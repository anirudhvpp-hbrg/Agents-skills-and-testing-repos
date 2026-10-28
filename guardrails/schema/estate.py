"""MITRA estate records (generated)."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class MemoryEvent:
    """One learning, appended to 10 Memory/events/<device>/<date>.jsonl (the source of truth)."""

    seq: int = 0  # position in this device's log
    ts: str = ""  # when
    device: str = ""  # which device wrote it
    op: str = ""  # add | reinforce | supersede | forget | answer
    kind: str = ""  # atom | preference | decision | heuristic | procedure | episode | open_loop | scar | concept
    domain: str = ""  # e.g. enterprise-learning-design
    text: str = ""  # the memory in one sentence
    source: str = ""  # session id, file or person
    confidence: float = 0.0  # 0..1
    prev: str = ""  # hash of the previous event
    hash: str = ""  # sha256(prev + event)

@dataclass
class Card:
    """A Markdown card in 20 Codex, 30 Meetings or 40 Agents: front matter plus sections."""

    type: str = ""  # person | organization | project | domain | meeting | agent
    name: str = ""  # display name
    aliases: list[str] = field(default_factory=list)  # other names, initials, emails
    tags: list[str] = field(default_factory=list)  # free tags
    links: list[str] = field(default_factory=list)  # names of related cards
    updated: str = ""  # last change
    confidence: float = 0.0  # how sure MITRA is of the card overall
    sections: dict[str, str] = field(default_factory=dict)  # heading → body

@dataclass
class LedgerEntry:
    """One session or job, appended to 70 Sessions/ledger/<device>/<YYYY-MM>.jsonl."""

    ts: str = ""  # when it ended
    device: str = ""  # where
    session: str = ""  # session id
    kind: str = ""  # chat | automation | kernel
    project: str = ""  # the project card it maps to
    chat_type: str = ""  # build | fix | research | write | deck | data | review | explain | …
    model: str = ""  # model label
    tokens: int = 0  # input + output tokens
    usd: float = 0.0  # cost
    tools: list[str] = field(default_factory=list)  # tools used
    outcome: str = ""  # completed | corrected | failed | …
    summary: str = ""  # one line

@dataclass
class Question:
    """Something MITRA could not resolve and asks you about (30 Meetings/QUESTIONS.md)."""

    id: str = ""  # short id
    asked: str = ""  # when
    about: str = ""  # a person, term or project
    question: str = ""  # the question
    context: str = ""  # where it came up
    answer: str = ""  # your answer, when given

@dataclass
class GoldenCase:
    """A question you wrote, with the facts a right answer must contain."""

    id: str = ""  # short id
    question: str = ""  # the question
    expect: list[str] = field(default_factory=list)  # facts
    category: str = ""  # grouping
    added: str = ""  # when
