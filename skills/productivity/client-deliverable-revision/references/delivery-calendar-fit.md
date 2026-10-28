# Fitting a rebuilt programme to a client delivery calendar

Use when the client (or the user) fixes a cadence — weekday slot length, a Friday hour, weekend hours — and a start/end window, and asks whether the tracks fit and how the weeks unfold. Also covers rebuilding a track from a differently shaped source so it fits the same slots.

## 1. Compute capacity in code, per week

- Enumerate the window with Python `datetime`: per ISO week count Mon–Thu days, Fridays and weekend days. A window that ends on a Friday has a final week with no weekend — print it, because the last week then holds weekday-only work (defence panels, close).
- Capacity per week = weekday days x slot length + Fridays x Friday hour + weekend hours (only if both weekend days fall inside the window). Print a week table (W1..Wn, dates, each column, total) and the grand total split by slot type (weekday hours / Friday hours / weekend hours). The split matters more than the total: weekends are almost always the binding constraint.
- Check the national holiday calendar for the window before stating capacity (India Post / timeanddate list gazetted dates; festival clusters like Diwali span Friday-to-Wednesday). Report clean capacity and realistic capacity (minus the at-risk slots) separately, and name which week each loss falls in.

## 2. Convert session types to slot types

Every session must fit exactly one slot type; a 2h session fits neither a 1.5h weekday nor a 3h weekend block, so re-time it (to 1.5h or 3h) and say so.

| Session type | Slot |
|---|---|
| Masterclass 1.5h | one weekday slot |
| Reflection 1h | the Friday hour — make Friday a weekly reflection; it also debriefs the previous weekend's case |
| Deep dive 3h | one weekend block, or two weekday halves on consecutive days (a: demo/setup, b: build), same week |
| Case 4h | 3h weekend block + debrief inside the next Friday reflection |
| Hackathon 6h | one whole weekend (one 6h day, or Sat+Sun 3h each as a two-day sprint) |
| Capstone | build in the last weekend, defence panels in weekday slots of the final week |

Model the weekend as two 3h blocks whatever the option (one 6h day vs 3h+3h): then the weekend option never changes the design, only the hackathon's shape.

## 3. Allocate per track, then check order

- Count demand per slot type per track: weekday slots = masterclasses + 2 x weekday deep dives + defence slots; weekend blocks = weekend deep dives + cases + 2 (hackathon) + 1 (capstone build). Solve weekend first (it is fixed), push the remaining deep dives to weekday halves, and report spare weekday slots per track as the holiday buffer.
- Place the hackathon so it starts near 45–55% of hours; with a weekend-bound calendar it usually lands one week later than the baseline's phase order suggests. If capacity before the hackathon is short, move a self-contained block (e.g. the cloud specialisation, or one case) before it rather than splitting a session across weeks.
- Then re-read the order: every lab must follow the masterclass it depends on (same week or earlier), and no hardening/security content should land after the capstone.
- Leadership pathways do not run on the practitioner cadence: give them a lighter pattern (1–2 weekday slots, alternate Fridays, single weekend blocks) and state their total separately.

## 4. Present week units, not dates

- Label weeks W1..Wn in the design; keep dates only in the capacity table. Each week is a fixed package (weekday slots, Friday, weekend blocks); a lost week or a pace change moves the package intact rather than compressing content. Say this rule in the plan — it is what makes the design survive a date change.
- When a weekend is lost to a holiday, prefer a weekend option that leaves a reserve day (Saturday-only keeps Sundays free as make-up) over trimming hours, especially when the client has said depth must not be cut to meet the timeline.
- Report per track: weekday slots used / available, Fridays, weekend blocks used / available, total hours, spare slots. Note where totals moved from the content outline (weekly reflections, re-timed cases, split capstone) so the reader can reconcile.
- State the learner load plainly (hours per week alongside client work); it is the attendance risk the sponsor needs to see.

## 5. Rebuilding a track from a differently shaped source

A sibling practice's source may be a multi-level ladder (diagnostic, foundation, fundamentals, production core, platform specialisations, bridge, architect) of uniform 3h sessions, while the baseline is a single ~80h track of mixed session types.

- Set the entry bar from the audience profile the client already accepted: the level whose exit matches what learners arrive with is skipped (becomes pre-read); the next level is the core.
- Keep the production core, compress the platform level into the baseline's own specialisation pattern (one opener + four 3h labs per cloud, one cloud per learner), drop bridge/architect levels except one idea that can become a case, and borrow the diagnostic's hands-on probes as a short entry check.
- Add the content the source is thin on as new sessions inside the hours, tag sessions R / RF / N against the source, and total in code to the target hours.
- Strip the source's practice-specific furniture (population, cohort caps, ladder week counts, progression gates) and any product names the client has not confirmed.
