# Lab design patterns

## Two environments, one golden image
- Development VM: browser login (many enterprise clients block RDP), outbound 443 only, disk persists for the access window.
  Diagnostic tier used: 2 vCPU / 8 GB / 32 GB SSD (no local models); move to 4 vCPU / 16 GB only for Docker or local vector
  stores. Build tiers run from 4/16/64 GB (foundation) up to 8/32/120 GB SSD (Foundry / App Insights tiers).
- Cloud services lab (Azure): one resource group per learner, learner at Contributor on that RG only.
- One isolated Python env per agent framework (Semantic Kernel, LangGraph, CrewAI), managed with uv, each with its own lock.
- Model access pre-wired: one gateway key per learner from the vendor secret store, allowlist of the approved models, env var
  names published in `.env.example`; keys never in image, repo or notebook.

## Persistence options (state which one is the build spec)
- Option 1: everything on 24/7 — simplest, highest idle cost; not recommended.
- Option 2: core workspace + model endpoint stay on, temporary services auto-pause/delete. Implement by tagging `lab=core`
  vs `lab=temp` and having the vendor's nightly clean-up skip `lab=core`.
- Persistence raises cost; any uplift multiple quoted to the client needs a stated basis, or the client holds the original cap.

## One-command recover script (`lab-up`), idempotent
1. Sign in with the injected lab identity; select subscription and RG.
2. Core AI resource: if soft-deleted, `az cognitiveservices account list-deleted` then `az cognitiveservices account recover`;
   if missing, create.
3. Model deployment: recreate if absent with the approved model, version current in region, low TPM quota.
4. Write endpoint and deployment name into the learner `.env` (secrets from the store).
5. Test call; print READY / RECOVERED (what was repaired) / ESCALATE (contact).
`lab-down` removes `lab=temp` only. Target under about 3 minutes. Needed because portal sign-in often fails for lab accounts
(MFA / mobile registration), so learners must never depend on the portal.

## Spend control in three layers
Cloud budget alerts lag 24–48 h, so they cannot stop an overrun in a 2–3 day window on their own.
1. Hard per-key credit limit on the model gateway at the agreed per-participant cap.
2. Low tokens-per-minute quota on the cloud deployment.
3. Budget alerts (50/80/100%) to the facilitator plus a daily per-learner usage report.
Give any coding assistant its own capped key — an assistant doing environment set-up drains the scenario budget mid-session.

## Health check output
One screen, three outcomes: ready to start · known issue + exact recovery command · escalate + facilitator contact.
Checks: env versions vs locks (print image tag), gateway key per model with remaining credit, cloud endpoint, tool stubs and
MCP stub start, trace capture, recover scripts present.

## Starter repo layout
README (provided vs you build vs recover), `lab-check`, `lab-up`/`lab-down`, `data/` (synthetic), `tools/` (stubs with schemas
and sample failures), then numbered exercises: first agent (the timed target), graph stubs, crew stubs, MCP stub wired into the
framework the client flagged as unverified. Each exercise README: goal, files to edit, command, what success looks like.

## Acceptance before hand-over
Two fresh clones — a technical user and a non-coder. Pass when: health check ready with no manual step; non-coder hits the
first-agent time target; the MCP exercise runs; after a simulated reset the recover script returns RECOVERED and the first
exercise reruns unchanged; a forced overspend hits the hard limit and alerts; all repeated from a client-network machine;
vendor fills the client's red-flag sheet line by line as the written close-out.
