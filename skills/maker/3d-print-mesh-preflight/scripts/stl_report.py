#!/usr/bin/env python3
"""Preflight an STL mesh for FDM printing.

Usage:
    python stl_report.py MODEL.stl [--render OUTDIR] [--target-height MM]

Measures triangle count, bbox (mm and inches), triangle density, open edges,
non-manifold edges, shell count, volume, surface area, overhang area and a
guessed up-axis. STL is unitless; the report assumes mm and says so.

Needs numpy; Pillow only for --render. No mesh library required.
"""
from __future__ import annotations

import argparse
import os

import numpy as np

HEADER = 84
TRI_BYTES = 50
STL_DTYPE = np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")])


# ---------------------------------------------------------------- loading ---
def load_stl(path):
    size = os.path.getsize(path)
    with open(path, "rb") as fh:
        head = fh.read(HEADER)
    if len(head) < HEADER:
        raise SystemExit(f"{path}: too short to be an STL")
    declared = int(np.frombuffer(head[80:84], dtype="<u4")[0])
    label = head[:80].decode("latin-1", "replace").strip()
    if declared and size == HEADER + TRI_BYTES * declared:
        raw = np.fromfile(path, dtype=np.uint8)
        data = raw[HEADER:].view(STL_DTYPE)
        return data["v"].reshape(-1, 3, 3).astype(np.float64), "binary", declared, label
    return _load_ascii(path), "ascii", None, label


def _load_ascii(path):
    verts = []
    with open(path, "r", errors="replace") as fh:
        for line in fh:
            p = line.split()
            if len(p) == 4 and p[0].lower() == "vertex":
                verts.append((float(p[1]), float(p[2]), float(p[3])))
    arr = np.asarray(verts, dtype=np.float64)
    if not len(arr):
        raise SystemExit(f"{path}: no vertices found (not an STL?)")
    arr = arr[: len(arr) - len(arr) % 3]
    return arr.reshape(-1, 3, 3)


# --------------------------------------------------------------- topology ---
def weld(V):
    """Vertices repeat per facet in STL; weld by rounding or every facet looks open."""
    _, inv = np.unique(np.round(V.reshape(-1, 3), 5), axis=0, return_inverse=True)
    idx = inv.reshape(-1, 3).astype(np.int64)
    return idx, int(idx.max()) + 1


def edge_stats(idx, nv):
    e = np.concatenate([idx[:, [0, 1]], idx[:, [1, 2]], idx[:, [2, 0]]])
    e.sort(axis=1)
    _, counts = np.unique(e[:, 0] * nv + e[:, 1], return_counts=True)
    return int((counts == 1).sum()), int((counts > 2).sum()), e


def shell_count(idx, edges, nv):
    try:
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components

        m = coo_matrix((np.ones(len(idx)), (idx[:, 0], idx[:, 1])), shape=(nv, nv))
        n, _ = connected_components(m, directed=False)
        return int(n)
    except Exception:
        parent = np.arange(nv)

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for a, b in edges:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb
        return int(len(np.unique([find(i) for i in range(nv)])))


# -------------------------------------------------------------- geometry -----
def up_axis(V, nrm, area):
    """Axis with the largest flat downward-facing plane at its minimum = the base."""
    best_ax, best_area, per_axis = 0, -1.0, []
    for ax in range(3):
        lo = V[:, :, ax].min(axis=1)
        m = (lo < lo.min() + 0.05) & (nrm[:, ax] < -0.99)
        a = float(area[m].sum())
        per_axis.append(a)
        if a > best_area:
            best_ax, best_area = ax, a
    return best_ax, best_area, per_axis


def render(V, outdir, max_tris):
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        print("render: Pillow not installed, skipped")
        return
    os.makedirs(outdir, exist_ok=True)
    rng = np.random.default_rng(0)
    sel = rng.choice(len(V), size=min(max_tris, len(V)), replace=False)
    T = V[sel]
    cr = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    da = np.linalg.norm(cr, axis=1)
    keep = da > 0
    T, cr, da = T[keep], cr[keep], da[keep]
    nrm = cr / da[:, None]
    light = np.array([0.4, 0.6, 0.7])
    light = light / np.linalg.norm(light)
    shade = np.clip(nrm @ light, 0.05, 1.0)
    W = 520
    views = ((0, 2, 1, "x"), (0, 1, 2, "y"), (2, 1, 0, "z"))
    for u, v, w, name in views:
        uu, vv = T[:, :, u], T[:, :, v]
        umin, vmin = uu.min(), vv.min()
        s = min((W - 40) / max(np.ptp(uu), 1e-9), (W - 40) / max(np.ptp(vv), 1e-9))
        img = Image.new("L", (W, W), 0)
        d = ImageDraw.Draw(img)
        for i in np.argsort(T[:, :, w].mean(axis=1)):
            tri = T[i]
            d.polygon(
                [((tri[k][u] - umin) * s + 20, W - 20 - (tri[k][v] - vmin) * s) for k in range(3)],
                fill=int(40 + 200 * shade[i]),
            )
        out = os.path.join(outdir, f"view_{name}.png")
        img.save(out)
        print(f"render: {out}")


