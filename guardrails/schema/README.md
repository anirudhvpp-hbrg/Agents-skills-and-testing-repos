# Estate records

Defined once; also published as `estate.schema.json`, `estate.yaml`, `estate.proto`, `estate.rs` and `estate.py` in this folder.

## MemoryEvent

One learning, appended to 10 Memory/events/<device>/<date>.jsonl (the source of truth).

| field | type | meaning |
|---|---|---|
| seq | int | position in this device's log |
| ts | time | when |
| device | str | which device wrote it |
| op | str | add | reinforce | supersede | forget | answer |
| kind | str | atom | preference | decision | heuristic | procedure | episode | open_loop | scar | concept |
| domain | str | e.g. enterprise-learning-design |
| text | str | the memory in one sentence |
| source | str | session id, file or person |
| confidence | float | 0..1 |
| prev | str | hash of the previous event |
| hash | str | sha256(prev + event) |

## Card

A Markdown card in 20 Codex, 30 Meetings or 40 Agents: front matter plus sections.

| field | type | meaning |
|---|---|---|
| type | str | person | organization | project | domain | meeting | agent |
| name | str | display name |
| aliases | list[str] | other names, initials, emails |
| tags | list[str] | free tags |
| links | list[str] | names of related cards |
| updated | time | last change |
| confidence | float | how sure MITRA is of the card overall |
| sections | map | heading → body |

## LedgerEntry

One session or job, appended to 70 Sessions/ledger/<device>/<YYYY-MM>.jsonl.

| field | type | meaning |
|---|---|---|
| ts | time | when it ended |
| device | str | where |
| session | str | session id |
| kind | str | chat | automation | kernel |
| project | str | the project card it maps to |
| chat_type | str | build | fix | research | write | deck | data | review | explain | … |
| model | str | model label |
| tokens | int | input + output tokens |
| usd | float | cost |
| tools | list[str] | tools used |
| outcome | str | completed | corrected | failed | … |
| summary | str | one line |

## Question

Something MITRA could not resolve and asks you about (30 Meetings/QUESTIONS.md).

| field | type | meaning |
|---|---|---|
| id | str | short id |
| asked | time | when |
| about | str | a person, term or project |
| question | str | the question |
| context | str | where it came up |
| answer | str | your answer, when given |

## GoldenCase

A question you wrote, with the facts a right answer must contain.

| field | type | meaning |
|---|---|---|
| id | str | short id |
| question | str | the question |
| expect | list[str] | facts |
| category | str | grouping |
| added | time | when |
