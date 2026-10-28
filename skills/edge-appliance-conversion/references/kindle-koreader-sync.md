# Jailbreaking and De-Slopping Amazon Kindle E-Readers

## Firmware Gating
Amazon continuously patches Kindle vulnerabilities via over-the-air (OTA) updates.
- **Firmware ≤ 5.16.2.1.1:** Vulnerable to **LanguageBreak** (software jailbreak over USB; no hardware teardown required).
- **Firmware 5.16.3 to 5.16.9:** Gated; check MobileRead exploit matrices.
- **Firmware ≥ 5.17.x:** Software jailbreak currently patched. Set device to **Airplane Mode** immediately to prevent further updates.

## LanguageBreak Procedure
1. Obtain the `LanguageBreak` payload matching Kindle hardware generation.
2. Connect Kindle via USB to PC. Place exploit files in `/mnt/us/`.
3. Eject USB cleanly. Open **Settings → Language & Dictionaries → Language**.
4. Select the specific exploit language trigger.
5. The device triggers a buffer overflow, runs root bootstrap scripts, and reboots with unsigned code execution enabled.

## Replacing Amazon Bloat with KOReader
1. Install **MRPI** (MobileRead Package Installer) into `/extensions/`.
2. Install **KUAL** (Kindle Unified Application Launcher).
3. Install **KOReader** (`koreader-kindle-*.zip` via MRPI).
4. Launch KOReader from KUAL to bypass the Amazon home screen, Kindle Unlimited ads, and store feeds.

## Freezing OTA Updates Permanently
Prevent Amazon from silently pushing firmware updates that remove root access:
```bash
touch /mnt/us/update.bin.tmp.partial
chmod 000 /mnt/us/update.bin.tmp.partial
```

## Adding Tailscale & Document Synchronization
- Run cross-compiled ARM32 `tailscaled` binary on the Kindle Linux userland.
- Configure cron or KOReader sync to fetch EPUBs/markdown documents automatically from a private home server, Calibre-Web, or personal cloud folder.