# ----------------------------------------------------------------- report ---
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model")
    ap.add_argument("--render", metavar="OUTDIR")
    ap.add_argument("--target-height", type=float, default=None, help="mm; prints scale factor")
    ap.add_argument("--max-render-tris", type=int, default=150000)
    a = ap.parse_args()

    V, fmt, declared, label = load_stl(a.model)
    size_mb = os.path.getsize(a.model) / 1048576
    A, B, C = V[:, 0], V[:, 1], V[:, 2]
    cr = np.cross(B - A, C - A)
    da = np.linalg.norm(cr, axis=1)
    area = 0.5 * da
    nrm = cr / np.where(da[:, None] == 0, 1.0, da[:, None])
    volume = float(np.einsum("ij,ij->i", A, np.cross(B, C)).sum() / 6.0)
    dims = np.ptp(V.reshape(-1, 3), axis=0)

    idx, nv = weld(V)
    open_edges, nonmanifold, edges = edge_stats(idx, nv)
    shells = shell_count(idx, edges, nv)

    up, base_area, per_axis = up_axis(V, nrm, area)
    ax_name = "XYZ"[up]
    oh = nrm[:, up] < -0.7071
    oh_area = float(area[oh].sum())
    above = oh & (V[:, :, up].min(axis=1) > 0.5)

    print(f"file            {a.model}")
    print(f"format          {fmt} STL, {size_mb:.1f} MB, {len(V):,} triangles"
          + (f" (header declares {declared:,})" if declared else ""))
    if label:
        print(f"header          {label[:60]}")
    print(f"degenerate      {int((area <= 0).sum())} zero-area triangles")
    print(f"bbox mm         {dims[0]:.2f} x {dims[1]:.2f} x {dims[2]:.2f}")
    print(f"bbox inch       {dims[0]/25.4:.3f} x {dims[1]/25.4:.3f} x {dims[2]/25.4:.3f}")
    for i, d in enumerate(dims):
        k = d / 25.4
        if abs(k - round(k)) < 0.01 and round(k) >= 1:
            print(f"SCALE WARN      {'XYZ'[i]} is {d:.2f} mm = {round(k)} inch exactly "
                  f"-> likely inch-unit export, intended size {d*25.4:.1f} mm")
    print(f"surface area    {area.sum():.1f} mm^2 ({area.sum()/100:.2f} cm^2)")
    print(f"density         {len(V)/max(area.sum(),1e-9):.1f} triangles per mm^2"
          + ("  [over-tessellated: decimate]" if len(V)/max(area.sum(), 1e-9) > 200 else ""))
    print(f"volume          {volume:.1f} mm^3 ({volume/1000:.2f} cm^3)")
    print(f"open edges      {open_edges}" + ("  [holes: repair before printing]" if open_edges else "  [watertight]"))
    print(f"non-manifold    {nonmanifold} edges used by >2 faces")
    print(f"shells          {shells}" + ("  [floating parts]" if shells > 1 else "  [single shell]"))
    print(f"base plane      {'XYZ'[up]} axis, {base_area:.2f} mm^2 flat downward face at its min"
          f" (x {per_axis[0]:.1f} / y {per_axis[1]:.1f} / z {per_axis[2]:.1f})")
    print(f"up-axis guess   {ax_name}-up -> "
          + ("already Z-up for a slicer" if up == 2 else f"rotate -90 deg about {'XY'[up == 2]} so {ax_name} becomes Z"))
    print(f"overhang        {oh_area:.1f} mm^2 >45 deg ({100*oh_area/max(area.sum(),1e-9):.1f}% of surface), "
          f"{float(area[above].sum()):.1f} mm^2 of it above the bed")
    if a.target_height:
        cur = dims[up]
        f = a.target_height / cur
        print(f"scale for {a.target_height} mm tall: x{f:.3f} -> "
              f"{dims[0]*f:.1f} x {dims[1]*f:.1f} x {dims[2]*f:.1f} mm footprint")
    if a.render:
        render(V, a.render, a.max_render_tris)


if __name__ == "__main__":
    main()
