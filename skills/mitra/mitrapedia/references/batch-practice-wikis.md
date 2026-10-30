# Batch wikis: one article per folder (PwC AI University run, 2026-10-30)

Use when asked for individual wikis for every item in a folder (21 practices made in one night).

1. Build evidence packs per item first (deterministic, no LLM): local files to text (html, xlsx, docx, pptx, pdf), meeting archive records matched by title regex or keyword count, brain FTS recall, Gmail threads. Scripts were in cache/scratch/packs (build_packs.py, gmail_packs.py); recreate if absent.
2. Gmail: Total Query Cost quota trips fast; cache message ids, retry with growing sleep, cap about 200 per item and state the cap. Run with the managed gateway venv python and HERMES_HOME set.
3. Tighten title regexes for common words (deals, qa, eb, climate) or packs fill with unrelated meetings; prioritize title hits under a size budget.
4. Fan out authors with delegate_task, 10 at a time, each given one shared BRIEF.md (read skill, read pack, write article.json, run builder --check then -o, final reply under 200 words). Authors may override the 'current design' file when evidence says the loose root file is older; require the conflict logged in the discrepancy register.
5. Re-verify independently: re-run --check, count citations in normal edition (must be 0), scan normal text for emails, phones, secrets, tool/source words, rate-card terms. Benign hits (CSS margin, per participant) are expected.
6. Deliver into Practice Wikis/Normal and /Unabridged plus _data (JSON per item), mirror to Downloads/Mitra Artifacts. Do not edit the source folder.
7. Chrome headless can hang: wrap in timeout 60 and taskkill after.
8. Avoid GitHub code search for private-corpus questions: public noise floods context.
