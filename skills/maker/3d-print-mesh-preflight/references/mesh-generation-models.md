# Mesh-generation models — what each one is and what it takes to print

A candidate for the printing pipeline must accept an image and emit a triangle mesh:
`photo -> mask -> mesh -> repair -> scale/decimate -> STL`. Anything that generates images, depth,
motion or voxels is a component of that chain, not a replacement for it. `pipeline_tag: text-to-3d`
on the Hub spans all of those, so the tag decides nothing — the usage snippet does.

## Verified notes (measured on this estate unless marked)

- **SF3D** (`stabilityai/stable-fast-3d`) — image -> textured mesh, sub-second on a modern GPU;
the model the `vision3d` env is built for. Weights `model.safetensors` 4.02 GB and **gated
(`auto`)**: needs an HF token plus accepting the licence, so it belongs in the installer's model
pack, never in a silent first-run download. Licence: Stability community (revenue-capped).
Requirements: einops, jaxtyping, omegaconf, transformers, open_clip_torch, trimesh, numpy,
huggingface-hub, rembg[gpu], pynanoinstantmeshes, gpytoolbox, plus two **local compiled
submodules** (`texture_baker`, `uv_unwrapper`).
  - **Lean cut:** `sf3d/system.py` finishes the geometry at `mesh.unwrap_uv()`; every line after it
    (`self.baker.rasterize` / `interpolate`, then the bake) is texture work. An early return there
    removes both compiled submodules and with them the MSVC/CUDA build. A one-colour FDM print
    needs no UV and no texture. Note the cut is a small patch, not a flag: `self.baker =
    TextureBaker()` is built unconditionally in `__init__` and the import raises if the submodule
    is absent.
- **LGM** (`ashawkey/LGM`) — MIT, image or text -> 3D Gaussians -> mesh, ~5 s. Weights 4.98 GB
across `model` / `model_fixrot` / `model_fp16` / `model_fp16_fixrot`. Needs its own repo
(`3DTopia/LGM`, custom CUDA rasteriser) — not diffusers-loadable. The licence escape from SF3D's
community licence. `JCTN/LGM` is a mirror of the same weights; use the author's.
- **shap-e** (`openai/shap-e`) — MIT, diffusers `ShapEPipeline`, ~3.4 GB pulled, 1.34 GB VRAM on
load, 32 steps in ~6 s at 2.39 GB peak. Returns a **watertight** mesh directly, but with 9
disconnected components and blob-grade shape. The Hub repo carries **no `image_encoder`**, so the
image-to-3D pipeline cannot load from it: text -> 3D only. Useful as a licence-clean smoke test,
not as the figurine path.
- **stable-zero123** — Stability **non-commercial** research licence (17 GB, two checkpoints) and
not image -> mesh at all: a novel-view model that needs a threestudio SDS optimisation per object.
Two independent blocks, either one sufficient.
- **CraftsMan** (`wyysf/CraftsMan`) — AGPL-3.0, 11.2 GB of `.ckpt`, needs the author's repo. Best
reported quality in this class, worst licence for anything shipped.
- **Bootstrap3D / `Zery/MVPixArt-*`** — PixArt-XL-2-512 transformers (610.9M, loads as
`PixArtTransformer2DModel` in diffusers 0.42) fine-tuned to emit ONE 512x512 image holding a 2x2
grid of four views. Still needs PixArt-alpha's T5-XXL (~10 GB) to run, and a reconstruction stage
the release does not include. Good as a concept-sheet generator for client sign-off; not geometry.
- **MeshGPT-preview** — 1.23 GB, Apache-2.0, a fan-trained preview (50M tokenizer + 184M
GPT2-small). Emits triangles directly, which is the right output shape, but it is a toy on a
narrow category set; the original MeshGPT weights were never released.
- **VoxelModel-v1** — 32^3 occupancy grid, 161 MB, text-only. Voxels are watertight by
construction, but 32^3 is ~3 mm per voxel on a 100 mm part: bulky shapes only.
- **3dlfm** — the repo carries no weights (README, licence and demo images; weights on Google
Drive). Verify the tree before planning a pull.

## Lean install manifest for a photo -> STL build

| item | size | note |
|---|---|---|
| Python runtime | ~80 MB | per-user, no admin |
| torch cu128 | 4.2 GB installed | the floor **only while torch is what ships** — see "Budgets decide the runtime" |
| SF3D code | ~1 MB | `sf3d/` package only |
| SF3D weights | 4.02 GB | gated; sideload |
| einops, jaxtyping, omegaconf, safetensors, huggingface_hub, PIL, transformers | ~550 MB | geometry + image tower |
| rembg[gpu] + onnxruntime-gpu + u2net | ~380 MB | foreground mask |
| trimesh, manifold3d, pymeshfix, fast-simplification | ~5 MB | repair, booleans, decimation |
| tkinter | 0 | stdlib shell |

Cut: `texture_baker`, `uv_unwrapper`, nvdiffrast, pytorch3d, InstantMesh + diffusers + its
checkpoints, torch-geometric, timm, torchmetrics, opencv, open_clip, gpytoolbox,
pynanoinstantmeshes. Zero-install alternative: a hosted per-object API — 0 GB and no GPU, at the
cost of offline operation and "nothing leaves the device".

## Budgets decide the runtime — torch is a build dependency, not a ship dependency

Get the user's two numbers (disk, peak RAM) before comparing models, because they eliminate whole
architectures before quality is even discussed.

| floor, no model | size |
|---|---|
| Python runtime | ~80-100 MB |
| onnxruntime CPU wheel | 14.9 MB (~50 MB installed) |
| onnxruntime DirectML wheel | 25.1 MB (~120 MB installed, uses the GPU) |
| onnxruntime-gpu wheel | 168 MB (~229 MB installed) |
| trimesh + manifold3d + pymeshfix | ~15 MB |

Quantizing a checkpoint: fp16 is half the fp32 bytes, int8 about a quarter. SF3D 4.02 GB ->
2.01 fp16 -> ~1.01 int8; TripoSR 1.68 GB -> ~0.84 -> ~0.42.

- **A 3 GB disk budget rules out PyTorch, not the model.** torch cu128 is 4.2 GB installed on its
own. Hitting 3 GB means exporting the neural half to ONNX and shipping only onnxruntime plus the
ONNX weights: SF3D fp16 ~2.25 GB installed, TripoSR fp16 ~1.08 GB, either int8 under ~1.3 GB.
Torch stays on the build machine.
- **A 4-6 GB peak-RAM budget decides the execution provider, not the model.** SF3D fp16 on
DirectML lands around 3.2-4.5 GB peak (2.0 GB weights + ~1-1.5 GB runtime and GPU staging + small
activations for one 512 px image). The same weights in fp32 on CPU are 4 GB before activations and
breach the ceiling. TripoSR is the only one comfortable on CPU alone.
- **Keep surface extraction CPU/numpy.** Shipping a CUDA marching-cubes extension (torchmcubes,
nvdiffrast) drags the CUDA stack back and blows the disk budget; marching cubes over a triplane at
256-512 resolution costs seconds, not minutes.
- **Prove the export before quoting these as a plan.** ONNX-exportability of the image tower and
the transformer is the unproven step, and int8 drift has to be measured on a real mesh
(watertight, volume, triangle count after repair) rather than assumed.

## Rule

A model that runs is not a model that prints. Every generated mesh goes through the preflight
measurements (`scripts/stl_report.py`) before it is called usable: watertight says nothing about
component count, scale, tessellation or support load.
