# Driving a router admin UI in the user's own browser

## Reading the session

- When the user logs into the router in their own Chrome, read it with `computer_use`, not
  `browser_exec`. browser_exec runs a separate browser with no session, and a second login
  can kick theirs off.
- On Windows Chrome, background clicks by element index work; scroll and typing need
  `delivery_mode="foreground"`. `coordinate=` takes screenshot pixels.
- Find links by grepping the saved `elements_*.json`, because off-screen elements do not
  respond to clicks.
- Re-capture before every index click: SPA sidebars (TP-Link) collapse and expand submenus,
  so an index from the last capture lands on a different item.
- If the tab is sitting in Quick Setup, leave with browser Back and never press Next.

## Changing settings safely

- Ticking a box makes a Save button appear at the bottom of the page; a stray click there
  commits the change. After any click on a settings page, reload and read the control's
  saved state, and disclose any change you did not intend.
- Archer pages re-lay out after the first click (the MAC-clone fields collapse), so the
  checkbox moves. Re-capture and click again from the new screenshot, and check the box's
  state before you press Save. Save sits at the bottom right and only appears after a change.
  When it is gone and the box shows the new state, the save worked.
- Wireless Settings pages display Wi-Fi passwords in clear; never repeat or log them, and
  tell the user the page is open on screen.

## TP-Link Archer C6 v4 (fw 1.14.30) map

- Network Map > Clients: name, IP, MAC, band, Tx/Rx link and real-time rate.
- Advanced > Network > Status: WAN IP, gateway, ISP DNS.
- Advanced > Network > Internet: connection type, MAC clone, DoH, NAT and NAT Boost
  (bottom), port negotiation speed.
- Advanced > Wireless > Wireless Settings: SSIDs, channel, width, passwords in clear.
- Advanced > QoS: Enable box, Download/Upload Bandwidth (default 1000/1000 Mbps).
  QoS cannot be on while NAT Boost is on; switch NAT Boost off first. Worth it on a capped
  line; revert above about 300 Mbps, where NAT Boost matters.
- Header UPDATE link: Advanced > System > Firmware Update (Check for Updates, Auto Update
  window). System Log and Backup sit in the same submenu.
