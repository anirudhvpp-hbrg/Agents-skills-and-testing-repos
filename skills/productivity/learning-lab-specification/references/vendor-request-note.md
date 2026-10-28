# Note to the lab owner: what to ask the vendor for

Derived from the lab configuration spec. Audience: upGrad's lab/project owner (Arjun on PwC), who forwards to the vendor.
Signed by Anirudh. Plain text, pasteable into mail: no tables, no bold, no section sign.

## Skeleton (the accepted simple version)

1. Subject: `<Track> lab: what to ask the vendor for`
2. Verdict (2-3 sentences): send the vendor this request; it fixes what the client marked failing; the vendor's cost and
   build time is what lets us give the client the date they asked for.
3. Why we are doing this: the client checker's problems in plain words, 3-5 bullets (e.g. lab wiped nightly, no starter
   guide, versions not fixed, no spend warning).
4. What to ask the vendor for, numbered, short bullets each:
   1. Logins: learners (round up), trainers, client re-check IDs; access window + 1 trainer pre-access day; browser login
   2. The machine: OS, vCPU/RAM/disk, files persist, no downloads needed
   3. Software: runtime, editor, one isolated setup per framework; vendor installs latest, tests, then locks
   4. Model access: gateway, the client-approved models at the approved tier only, one pre-set key per learner
   5. Cloud lab: core model endpoint kept out of nightly clean-up; only learner-created extras removed
   6. One-click fix: `lab-up` restores the endpoint, under ~3 minutes, no portal needed
   7. Spend limit: hard per-key cap, alerts at 50/80/100%, separate capped key for any coding assistant
   8. Start-up check: three messages (Ready / Problem + fix command / Contact trainer); we supply exercises and data
   9. Testing before hand-over: technical + non-technical tester, time target, survives reset, cap stops key, works from
      client network, vendor marks the client's checklist line by line
5. What I need back from the vendor (numbered): build+test days; cost per login and the extra for persistence (the basis
   for any cost-uplift message); confirmation clean-up can change and per-key limits exist; a client-network test slot.
6. Please do not: promise a full lab guide before the trainer is fixed; offer free models or file downloads; put
   credentials in mail (ask the vendor to reset logins already shared in plaintext).
7. Scope line: which cohort this covers; the other cohort is settled separately with the client SPOC.
8. Forward termination: owner sends to vendor and forwards the reply; he sends the client the date the same day.

## Checks before delivery

- Every ask traces to a row of the spec's gate table; nothing new is introduced in the note.
- No date the record does not carry; timing is relative ("the same day", T + n).
- Banned-token grep clean (writing engine list).
- Chat reply lists the "my call" positions and the commitments made in his name.
