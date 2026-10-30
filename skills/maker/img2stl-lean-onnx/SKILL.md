---
name: img2stl-lean-onnx
description: "Use when a 3D app must fit 1-3 GB disk and 4-6 GB RAM."
version: 1.1.0
author: MITRA Hermes
license: internal
platforms: [windows]
metadata:
  hermes:
    tags: [3d, stl, onnx, triposr, lean, img2stl]
    related_skills: [3d-print-mesh-preflight, flashforge-ad5x-print-optimizer]
---

# Lean image-to-STL without PyTorch

## When to Use

- A photo-to-STL / image-to-3D app must ship small (1-3 GB installed) and hold a peak-RAM ceiling
  (4-6 GB), which rules out PyTorch: torch cu128 alone is 4.2 GB installed.
- Someone asks whether a 3D model can be exported to ONNX and run lean on Windows.
- Rebuilding the shipped artifact after a model or export change.

Not for: the torch/SF3D build path (that is the 10 GB option), or slicer settings.

## The rule that makes lean possible

Torch is a BUILD dependency, not a SHIP dependency. Export the neural graph to ONNX once on a
build machine, then ship onnxruntime + the .onnx file. The user's box never sees torch or CUDA.

Measured on the RTX 4050 Laptop / Intel UHD box (16 GB RAM), fp16 ONNX, one 512x512 image:

| Item | Number |
|---|---|
| TripoSR graph, image -> scene codes, fp16 ONNX | **838.0 MB** |
| whole install (model + onnxruntime-directml + numpy + trimesh/manifold3d/pymeshfix + Python) | **~1.0 GB** |
| onnxruntime **CPU**, one forward | **13.2-14.7 s** |
| onnxruntime **CPU**, peak process RSS | **4.22 GB** |
| onnxruntime **DirectML**, same model, same box | **1.00-1.19 s** |
| onnxruntime **DirectML**, peak process RSS / system RAM delta | **1.18 GB / 0.84 GB** |
| DirectML vs CPU, identical input | corr 0.999987, mean abs diff 0.28, max 11.0 (values run to 1453) |
| SF3D weights for comparison | 4.02 GB fp32 -> ~2.01 GB fp16 -> ~1.01 GB int8 |
| onnxruntime wheels (win_amd64) | CPU 14.9 MB, DirectML 25.1 MB, GPU 168.1 MB |

Read: **ship DirectML, not CPU.** CPU only just fits a 4-6 GB band at 4.22 GB peak; DirectML does
the same work at 1.18 GB and about 13x faster, so "1-2 GB disk" and "under 4 GB RAM" are both met
with room. DirectML is a requirement here, not an optimisation: on CPU alone the app sits at the
ceiling of the band. int8 is still unmeasured and is no longer needed to hit the RAM target.

## Export recipe (TripoSR, proved end to end)

1. `git clone --depth 1 https://github.com/VAST-AI-Research/TripoSR` and pull both files from HF
   (`stabilityai/TripoSR`, ungated, MIT): `model.ckpt` 1.68 GB **and `config.yaml`**.
2. **`config.yaml` is not in the git repo** — it exists only on the Hub. Fetch it into
   `weights/config.yaml` or `from_pretrained` fails on a missing path.
3. Stub the CUDA marching-cubes extension: TripoSR imports `torchmcubes` at module load and it needs
   compilation. Put a fake module in `sys.modules` before importing `tsr`. Surface extraction stays
   in numpy/trimesh afterwards, so the extension is never needed.
4. **Remap the ViT keys.** The checkpoint predates the transformers refactor, so loading throws
   dozens of missing keys. Map these inside the `image_tokenizer.model.` sub-dict:
   `encoder.layer.` -> `layers.`, `.attention.attention.query.` -> `.attention.q_proj.`,
   `.key.` -> `.k_proj.`, `.value.` -> `.v_proj.`, `.attention.output.dense.` -> `.attention.o_proj.`,
   `.intermediate.dense.` -> `.mlp.fc1.`, `.output.dense.` -> `.mlp.fc2.`
   `layernorm_before/after` keep their names. Result: 200/200 image-tokenizer keys, 326/326 backbone.
   Do this instead of pinning `transformers==4.35.0`; no pinned venv then ships with the app.
