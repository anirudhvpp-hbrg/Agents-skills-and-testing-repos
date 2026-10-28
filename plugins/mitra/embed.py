"""The embedder: potion-base-8M (a 29,528 × 256 static-embedding table, MIT) read natively — no numpy, no ML runtime.

Co-designed with how MITRA runs everywhere (Termux, a locked-down laptop, the Mac mini):
    weights    the safetensors file is memory-mapped; a sentence touches only its own ~20 rows (~20 KB), so the
               30 MB table costs page cache, not process memory, and loads in milliseconds
    tokenizer  BERT-uncased WordPiece from tokenizer.json, implemented here (normalise → split on whitespace and
               punctuation → greedy longest-match with ##), unknown pieces dropped
    vector     mean of the token rows, L2-normalised (the model2vec recipe), as an `array('f')` of 256 floats
    cache      the last 4,096 texts, so a request embedded for routing is free for recall and search
"""

from __future__ import annotations

import array
import json
import math
import mmap
import struct
import threading
import unicodedata
from collections import OrderedDict

DIM = 256
_dot = getattr(math, "sumprod", None) or (lambda a, b: sum(x * y for x, y in zip(a, b)))


def _is_punct(ch: str) -> bool:
    cp = ord(ch)
    if 33 <= cp <= 47 or 58 <= cp <= 64 or 91 <= cp <= 96 or 123 <= cp <= 126:
        return True
    return unicodedata.category(ch).startswith("P")


def _is_cjk(cp: int) -> bool:
    return (0x4E00 <= cp <= 0x9FFF or 0x3400 <= cp <= 0x4DBF or 0x20000 <= cp <= 0x2A6DF or 0x2A700 <= cp <= 0x2B73F
            or 0x2B740 <= cp <= 0x2B81F or 0x2B820 <= cp <= 0x2CEAF or 0xF900 <= cp <= 0xFAFF or 0x2F800 <= cp <= 0x2FA1F)


class WordPiece:
    def __init__(self, tokenizer_json: str):
        t = json.load(open(tokenizer_json, encoding="utf-8"))
        m = t["model"]
        if m.get("type") != "WordPiece":
            raise ValueError("expected a WordPiece tokenizer")
        self.vocab: dict[str, int] = m["vocab"]
        self.prefix = m.get("continuing_subword_prefix") or "##"
        self.unk = m.get("unk_token") or "[UNK]"
        self.max_chars = int(m.get("max_input_chars_per_word") or 100)
        self.lower = bool((t.get("normalizer") or {}).get("lowercase", True))

    def normalize(self, text: str) -> str:
        out = []
        for ch in text:
            cp = ord(ch)
            if cp == 0 or cp == 0xFFFD or unicodedata.category(ch) in ("Cc", "Cf") and ch not in "\t\n\r":
                continue
            if _is_cjk(cp):
                out.append(f" {ch} ")
            elif ch.isspace():
                out.append(" ")
            else:
                out.append(ch)
        s = "".join(out)
        if self.lower:  # BertNormalizer: lowercase also strips accents when strip_accents is unset
            s = s.lower()
            s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
        return s

    def words(self, text: str) -> list[str]:
        out, buf = [], []
        for ch in self.normalize(text):
            if ch.isspace():
                if buf:
                    out.append("".join(buf))
                    buf = []
            elif _is_punct(ch):
                if buf:
                    out.append("".join(buf))
                    buf = []
                out.append(ch)
            else:
                buf.append(ch)
        if buf:
            out.append("".join(buf))
        return out

    def ids(self, text: str) -> list[int]:
        out: list[int] = []
        for w in self.words(text):
            if len(w) > self.max_chars:
                continue
            start, pieces, bad = 0, [], False
            while start < len(w):
                end, cur = len(w), None
                while start < end:
                    sub = w[start:end] if start == 0 else self.prefix + w[start:end]
                    if sub in self.vocab:
                        cur = self.vocab[sub]
                        break
                    end -= 1
                if cur is None:
                    bad = True
                    break
                pieces.append(cur)
                start = end
            if not bad:
                out += pieces
        return out


class Embedder:
    def __init__(self, weights: str, tokenizer_json: str, cache_size: int = 4096):
        self.tok = WordPiece(tokenizer_json)
        self._fh = open(weights, "rb")
        self._mm = mmap.mmap(self._fh.fileno(), 0, access=mmap.ACCESS_READ)
        n = struct.unpack("<Q", self._mm[:8])[0]
        header = json.loads(self._mm[8:8 + n])
        e = header["embeddings"]
        if e["dtype"] != "F32" or len(e["shape"]) != 2:
            raise ValueError("expected a float32 [vocab, dim] embedding table")
        self.vocab_size, self.dim = e["shape"]
        self._base = 8 + n + e["data_offsets"][0]
        self._row = self.dim * 4
        self._cache: OrderedDict[str, array.array] = OrderedDict()
        self._cache_size = cache_size
        self._lock = threading.Lock()  # one embedder serves the turn worker, the steward and capture threads

    def _rowvec(self, i: int) -> array.array:
        a = array.array("f")
        off = self._base + i * self._row
        a.frombytes(self._mm[off:off + self._row])
        return a

    def encode(self, text: str) -> array.array | None:
        """The normalised 256-d vector of a text, or None when no token of it is in the vocabulary."""
        key = text[:2000]
        with self._lock:
            hit = self._cache.get(key)
            if hit is not None:
                self._cache.move_to_end(key)
                return hit
        ids = self.tok.ids(key)
        if not ids:
            return None
        acc = [0.0] * self.dim
        for i in ids:
            if 0 <= i < self.vocab_size:
                r = self._rowvec(i)
                for d in range(self.dim):
                    acc[d] += r[d]
        norm = math.sqrt(sum(x * x for x in acc)) or 1.0
        v = array.array("f", (x / norm for x in acc))
        with self._lock:
            self._cache[key] = v
            while len(self._cache) > self._cache_size:
                self._cache.popitem(last=False)
        return v

    @staticmethod
    def cos(a, b) -> float:
        """Cosine of two normalised vectors: a dot product, in C where Python has it (math.sumprod, 3.12+)."""
        return _dot(a, b)

    def close(self) -> None:
        self._mm.close()
        self._fh.close()
