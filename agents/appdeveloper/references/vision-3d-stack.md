# Vision and 3D stack: OpenCV and PyTorch family

Packaged 2026-10-27 from 7 zips in `C:\Users\aniru\Downloads\Skills\3d Modelling Applicaiton` (sources stay there; nothing vendored). Versions and licences read from the zips (SRC). Install and build notes are from general knowledge, not yet run on this box (UNVERIFIED until the spike in the last section passes).

## What each zip is, and how the app uses it

| Zip | Version / licence (SRC) | Role | Ship in app? |
|---|---|---|---|
| opencv-python-4.x | wheel-build repo, Apache-2.0 (OpenCV) | Recipe for the pip wheel | No. Use `pip install opencv-python-headless` (no GUI, smaller). Read only to rebuild a custom wheel |
| opencv-5.x | 5.1, Apache-2.0 | C++ source: reference for algorithms/modules | No. Building needs CMake + a C++ compiler; this box has GNU only, no MSVC |
| pytorch-main | Apache/BSD-style | Framework source | Wheel only, never the source tree |
| pytorch-image-models-main (timm) | 1.0.31.dev0, Apache-2.0 | Pretrained image backbones, pure Python | Yes, via pip, if the app needs these backbones |
| pytorch_geometric-master (PyG) | 2.9.0, MIT-style | Graph nets on meshes/point clouds, pure Python | Via pip if the app runs graph nets |
| pytorch3d-main | 0.7.9, BSD | Meshes, renderers, losses | Via pip/wheel if the app renders or optimises meshes. Needs a compiled extension (CUDA or MSVC): hardest Windows install of the set |
| pytorch-deep-learning-main | MIT, 467 MB (mostly data) | Course notebooks | Reference only. Never copy into a project |

## Size rule for this stack (override of G-FP, brief-level)

The 500 MB installed / 1.5 GB RAM ceiling does **not** apply to apps built on this stack. PyTorch, OpenCV and the model weights may ship at their real size. Record the override in the stage-1 brief (`footprint: none for vision/3D`) so the G-FP gate is set to report-only, not fail.

Optimise at the final build instead (stage 6, before the installer is cut), in this order, and report installed MB and peak RAM before/after:

1. Runtime choice: PyTorch only where the feature needs it; otherwise export to ONNX and use ONNX Runtime.
2. Pick the wheel for the target: CPU wheel unless a GPU is required; one CUDA build, not several. `opencv-python-headless` over the GUI wheel.
3. Strip what is unused: tests, docs, `.pyc` of dev tools, unused `torch` submodules, duplicate DLLs, debug symbols.
4. Models: quantise (fp16/int8) and compare accuracy before keeping it; ship weights as a separate data package.
5. Load lazily: import torch/cv2 on first use, free models after use, cap batch size and image resolution. Cold start and peak RAM are measured on the slowest target machine.
6. Installer: compress (MSI cab LZX), one private runtime, no second Python.

Gate G-OPT (replaces G-FP here): the final build has been through steps 1-6, with before/after numbers attached. No size ceiling, but no unexplained bloat.

## Stage hooks

- Stage 2: pick the runtime (PyTorch vs ONNX Runtime) on features and speed; size is no longer a constraint. Log the override in the brief.
- Stage 6 build: pin versions in a lockfile; label results SIM/SRC/ART/REAL as usual.
- Packaging (MSI): bundle the private Python runtime plus `site-packages`; check that `cv2` and `onnxruntime` load on a clean machine (their DLLs are the usual failure).

## Spike before first use (≤ 1 h)

On the target Windows box: `pip install opencv-python-headless onnxruntime`, load an image, run one ONNX model, record installed MB and peak RAM (baseline for G-OPT). Only then mark this file VERIFIED.

## Second batch: image-to-3D and inference/installer tools (packaged 2026-10-27)

Same folder, 8 more zips. Licences read from the zips (SRC). Dev GPU on this box: RTX 4050 Laptop, 6 GB VRAM (REAL, nvidia-smi), which caps what runs locally.

| Zip | Licence (SRC) | Role | Notes |
|---|---|---|---|
| InstantMesh-main | Apache-2.0 | Single image → 3D mesh (sparse-view LRM) | Weights come from Hugging Face (TencentARC/InstantMesh), not the zip. Needs CUDA + nvdiffrast; likely tight on 6 GB |
| stable-fast-3d-main | Stability AI Community Licence | Single image → UV-unwrapped mesh, fast | Licence limits commercial use by revenue: check before any client release. Weights gated on Hugging Face |
| sd-instantmesh3D-main | **AGPL-3.0** | A1111 WebUI extension wrapping InstantMesh | AGPL: do not link into a shipped app. Reference only; use InstantMesh directly |
| AIEXX_GENAI_IMAGE_TO_3D-main | Apache-2.0 | Image-to-3D pipeline (188 files) | Not yet read in detail; check its model dependencies before relying on it |
| Stable-Diffusion-WebUI-TensorRT-main | MIT | TensorRT engines for Stable Diffusion in A1111 | NVIDIA RTX only; SDXL wants ≥ 12 GB VRAM, so SD 1.5 only on this box |
| TensorRT-main (30 MB) | Apache-2.0 | TensorRT OSS: plugins, parsers, samples, docs (v11) | Needs the NVIDIA TensorRT binary SDK and CUDA, which are not in the zip |
| TensorRT-main (1) (609 MB) | Apache-2.0 | Same repo, 45,541 files (bundled third-party trees) | Duplicate of the line above. Keep only one; the small one is the cleaner copy |
| wix-main | MS-RL / OSMF terms | WiX Toolset source | The MSI tool. Use the released `wix` .NET tool, not a source build. Binary releases fall under the Open Source Maintenance Fee: check terms before client release |

Use: image → 3D runs on a CUDA machine in the dev loop; the app ships the exported mesh model (ONNX/TensorRT engine built per target GPU, since TensorRT engines are not portable across GPU generations). Everything here is a reference or a dev tool until the install spike passes.