5. Pin the interpolation before building the module: `cfg.backbone.in_channels = 1024`, otherwise
   OmegaConf raises `InterpolationKey 'tokenizer.num_channels' not found`.
6. Wiring order matters (wrong order gives a GroupNorm shape error):
   `image_tokenizer(image[:,None])` -> tokens (B,1025,768); `tokenizer(batch)` -> plane tokens
   (B,N,1024); `backbone(plane, encoder_hidden_states=image_tokens)`; then
   `post_processor(tokenizer.detokenize(...))` -> scene codes `(B,3,40,64,64)`.
7. Export the whole thing as ONE graph `image -> scene_codes`, fp16, opset 17, `dynamo=False`.
   Isosurface, colour, scale, repair and STL export stay outside the graph in numpy/trimesh.
8. Ship `onnxruntime-directml` and create the session with
   `providers=["DmlExecutionProvider", "CPUExecutionProvider"]`. Keep the CPU entry as the fallback
   for a box with no usable GPU, and always print `s.get_providers()[0]`: a silent CPU fallback runs
   13x slower and reads to the user as "the app is broken".
9. **Export a SECOND graph for density.** `extract_mesh` does not use the scene-code graph's output
   directly: it samples the triplane and runs a decoder MLP. Wrap
   `renderer.query_triplane(decoder, positions, scene_codes[0])` and export
   `(scene_codes, positions) -> (density_act, colour)`, opset 17, fp16, with
   `dynamic_axes={"positions": {0: "N"}}` so any number of query points fits. It is 0.096 MB — the
   whole cost of this graph is one more session.
   **Pass `scene_codes[0]`, not `scene_codes`.** `query_triplane` calls
   `rearrange(triplane, "Np Cp Hp Wp -> Np Cp Hp Wp", Np=3)`, which reads the FIRST axis as the three
   planes, so the batched `(1,3,40,64,64)` tensor raises an EinopsError. `extract_mesh` unbatches in a
   loop for the same reason.
10. Set `m.renderer.chunk_size = 0` before exporting the query graph and chunk the point loop
   yourself; the model's own chunking is a torch-side helper and will not survive the trace.

Re-runnable: `scripts/export_triposr_onnx.py` (this skill) performs steps 1–7 and prints the model
size, one onnxruntime CPU forward and the peak RSS, so a rebuild does not depend on the old scratch dir.
Run it with the torch env, e.g.
`C:/MITRA/envs/vision3d/Scripts/python.exe scripts/export_triposr_onnx.py --src C:/MITRA/src/TripoSR`.

`scripts/measure_directml.py` A/Bs any exported .onnx on CPU vs DirectML and prints wall time, peak
process RSS, system RAM delta and the output divergence — run it from the throwaway DirectML venv
before quoting any RAM or seconds figure to the user.

`scripts/check_mesh.py` is the mesh gate: watertight, winding, volume sign, edge census, and
self-intersection via manifold3d, one JSON record per file. Run `--self-test` first — it calibrates the
test on a sphere (genus 0) and two overlapping boxes (genus -1), so a later "none detected" means
something. Use it in place of eyeballing an STL, and keep its exit code as the regression gate.

## Pitfalls

- `variant="fp16"` fails on HF repos that ship fp16 for only some components (shap-e does this).
  Load fp32 and cast with `torch_dtype` instead.
- Native Windows binaries (curl.exe, uv) do not understand MSYS paths. `curl -o /c/Users/...` exits
  23 "Failed writing body"; use `C:/Users/...` or a relative path from the cwd.
- `uv pip install --python <path>` resolves against a `pyproject.toml` above the cwd, and
  `uv venv --system-site-packages` does not reliably inherit torch — run installs from a neutral dir.
- **Prove the provider was actually used.** `providers=[...]` is a preference list, not a guarantee:
  ORT picks the first that can run the graph and says nothing unless asked. Read back
  `s.get_providers()[0]` and print the forward time next to it; otherwise a CPU run at 14 s gets
  reported as the GPU number.
- **Measure peak RSS with `wintypes.DWORD` for `cb`, not `ctypes.c_ulong`.** The
  `PROCESS_MEMORY_COUNTERS` struct starts with two `DWORD`s; using an 8-byte type misaligns every
  field after it, `GetProcessMemoryInfo` returns 0, and the tool prints "0.00 GB" instead of failing.
  psutil is simpler and cannot be got wrong.
