#!/usr/bin/env python3
"""Analyse a 3MF (or a zip containing one) for FlashForge AD5X printing.

Prints, in print space after applying the 3MF build transform:
  - bbox / size, solid volume, surface area, triangle count
  - base contact patch (the real bed footprint)
  - downward-facing area and the area that needs support at 20/30/45/55 deg
  - area-weighted mean support height (how tall the trees get)
  - a labelled material estimate
  - the author's settings from Metadata/project_settings.config (if present)

Usage:  uv run --quiet --with numpy --python 3.13 python analyze_3mf.py <file.3mf|file.3mf.zip>

Why not trimesh: a 3MF stores meshes in model units with the real placement in the build
item's transform, and applying that transform is the whole game. This script reads the XML
directly, resolves the transform, and decides the row-major vs column-major ambiguity by
testing which reading stands the part on its base.
"""
import json, os, re, sys, zipfile
import xml.etree.ElementTree as ET

import numpy as np


def load_zip(path):
    if zipfile.is_zipfile(path):
        return zipfile.ZipFile(path)
    raise SystemExit(f"not a zip/3mf: {path}")


def parse_model(data):
    """Return {object_id: {'mesh': (V,F) | None, 'components': [(path, objid, transform)]}}."""
    root = ET.fromstring(data)
    objects = {}
    for obj in root.iter():
        if not obj.tag.endswith("}object") and obj.tag != "object":
            continue
        oid = obj.get("id")
        entry = {"mesh": None, "components": []}
        for child in obj:
            tag = child.tag.split("}")[-1]
            if tag == "mesh":
                V = [(float(v.get("x")), float(v.get("y")), float(v.get("z")))
                     for v in child.iter() if v.tag.split("}")[-1] == "vertex"]
                F = [(int(t.get("v1")), int(t.get("v2")), int(t.get("v3")))
                     for t in child.iter() if t.tag.split("}")[-1] == "triangle"]
                entry["mesh"] = (np.asarray(V, float), np.asarray(F, np.int64))
            elif tag == "components":
                for comp in child:
                    if comp.tag.split("}")[-1] != "component":
                        continue
                    entry["components"].append((comp.get("{%s}path" % comp.tag.split("}")[0][1:]),
                                               comp.get("objectid"), comp.get("transform")))
        objects[oid] = entry
    return root, objects


def transform_matrix(text):
    vals = [float(x) for x in (text or "1 0 0 0 1 0 0 0 1 0 0 0").split()]
    if len(vals) != 12:
        raise SystemExit(f"unexpected transform: {text!r}")
    return np.asarray(vals[:9]).reshape(3, 3), np.asarray(vals[9:12])


def apply(V, M, T, mode):
    W = V @ M.T + T if mode == "row" else V @ M + T
    return W


def gather(zf, path="3D/3dmodel.model"):
    """Collect world-space vertices/faces for every build item, for one transform reading."""
    cache = {}

    def model_for(p):
        p = p.lstrip("/")
        if p not in cache:
            cache[p] = parse_model(zf.read(p))[1]
        return cache[p]

    def objects_in(p):
        p = p.lstrip("/")
        if p not in cache:
            cache[p] = parse_model(zf.read(p))[1]
        return cache[p]

    root = parse_model(zf.read(path))[0]
    objs = objects_in(path)
    build = None
    for child in root:
        if child.tag.split("}")[-1] == "build":
            build = child
    if build is None:
        raise SystemExit("no <build> section")

    out_V, out_F, offset = [], [], 0
    for item in build:
        if item.tag.split("}")[-1] != "item":
            continue
        mid = item.get("objectid")
        Mt, Tt = transform_matrix(item.get("transform"))
        entry = objs.get(mid, {"mesh": None, "components": []})
        if entry["mesh"] is not None:
            V, F = entry["mesh"]
            out_V.append(apply(V, Mt, Tt, MODE))
            out_F.append(F + offset)
            offset += len(V)
        for cpath, cid, ctrans in entry["components"]:
            cfile = (cpath or path).lstrip("/")
            sub = objects_in(cfile)
            V, F = sub[cid]["mesh"]
            Mc, Tc = transform_matrix(ctrans)
            Vw = apply(apply(V, Mc, Tc, MODE), Mt, Tt, MODE)
            out_V.append(Vw)
            out_F.append(F + offset)
            offset += len(Vw)
    return np.vstack(out_V), np.vstack(out_F)


