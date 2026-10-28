# On-device small language models (< 1 B parameters)

The goal is native intelligence that works offline, on the user's own hardware, with nothing leaving the device. Every model is under 1 B parameters, matching the VSLM direction in the Mac sessions: several small specialist models rather than one big one, cross-platform formats, and a ledger entry for every model.

## 1. Decide whether a model is needed at all

Use a model only when a requirement needs understanding that rules cannot do: free-text classification, summarising, rewriting, extraction from messy text, semantic search, speech or images. Use plain code for sorting, filtering, matching known formats or a fixed vocabulary. It is cheaper, deterministic and testable. Record the decision in stage 3 (IN with an R-ID, or OUT with the reason).

## 2. Match the task to the smallest model class

| Task | Model class | Typical size class | Candidate families (check current versions at stage 2) |
|---|---|---|---|
| Semantic search / similar items | Sentence embedding | 20-35 M | all-MiniLM-L6-v2 int8 (23 MB), BGE-small (quantize first); vectors in SQLite via sqlite-vec |
| Classify / route / tag text | Small encoder or fine-tuned tiny LM | 60-350 M | DistilBERT/MiniLM classifiers, SmolLM2-135M/360M fine-tunes |
| Short rewrite, extract fields to JSON, short summaries | Instruct LM | 135-360 M within the footprint budget | SmolLM2-135M (105 MB), LFM2-350M (229 MB), Gemma 3 270M (253 MB), SmolLM2-360M (271 MB); Qwen3-0.6B (397 MB) only as the sole model |
| Speech to text | ASR | 39-74 M | Whisper base q5_1 (60 MB) / tiny (78 MB) via whisper.cpp or sherpa-onnx; Moonshine |
| Image labels / OCR | Vision encoder / OCR | 3-100 M | MobileNet/EfficientNet, Windows Text Recognition API (OS-provided) |

Facts to state up front at stage 3, so the limits are not discovered later:
- Sub-1 B generative models handle short, narrow, templated tasks well. They handle open-ended reasoning, long documents and factual Q&A without retrieval badly. Narrow the task with a fixed prompt, a grammar/JSON schema and retrieval over the user's own data.
- **Phi Silica** (Windows AI API) is an OS-provided model on Copilot+ PCs only and is **over 1 B**. It can be an optional upgrade path, never the base.

## 3. Runtime by platform

| Runtime | Windows | Android | Format | Use when |
|---|---|---|---|---|
| **llama.cpp** | ✓ (CPU, Vulkan) | ✓ (NDK/JNI) | GGUF | Generative LMs; one model file for both platforms |
| **ONNX Runtime (+ GenAI)** | ✓ (CPU, DirectML) | ✓ (CPU, NNAPI/QNN) | ONNX | Embeddings, classifiers, Whisper, vision; also generative |
| **Windows ML** (in Windows App SDK) | ✓ (picks CPU/GPU/NPU) | - | ONNX | WinUI apps that want NPU acceleration without shipping their own EP |
| **LiteRT / MediaPipe** | - | ✓ | .tflite / .task | Android-only with Google's stack |

Default: GGUF via llama.cpp for generative models, and ONNX via ONNX Runtime (Windows ML on Windows) for everything else. That way both platforms load the same files.

## 4. Size and memory budget (rule of thumb)

- **Don't estimate from parameter count.** At this scale the vocabulary and embedding tables are a big share of the file: Qwen2.5-0.5B is 491 MB at Q4_K_M and Gemma 3 270M is 253 MB, both far above a params × bits estimate. Look up the real file; the measured table is in `footprint-budget.md` § 2.
- RAM at run time ≈ file + KV cache (grows with context length) + runtime buffers. **Measure the peak** on the target and record it in the ledger.
- Use 4-bit (Q4_K_M/Q4_0) as the starting point and 8-bit only if the eval shows the 4-bit model failing *and* the budget allows it.
- The app-wide budget (≤ 500 MB installed, ≤ 1.5 GB peak RAM) caps models at **≤ 300 MB total** and **one heavy model resident at a time** (`footprint-budget.md`). In practice that means one generative model of ≤ 230-270 MB, plus small ONNX helpers.

## 5. Selection procedure (stage 6, as a slice)

1. **Build the eval set from the requirement**: 30-100 real inputs with expected outputs or a scoring rule, drawn from Anirudh's own material where possible. Freeze it before trying models.
2. Run 2-4 candidates on the **target hardware** (the slowest machine/phone in scope). Record quality score, p50/p95 latency, peak RAM and file size.
3. Pick the smallest model that meets the bar. Settings: temperature 0, fixed seed, a versioned prompt (deterministic where it matters, as in MITS G2).
4. Fine-tune (LoRA) only if no candidate passes and the eval says the gap is task-specific.
5. **Ledger row** (add to `Important Not Apps\MITRA_VSLM_Ledger.xlsx`): model, version/hash, params, quantisation, licence, purpose, which R-ID, eval score, latency, RAM, why chosen, what was rejected.

Reference apps to copy the model download/cache/hardware-detection UX from: `microsoft/ai-dev-gallery` (WinUI) and `google-ai-edge/gallery` (Android); see `repo-catalog.md`.

## 6. Shipping rules

- Ship the model as a separate component/data package (MSI feature, Play Asset Pack, or a first-run download with a SHA-256 check), never baked into the code package. A bug fix then stays a few hundred KB.
- Store models under the user data dir, versioned, so an app update does not delete them.
- **Model states are screens**: downloading, verifying, loading, ready, failed, and "not sure" (low confidence). Each one is in the stage-4 spec and the wireframe.
- **Fallback**: with the model removed, the app still works in a reduced mode (manual entry, keyword search). Test this as a G7 condition.
- Load the model lazily and release it explicitly on exit (native teardown crashes, any2md lesson 4.7). Run one model at a time, with other work running in parallel (lesson 4.9).
- Check the licence before shipping (Gemma terms, Qwen/Apache, etc.) and record it in the ledger.
- `doctor` loads each model and runs one fixed probe, comparing against the expected answer.