- **Process RSS understates a DirectML run.** The weights live in VRAM, and on a laptop GPU they spill
  into shared GPU memory that is charged to the system, not to the process. Report both the peak
  process RSS and the `GlobalMemoryStatusEx` system delta; the system figure (0.84 GB here) is the one
  the user feels, and it can exceed or trail process RSS in either direction.
- ORT writes warnings to stderr containing NUL bytes on Windows, so piping through grep prints
  "Binary file (standard input) matches" and hides the real output. Pipe through `tr -d '\000'`
  (or `grep -a`) before filtering.
- DirectML re-quantises fp16 on some ops, so outputs drift in the last digits (corr 0.999987, mean
  abs diff 0.28 here). That is not corruption — but judge it on geometry, not on the tensor: a drift
  invisible in scene codes can still move a vertex.
- **Never report a mesh-to-mesh distance without a self-comparison control.** Point-sample both
  meshes, take nearest-neighbour distances, then run the identical metric on ONE mesh against itself.
  Here the self-pair scored mean 0.00476, the same value as every real pair — the metric could not
  resolve any difference, and only the control revealed that. Report "indistinguishable at the
  measurement floor", not a number the sampler invented.
- **A fresh process pays 11.5-60.8 s before the first forward, and it does not cache.**
  onnxruntime-DirectML builds the execution plan and compiles kernels for the 838 MB graph at every
  session creation. It drops an empty `NVIDIA\` directory in the working directory and leaves it empty;
  a second run in the same directory repays the full cost. Consequences: never put
  `InferenceSession(...)` inside a stage timer labelled "encode", because that stage will read 2 s one
  night and 61 s the next and neither number belongs to the model; create both sessions once at app
  start behind a "warming up" state; label cold start and per-object separately. When someone reports a
  suspiciously good single-shot total, the first question is whether session creation sat inside or
  outside the timer.
- onnxruntime-gpu and onnxruntime-directml cannot coexist in one environment (same package name).
  To A/B DirectML against CPU, use a throwaway venv.
- fp16 on the CPU provider is usually emulated (expanded to fp32 per op), which is part of why the
  forward costs 13 s and RSS reaches 4.2 GB. Measure before promising a RAM figure.
- pymeshfix silently bridges separate shells: on a shap-e elephant it merged 9 components and moved
  volume 1.02 -> 1.61 mm3. Check component count BEFORE repair, never after.
- **Verify manifoldness with manifold3d, not with `is_watertight` alone.** Build
  `m3.Manifold(m3.Mesh(vert_properties=verts.astype(np.float32), tri_verts=faces.astype(np.uint32)))`
  and read `status()`, `genus()` and `num_tri()`. Healthy = `Error.NoError`, triangle count unchanged
  from the input, genus >= 0. Calibrate the test once on a sphere (genus 0) and on two overlapping boxes
  (genus -1) so you know what a failure looks like. `is_watertight` is true on a mesh that can still
  self-intersect, and it was true here while the volume was negative.
- **Genus, not volume, is what changes with resolution.** The same chair measured genus 10 at res 256
  and genus 15 at res 512 while volume moved only 0.46%: the extra detail is inventing handles, not just
  adding triangles. Check genus before answering "is 512 the same but finer".
- shap-e (MIT, diffusers-native, 1.34 GB VRAM, 6.2 s) is watertight out of the box but blob-grade
  geometry, and its HF repo has no image_encoder, so photo->3D cannot load there at all.

## Model facts worth keeping

- Licences that matter for shipping: TripoSR MIT; LGM MIT (needs its own repo + CUDA rasterizer);
  SF3D Stability Community Licence (gated on HF, revenue limit); CraftsMan AGPL-3.0;
  stable-zero123 Stability NON-COMMERCIAL; MVPixArt/Bootstrap3D Apache-2.0, and it emits a 2x2 grid
  of four views, not geometry.
- SF3D ships two compiled submodules (`texture_baker`, `uv_unwrapper`). Geometry is finished at
  `sf3d/system.py:366` (`mesh.unwrap_uv()`); everything after is texture. An early return there
  removes both, plus the Visual Studio 2022 and nvdiffrast requirement. A one-colour FDM print
  needs no UV.

## The mesh chain, proved end to end, no torch at runtime

Two graphs and four numpy steps: image -> scene codes -> density on a grid -> marching cubes ->
repair -> STL. Measured on `examples/chair.png` from the TripoSR repo, DirectML, on the RTX 4050 box:

| | res 128 | res 256 | res 512 |
|---|---|---|---|
| peak process RSS | ~1.1 GB | **1.03-1.16 GB** | 1.12 GB |
| triangles after repair | 25,868 | 110,048 | 454,468 |
| density / cubes / repair, seconds (stable) | 0.36 / 0.24 / 0.32 | 1.1-1.3 / 1.1-1.6 / 2.8-3.5 | 12.9 / 8.4 / 14.0 |
| **total in a fresh process** | - | **19.9 s best, 27.9 median, 69.5 worst** | 55.0 s |

Disk: about 1.0 GB with fp16 graphs, 1.82 GB with fp32 (model 1675.3 MB + query 0.18 MB + 135 MB
runtime). Both budgets in the trigger are met by the fp16 build with room to spare.

**The total is not a single number and must never be quoted as one.** The figures above are nine
clean-shell runs of the same image, same models, same box, taken back to back: 19.9, 20.5, 21.2,
23.3, 27.9, 31.1, 37.9, 54.9, 69.5 s. The spread is 3.5x and it is dominated by one component, session
creation, which runs 11.5-60.8 s per fresh process. Steady state with both sessions already open is
6-7 s per object. Say which of the two you are quoting, every time.

The geometry is the part that reproduces exactly: vertex and triangle counts are identical run to run,
and two runs at the same resolution produce **byte-identical STLs** (equal `sha256`), so a hash or a
triangle count is a legitimate regression test where a duration is not.

1. Build the grid exactly as TripoSR does, or the mesh is mirrored or rotated.
   `np.linspace(0,1,res)` cubed with `meshgrid(..., indexing="ij")` gives index order (i,j,k) with k
   fastest; fill a fresh `(res**3, 3)` array one z-slab at a time (`i//res**2` is x, the two remainders
   are y and z) so a 134M-point grid never materialises as three stacked float32 arrays. Then map
   0..1 to `(-radius, radius)` with `radius = 0.87` from `weights/config.yaml`.
