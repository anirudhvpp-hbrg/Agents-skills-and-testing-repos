# Building CUDA / native Python extensions on Windows (no admin toolchain beforehand)

Proven order on a box with an NVIDIA GPU but no compiler:

1. Env: `uv venv <dir> --python 3.12`, then `uv pip install --python <abs C:/ path>` torch/torchvision from the matching `download.pytorch.org/whl/cuXXX` index. Use `C:/...` paths for native tools (uv, python); MSYS `/c/...` paths are not translated and fail with "No virtual environment found".
2. Host compiler: Visual Studio Build Tools, workload `Microsoft.VisualStudio.Workload.VCTools --includeRecommended`, needs one UAC click (`Start-Process -Verb RunAs`, pass a Windows path, not MSYS). It installs the Windows SDK late: wait until the installer process has exited before building, or the build fails with `Cannot open include file: math.h / corecrt.h`.
3. CUDA compiler without admin: the pip `nvidia-cuda-nvcc-cu12` wheel has `ptxas` but no `nvcc.exe` on Windows. Use micromamba: `micromamba create -p <dir> -c nvidia/label/cuda-12.8.1 -c conda-forge cuda-nvcc cuda-cudart-dev cuda-nvrtc-dev cuda-libraries-dev cuda-cccl`. Match the toolkit to the torch CUDA tag.
4. Build from a `.bat` (cmd.exe /c, stdin from /dev/null) that: calls `vcvars64.bat`; sets `CUDA_HOME=<env>\Library`, `PATH`, `TORCH_CUDA_ARCH_LIST` (8.9 for RTX 40xx; list several arches for distribution), `DISTUTILS_USE_SDK=1`; appends `<CUDA_HOME>\include\targets\x64` to `INCLUDE` and `NVCC_APPEND_FLAGS=-I...` (the conda layout hides `nv/target`, else `cuda_fp16.h` fails); then `uv pip install --no-build-isolation .` (install setuptools, wheel, ninja first). Write the .bat with the file tool, not sed: sed mangles backslashes.
5. Run builds as background jobs with a log; pytorch3d takes ~10+ minutes. `cmd.exe //c` opens an interactive shell under MSYS; use `cmd.exe /c`.
6. Smoke-test the compiled kernels, not just `import` (e.g. `knn_points` on CUDA, `dr.RasterizeCudaContext()`).

Known fixes:
- `error C2872: 'std': ambiguous symbol` in `torch/csrc/dynamo/compiled_autograd.h` when a `.cu` includes `torch/extension.h` under nvcc+MSVC: include `torch/types.h` in the `.cu` instead.
- `ImportError: find_pruneable_heads_and_indices` from `transformers.pytorch_utils` (removed in transformers 5): wrap the import in try/except with stubs; head pruning is unused at inference. Prefer this over downgrading transformers against a new torch.
- Repos pin old versions (numpy 1.26, transformers 4.34, gradio 3). Install unpinned into the shared env and shim, or give the repo its own venv; do not let one pin downgrade torch.
- PyPI `pytorch3d` has only old-Python wheels: build from source.
