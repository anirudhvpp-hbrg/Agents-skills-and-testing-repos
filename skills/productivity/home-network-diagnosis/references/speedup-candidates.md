# Judging a proposed "make my internet faster" tool

Every candidate gets the same three questions before anything is downloaded:

1. **Where is the bottleneck, as measured?** A downstream-only shaper (low download,
   healthy upload, low latency, zero loss) is not something any client software touches.
2. **Which layer does the tool act on?** If the tool works below the socket layer on the
   *local* host, it can only help when the local host is the limit — proven by a PHY
   ceiling, RX errors, or aggregate throughput that rises with parallel streams.
3. **What does it risk here?** Kernel drivers, boot-configuration changes and
   certificate stores are not reversible in one step, and they collide with a machine
   that must keep its application-control posture.

A candidate that fails (1) or (2) is answered in the first line, not tested.

## Kernel packet-processing stacks (XDP-class, including the Windows port)

What they are: a kernel driver plus a user-mode API that sends and receives packets by
bypassing most of the OS networking stack; the Windows implementation is a separate
port (not source-compatible with Linux XDP), with eBPF program support layered on
through the eBPF-for-Windows project, and its older built-in rule API deprecated.

What they buy: packet-per-second throughput for server workloads — load balancers,
DDoS filtering, custom socket applications on dedicated hardware.

Why they do not help a home line: the shaper sits at the ISP or on the WAN side of the
router. The stack the tool bypasses is not the constriction.

Cost to state plainly: an in-box kernel driver, Windows Server-class OS support only,
and — for any build that is not production-signed — test signing with Secure Boot
disabled. On a laptop that must keep application control enabled, that is a
machine-integrity change for zero throughput.

## Repos and archives whose name lies

"Network speed and compression" in a machine-learning context means **neural-network**
compression: MobileNet/SqueezeNet/ShuffleNet, pruning, quantisation, distillation. It is
a model-size reading list, not a link-tuning kit.

The check that settles it in seconds: list the archive's entries and read the README.
A 6.8 KB README and one folder is a bibliography; a tuning kit ships scripts, configs
or a driver. Never quote a repo's title as its capability.

## Where client-side work does pay off

- **The LAN ceiling, not the WAN.** Router class, negotiated PHY, channel width, adapter
  power-save and multi-channel-concurrent settings move real throughput when the plan is
  faster than the radio. See the spec-ceiling table in SKILL.md.
- **Removing the wire from the task.** When the line is throttled, a local index of the
  material being searched (documentation, standards, corpora) answers in milliseconds and
  keeps working at 4 Mbps or offline. That is the honest speed-up to offer, and it is
  measurable: local lookup versus page-fetch time on the current line.
- **What is never a speed-up:** a kernel driver for a consumer laptop, a "network
  accelerator" that only reorders TCP on one host, or anything that requires disabling a
  security control to install.
