# Vetting an open-weight model repo before pulling gigabytes

Applies to Hugging Face (and mirrors) the same standard as a vendor decision: verified from the
source, with a number, and with a named blocker — but the API is different and the traps cost
whole turns if you meet them mid-pull.

## Order of work

1. **Metadata first, no downloads.**

```bash
# gate, licence, pipeline tag, per-file sizes
curl -s "https://huggingface.co/api/models/<org>/<id>?blobs=true" \
 | python -c "import sys,json;j=json.load(sys.stdin);print(j.get('gated'),(j.get('cardData') or {}).get('license'),j.get('pipeline_tag'),j.get('lastModified'));[print(s['rfilename'],round((s.get('size') or 0)/1e6,1)) for s in j['siblings']]"
curl -sL "https://huggingface.co/<org>/<id>/raw/main/README.md"          # usage snippet
curl -sL "https://huggingface.co/<org>/<id>/raw/main/model_index.json"   # components the pipeline needs
curl -sL "https://huggingface.co/<org>/<id>/raw/main/<component>/config.json"
```

2. **Gate and licence decide adoption before capability does.**
   - `gated: false` — anonymous resolve works; confirm with `curl -sL -o /dev/null -w '%{http_code}'`
     against any `.../resolve/main/<file>`.
   - `gated: auto` or `true` — the user must accept terms and supply a token. That model belongs in
     an installer's model pack or a sideload step, never in a silent first-run download.
   - `cardData.license: other` is not a licence, it is a pointer: read the repo's `LICENSE*.md`.
     That is exactly where non-commercial research licences hide.

3. **Check the tree actually carries weights.** A card can be README, licence and demo images with
   the real checkpoint behind a Drive link. Size the siblings before planning a pull.

4. **Read the usage snippet, not the `pipeline_tag`.** `text-to-3d` spans image-to-mesh, RGB+depth,
   skeletal motion, voxel grids and multi-view contact sheets. Decide from the snippet: does it
   take an image or only text, and does it return a triangle mesh or a picture of one?

5. **One cheap probe instead of a full pull.** Load the single component or the pipeline in fp16,
   run 2-25 steps, print the output type/shape and the measured peak VRAM and seconds. That settles
   "will it run here" in minutes and is cheaper than reasoning over dozens of config keys.

## Traps that cost a turn each

- **`variant="fp16"` fails unless every component ships one.** Omit the variant and pass
  `torch_dtype=torch.float16` at load; the fp32 files are then cast on load.
- **A deprecated pipeline imports fine and its postprocess may be broken against the current
  Pillow.** `Image.fromarray(..., mode="I;16")` raising `buffer is not large enough` is that class of
  break. Read the installed pipeline source under `diffusers/pipelines/deprecated/` before writing a
  workaround.
- **Never hand-write a decode without reading the pipeline's `postprocess`.** A six-channel image
  processor can run an 8-bit RGB-combine helper over float `0..1` data and collapse the second
  channel to 0/257 — the model is fine and the output is silently garbage.
- **`output_type` semantics are per-pipeline.** `"np"` may return a `(rgb, depth)` tuple or an
  output object with `.rgb`/`.depth`; `"mesh"` may return a dict-like whose `verts`/`faces` are
  tensors of shape `(V,3)`. Indexing `[0]` on those takes row 0, not sample 0.
- **The image-input pipeline may need a component the Hub repo does not carry** (an `image_encoder`,
  for instance). If it is absent from `model_index.json`, text-to-X is all that repo can do — say
  so before the user plans a photo workflow around it.
- **The Windows HF cache cannot use symlinks**, so files are duplicated; a cache with several
  variants can exceed the logical model size. Use `du -sh` on the model dir, not the API's sizes.

## Report shape

- Verdict first: install / skip / conditional, then the numbers and what produced them.
- One line per candidate, each carrying the number that kills it — licence class, gate, size,
  missing weights, wrong modality.
- Name the single conditional "add when" instead of offering a menu.
- Tag coverage: metadata-only versus actually run. A card read is not a run.
- State the disk cost of the pull before taking it, and offer the delete afterwards; the model
  cache is the agent's mess, not the user's.

## Ship-size arithmetic

fp16 is half the fp32 bytes, int8 about a quarter. torch cu128 is 4.2 GB installed by itself, so any
app with a ~3 GB disk budget exports the neural half to ONNX and ships onnxruntime (CPU ~50 MB
installed, DirectML ~120 MB) plus the ONNX weights instead of shipping torch.