2. Chunk the query at 400k-500k points and call the query graph; `density_act` is the first output.
3. Marching cubes on `(threshold - density)` at level 0.0, with `threshold = 25.0`. Rescale the
   vertices by `v / (res-1) * 2*radius - radius`.
4. One `pymeshfix.MeshFix(vertices, faces).repair()` pass, then `trimesh.Trimesh(fx.points, fx.faces)`.
   The raw cubes output is NOT watertight at any resolution: res 256 produced 0 boundary edges but 82
   non-manifold edges, and fp32 produced the same, so this is the isosurface method, not the precision.
   One pass closes it (12,895 -> 12,189 vertices) and takes 0.3 s at 256, 3 s at 512.
   **The repaired mesh comes back inside-out.** Watertight, consistently wound, zero non-manifold
   edges, and `trimesh` volume **-0.093050371** — negative, so every normal points inward. Invert before
   export (`if mesh.volume < 0: mesh.invert()`). A slicer may silently auto-fix it and hide the defect;
   anything that sums volume, orients a toolpath or computes mass will not.

### PyMCubes, not torchmcubes

`mcubes.marching_cubes` returns vertices in array-index (i,j,k) order. Do NOT copy TripoSR's
`v_pos[..., [2,1,0]]` flip — that exists only because torchmcubes reverses the axis order, and copying
it mirrors the model. Settle it once with a sphere: build `0.66**2 - (x**2+y**2+z**2)` on a 32-cube,
run the cubes, assert the centroid is 0 and the mean radius is 0.66, then map index to -1..1. That
check catches both a missing and a doubled axis swap, and it is the cheapest runnable test in the
chain — leave it in.

## How accurate this can be, and where it stops

Measured on the same image, comparing the whole mesh, not the tensor:

