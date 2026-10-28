---
name: edge-appliance-conversion
description: "Use when converting devices into dedicated appliances."
version: 1.0.0
author: Mitra Hermes
license: MIT
platforms: [linux, windows, macos]
metadata:
  hermes:
    category: infrastructure
    tags: [hardware, edge, appliances, llama-cpp, kindle, tizen, android, tokens]
---

# Edge Appliance Conversion & Hardware De-Slopping

## When to Use

Use when repurposing consumer hardware (smartphones, smart TVs, e-readers, tablets, SBCs) into dedicated single-purpose appliances, private edge inference servers, or distraction-free interfaces.

## Core Principle

Consumer hardware is frequently sold at or near cost, monetized through telemetry, ad slots, and vendor cloud lock-in. Converting a device into an appliance strips the background bloatware to recover hardware resources (RAM, CPU cycles, battery longevity, thermal headroom) dedicated exclusively to one deterministic workload.

## Workflow

1. **Classify Architecture & Execution Surface:**
   - **Android Phones / Tablets:** ARM64 (Cortex-A / X-series cores). Reclaim RAM by replacing OEM skins with clean AOSP/GrapheneOS; run services via Termux / `init.d`.
   - **Smart TVs:** Distinguish OS. Android TV / Google TV allows direct `adb` package removal. Proprietary platforms (Samsung Tizen, LG webOS) require DNS sinkholing, disabling ACR / auto-hubs, and deploying web widgets via developer bridges (`sdb`).
   - **E-Readers (Kindle, Kobo):** Linux kernel on ARM32/ARM64 with e-ink controller. Gated strictly by firmware version. Exploit → KUAL → KOReader.
2. **Reclaim Memory Budget:**
   - OEM background services (Google Play Services, Samsung Knox, OEM telemetry) idle at 3.0–4.5 GB RAM.
   - Minimal AOSP/GrapheneOS idles at ~1.0–1.2 GB RAM, leaving 70–85% of total physical RAM available for model weights or local buffers.
3. **Targeted Native Execution:**
   - Build inference engines (`llama.cpp`) natively for the exact CPU architecture (`-march=armv8-a+simd` or NEON) rather than running inside container layers.
4. **Appliance Mode Configuration:**
   - **Power & Thermal:** Enable wake locks (`termux-wake-lock`), disable battery optimization, and schedule CPU thermal governors.
   - **Display blanking:** Set AMOLED screens to 0% brightness or kill display server while leaving kernel/CPU active to prevent burn-in and thermal throttling.
   - **Boot Persistence:** Configure automatic service start on AC power connection (e.g. `Termux:Boot`).
5. **Network Exposure:**
   - Bind server daemons to private overlay networks (Tailscale, WireGuard) or local loopback only. Never expose raw appliance ports to public interfaces.

## Sub-Topic References

- `references/mobile-token-server.md`: Turn an Android/Pixel phone into a 24/7 headless OpenAI-compatible token engine via `llama.cpp` and GrapheneOS.
- `references/smart-tv-deslopping.md`: De-slop Samsung Tizen and Android TVs (DNS blocklists, ACR killing, SDB web launchers).
- `references/kindle-koreader-sync.md`: Jailbreak firmware gating, KOReader deployment, update freezing, and Tailscale sync.

## Pitfalls

- **Do not assume all smart TVs have ADB:** Samsung Tizen and LG webOS do not have Android package managers (`pm`). Running `adb uninstall` on a Samsung TV fails because it uses `sdb` (Smart Development Bridge) and signed `.wgt` widgets.
- **Check Kindle firmware version before attempting jailbreak:** Modern jailbreaks (e.g. LanguageBreak) are hard-capped at specific firmware releases (typically ≤ 5.16.2.1.1). An over-the-air update permanently closes the exploit window until a new vulnerability is discovered.
- **Stock Android memory starvation:** Running a 3B parameter model on a stock Android phone with 8 GB RAM will trigger the Android Low Memory Killer (OOM-killer) because Google Play Services and system daemons consume ~4 GB. Use GrapheneOS or stripped AOSP to keep system RAM under 1.2 GB.
- **Display burn-in on headless appliances:** Leaving a smartphone screen powered on as a server will destroy the OLED panel and overheat the battery. Force display sleep or 0% brightness while holding a kernel wake lock.
- **Battery swelling on continuous wall power:** Keeping a phone plugged into AC power 24/7 at 100% saturation under inference heat degrades the lithium pack into a safety hazard within months. Always enforce a 70–80% charge ceiling via GrapheneOS battery limits or root charging controllers.
