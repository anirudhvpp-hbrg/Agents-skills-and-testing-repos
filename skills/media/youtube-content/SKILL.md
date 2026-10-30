---
name: youtube-content
description: "Use when turning YouTube transcripts into summaries, threads or blogs."
version: 1.0.0
author: Teknium (teknium1), Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [YouTube, Video, Transcripts, Media]
    related_skills: []
---

# YouTube Content Tool

## When to use

Use when the user shares a YouTube URL or video link, asks to summarize a video, requests a transcript, or wants to extract and reformat content from any YouTube video. Transforms transcripts into structured content (chapters, summaries, threads, blog posts).

Extract transcripts from YouTube videos and convert them into useful formats.

## Setup

Use `terminal` with the Python from a PM-prepared Hermes source checkout. The
`youtube` extra declares the helper's dependency; do not install packages into
Hermes with raw pip or project-discovering `uv run`.

From that checkout, first follow the isolated development-home setup in
[Package Management](https://hermes-agent.nousresearch.com/docs/reference/package-management#developer-workflow),
then prepare the extra and reactivate before running the helper:

```bash
source ./activate
python -c "import pm; pm.sync_venv(['youtube'], explicit=True)"
source ./activate
python -c "import youtube_transcript_api; print(youtube_transcript_api.__file__)"
```

On Windows, use `. .\activate.ps1` instead of `source ./activate`. If the terminal
runs on a different host or in a sandbox, use an explicitly isolated helper
environment there, not the agent's production environment. Run every command
below with the interpreter whose import check succeeded.

## Helper Script

`SKILL_DIR` is the directory containing this SKILL.md file. The script accepts any standard YouTube URL format, short links (youtu.be), shorts, embeds, live links, or a raw 11-character video ID.

```bash
# JSON output with metadata
python SKILL_DIR/scripts/fetch_transcript.py "https://youtube.com/watch?v=VIDEO_ID"

# Plain text (good for piping into further processing)
python SKILL_DIR/scripts/fetch_transcript.py "URL" --text-only

# With timestamps
python SKILL_DIR/scripts/fetch_transcript.py "URL" --timestamps

# Specific language with fallback chain
python SKILL_DIR/scripts/fetch_transcript.py "URL" --language tr,en
```

## Output Formats

After fetching the transcript, format it based on what the user asks for:

- **Chapters**: Group by topic shifts, output timestamped chapter list
- **Summary**: Concise 5-10 sentence overview of the entire video
- **Chapter summaries**: Chapters with a short paragraph summary for each
- **Thread**: Twitter/X thread format — numbered posts, each under 280 chars
- **Blog post**: Full article with title, sections, and key takeaways
- **Quotes**: Notable quotes with timestamps
- **Motion explainer / subtitled video**: Multi-scene visual recap with burned-in subtitles and sidecar .srt

### Example — Chapters Output

```
00:00 Introduction — host opens with the problem statement
03:45 Background — prior work and why existing solutions fall short
12:20 Core method — walkthrough of the proposed approach
24:10 Results — benchmark comparisons and key takeaways
31:55 Q&A — audience questions on scalability and next steps
```

## Long videos → a written artifact (note, article, book, playbook)

A bare link from this owner almost always means "write me the artifact", and it is never a summary. Four shapes:

- **Note** (~500–1,500 words): source line, the claim or recipe with its real quantities/steps, what happened when it was actually tested, then one short *what this shows / does not show* block.
- **Article** (~2,000–3,500 words): one argument, sectioned by claim. Per item: the claim (verbatim where it matters) → what it actually means → `**[my read]**` analysis, including what would falsify it. Close with the mechanism that ties the items together.
- **Book** (6,000+ words): a chapter per phase or section of the source, each carrying the claim, the concrete steps or commands the source gives, and an explicit *what the source did not cover*.
- **Execution Playbook / Actionable Blueprint** (~1,500–3,000 words): used when the user asks to "internalize this", "learn and apply", or extract a tactical system. De-slop the clickbait/hype (extract the real economic/technical thesis), document the reverse-engineering mechanics, toolchains, anti-slop quality gates, outbound/acquisition scripts, and finish with a structured 30-day implementation roadmap (sprints, daily cadences, operational traps).

Rules that keep them honest:

- Quote only from the captions. Mark every inference `**[my read]**` (or `[my read — <domain>]`) and end with a provenance footer: segment count, word count, duration, and a plain statement that the analysis is yours, not the speaker's.
- Never invent a speaker's claim to fill a transcript gap. When their own enumeration is ambiguous, count the items they list instead of trusting a summary of the video.
- Save the finished file into the folder he keeps for Telegram-sourced artifacts and deliver the absolute path, the word count and the one caveat that would otherwise mislead him — not the body again.
- Write the domain application he will actually use (learning design, hiring, pricing) as analysis under `**[my read]**`, never as the source's view.

## Reading a long transcript without losing it

A 34-minute talk is ~8,200 words over ~1,200 caption segments; a 76-minute course is two to three times that. Do not summarise from the head of the text.

- Dump the transcript to ~45-word lines prefixed `[mm:ss]`, then read it in pages. The line form gives pagination, citable timestamps and natural chapter boundaries; a single 45K-character line is unreadable and truncates.
- **Fetch and write inside one script that finishes in seconds.** A long network call is yielded to the background when the user messages mid-command, and the file then never appears; a script that writes its output before it returns survives that.
- Resolve the interpreter by probing (`python -c "import youtube_transcript_api"`) and use whichever python answers. A venv path that worked in an earlier session is not evidence it still exists after the estate moves.

## Workflow

1. **Fetch Transcript Fast**: Try `yt-dlp --skip-download --write-auto-subs --sub-lang en --output "C:/.../scratch/%(id)s" "URL"` first; it often extracts `.en.vtt` in <1s even when browser extensions and caption APIs fail. Fall back to `fetch_transcript.py`. If both fail, use the local-audio ASR fallback below.
   - *Windows path pitfall:* In MSYS bash, `$TMPDIR` expands to `/tmp/...` which native Windows Python cannot resolve (`FileNotFoundError`). Always pass native forward-slash paths (e.g. `C:/Users/<user>/.../scratch/...`).
2. **Validate**: confirm the output is non-empty. If the video is non-English, `api.fetch(video_id)` defaults to English and may fail unless auto-fallback runs or `--language <code>` is specified. If needed, inspect available transcripts via `python -c "from youtube_transcript_api import YouTubeTranscriptApi; print([(t.language_code, t.language) for t in YouTubeTranscriptApi().list('VIDEO_ID')])"`.
3. **Chunk if needed**: if the transcript exceeds ~50K characters, split into overlapping chunks (~40K with 2K overlap) and summarize each chunk before merging.
4. **Transform** into the requested output format. If the user did not specify a format, default to a summary.
5. **Verify**: re-read the transformed output to check for coherence, correct timestamps, and completeness before presenting.

## Error Handling

- **Transcript disabled**: tell the user; suggest they check if subtitles are available on the video page.
- **Private/unavailable video**: relay the error and ask the user to verify the URL.
- **No matching language / NoTranscriptFound**: `api.fetch(video_id)` defaults to English (`en`) and fails on non-English videos (e.g. Hindi, Spanish) even when auto-generated captions exist. `fetch_transcript.py` falls back to `api.list(video_id)` automatically, or pass explicit `--language <code>` (e.g. `--language hi`).
- **Dependency missing**: repeat PM preparation and reactivation above, then verify the helper uses that Python. Do not repair the selected generation with pip.
- **Caption endpoint returns 5xx (`YouTubeRequestFailed`, 502) or 429**: this is a rate limit, not a verdict on the video. Pause and retry; if it persists across videos, switch to the local-audio fallback below rather than telling the user the video has no captions.

## When captions are refused: transcribe the audio locally

Diagnose before building anything. If `youtube_transcript_api`, `yt-dlp --write-auto-subs` (HTTP 429 on timedtext) **and** a real browser's "Show transcript" panel (spinner that never resolves) all fail, the caption service is refusing this network. The media endpoints are usually still healthy — `yt-dlp -F` lists formats fine — so the video is downloadable even when its text is not.

1. **Pull audio only**: `python -m yt_dlp -f "bestaudio[ext=m4a]/bestaudio" -o "%(id)s.%(ext)s" URL`. Confirm with `ls -la`; a 76-minute video is ~70 MB, a 15-minute one ~14 MB.
2. **Install the ASR once**: `pip install faster-whisper` (it brings ctranslate2; `av` comes along and does not need to work). Verify with `import faster_whisper, ctranslate2`.
3. **Do not let faster-whisper open the file.** Recent PyAV removed the `metadata_errors` keyword that faster-whisper still passes, so `model.transcribe(path)` dies with `TypeError: open() got an unexpected keyword argument 'metadata_errors'`. Downgrading `av` often cannot build a wheel. Bypass the decoder: `ffmpeg -y -i in.m4a -ar 16000 -ac 1 -c:a pcm_s16le out.wav`, read it with `wave`, convert with `numpy.frombuffer(..., int16)/32768.0`, and pass **the array** to `transcribe()`. That path never calls `av.open`.
4. **Run it in the background and report a real ETA.** `WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=8)` with `vad_filter=True, beam_size=1, condition_on_previous_text=False` measured 5.6× realtime on a Windows laptop: 14.7 min audio → 156 s, 76 min audio → 801 s. `small.en` is the right default — `base.en` garbles technical nouns.
5. **Treat the transcript as noisy evidence, not text.** `small.en` reliably mangles proper nouns (product names, tool names, surnames, acronyms). Correct only what you can verify against the video or public fact, and say in the artifact which names you fixed and which you left as heard. Never silently "repair" a name into a plausible-but-unverified one.

## Generating a Subtitled Motion Video Recap (or Explainer Video)

When the user asks to depict, visualize, or recreate an explainer video based on video content:
1. **Grounded & Accessible Explanation (Dumb It Down)**:
   - Stay strictly within the dimensions and canonical lore of the video content—do not invent external filler.
   - For every key concept, structure the explanation into three distinct parts:
     - **Definition**: What is it in plain words (no technical or domain jargon).
     - **Why it exists**: The narrative motive or cosmic/functional reason.
     - **Real-World Analogy**: An everyday physical comparison (e.g., blender base, power grid surge protector, emergency credit card, junkyard guard dog).
2. **Split-Screen Visual Architecture**:
   - **Header**: Scene number, topic category badge, and clear title.
   - **Left Panel**: Animated procedural diagram or motion graphic depicting the physical or cosmological action.
   - **Right Panel**: The 3-part card (What is it, Why it exists, Everyday analogy) with automatic text wrapping via `font.getbbox(test_line)`.
   - **Bottom Strip**: A high-contrast subtitle bar (e.g. dark pill with bold yellow/white text) narrating the scene.
   - **Pacing**: Allow ~7–9 seconds per scene (168–216 frames @ 24 fps) so viewers have ample time to read the card and subtitles.
3. **Piping Frames to FFmpeg**:
   - Generate frames using PIL/numpy and pipe raw RGB bytes to ffmpeg via `subprocess.Popen`:
     `ffmpeg -y -f rawvideo -vcodec rawvideo -s 1280x720 -pix_fmt rgb24 -r 24 -i - -i audio.wav -c:v libx264 -c:a aac -pix_fmt yuv420p -preset faster -crf 18 -shortest output.mp4`
4. **CRITICAL Windows/MSYS Pipe Deadlock Pitfall**:
   - Always set `stderr=subprocess.DEVNULL` in `subprocess.Popen`. Using `stderr=subprocess.PIPE` without active reading will fill the operating system pipe buffer and permanently deadlock the ffmpeg process, causing a timeout at 180s.
5. **Atmospheric Audio Bed**:
   - If audio is needed or desired, generate a subtle ambient sci-fi drone (e.g. 55 Hz + 110 Hz harmonics) with soft decaying chimes at scene boundaries via `numpy` and `wave`.
6. **Deliver Both Video & Sidecar Subtitles**:
   - Always produce both the `.mp4` (with burned-in graphic cards + subtitles) and a matching `.srt` subtitle file in the designated artifacts directory.

Keep the timestamped `[mm:ss]` lines the script writes: they give the page-by-page reading, citable timestamps and chapter boundaries for a 6,000-word book, and they are the only record if the ASR run has to be repeated.