| Change | Effect on the mesh |
|---|---|
| fp32 ONNX vs torch fp32, identical points | corr **1.00000000**, mean abs diff 0.000094, occupancy IoU **1.000000** |
| fp16 vs fp32, res 256 | volume moves **0.16%** (837 MB and 0.83 GB of RAM cheaper) |
| res 256 -> 512, fp16 | volume moves **0.46%**, triangles x4.1, time x4.4 |
| res 256 -> 512, fp32 | volume moves **0.59%** |
| at a 100 mm print | the entire fp16 gap is **0.05 mm** linear, an eighth of a 0.4 mm nozzle |

Run the fp32-against-torch comparison FIRST. If it is not exact, the export is wrong and every fp16
drift figure you compute afterwards is measuring your own bug. Once it is exact, any remaining
difference is genuinely the precision.

Then say plainly what none of this fixes: a single photograph does not contain the back of the object,
and the network invents it. Precision and resolution polish that inference, they do not improve it.
Ranked levers, and only the first one adds information: more views, photogrammetry or a scan for a
real part, then resolution, then precision. For FDM printing specifically the nozzle is the accuracy
floor, so default to res 256 fp16 and do not sell 512 as more accurate.

See `references/resolution-and-precision.md` for the full decision table and the sampling-floor trap.

### Still unmeasured

- int8 vs fp16 quality drift. Not needed for the RAM target; revisit only if disk pressure returns.
- Any GPU other than the machine this was proved on.

## Where the artefacts are

- **The audit harness, and the first place to look:** `C:\Users\aniru\Downloads\Mitra Artifacts\img2stl-audit\`
  — `measure.py` (one clean-shell run, per-stage seconds and sampled peak RSS, JSON out),
  `watertight-check.py`, `run-repro.sh`, `environment.txt` (versions and model hashes), `claims.csv`
  (every claim mapped to the file that supports it), `P-1-BLOCKER.md` (why the old timings did not
  reproduce), plus `stl/` baselines. Re-run this before quoting any number from this skill.

  Run that harness as a **gate**, not a demo. Every numeric claim in a plan or a report maps to a file in
  the folder or is marked `not_captured`; a row classed `verified` with no matching file fails the gate; and
  a failed gate stops the build with a written blocker naming the claim that failed, rather than proceeding
  to the next phase on a number nobody reproduced. Gate on what reproduces — triangle count, volume, and a
  byte-identical STL hash across two runs. Never gate on a duration: quote durations as a range with the
  session-creation tax named separately, or the next session will inherit a number that is 3.5x out.
- Build scripts and logs: `C:\Users\aniru\Documents\MitraData\MitraHermesAgent\cache\scratch\onnxspike\`
  — `stage4_full.py` (image graph export), `stage6_export_query.py` (query graph + torch fp32
  reference grid), `stage11_resolution.py` (the whole chain, resolution and precision as argv),
  `stage13_compare.py` (mesh-to-mesh with the self-comparison control), `stage14b_control.py`
  (fp32 ONNX vs torch fp32). The earlier `stage5*.py` are history; use `scripts/measure_directml.py`.
- Exported models in that folder: `triposr_image2scenecode.fp16.onnx` (838 MB) and `.fp32.onnx`
  (1675.3 MB), plus `triposr_query.fp16.onnx` (0.096 MB) and `.fp32.onnx` (0.18 MB).
- Reference meshes and the torch-side density grid: `ref_density_256.npy`, `ref_chair_256.stl`,
  `chair_fp16_res256.stl` / `_res512` / `chair_fp32_res512.stl` in the same folder — these are the
  regression baselines for a rebuild.
- Development plan for the app itself (phases, gates, budgets, risks):
  `C:\Users\aniru\Downloads\Mitra Artifacts\2026-10-28-Image-to-STL-App-Development-Plan.html`,
  generated by `onnxspike/build_plan.py`.
- DirectML A/B venv (throwaway, 229 MB): `…\onnxspike\dml\Scripts\python.exe`.
- Exported model: `triposr_image2scenecode.fp16.onnx` (838 MB) in that same folder.
- TripoSR checkout: `C:\MITRA\src\TripoSR` (weights 1.68 GB + config.yaml).
- App brief and open questions: `C:\Users\aniru\Downloads\Mitra Artifacts\2026-10-27-img2stl-review-and-brief.md`.
