# Converting Android / Pixel Phones into Headless Token Servers

## Hardware Target Profile (e.g. Google Pixel 6)
- **SoC:** Google Tensor G1 (2× Cortex-X1 @ 2.80GHz, 2× Cortex-A76 @ 2.25GHz, 4× Cortex-A55 @ 1.80GHz).
- **RAM:** 8 GB LPDDR5.
- **Storage:** UFS 3.1.
- **Power Draw at Idle / Load:** ~0.8W idle, ~3.5–5W peak compute.

## Step 1: Flashing Minimal AOSP / GrapheneOS
Stock OEM skins (OneUI, Pixel OS, MIUI) run Google Play Services and manufacturer telemetry consuming 3.5–4.5 GB of RAM at idle.
1. Unlock bootloader via Fastboot:
   ```bash
   adb reboot bootloader
   fastboot flashing unlock
   ```
2. Flash official GrapheneOS (or minimal LineageOS).
3. **Critical:** Do NOT install Google Play Services sandboxes. GrapheneOS idles at ~1.0–1.1 GB RAM, freeing **~6.9 GB of RAM strictly for model weights**.

## Step 2: Native llama.cpp Compilation in Termux
Do not run models through Python or Docker layers on mobile hardware. Compile `llama.cpp` directly against the ARMv8.2-A / NEON instructions:
```bash
pkg update && pkg upgrade -y
pkg install -y git clang cmake make opencl-headers ocl-icd termux-tools jq

git clone https://github.com/ggerganov/llama.cpp
cd llama.cpp
mkdir build && cd build
cmake .. -DGGML_OPENCL=ON -DCMAKE_BUILD_TYPE=Release
cmake --build . --config Release -j8
```

## Step 3: Model Sizing for 8 GB RAM Budget
Use **Q4_K_M** GGUF quantizations:
- **SmolLM2-1.7B-Instruct:** ~1.1 GB footprint | **35–45 tokens/sec**. Sub-second latency for intent classification and tool routing.
- **Llama-3.2-3B-Instruct:** ~2.2 GB footprint | **16–22 tokens/sec**. General reasoning, summarization, and drafting.
- **Qwen2.5-Coder-1.5B-Instruct:** ~1.2 GB footprint | **30–40 tokens/sec**. Code generation and syntax verification.

## Step 4: Daemonization & Appliance Mode
1. **Prevent Battery Swelling & Degradation:**
   - A phone connected to a wall charger 24/7 running continuous matrix multiplication will suffer accelerated battery swelling if held at 100% charge.
   - On GrapheneOS: navigate to **Settings → Battery → Charge limit** and cap at **70–80%**.
   - With root: install `acc` (Advanced Charging Controller) and configure `acc 65 60` (start charge at 60%, stop at 65%).
2. **Prevent Display Burn-in & Thermal Throttling:**
   - In Developer Options, enable *Stay Awake while charging*.
   - Set screen brightness to 0% or use `termux-brightness 0` to disable backlight draw.
3. **Hold Kernel Wake Lock:**
   - Execute `termux-wake-lock` to prevent the Linux kernel from dropping into deep sleep states.
4. **Launch Server:**
   ```bash
   ./llama-server \
     -m ~/models/llama-3.2-3b-instruct.Q4_K_M.gguf \
     --host 0.0.0.0 \
     --port 8080 \
     --threads 6 \
     --ctx-size 8192 \
     --n-predict 2048 \
     --cont-batching
   ```
4. **Auto-Boot:**
   - Install `Termux:Boot` app and place launch script in `~/.termux/boot/start-llama.sh`.
