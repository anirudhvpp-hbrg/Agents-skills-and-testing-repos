# Learning-Design Checks

What to test in a capability-programme deck before judging the design as good. Ordered by how often each one is the real defect.

## 1. Is there an evidence model at all?

Most first-cuts have objectives, sessions and a capstone, and nothing that proves a learner changed. Check for:

- a scored capstone rubric (criteria × levels × weights), not a list of four questions the panel "asks";
- a post-program assessment that replays the pre-program assessment, so level shift is visible;
- a traceability line per objective: objective → session → artefact → evidence;
- a named evidence level per claim (demonstrated in session / works in a controlled environment / ready for assignment review).

If the pre-assessment is collected and nothing closes the loop, say so first: it is the most expensive omission in the document.

## 2. Does the design serve the whole named audience?

Take the audience line literally and walk each role through the session table. A recurring failure: "developers and quality engineers" where every session until the integration week is developer-shaped, so half the room is a passenger for most of the programme. Either the other role gets its own lane (its own labs, its own capstone option, its own artefacts) or it comes out of the audience claim.

## 3. Does the level-spread answer survive the hard weeks?

The differentiation mechanism is usually strong where the content is easy (express/deep lab variants in the foundation weeks) and absent where the spread actually bites (design, architecture, framework and orchestration weeks). Check that the deep path carries an owned artefact in every advanced week, otherwise senior learners idle for weeks and beginners drown in the first hard one.

## 4. Per-session load arithmetic

Count the load for each session: topics + patterns + frameworks + labs + challenge, against the block length, at the stated cohort size. Five topics, ten named patterns, an HLD and an LLD plus two labs in four hours for thirty people is a lecture, whatever the delivery model says. The fix is cut or pre-read, never "more time" (the hours are usually a commercial constant). The session with a minute-level run sheet is the only one a trainer can actually run — treat that as the house standard and flag the sessions that have none.

## 5. Operating model and economics

- **Tooling and seats.** Who pays for the AI tool licences is a separate line item from the per-learner token budget, and it is routinely missing. So is the metering rule: who stops a learner, what happens at exhaustion, whether it resets.
- **Budget realism.** Divide the per-learner budget by contact hours and state the rate. A budget that reads well as a headline is often thin per hour once agent-chain labs are involved.
- **Facilitator model.** A lab room needs a ratio (roughly 1:12–15 for hands-on support). "A single facilitation team carrying several cohorts" implies N simultaneous rooms; check that N facilitators exist and that the capstone does not depend on one unnamed person's model.
- **Readiness.** Every technical lab implies provisioning: installs, keys, a sample repository, data access, network. If there is no pre-Day-1 checklist with owner and deadline, the first hands-on session is the shakedown cruise.
- **Programme-level governance.** Client code going into an external model needs a stated agreement, retention setting, and a rule for what may not be pasted. Teaching governance as a topic is not the same as the programme having one.

## 6. Calendar and format realism

- A "same slot every week" claim breaks the moment one week is "timing set separately".
- A presentation week that holds 80 minutes of content is a session, not a week.
- A per-team presentation format does not absorb individual projects: check the format against the maximum number of units allowed.
- A four-hour block with no break does not survive thirty people; if a break is added, contact hours and the headline total change.
- Completion thresholds ("6 of 8 sessions") that sit below the weeks the capstone depends on are a contradiction, not a policy.
- A start date, extra elapsed weeks, and a previously promised close are one constraint, not three. Compute the capstone Saturday and the last untaught window before accepting any two of them. If the consolidation window falls after the promised close, the document is claiming both and delivering one.
- Taught-week numbers and calendar-week numbers in the same file are a scheduling defect unless each pathway header carries both. A reader booking from a pathway tab will put "Week 5" on the wrong calendar week.
- A cohort size updated on some tabs and left on others is a contradiction even when one pathway was told to stay unchanged. The freeze covers content, not the headcount the panel math uses.

## 7. Opening credibility

The problem statement describes the client's current practice. Assertions with no source ("tokens spent inefficiently", "design steps are skipped") read as accusation; the fix is a baseline, a pre-assessment finding, or an explicit hypothesis framing. Equally, a headline stat that is a constraint on the client's own spend ("$50 token budget per learner") sells scarcity — spend the headline slot on capability instead.
