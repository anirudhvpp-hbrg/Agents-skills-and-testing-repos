# De-Slopping Smart TVs (Samsung Tizen vs Android TV)

## Architecture Split: Android TV vs Samsung Tizen
- **Android TV / Google TV / Xiaomi / Sony:** Standard Android stack with open ADB over Wi-Fi. Bloatware can be disabled using standard Android package management commands (`pm uninstall -k --user 0 <package>`).
- **Samsung Smart TV:** Runs **Tizen OS**. There is NO Android package manager. You cannot run `pm uninstall`. Samsung monetizes TV hardware via ACR (Automatic Content Recognition) and Samsung TV Plus ad tiles.

## Samsung TV De-Slopping Procedure

### 1. Network-Level Ad & Telemetry Severing
Samsung Tizen requests ads and telemetry from dedicated endpoints. Add these rules to NextDNS, Pi-hole, or AdGuard Home:
```text
samsungadhub.com
samsungads.com
samsung-ads.com
config.samsungcloudsolution.com
gpm.samsungqbe.com
log-config.samsungcloudsolution.com
scloud.samsungcloudsolution.net
nmetrics.samsung.com
events.samsung.com
notice.samsungcloudsolution.com
oempp.samsungcloudsolution.com
time.samsungcloudsolution.com
lcprd1.samsungcloudsolution.net
```
*Outcome:* Sponsored tiles and home screen banners fail silently, leaving clean UI space without breaking Netflix, Prime, YouTube, or Plex.

### 2. Disable ACR & Smart Hub Auto-Run
1. Go to **Settings → General & Privacy → Start Screen Option**.
   - Uncheck `Start with Smart Hub Home` (TV will power directly into the last input).
   - Uncheck `Autorun Last App`.
2. Go to **Settings → General & Privacy → Terms & Privacy → Privacy Choices**.
   - Disable `Viewing Information Services` (disables ACR screen fingerprinting).
   - Disable `Interest-Based Advertisements`.

### 3. Tizen Developer Mode & Custom Web Dashboard
1. Open the TV App Store.
2. Press remote keys `1` `2` `3` `4` `5`.
3. Set Developer Mode to **ON** and register host laptop IP.
4. From the laptop, connect via Smart Development Bridge:
   ```bash
   sdb connect <TV_IP>
   sdb devices
   ```
5. Deploy custom HTML5/React fullscreen dashboard as a `.wgt` package that deep-links directly to desired streaming applications.
