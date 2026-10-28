# any2md, isolated: one file per subprocess, two retries, state file. any2md corrupts its
# heap on some PDFs (rc=2147483651 / 0xC0000374) and silently abandons the rest of a batch.
import json, subprocess, time
from pathlib import Path

SRC = Path(r"C:\Users\aniru\Dropbox\MITRA\Rough to absorb")
OUT = Path(r"C:\Users\aniru\Dropbox\MITRA\_converted-md\rough-to-absorb")
ANY2MD = r"C:\Users\aniru\AppData\Local\Programs\any2md\bin\any2md.cmd"
SUFFIX = {".pdf", ".doc", ".docx", ".ppt", ".pptx", ".xls", ".xlsx"}
STATE = OUT.parent / "convert_state.json"

OUT.mkdir(parents=True, exist_ok=True)
files = sorted(p for p in SRC.rglob("*") if p.is_file() and p.suffix.lower() in SUFFIX)
done = {p.stem.lower().strip() for p in OUT.rglob("*.md")}
todo = [p for p in files if p.stem.lower().strip() not in done]
state = {"ok": [], "failed": {}}
start = time.time()
for i, p in enumerate(todo, 1):
    for attempt in (1, 2):
        try:
            subprocess.run([ANY2MD, "convert", str(p), "-o", str(OUT)], capture_output=True,
                           text=True, errors="replace", timeout=240)
            if any(q.stem.lower().strip() == p.stem.lower().strip() for q in OUT.rglob("*.md")):
                state["ok"].append(str(p))
                break
            state["failed"][str(p)] = "no md produced"
        except subprocess.TimeoutExpired:
            state["failed"][str(p)] = "timeout 240s"
    if i % 10 == 0:
        print(f"{i}/{len(todo)} ok={len(state['ok'])} fail={len(state['failed'])} {time.time()-start:.0f}s", flush=True)
        STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")
STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")
print(f"done ok={len(state['ok'])} failed={len(state['failed'])} elapsed={time.time()-start:.0f}s")
