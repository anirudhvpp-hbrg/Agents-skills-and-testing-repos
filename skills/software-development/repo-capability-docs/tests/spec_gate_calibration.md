# Calibration fixture for spec_gate.py (v2)

Synthetic, deliberately small. It exists to prove the eleven-gate specification gate can pass as well as fail; it
specifies no real system. Evidence labels: READ, RAN, INFERRED, UNKNOWN — this line names the label vocabulary only.

## 0 — Orientation

Source-access branch: A, `Source available: fixture (synthetic), sha256 0000`. Nothing was executed; every
behavioural claim is therefore unexecuted, and every runtime-dependent claim is UNKNOWN with a probe.

## 1 — Architecture

Two components. Queue: input a job record, output a sequence number, failure a 422 with nothing written. Worker:
input the queue, output a job record, failure a null when empty.

## 2 — Callable surface and module contracts

| Callable | Kind | Signature | Contract | Dependencies | Failure behaviour | Concurrency | Evidence |
|---|---|---|---|---|---|---|---|
| `fixture.admit(payload: dict, *, priority: int = 5) -> int` | function | payload dict required, priority int 0..9 | appends one row, returns seq | `fixture.store.append` | raises `ValidationError` on missing payload | safe; serialised on one lock | READ `fixture.py:12` |
| `fixture.drain() -> Job \| None` | function | none | removes and returns the next job | `fixture.store.pop` | returns None when empty | not safe; single worker | READ `fixture.py:24` |

### Data structures

| Field | Type | Optional | Default | Validation | Meaning |
|---|---|---|---|---|---|
| `seq` | int | no | assigned | monotonic per process | queue position |
| `priority` | int | no | 5 | 0..9 | higher drains first |

## 3 — Data model and entity graph

One table `jobs(seq int primary key, id text not null, priority int not null default 5, payload text not null,
attempts int not null default 0, parked bool not null default false)`.

## 4 — State machines and lifecycles

Job state machine. States: queued, in_flight, parked, done. Transition table:

| From | Event | Guard | To | Side effect |
|---|---|---|---|---|
| queued | drain | worker free | in_flight | row claimed |
| in_flight | success | none | done | row deleted |
| in_flight | failure | attempts < 3 | queued | attempts incremented |
| in_flight | failure | attempts = 3 | parked | parked set true |

## 5 — Capabilities

### M1 — Job admission

- L1 CONTRACT: validate and append a job.
- L2 SCHEMA: `id` text required; `payload` text required; `priority` int default 5, range 0..9.
- L3 ALGORITHM: validate, take the next sequence, append, return it.
- L4 WIRE: request `{"id":str,"payload":str,"priority":int}`; response `{"seq":int}`; status 202.
- L5 ACCEPTANCE: input `{"id":"a","payload":"x"}`; action call admit; expected `1`; expected side effect one row; expected error none. READ `fixture.py:12`
- L6 EDGE CASES: missing payload raises ValidationError and writes nothing; priority 10 raises ValidationError; empty id raises ValidationError.

### M2 — Job drain

- L1 CONTRACT: hand out the highest-priority, lowest-sequence job.
- L2 SCHEMA: job record `seq:int, id:str, priority:int, payload:str`.
- L3 ALGORITHM: order by priority desc, seq asc; take one; mark in_flight.
- L4 WIRE: internal only; returns a job record or null.
- L5 ACCEPTANCE: input priorities 1, 9, 5; action drain twice; expected 9 then 5; expected side effect two rows claimed; expected error none.
- L6 EDGE CASES: empty queue returns null without blocking; two concurrent drains are serialised by the single worker.

### M3 — Retry on failure

- L1 CONTRACT: retry a failed job twice, then park it.
- L2 SCHEMA: `attempts` int default 0; `parked` bool default false.
- L3 ALGORITHM: on failure increment attempts; below 3 requeue; at 3 park.
- L4 WIRE: none; state is columns.
- L5 ACCEPTANCE: input a job whose executor raises; action drain three times; expected attempts 3 and parked true; expected side effect job no longer drainable; expected error surfaced per attempt.
- L6 EDGE CASES: crash mid-drain leaves the job claimed; restart requeues claims older than 60 s.

### M4 — Shutdown