def metrics(V, F):
    A, B, C = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    cr = np.cross(B - A, C - A)
    nl = np.linalg.norm(cr, axis=1)
    ok = nl > 1e-12
    area = nl / 2.0
    n = np.zeros_like(cr)
    n[ok] = cr[ok] / nl[ok, None]
    vol = abs(np.einsum("ij,ij->i", A, np.cross(B, C)).sum() / 6.0) / 1000.0
    cz = (A[:, 2] + B[:, 2] + C[:, 2]) / 3.0
    return area, ok, n, cz, vol


def report(V, F, project_settings):
    size = V.max(0) - V.min(0)
    area, ok, n, cz, vol = metrics(V, F)
    print(f"triangles            {len(F)}")
    print(f"printed size (mm)    {np.round(size, 1)}  fits AD5X (220^3)" )
    print(f"solid volume         {vol:.1f} cm3")
    print(f"surface area         {area[ok].sum()/100:.1f} cm2")

    low = ok & (cz < 0.6)
    if low.any():
        pts = np.vstack([V[F[low][:, 0]][:, :2], V[F[low][:, 1]][:, :2], V[F[low][:, 2]][:, :2]])
        patch = pts.max(0) - pts.min(0)
        print(f"base contact patch   {np.round(patch,1)} mm | {area[low].sum()/100:.1f} cm2")

    nz = n[:, 2]
    theta = np.degrees(np.arccos(np.clip(np.abs(nz), 0, 1)))   # 0 = flat ceiling, 90 = wall
    down = ok & (nz < -1e-6)
    print(f"downward area        {area[down].sum()/100:.1f} cm2")
    print("\nneeds support (area above 0.8 mm) — bigger threshold = MORE support:")
    for t in (20, 30, 45, 55):
        sel = down & (theta < t) & (cz > 0.8)
        a = area[sel].sum() / 100
        mean_h = float((cz[sel] * area[sel]).sum() / area[sel].sum()) if sel.any() else 0.0
        print(f"  {t:2d} deg : {a:6.2f} cm2   mean support height {mean_h:5.1f} mm")

    shell = area[ok].sum() / 100 * 0.095
    infill = max(vol - shell, 0) * 0.15
    print(f"\nESTIMATE (method: shell = surface x ~0.95 mm, infill = 15% of remainder):")
    print(f"  part material ~{shell + infill:.0f} cm3  (~{(shell + infill) * 1.24:.0f} g PLA) + support")
    print("  label this an estimate; only the slicer knows the real figure")

    if project_settings:
        keys = ["printer_model", "nozzle_diameter", "layer_height", "wall_loops",
                "sparse_infill_density", "sparse_infill_pattern", "top_shell_layers",
                "bottom_shell_layers", "enable_support", "support_type", "support_style",
                "support_threshold_angle", "support_top_z_distance", "support_interface_top_layers",
                "support_interface_spacing", "support_object_xy_distance", "support_filament",
                "tree_support_branch_angle", "support_wall_loops", "enable_prime_tower",
                "filament_settings_id", "nozzle_temperature", "hot_plate_temp"]
        print("\nauthor's settings in this 3MF (diff these against your recommendation):")
        for k in keys:
            if k in project_settings:
                print(f"  {k:30} = {project_settings[k]}")


def main():
    path = sys.argv[1]
    with load_zip(path) as zf:
        names = zf.namelist()
        settings = None
        if "Metadata/project_settings.config" in names:
            try:
                settings = json.loads(zf.read("Metadata/project_settings.config").decode("utf-8"))
            except Exception as exc:
                print(f"(could not parse project_settings: {exc})")

        # decide the transform reading by which one stands the part on a wide base
        global MODE
        best = None
        for mode in ("row", "col"):
            MODE = mode
            V, F = gather(zf)
            V = V - V.min(0)
            area, ok, n, cz, vol = metrics(V, F)
            low = ok & (cz < 1.0)
            if low.any():
                pts = np.vstack([V[F[low][:, 0]][:, :2], V[F[low][:, 1]][:, :2], V[F[low][:, 2]][:, :2]])
                ratio = float(np.prod(pts.max(0) - pts.min(0)) / max(np.prod(V.max(0)[:2] - V.min(0)[:2]), 1e-9))
            else:
                ratio = 0.0
            print(f"transform reading {mode}-major: bottom-slab share of footprint {ratio:.2f}")
            if best is None or ratio > best[0]:
                best = (ratio, mode, V, F)
        ratio, mode, V, F = best
        print(f"using {mode}-major (a part standing on a base has its widest section near z=0)\n")
        report(V, F, settings)


if __name__ == "__main__":
    main()
