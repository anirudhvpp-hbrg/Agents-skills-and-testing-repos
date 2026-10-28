# Output Format Examples

## Chapters

```
00:00 Introduction
02:15 Background and motivation
05:30 Main approach
12:45 Results and evaluation
18:20 Limitations and future work
21:00 Q&A
```

## Summary

A 5-10 sentence overview covering the video's main points, key arguments, and conclusions. Written in third person, present tense.

## Chapter Summaries

```
## 00:00 Introduction (2 min)
The speaker introduces the topic of X and explains why it matters for Y.

## 02:15 Background (3 min)
A review of prior work in the field, covering approaches A, B, and C.
```

## Thread (Twitter/X)

```
1/ Just watched an incredible talk on [topic]. Here are the key takeaways: 🧵

2/ First insight: [point]. This matters because [reason].

3/ The surprising part: [unexpected finding]. Most people assume [common belief], but the data shows otherwise.

4/ Practical takeaway: [actionable advice].

5/ Full video: [URL]
```

## Blog Post

Full article with:
- Title
- Introduction paragraph
- H2 sections for each major topic
- Key quotes (with timestamps)
- Conclusion / takeaways

## Execution Playbook / Actionable Blueprint

Used when the user requests to "internalize" a tactical video, "learn and apply", or operationalize a workflow:
- **Core Economic / Strategic Thesis**: De-slop the premise; identify the commercial or technical arbitrage (in-house costs vs automated delivery).
- **Reverse-Engineering & Signal Mining**: The concrete data indicators used to identify winning patterns without guessing (e.g. ad longevity, variation count, multi-geo distribution).
- **Production Pipeline & Anti-Slop Gates**: Detailed toolchain (LLMs, diffusion models, layout tools) paired with explicit quality thresholds ("equal or better than human baseline").
- **Acquisition / Outbound Protocol**: Trigger criteria (e.g. active job postings, competitive asymmetry), the "Trojan Horse" proof-of-work asset, and cold outreach scripts (Loom, email, DM) targeting decision-makers.
- **Packaging & Commercial Anchoring**: Retainer tiers, pricing benchmarks, and sales call comparison anchors.
- **30-Day Execution Roadmap**: Step-by-step phased rollout (toolchain calibration, asset building, outreach sprints, discovery closing) with explicit operational traps.

## Quotes

```
"The most important thing is not the model size, but the data quality." — 05:32
"We found that scaling past 70B parameters gave diminishing returns." — 12:18
```

## Motion Explainer / Subtitled Video (MP4)

A visual sequence translating the core conceptual narrative into animated scenes:
- **Aspect & Specs**: 1280x720, 24 fps, H.264 (`yuv420p`, `-preset faster -crf 18`).
- **Scene Pacing**: Allow 7.5–9.0 seconds per scene (180–216 frames @ 24 fps) so viewers have comfortable time to read both cards and subtitles.
- **Split-Screen Architecture**:
  - **Header**: Top bar with scene number, category badge, title, and live telemetry timestamp.
  - **Left Panel**: Animated procedural diagram or motion graphic depicting the physical mechanism.
  - **Right Panel**: The 3-part card (`WHAT IS IT?`, `WHY DOES IT EXIST?`, `REAL-WORLD ANALOGY`) with automatic text wrapping via `font.getbbox(test_line)`.
  - **Bottom Banner**: Fixed subtitle strip with high contrast (`#0A0E14` fill with `#FFF5C8` bold text) and matching `.srt` sidecar.
- **Pure Concept Deconstruction**: When the user requests the scientific or theoretical essence of a visualization, strip away all fictional narrative framing (characters, dialogue, plot motives) and explain the underlying physics/mechanisms directly from first principles.
- **Piping Rule**: Always pass `stderr=subprocess.DEVNULL` to `subprocess.Popen` when streaming raw video frames to `ffmpeg -i -`. Omitting this on Windows causes unread pipe buffers to deadlock the process at 180s.
- **Atmospheric Audio**: Generate a synchronized ambient sci-fi sound bed (e.g. 55 Hz drone with soft harmonic transition chimes) via `numpy` and `wave`.