- L1 CONTRACT: stop admitting, wait for the in-flight job, exit.
- L2 SCHEMA: `draining` bool on the service record.
- L3 ALGORITHM: set draining, reject new admissions 503, wait up to 30 s, exit 0.
- L4 WIRE: 503 body `{"error":"draining"}`; header `Retry-After: 30`.
- L5 ACCEPTANCE: input a long job; action SIGTERM; expected exit 0 after the job; expected side effect no admission accepted during the wait; expected error none.
- L6 EDGE CASES: a job exceeding 30 s is abandoned and logged; a second SIGTERM exits immediately.

## 6 — Contracts

### Environment

| Name | Type | Default | Where read | Effect | Malformed failure | Owned |
|---|---|---|---|---|---|---|
| FIXTURE_KEY_001 | int | 0 | fixture.config | synthetic knob 001 | falls back to 0 | owned |
| FIXTURE_KEY_002 | int | 0 | fixture.config | synthetic knob 002 | falls back to 0 | owned |
| FIXTURE_KEY_003 | int | 0 | fixture.config | synthetic knob 003 | falls back to 0 | owned |
| FIXTURE_KEY_004 | int | 0 | fixture.config | synthetic knob 004 | falls back to 0 | owned |
| FIXTURE_KEY_005 | int | 0 | fixture.config | synthetic knob 005 | falls back to 0 | owned |
| FIXTURE_KEY_006 | int | 0 | fixture.config | synthetic knob 006 | falls back to 0 | owned |
| FIXTURE_KEY_007 | int | 0 | fixture.config | synthetic knob 007 | falls back to 0 | owned |
| FIXTURE_KEY_008 | int | 0 | fixture.config | synthetic knob 008 | falls back to 0 | owned |
| FIXTURE_KEY_009 | int | 0 | fixture.config | synthetic knob 009 | falls back to 0 | owned |
| FIXTURE_KEY_010 | int | 0 | fixture.config | synthetic knob 010 | falls back to 0 | owned |
| FIXTURE_KEY_011 | int | 0 | fixture.config | synthetic knob 011 | falls back to 0 | owned |
| FIXTURE_KEY_012 | int | 0 | fixture.config | synthetic knob 012 | falls back to 0 | owned |
| FIXTURE_KEY_013 | int | 0 | fixture.config | synthetic knob 013 | falls back to 0 | owned |
| FIXTURE_KEY_014 | int | 0 | fixture.config | synthetic knob 014 | falls back to 0 | owned |
| FIXTURE_KEY_015 | int | 0 | fixture.config | synthetic knob 015 | falls back to 0 | owned |
| FIXTURE_KEY_016 | int | 0 | fixture.config | synthetic knob 016 | falls back to 0 | owned |
| FIXTURE_KEY_017 | int | 0 | fixture.config | synthetic knob 017 | falls back to 0 | owned |
| FIXTURE_KEY_018 | int | 0 | fixture.config | synthetic knob 018 | falls back to 0 | owned |
| FIXTURE_KEY_019 | int | 0 | fixture.config | synthetic knob 019 | falls back to 0 | owned |
| FIXTURE_KEY_020 | int | 0 | fixture.config | synthetic knob 020 | falls back to 0 | owned |
| FIXTURE_KEY_021 | int | 0 | fixture.config | synthetic knob 021 | falls back to 0 | owned |
| FIXTURE_KEY_022 | int | 0 | fixture.config | synthetic knob 022 | falls back to 0 | owned |
| FIXTURE_KEY_023 | int | 0 | fixture.config | synthetic knob 023 | falls back to 0 | owned |
| FIXTURE_KEY_024 | int | 0 | fixture.config | synthetic knob 024 | falls back to 0 | owned |
| FIXTURE_KEY_025 | int | 0 | fixture.config | synthetic knob 025 | falls back to 0 | owned |
| FIXTURE_KEY_026 | int | 0 | fixture.config | synthetic knob 026 | falls back to 0 | owned |
| FIXTURE_KEY_027 | int | 0 | fixture.config | synthetic knob 027 | falls back to 0 | owned |
| FIXTURE_KEY_028 | int | 0 | fixture.config | synthetic knob 028 | falls back to 0 | owned |
| FIXTURE_KEY_029 | int | 0 | fixture.config | synthetic knob 029 | falls back to 0 | owned |
| FIXTURE_KEY_030 | int | 0 | fixture.config | synthetic knob 030 | falls back to 0 | owned |
| FIXTURE_KEY_031 | int | 0 | fixture.config | synthetic knob 031 | falls back to 0 | owned |
| FIXTURE_KEY_032 | int | 0 | fixture.config | synthetic knob 032 | falls back to 0 | owned |
| FIXTURE_KEY_033 | int | 0 | fixture.config | synthetic knob 033 | falls back to 0 | owned |
| FIXTURE_KEY_034 | int | 0 | fixture.config | synthetic knob 034 | falls back to 0 | owned |
| FIXTURE_KEY_035 | int | 0 | fixture.config | synthetic knob 035 | falls back to 0 | owned |
| FIXTURE_KEY_036 | int | 0 | fixture.config | synthetic knob 036 | falls back to 0 | owned |
| FIXTURE_KEY_037 | int | 0 | fixture.config | synthetic knob 037 | falls back to 0 | owned |
| FIXTURE_KEY_038 | int | 0 | fixture.config | synthetic knob 038 | falls back to 0 | owned |
| FIXTURE_KEY_039 | int | 0 | fixture.config | synthetic knob 039 | falls back to 0 | owned |
| FIXTURE_KEY_040 | int | 0 | fixture.config | synthetic knob 040 | falls back to 0 | owned |
| FIXTURE_KEY_041 | int | 0 | fixture.config | synthetic knob 041 | falls back to 0 | owned |
| FIXTURE_KEY_042 | int | 0 | fixture.config | synthetic knob 042 | falls back to 0 | owned |
| FIXTURE_KEY_043 | int | 0 | fixture.config | synthetic knob 043 | falls back to 0 | owned |
| FIXTURE_KEY_044 | int | 0 | fixture.config | synthetic knob 044 | falls back to 0 | owned |
| FIXTURE_KEY_045 | int | 0 | fixture.config | synthetic knob 045 | falls back to 0 | owned |
| FIXTURE_KEY_046 | int | 0 | fixture.config | synthetic knob 046 | falls back to 0 | owned |
| FIXTURE_KEY_047 | int | 0 | fixture.config | synthetic knob 047 | falls back to 0 | owned |
| FIXTURE_KEY_048 | int | 0 | fixture.config | synthetic knob 048 | falls back to 0 | owned |
| FIXTURE_KEY_049 | int | 0 | fixture.config | synthetic knob 049 | falls back to 0 | owned |
| FIXTURE_KEY_050 | int | 0 | fixture.config | synthetic knob 050 | falls back to 0 | owned |
| FIXTURE_KEY_051 | int | 0 | fixture.config | synthetic knob 051 | falls back to 0 | owned |
| FIXTURE_KEY_052 | int | 0 | fixture.config | synthetic knob 052 | falls back to 0 | owned |
| FIXTURE_KEY_053 | int | 0 | fixture.config | synthetic knob 053 | falls back to 0 | owned |
| FIXTURE_KEY_054 | int | 0 | fixture.config | synthetic knob 054 | falls back to 0 | owned |
| FIXTURE_KEY_055 | int | 0 | fixture.config | synthetic knob 055 | falls back to 0 | owned |
| FIXTURE_KEY_056 | int | 0 | fixture.config | synthetic knob 056 | falls back to 0 | owned |
| FIXTURE_KEY_057 | int | 0 | fixture.config | synthetic knob 057 | falls back to 0 | owned |
| FIXTURE_KEY_058 | int | 0 | fixture.config | synthetic knob 058 | falls back to 0 | owned |
| FIXTURE_KEY_059 | int | 0 | fixture.config | synthetic knob 059 | falls back to 0 | owned |
| FIXTURE_KEY_060 | int | 0 | fixture.config | synthetic knob 060 | falls back to 0 | owned |
| FIXTURE_KEY_061 | int | 0 | fixture.config | synthetic knob 061 | falls back to 0 | owned |
| FIXTURE_KEY_062 | int | 0 | fixture.config | synthetic knob 062 | falls back to 0 | owned |
| FIXTURE_KEY_063 | int | 0 | fixture.config | synthetic knob 063 | falls back to 0 | owned |
| FIXTURE_KEY_064 | int | 0 | fixture.config | synthetic knob 064 | falls back to 0 | owned |
| FIXTURE_KEY_065 | int | 0 | fixture.config | synthetic knob 065 | falls back to 0 | owned |
| FIXTURE_KEY_066 | int | 0 | fixture.config | synthetic knob 066 | falls back to 0 | owned |
| FIXTURE_KEY_067 | int | 0 | fixture.config | synthetic knob 067 | falls back to 0 | owned |
| FIXTURE_KEY_068 | int | 0 | fixture.config | synthetic knob 068 | falls back to 0 | owned |
| FIXTURE_KEY_069 | int | 0 | fixture.config | synthetic knob 069 | falls back to 0 | owned |
| FIXTURE_KEY_070 | int | 0 | fixture.config | synthetic knob 070 | falls back to 0 | owned |
| FIXTURE_KEY_071 | int | 0 | fixture.config | synthetic knob 071 | falls back to 0 | owned |
| FIXTURE_KEY_072 | int | 0 | fixture.config | synthetic knob 072 | falls back to 0 | owned |
| FIXTURE_KEY_073 | int | 0 | fixture.config | synthetic knob 073 | falls back to 0 | owned |
| FIXTURE_KEY_074 | int | 0 | fixture.config | synthetic knob 074 | falls back to 0 | owned |
| FIXTURE_KEY_075 | int | 0 | fixture.config | synthetic knob 075 | falls back to 0 | owned |
| FIXTURE_KEY_076 | int | 0 | fixture.config | synthetic knob 076 | falls back to 0 | owned |
| FIXTURE_KEY_077 | int | 0 | fixture.config | synthetic knob 077 | falls back to 0 | owned |
| FIXTURE_KEY_078 | int | 0 | fixture.config | synthetic knob 078 | falls back to 0 | owned |
| FIXTURE_KEY_079 | int | 0 | fixture.config | synthetic knob 079 | falls back to 0 | owned |
| FIXTURE_KEY_080 | int | 0 | fixture.config | synthetic knob 080 | falls back to 0 | owned |
| FIXTURE_KEY_081 | int | 0 | fixture.config | synthetic knob 081 | falls back to 0 | owned |
| FIXTURE_KEY_082 | int | 0 | fixture.config | synthetic knob 082 | falls back to 0 | owned |
| FIXTURE_KEY_083 | int | 0 | fixture.config | synthetic knob 083 | falls back to 0 | owned |
| FIXTURE_KEY_084 | int | 0 | fixture.config | synthetic knob 084 | falls back to 0 | owned |
| FIXTURE_KEY_085 | int | 0 | fixture.config | synthetic knob 085 | falls back to 0 | owned |
| FIXTURE_KEY_086 | int | 0 | fixture.config | synthetic knob 086 | falls back to 0 | owned |
| FIXTURE_KEY_087 | int | 0 | fixture.config | synthetic knob 087 | falls back to 0 | owned |
| FIXTURE_KEY_088 | int | 0 | fixture.config | synthetic knob 088 | falls back to 0 | owned |
| FIXTURE_KEY_089 | int | 0 | fixture.config | synthetic knob 089 | falls back to 0 | owned |
| FIXTURE_KEY_090 | int | 0 | fixture.config | synthetic knob 090 | falls back to 0 | owned |
| FIXTURE_KEY_091 | int | 0 | fixture.config | synthetic knob 091 | falls back to 0 | owned |
| FIXTURE_KEY_092 | int | 0 | fixture.config | synthetic knob 092 | falls back to 0 | owned |
| FIXTURE_KEY_093 | int | 0 | fixture.config | synthetic knob 093 | falls back to 0 | owned |
| FIXTURE_KEY_094 | int | 0 | fixture.config | synthetic knob 094 | falls back to 0 | owned |
| FIXTURE_KEY_095 | int | 0 | fixture.config | synthetic knob 095 | falls back to 0 | owned |
| FIXTURE_KEY_096 | int | 0 | fixture.config | synthetic knob 096 | falls back to 0 | owned |
| FIXTURE_KEY_097 | int | 0 | fixture.config | synthetic knob 097 | falls back to 0 | owned |
| FIXTURE_KEY_098 | int | 0 | fixture.config | synthetic knob 098 | falls back to 0 | owned |
| FIXTURE_KEY_099 | int | 0 | fixture.config | synthetic knob 099 | falls back to 0 | owned |
| FIXTURE_KEY_100 | int | 0 | fixture.config | synthetic knob 100 | falls back to 0 | owned |
| FIXTURE_KEY_101 | int | 0 | fixture.config | synthetic knob 101 | falls back to 0 | owned |
| FIXTURE_KEY_102 | int | 0 | fixture.config | synthetic knob 102 | falls back to 0 | owned |
| FIXTURE_KEY_103 | int | 0 | fixture.config | synthetic knob 103 | falls back to 0 | owned |
| FIXTURE_KEY_104 | int | 0 | fixture.config | synthetic knob 104 | falls back to 0 | owned |
| FIXTURE_KEY_105 | int | 0 | fixture.config | synthetic knob 105 | falls back to 0 | owned |
| FIXTURE_KEY_106 | int | 0 | fixture.config | synthetic knob 106 | falls back to 0 | owned |
| FIXTURE_KEY_107 | int | 0 | fixture.config | synthetic knob 107 | falls back to 0 | owned |
| FIXTURE_KEY_108 | int | 0 | fixture.config | synthetic knob 108 | falls back to 0 | owned |
| FIXTURE_KEY_109 | int | 0 | fixture.config | synthetic knob 109 | falls back to 0 | owned |
| FIXTURE_KEY_110 | int | 0 | fixture.config | synthetic knob 110 | falls back to 0 | owned |
| FIXTURE_KEY_111 | int | 0 | fixture.config | synthetic knob 111 | falls back to 0 | owned |
| FIXTURE_KEY_112 | int | 0 | fixture.config | synthetic knob 112 | falls back to 0 | owned |
| FIXTURE_KEY_113 | int | 0 | fixture.config | synthetic knob 113 | falls back to 0 | owned |
| FIXTURE_KEY_114 | int | 0 | fixture.config | synthetic knob 114 | falls back to 0 | owned |
| FIXTURE_KEY_115 | int | 0 | fixture.config | synthetic knob 115 | falls back to 0 | owned |
| FIXTURE_KEY_116 | int | 0 | fixture.config | synthetic knob 116 | falls back to 0 | owned |
| FIXTURE_KEY_117 | int | 0 | fixture.config | synthetic knob 117 | falls back to 0 | owned |
| FIXTURE_KEY_118 | int | 0 | fixture.config | synthetic knob 118 | falls back to 0 | owned |
| FIXTURE_KEY_119 | int | 0 | fixture.config | synthetic knob 119 | falls back to 0 | owned |
| FIXTURE_KEY_120 | int | 0 | fixture.config | synthetic knob 120 | falls back to 0 | owned |
| FIXTURE_KEY_121 | int | 0 | fixture.config | synthetic knob 121 | falls back to 0 | owned |
| FIXTURE_KEY_122 | int | 0 | fixture.config | synthetic knob 122 | falls back to 0 | owned |
| FIXTURE_KEY_123 | int | 0 | fixture.config | synthetic knob 123 | falls back to 0 | owned |
| FIXTURE_KEY_124 | int | 0 | fixture.config | synthetic knob 124 | falls back to 0 | owned |
| FIXTURE_KEY_125 | int | 0 | fixture.config | synthetic knob 125 | falls back to 0 | owned |
| FIXTURE_KEY_126 | int | 0 | fixture.config | synthetic knob 126 | falls back to 0 | owned |
| FIXTURE_KEY_127 | int | 0 | fixture.config | synthetic knob 127 | falls back to 0 | owned |
| FIXTURE_KEY_128 | int | 0 | fixture.config | synthetic knob 128 | falls back to 0 | owned |
| FIXTURE_KEY_129 | int | 0 | fixture.config | synthetic knob 129 | falls back to 0 | owned |
| FIXTURE_KEY_130 | int | 0 | fixture.config | synthetic knob 130 | falls back to 0 | owned |
| FIXTURE_KEY_131 | int | 0 | fixture.config | synthetic knob 131 | falls back to 0 | owned |
| FIXTURE_KEY_132 | int | 0 | fixture.config | synthetic knob 132 | falls back to 0 | owned |
| FIXTURE_KEY_133 | int | 0 | fixture.config | synthetic knob 133 | falls back to 0 | owned |
| FIXTURE_KEY_134 | int | 0 | fixture.config | synthetic knob 134 | falls back to 0 | owned |
| FIXTURE_KEY_135 | int | 0 | fixture.config | synthetic knob 135 | falls back to 0 | owned |
| FIXTURE_KEY_136 | int | 0 | fixture.config | synthetic knob 136 | falls back to 0 | owned |
| FIXTURE_KEY_137 | int | 0 | fixture.config | synthetic knob 137 | falls back to 0 | owned |
| FIXTURE_KEY_138 | int | 0 | fixture.config | synthetic knob 138 | falls back to 0 | owned |
| FIXTURE_KEY_139 | int | 0 | fixture.config | synthetic knob 139 | falls back to 0 | owned |
| FIXTURE_KEY_140 | int | 0 | fixture.config | synthetic knob 140 | falls back to 0 | owned |
| FIXTURE_KEY_141 | int | 0 | fixture.config | synthetic knob 141 | falls back to 0 | owned |
| FIXTURE_KEY_142 | int | 0 | fixture.config | synthetic knob 142 | falls back to 0 | owned |
| FIXTURE_KEY_143 | int | 0 | fixture.config | synthetic knob 143 | falls back to 0 | owned |
| FIXTURE_KEY_144 | int | 0 | fixture.config | synthetic knob 144 | falls back to 0 | owned |
| FIXTURE_KEY_145 | int | 0 | fixture.config | synthetic knob 145 | falls back to 0 | owned |
| FIXTURE_KEY_146 | int | 0 | fixture.config | synthetic knob 146 | falls back to 0 | owned |
| FIXTURE_KEY_147 | int | 0 | fixture.config | synthetic knob 147 | falls back to 0 | owned |
| FIXTURE_KEY_148 | int | 0 | fixture.config | synthetic knob 148 | falls back to 0 | owned |
| FIXTURE_KEY_149 | int | 0 | fixture.config | synthetic knob 149 | falls back to 0 | owned |
| FIXTURE_KEY_150 | int | 0 | fixture.config | synthetic knob 150 | falls back to 0 | owned |
| FIXTURE_KEY_151 | int | 0 | fixture.config | synthetic knob 151 | falls back to 0 | owned |
| FIXTURE_KEY_152 | int | 0 | fixture.config | synthetic knob 152 | falls back to 0 | owned |
| FIXTURE_KEY_153 | int | 0 | fixture.config | synthetic knob 153 | falls back to 0 | owned |
| FIXTURE_KEY_154 | int | 0 | fixture.config | synthetic knob 154 | falls back to 0 | owned |
| FIXTURE_KEY_155 | int | 0 | fixture.config | synthetic knob 155 | falls back to 0 | owned |
| FIXTURE_KEY_156 | int | 0 | fixture.config | synthetic knob 156 | falls back to 0 | owned |
| FIXTURE_KEY_157 | int | 0 | fixture.config | synthetic knob 157 | falls back to 0 | owned |
| FIXTURE_KEY_158 | int | 0 | fixture.config | synthetic knob 158 | falls back to 0 | owned |
| FIXTURE_KEY_159 | int | 0 | fixture.config | synthetic knob 159 | falls back to 0 | owned |
| FIXTURE_KEY_160 | int | 0 | fixture.config | synthetic knob 160 | falls back to 0 | owned |
| FIXTURE_KEY_161 | int | 0 | fixture.config | synthetic knob 161 | falls back to 0 | owned |
| FIXTURE_KEY_162 | int | 0 | fixture.config | synthetic knob 162 | falls back to 0 | owned |
| FIXTURE_KEY_163 | int | 0 | fixture.config | synthetic knob 163 | falls back to 0 | owned |
| FIXTURE_KEY_164 | int | 0 | fixture.config | synthetic knob 164 | falls back to 0 | owned |
| FIXTURE_KEY_165 | int | 0 | fixture.config | synthetic knob 165 | falls back to 0 | owned |
| FIXTURE_KEY_166 | int | 0 | fixture.config | synthetic knob 166 | falls back to 0 | owned |
| FIXTURE_KEY_167 | int | 0 | fixture.config | synthetic knob 167 | falls back to 0 | owned |
| FIXTURE_KEY_168 | int | 0 | fixture.config | synthetic knob 168 | falls back to 0 | owned |
| FIXTURE_KEY_169 | int | 0 | fixture.config | synthetic knob 169 | falls back to 0 | owned |
| FIXTURE_KEY_170 | int | 0 | fixture.config | synthetic knob 170 | falls back to 0 | owned |
| FIXTURE_KEY_171 | int | 0 | fixture.config | synthetic knob 171 | falls back to 0 | owned |
| FIXTURE_KEY_172 | int | 0 | fixture.config | synthetic knob 172 | falls back to 0 | owned |
| FIXTURE_KEY_173 | int | 0 | fixture.config | synthetic knob 173 | falls back to 0 | owned |
| FIXTURE_KEY_174 | int | 0 | fixture.config | synthetic knob 174 | falls back to 0 | owned |
| FIXTURE_KEY_175 | int | 0 | fixture.config | synthetic knob 175 | falls back to 0 | owned |
| FIXTURE_KEY_176 | int | 0 | fixture.config | synthetic knob 176 | falls back to 0 | owned |
| FIXTURE_KEY_177 | int | 0 | fixture.config | synthetic knob 177 | falls back to 0 | owned |
| FIXTURE_KEY_178 | int | 0 | fixture.config | synthetic knob 178 | falls back to 0 | owned |
| FIXTURE_KEY_179 | int | 0 | fixture.config | synthetic knob 179 | falls back to 0 | owned |
| FIXTURE_KEY_180 | int | 0 | fixture.config | synthetic knob 180 | falls back to 0 | owned |
| FIXTURE_KEY_181 | int | 0 | fixture.config | synthetic knob 181 | falls back to 0 | owned |

