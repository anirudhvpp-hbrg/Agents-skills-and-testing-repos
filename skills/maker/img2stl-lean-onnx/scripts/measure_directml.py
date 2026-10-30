"""A/B one exported ONNX on CPU vs DirectML: wall time, peak process RSS, system RAM delta, drift.

Run from a venv that has onnxruntime-directml, numpy and psutil (DirectML cannot share an env with
onnxruntime-gpu). Example:

  <throwaway-venv>/Scripts/python.exe measure_directml.py \\
      --model triposr_image2scenecode.fp16.onnx --name image --shape 1,3,512,512 --dtype float16

Why both memory numbers: DirectML keeps the weights in VRAM, and on a laptop GPU that spills into
shared GPU memory charged to the system, not the process. Process RSS alone understates the cost.
ponytail: two providers, three numbers, one file. --selftest is the only test needed.
"""
import argparse
import ctypes
import threading
import time
from ctypes import wintypes as w

import numpy as np
import onnxruntime as ort
import psutil


class MEMSTAT(ctypes.Structure):
    _fields_ = [("dwLength", w.DWORD), ("dwMemoryLoad", w.DWORD),
                ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]


def sys_mem():
    """(used_gb, total_gb). Physical memory in use, machine-wide."""
    m = MEMSTAT()
    m.dwLength = ctypes.sizeof(MEMSTAT)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
        raise OSError("GlobalMemoryStatusEx failed")
    return (m.ullTotalPhys - m.ullAvailPhys) / 1e9, m.ullTotalPhys / 1e9


def bench(model, name, x, provider, runs):
    base_sys, _ = sys_mem()
    proc = psutil.Process()
    so = ort.SessionOptions()
    so.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    providers = [provider] if provider == "CPUExecutionProvider" else [provider, "CPUExecutionProvider"]
    s = ort.InferenceSession(model, so, providers=providers)
    used = s.get_providers()[0]          # a fallback is silent; read it back
    load_rss = proc.memory_info().rss / 1e9

    peak = {"rss": load_rss, "sys": base_sys}
    stop = threading.Event()

    def sampler():
        while not stop.is_set():
            peak["rss"] = max(peak["rss"], proc.memory_info().rss / 1e9)
            peak["sys"] = max(peak["sys"], sys_mem()[0])
            time.sleep(0.05)

    t = threading.Thread(target=sampler, daemon=True)
    t.start()
    times = []
    out = None
    for _ in range(runs):
        t0 = time.time()
        out = s.run(None, {name: x})[0]
        times.append(time.time() - t0)
    stop.set()
    t.join(timeout=1)

    print("  provider in use : %s%s" % (used, "" if used == provider else "  <-- FALLBACK, not %s" % provider))
    print("  load RSS        : %.2f GB" % load_rss)
    print("  forward         : %s" % ", ".join("%.2fs" % v for v in times))
    print("  peak process RSS: %.2f GB" % peak["rss"])
    print("  system RAM delta: %.2f GB" % (peak["sys"] - base_sys))
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=False)
    p.add_argument("--name", default="image", help="graph input name")
    p.add_argument("--shape", default="1,3,512,512")
    p.add_argument("--dtype", default="float16", choices=["float16", "float32"])
    p.add_argument("--runs", type=int, default=3)
    p.add_argument("--selftest", action="store_true")
    a = p.parse_args()

    if a.selftest:
        used, total = sys_mem()
        assert total > 0, "GlobalMemoryStatusEx returned no total physical memory"
        assert 0 < used <= total, "used %s not within total %s" % (used, total)
        print("selftest ok: %.1f GB used of %.1f GB; providers %s" % (used, total, ort.get_available_providers()))
        return
    if not a.model:
        raise SystemExit("--model is required (or --selftest)")

    shape = tuple(int(v) for v in a.shape.split(","))
    dtype = np.float16 if a.dtype == "float16" else np.float32
    x = np.random.default_rng(0).random(shape, dtype=np.float32).astype(dtype)

    print("available providers:", ort.get_available_providers())
    print("CPU")
    cpu = bench(a.model, a.name, x, "CPUExecutionProvider", a.runs)
    if "DmlExecutionProvider" not in ort.get_available_providers():
        print("DirectML not installed in this env — nothing to compare.")
        return
    print("DirectML")
    dml = bench(a.model, a.name, x, "DmlExecutionProvider", a.runs)

    c, d = cpu.astype(np.float32), dml.astype(np.float32)
    if c.shape != d.shape:
        print("shapes differ, no drift comparison: %s vs %s" % (c.shape, d.shape))
        return
    diff = np.abs(c - d)
    scale = np.abs(c).mean() or 1.0
    print("drift: max abs %.6f  mean abs %.6f  rel %.4f%%  corr %.6f"
          % (diff.max(), diff.mean(), 100 * diff.mean() / scale,
             np.corrcoef(c.ravel(), d.ravel())[0, 1]))
    print("Judge this on the mesh, not on the tensor: drift invisible here can still move a vertex.")


if __name__ == "__main__":
    main()
