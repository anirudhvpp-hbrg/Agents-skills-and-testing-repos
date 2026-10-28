# Share-Ready Notes: Sources Named in Sealed Form, Sendable Without Sanitising

A note that has to be cleaned before it goes out is a note written twice. The second write is the expensive one,
it happens under time pressure, and it is the one where a client name survives in a heading or a path survives in
a table.

The rule that removes it:

> **A note may say that it used a source. It never spells out which source. The identity travels as a sealed
> reference that only MITRA can open.**

The note is therefore the sendable version by construction. It can be forwarded, printed, pasted into a deck or
put in front of a client, because the only thing that could embarrass Anirudh — whose material it was — is a
ciphertext that reads as noise.

---

## 0. What the reader sees

A sealed reference is two braces, a standing letter and a payload:

```text
{{P:S7K2M9Q4}}          short sealed code — standing P, keyed eight-character code
{{S:gAAAAABm3k...}}     inline sealed payload — standing S, a Fernet ciphertext of the same reference
```

Both forms behave the same way for the reader: they say a source exists and what standing it has. Neither says
which source. Only a machine holding the key, inside Anirudh's Mitra system, can turn either into a name, a path,
a version and a statement of what the source supported.

Two forms, one purpose:

- **Short code** is the default. Deterministic per source per note, so the same source shows the same token every
  time it is cited, and a reader can see five claims resting on the same source. Resolves against the register.
- **Inline payload** is used when the note must resolve even on a machine without the register: the ciphertext
  carries the note id and the source id, so the key alone is enough.

The standing letter stays in clear on purpose. A reader must be able to weigh a claim — a party's own numbers
read differently from a vendor's marketing — without knowing whose numbers they are.

---

## 1. The two stores

| Store | Holds | Lives | Travelled with the note |
|---|---|---|---|
| The note | Sealed references, standing letters, counts, window, class descriptions | `0.  AP Knowledge Base/notes`, artefacts mirror, any mailbox it is sent to | Yes, by design |
| The register | Plaintext record: id, name, absolute path or URL, sha256, standing, what it supported, why it is sensitive | `0.  AP Knowledge Base/registers`, one JSON per note, beside the note and inside the brain folder | No |
| The key | 32 random bytes, created on first use | `C:/MITRA/vault/keys/sources.key`, outside every synced tree | No |

The register is the truth. The key is what makes the note resolvable. Lose the register and the tokens still
decrypt to a note id and a source id but nothing behind them; lose the key and the tokens are opaque even to
MITRA. Neither file is ever copied into a note, a mail or a shared folder.

**A second device reads the note only if it holds the key.** Copying `sources.key` plus the register into another
Mitra installation is what "put it in my system and I understand it" means in practice. That copy is a decision
for Anirudh, not something MITRA does quietly, because where the key file lives is where the whole scheme is
either protected or not.

---

## 2. What never appears in a note, in any form

| Never in clear | Because | What the note carries instead |
|---|---|---|
| File names, folder paths, drive letters, UNC paths | They identify the artefact and the machine | A sealed reference plus the artefact's class |
| URLs, domains, video links, handles | They identify the publisher and invite the reader to the original | A sealed reference plus standing S |
| Content hashes | They identify a version to anyone who holds a copy | A sealed reference; the hash lives in the register |
| Client, vendor, colleague or counterparty names | The reader may be, or may know, the party | A role description: the commissioning client, the vendor under review |
| Titles of documents or decks | A title is usually enough to find the source | A function: the pricing annex, the capability deck |
| Storage service names | They disclose where the estate keeps material | Never relevant to the reader; omit |
| Internal commentary about people, politics or motive | It is the part that damages relationships when forwarded | Removed entirely. A fact about the work survives; a remark about a person does not |
| Verbatim source text, page numbers, section numbers, timestamps | Already ruled out by the pointer standard | Paraphrase |

Two exceptions need Anirudh's explicit instruction, and only his: a public source he wants credited by name, and
a note whose subject is a named counterparty (a contract review, a negotiation brief), where the identity is the
content rather than the provenance.

---

## 3. Standing, count and window

The reader's ability to weigh a claim comes from four things, none of which is an identity:

| Code | Standing | Reader's inference |
|---|---|---|
| P | First-hand artefact from a party involved: their own document, recording, export or system output | The party's own statement, including their interest in how it reads |
| S | Published outside material: article, report, book, recording, vendor collateral | Public positioning, usually motivated, usually unverified |
| U | Informal or unverifiable channel: conversation, unattributed transcript, recollection | A lead, not evidence |
| I | This note's own inference, from no source | Reasoning, checkable only by its stated steps |

Provenance line, in this shape:

```text
Provenance: composed from 4 first-hand artefacts (P), 2 published sources (S) and 1 informal channel (U),
dated within a six-week window, plus this note's own inference (I). Source identities appear only as sealed
references, which open inside the author's system and read as noise elsewhere.
```

The sealed references themselves sit where the sources are used, in the body and in the source table, so a claim
is never bare:

| Claim | Reference | Standing | Weight |
|---|---|---|---|
| Delivery is priced per cohort of twenty | {{P:S7K2M9Q4}} | P | The party's own commercial annex |
| The market is growing at roughly a fifth a year | {{S:K3M8Q1XW}} | S | A published report that benefits from the claim |

---

## 4. Writing procedure

1. **Open the register before drafting.** `init` the note, then `add` each source as it is read, with its `what`
   and `sensitive` fields filled in at the time.
2. **Take the token, paste the token.** `token <note_id> SRC-n` prints the sealed reference for that source. The
   draft never types a source name, because the name is not on screen anywhere in the note.
3. **Write the provenance line** from the register counts.
4. **Run both gates.** `scan` for plaintext identity and unresolved references; `audit --share` for identifying
   artefacts, the provenance line and a clean appendix.
5. **Send it.** The copy in the note store and the copy in the mail are the same file.

Commands:

```
python scripts/source_register.py init    <note_id> --title "..."
python scripts/source_register.py add     <note_id> --ref <path|url> --standing P \
                                          --what "commercial figures, delivery split" \
                                          --sensitive "client identity, unreleased pricing"
python scripts/source_register.py token   <note_id> SRC-1            # paste this into the note
python scripts/source_register.py reveal  <note_id> <note.md>        # what this note's references point at
python scripts/source_register.py resolve <note_id> SRC-2            # one source, plaintext
python scripts/source_register.py scan    <note_id> <note.md>        # gate before sending
python scripts/source_register.py selftest                           # key, round trip, tamper, wrong-note
```

---

## 5. The resolution promise

When Anirudh asks where something came from, `reveal` on the note prints every reference with its identity, the
path, and what it supported. `resolve` prints one source in full.

That answer is for him, in session. It never goes into a note, a mail, or a message to anyone else. If he wants it
written down, it goes into the register, not into the deliverable.

---

## 6. Threat model, stated plainly

**What this protects.** A note that is forwarded one step further than intended, printed and left on a table,
attached to a mail by mistake, or pasted into a client deck. The reader sees that sources exist and how strong
they are; they cannot tell whose. It also protects against a recipient who happens to have the original: seeing a
token where they expected a name tells them less than a citation would.

**What it does not protect.** Anyone who can read the key file or the register on Anirudh's machine; anyone who
holds both the note and the register; and the content itself, which is supposed to be readable — a client who
recognises their own numbers in a paraphrase has recognised themselves, and that is not a leak, that is the note
doing its job.

**What it does not change.** The note must still be self-sustaining. Sealing a reference is not permission to
leave a claim unexplained. If a reader cannot judge the claim without the name, the claim is under-explained;
fix the explanation, not the seal.

---

## 7. Failure modes, and the guard for each

| Failure | Symptom | Guard |
|---|---|---|
| Identity typed by habit | A name reaches the prose before anyone notices | `scan` treats every registered identity as a hard failure, at any count, including in examples |
| A reference that resolves to nothing | A token copied from another version, or a source deleted from the register | `scan` fails unresolved references; `reveal` names them |
| The register drifts from the note | Sources added late are never registered | `add` at read time, not at send time |
| The key is lost or copied carelessly | Tokens become permanent noise, or the scheme silently widens | `selftest` after any change; the key path is named in one place, and copying it is Anirudh's decision |
| The note thins out as identity is sealed | Fewer specifics, weaker claims | Standing letters, counts, window, class descriptions and per-claim support are mandatory; `--share` fails a note without them |

The one failure this standard creates: **the scan can only find identities it knows.** An unregistered name is
invisible to it. Registration at read time is the load-bearing step; the gate is the second line of defence.