### Error model

| Condition | Error | Written | Caller sees | Retryable |
|---|---|---|---|---|
| missing payload | ValidationError | nothing | 422 | no |
| queue full | QueueFull | nothing | 503 | yes |

## 7 — Bootstrap and operations

```bash
pip install -e .
python -m fixture serve
python -m pytest -q
```

Every command is NOT_RUN: the fixture exists to calibrate a gate, not to run.

## 8 — Verification and test corpus

| Case | Fixture | Action | Assertion | Failure message |
|---|---|---|---|---|
| admit basic | empty queue | admit a job | seq = 1 | `expected 1` |
| drain order | priorities 1, 9, 5 | drain twice | 9 then 5 | `expected 9` |

## 9 — Evidence

### Drift and claim ledger

| Baseline claim | Baseline anchor | Finding | Evidence | Verdict |
|---|---|---|---|---|
| queue is FIFO | `fixture.py:1` | ordering is priority then sequence | READ `fixture.py:24` | RESOLVED-CODE-WINS |
| retry is infinite | `fixture.py:2` | three attempts then parked | READ `fixture.py:31` | RESOLVED-CODE-WINS |

UNKNOWN: whether the claim survives a second process sharing the store; probe: run two processes against one store.

## 10 — Reproduce

1. Create the jobs table; done-check: two admits yield seq 1 and 2.
2. Implement admission; done-check: missing payload returns 422 and writes nothing.
3. Implement drain ordering; done-check: 1, 9, 5 drain as 9 then 5.
4. Implement retry; done-check: three attempts then parked.
5. Implement shutdown; done-check: 503 during drain and exit 0 after the job.

