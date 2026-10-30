"""Export TripoSR's image -> scene-codes graph to ONNX fp16 and measure it on onnxruntime CPU.

Why this shape: torch is a BUILD dependency, not a SHIP dependency. Export once on a build machine,
ship onnxruntime + the .onnx file, and the user's box never sees torch or CUDA. Measured size for
this graph is ~838 MB; one CPU forward is ~13-15 s at a ~4.2 GB RSS peak, so read the RAM number
before promising a ceiling.

Prerequisites (build machine only):
  git clone --depth 1 https://github.com/VAST-AI-Research/TripoSR <src>
  pull BOTH files from huggingface.co/stabilityai/TripoSR into <src>/weights/:
      model.ckpt (1.68 GB) and config.yaml (987 B — NOT in the git repo)

Usage:
  python export_triposr_onnx.py --src C:/MITRA/src/TripoSR --out ./triposr_image2scenecode.fp16.onnx

ponytail: one graph, one file. Isosurface, colour, scale, repair and STL export stay in
numpy/trimesh downstream; never ship the CUDA marching-cubes extension.
"""
import argparse
import os
import sys
import types


def peak_rss_gb():
    """Peak working set on Windows; falls back to psutil elsewhere."""
    try:
        import psutil  # optional
        return psutil.Process().memory_info().rss / 1e9
    except Exception:
        pass
    try:
        import ctypes
        from ctypes import wintypes as w

        class PMC(ctypes.Structure):
            _fields_ = [("cb", w.DWORD), ("PageFaultCount", w.DWORD),
                        ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                        ("a", ctypes.c_size_t), ("b", ctypes.c_size_t), ("c", ctypes.c_size_t),
                        ("d", ctypes.c_size_t), ("PagefileUsage", ctypes.c_size_t),
                        ("PeakPagefileUsage", ctypes.c_size_t)]

        p = PMC()
        p.cb = ctypes.sizeof(PMC)
        ctypes.windll.psapi.GetProcessMemoryInfo(
            ctypes.windll.kernel32.GetCurrentProcess(), ctypes.byref(p), p.cb)
        return p.WorkingSetSize / 1e9
    except Exception:
        return -1.0


def remap_vit_key(key: str) -> str:
    """Old transformers ViT naming -> current naming. Keys start with 'encoder.', so no leading dot."""
    key = key.replace("encoder.layer.", "layers.")
    for old, new in (
        (".attention.attention.query.", ".attention.q_proj."),
        (".attention.attention.key.", ".attention.k_proj."),
        (".attention.attention.value.", ".attention.v_proj."),
        (".attention.output.dense.", ".attention.o_proj."),
        (".intermediate.dense.", ".mlp.fc1."),
        (".output.dense.", ".mlp.fc2."),
    ):
        key = key.replace(old, new)
    return key


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="TripoSR checkout containing tsr/ and weights/")
    ap.add_argument("--out", default="triposr_image2scenecode.fp16.onnx")
    ap.add_argument("--skip-ort", action="store_true", help="export only, do not run onnxruntime")
    args = ap.parse_args()

    import torch
    import torch.nn as nn
    from einops import rearrange
    from omegaconf import OmegaConf

    src = os.path.abspath(args.src)
    weights = os.path.join(src, "weights")
    for required in (os.path.join(weights, "model.ckpt"), os.path.join(weights, "config.yaml")):
        if not os.path.exists(required):
            print(f"missing {required}\n"
                  "pull model.ckpt AND config.yaml from stabilityai/TripoSR into weights/", flush=True)
            return 2
    sys.path.insert(0, src)

    # TripoSR imports this CUDA extension at module load; surface extraction stays in numpy.
    stub = types.ModuleType("torchmcubes")
    stub.marching_cubes = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("stubbed"))
    sys.modules["torchmcubes"] = stub

    from tsr.system import TSR

    cfg = OmegaConf.load(os.path.join(weights, "config.yaml"))
    cfg.backbone.in_channels = int(cfg.tokenizer.num_channels)  # pin the interpolation or OmegaConf raises
    model = TSR(cfg)

    ckpt = torch.load(os.path.join(weights, "model.ckpt"), map_location="cpu")
    state = ckpt.get("state_dict", ckpt)
    remapped = {}
    for key, value in state.items():
        remapped[remap_vit_key(key) if key.startswith("image_tokenizer.model.") else key] = value
    missing, unexpected = model.load_state_dict(remapped, strict=False)
    print(f"load: missing={len(missing)} unexpected={len(unexpected)}", flush=True)
    if missing or unexpected:
        print("  first missing:", list(missing)[:4], flush=True)
        print("  first unexpected:", list(unexpected)[:4], flush=True)
        return 3  # a key-map change upstream: fix remap_vit_key before exporting
    model.eval()

    class Graph(nn.Module):
        """image -> scene codes. Plane tokens drive the backbone; image tokens are the condition."""

        def __init__(self, m):
            super().__init__()
            self.m = m

        def forward(self, image):
            tokens = self.m.image_tokenizer(image[:, None])
            tokens = rearrange(tokens, "B Nv C Nt -> B (Nv Nt) C", Nv=1)
            planes = self.m.tokenizer(image.shape[0])
            planes = self.m.backbone(planes, encoder_hidden_states=tokens)
            return self.m.post_processor(self.m.tokenizer.detokenize(planes))

    graph = Graph(model).eval().half()
    dummy = torch.rand(1, 3, 512, 512).half()
    with torch.no_grad():
        shape = tuple(graph(dummy).shape)
    print(f"scene codes {shape}", flush=True)

    torch.onnx.export(graph, (dummy,), args.out, input_names=["image"],
                      output_names=["scene_codes"], opset_version=17,
                      dynamo=False, do_constant_folding=True)
    print(f"exported {args.out} {os.path.getsize(args.out) / 1e6:.1f} MB", flush=True)
    if args.skip_ort:
        return 0

    import numpy as np
    import onnxruntime as ort

    opts = ort.SessionOptions()
    opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    session = ort.InferenceSession(args.out, opts, providers=["CPUExecutionProvider"])
    feed = dummy.numpy()
    import time
    started = time.time()
    out = session.run(None, {"image": feed})[0]
    print(f"ort-cpu forward {time.time() - started:.2f}s out {out.shape} {out.dtype}", flush=True)
    print(f"peak rss {peak_rss_gb():.2f} GB", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
