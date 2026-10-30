# Is the folder missing what was actually sent?

A client estate assembled from a zip, a chat export and a few downloads is almost always short of
what the client was actually sent. Before declaring an engagement folder complete, diff it against
the mailbox. In one engagement the folder held 201 files and the mailbox had 136 more that had never
been saved — a whole generation of programme proposals, the diagnostic brief, pricing, RFP
responses and the delivery framework.

## Reach the mailbox

Prefer a Gmail connector when the session has one. When it does not, the local Google OAuth token is
enough — no MCP server, no `gws` binary:

```python
import json, os, urllib.request, urllib.parse
TOK = os.path.expanduser("~/Documents/MitraData/MitraHermesAgent/google_token.json")
d = json.load(open(TOK))
body = urllib.parse.urlencode({
    "client_id": d["client_id"], "client_secret": d["client_secret"],
    "refresh_token": d["refresh_token"], "grant_type": "refresh_token"}).encode()
req = urllib.request.Request(d["token_uri"], data=body,
        headers={"Content-Type": "application/x-www-form-urlencoded"})
at = json.load(urllib.request.urlopen(req, timeout=60))["access_token"]
```

Confirm the account before trusting the result: `GET /gmail/v1/users/me/profile` returns
`emailAddress` and `messagesTotal`. A token with `gmail.readonly` is enough for a diff; never write.

## Enumerate, then hash

1. Gate on the subject: `has:attachment (<client> OR "<programme name>")`. A filename or domain
gate alone drags in every other client's decks that happen to mention the programme.
2. Page `messages.list` (`maxResults=500`, follow `nextPageToken`), then fetch each message with
   **`format=full`**. `format=metadata` returns headers only — no `payload.parts`, so every message
   parses to zero attachments and the run reports success with an empty result.
3. Walk `payload.parts` recursively collecting `filename` and `body.attachmentId`, then download
   each through `messages/{id}/attachments/{aid}` and base64url-decode.
4. Hash every attachment (sha256) and compare against a hash set of the folder. **This is the whole
   test.** Fuzzy filename matching gives false negatives on every rename, and renamed copies are the
   norm — the same workbook goes out as `220526_PwC_Costing_version_2026.xlsx` and
   `PWC_Deals_EB_DS_Cost Sheet.xlsx`.

Gmail caps `maxResults` at 50 on some surfaces and rate-limits hard: ten threads earned 237 `403`s
out of 1013 messages. Run the message fetch single-threaded with about 0.3 s between calls and retry
with backoff; a 403 here is the quota, not an authorisation failure, so do not re-login on it.

## A scan that returns zero has failed, not found nothing

Every count this pipeline reports is worth exactly as much as the intermediate file behind it, so
open that file and read its length before reasoning from the result.

- A background retry left over from an earlier broken run finished late and rewrote the same
  `gmail_parts.json` the main pass had written, with an empty list. The reconciliation then reported
  "0 attachment refs" against a mailbox holding 339 of them, and the table looked like a clean bill
  of health. Check `len(rows)` on the JSON, and treat zero attachments across a non-empty message
  list as a bug in the fetcher, never as an empty mailbox.
- Two jobs writing the same scratch file is the common cause. Give each run its own output name, or
  re-derive the intermediate from disk (downloads on disk can be re-hashed without the network) rather
  than re-running the scan that produced it.
- The recovery that worked: a second pass over only the failed ids, single-threaded, 0.3–0.5 s apart,
  four attempts each with growing back-off — 237 failures recovered to zero in one run. Retry the
  failures, never the whole scan.
- Prefer bytes over recorded names once the tree has been renamed: after a rename pass, download the
  attachments again or re-hash what is already downloaded and match `sha256 → path`. A name-keyed
  reconciliation against a renamed tree reported 209 missing files that were all present.

## Triage what is new

New bytes are not automatically new work. Sort the misses into:

| class | examples | action |
|---|---|---|
| design, commercial, delivery documents | briefs, pricing, RFP answers, programme proposals, schedules, lab specs | import, into the subject folder the content names |
| people evidence | mentor and trainer profiles, staffing trackers | import, into `Mentor Profiles/` |
| credentials | `*_cred.xlsx`, `Login Cred.xlsx` | do **not** import into a client folder; name them in the reply and ask where they belong |
| another client's material | decks for a different account caught by a loose subject gate | skip, and say the gate was loose |
| noise | `invite.ics`, inline `image00N.png`, `.eml` forwards, invoices | skip |

Collapse repeated sends: the same document arrives eight times with a slightly different size each
time. De-dupe on a normalised name keeping the largest, unless the copies carry different dates in
their names — then they are a real progression and all of them stay.

## Did every discussion leave a document?

Attachments answer "what was sent". They do not answer "was this subject actually worked on". Run a
second, broader scan over the whole engagement window without `has:attachment`:

```
after:<start>/<end> (<client> OR "<programme name>")
```

Fetch with `format=metadata` and `metadataHeaders=Subject,From,Date` — headers only, fast enough for
two thousand messages — then count subjects mentioning each subject folder's name. Sort by message
date to get the engagement's shape (which months were heavy).

Put that count beside the folder's file count. A subject with dozens of subject-lines and one
workbook is either thin by nature (the work did not happen) or thin by loss (files were never saved);
say which, because they need different answers. A topic that carries mail but has no folder at all is
a third case and worth naming explicitly — a tool or practice that was discussed inside another
practice's calls and never designed.

Two things to watch:

- **A family word counts once, at family level.** Counting `IBT` against every IBT sub-folder gives
every child the family's total and invents five thin subjects that are not thin. Map a keyword to one
node, and let the children be measured by their own names.
- **It is a ranking, not a ledger.** One subject line can name two practices and one practice can be
discussed under another's thread. Use it to decide where to look, never as a coverage figure in the
report.

## Report it as a number, not a claim

Give the counts: messages scanned, attachments seen, unique names, how many were already present by
hash, how many imported. "Checked the mailbox" is not a finding; "1,013 messages, 2,261 attachments,
46 already present, 135 imported" is.