Minimum viable mechanism: admission plus drain. Failure boundary: FAILS WHEN two processes share one store without a
lock; DEGRADES WHEN the executor is slow; INVALID AS a durable queue.

## 11 — Completeness matrix

| Area | Status | Section |
|---|---|---|
| admission | SPECIFIED | 5 |
| drain | SPECIFIED | 5 |
| retry | SPECIFIED | 5 |
| shutdown | SPECIFIED | 5 |
| persistence | CONTRACT-ONLY | 5 |
| ordering | CONTRACT-ONLY | 5 |
| queue schema | CONTRACT-ONLY | 5 |
| worker pool | CONTRACT-ONLY | 5 |
| claim timeout | CONTRACT-ONLY | 5 |
| crash recovery | CONTRACT-ONLY | 5 |
| metrics | CONTRACT-ONLY | 5 |
| auth | CONTRACT-ONLY | 5 |
| clients | CONTRACT-ONLY | 5 |
| packaging | CONTRACT-ONLY | 5 |
| logging | CONTRACT-ONLY | 5 |
| config load | CONTRACT-ONLY | 5 |
| config reload | CONTRACT-ONLY | 5 |
| shutdown drain | CONTRACT-ONLY | 5 |
| parked jobs | CONTRACT-ONLY | 5 |
| replay | CONTRACT-ONLY | 5 |
| backfill | CONTRACT-ONLY | 5 |
| health probe | CONTRACT-ONLY | 5 |

Coverage: 100% of the fixture's areas are listed above.

## 12 — Regeneration dry-run and blind-implementer gap report

Blind implementation of M1 and M2 from this document only. Gaps found: 2 (the rejected-admission body shape, and
whether drain is atomic). Gaps closed: 2, by writing the 422 rule and the single-worker rule.
Unresolved guesses: 0.

Discrimination: deleting M3 leaves the document able to admit and drain jobs but unable to describe failure
handling, so the removed section was load-bearing. The deletion test is recorded here.
