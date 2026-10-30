"""Repair a mesh to a watertight solid, then verify it the way a slicer needs.

Usage:
  python mesh_repair.py <in.stl|obj|ply> [out.stl]   repair a real file, print the report
  python mesh_repair.py                              self-check on a deliberately broken mesh

Needs trimesh + pymeshfix in a throwaway venv (never the harness venv):
  uv venv --python 3.13 <dir> && uv pip install --python <dir>/Scripts/python.exe trimesh pymeshfix

Why this file exists: pymeshfix's API changed under trimesh 5.x and the old call shape fails on
all three points (see repair()). This is the verified sequence, plus the asserts that make a
silent repair failure visible.
"""
import sys

import trimesh
from pymeshfix import MeshFix


def stats(mesh):
    return {
        "tris": len(mesh.faces),
        "watertight": bool(mesh.is_watertight),
        "volume": float(mesh.volume),
        "components": len(mesh.split(only_watertight=False)),
    }


def repair(mesh):
    """Return (repaired_mesh, report). Verified against pymeshfix 0.18.1 + trimesh 5.2.

    Three traps in the old API, all fatal here:
      * MeshFix.repair() takes no verbose= kwarg.
      * MeshFix.return_mesh() does not exist.
      * MeshFix.mesh returns a pyvista polydata, which drags pyvista in as a dependency.
    The arrays .points / .faces are the dependency-free route.
    """
    before = stats(mesh)
    mf = MeshFix(mesh.vertices, mesh.faces)
    mf.repair()
    fixed = trimesh.Trimesh(mf.points, mf.faces, process=True)
    fixed.merge_vertices()
    after = stats(fixed)
    report = {
        "before": before,
        "after": after,
        "volume_delta_pct": (
            100.0 * (after["volume"] - before["volume"]) / before["volume"]
            if before["volume"] else None
        ),
        # pymeshfix bridges detached shells into the body: a floating part that would print
        # separately is gone after repair. Report it before repairing anything.
        "parts_merged": before["components"] > after["components"],
    }
    return fixed, report


def run(path_in, path_out):
    mesh = trimesh.load(path_in, force="mesh", process=True)
    fixed, rep = repair(mesh)
    fixed.export(path_out)
    back = trimesh.load(path_out, force="mesh")
    rep["stl_roundtrip_watertight"] = bool(back.is_watertight)
    rep["out"] = path_out
    print(f"{path_in}")
    for tag in ("before", "after"):
        s = rep[tag]
        print(f"  {tag:6s} tris={s['tris']:7d} watertight={s['watertight']!s:5s} "
              f"vol={s['volume']:10.3f} components={s['components']}")
    if rep["volume_delta_pct"] is not None:
        print(f"  volume delta {rep['volume_delta_pct']:+.2f}%")
    if rep["parts_merged"]:
        print("  WARNING: repair merged separate shells - a floating part is now bridged "
              "into the body; re-check components against the pre-repair count")
    print(f"  roundtrip watertight={rep['stl_roundtrip_watertight']}  -> {path_out}")
    return rep


def demo():
    import numpy as np

    # one sphere with 40 punched holes + one detached box, so both failure modes are present
    m = trimesh.creation.icosphere(subdivisions=3, radius=10.0)
    keep = np.ones(len(m.faces), bool)
    keep[np.arange(0, len(m.faces), max(1, len(m.faces) // 40))[:40]] = False
    broken = trimesh.Trimesh(m.vertices, m.faces[keep], process=False)
    shell = trimesh.creation.box(extents=[2, 2, 2])
    shell.apply_translation([30, 0, 0])
    bad = trimesh.util.concatenate([broken, shell])

    s0 = stats(bad)
    print(f"broken    tris={s0['tris']:6d} watertight={s0['watertight']!s} "
          f"vol={s0['volume']:.3f} components={s0['components']}")
    assert not s0["watertight"], "test mesh should be non-watertight"

    fixed, rep = repair(bad)
    s1 = rep["after"]
    print(f"pymeshfix tris={s1['tris']:6d} watertight={s1['watertight']!s} "
          f"vol={s1['volume']:.3f} components={s1['components']}")

    assert s1["watertight"], "repair did not produce a watertight mesh"
    assert s1["volume"] > 0, f"volume not positive: {s1['volume']}"
    assert abs(rep["volume_delta_pct"]) < 10, f"volume moved too far: {rep['volume_delta_pct']:+.2f}%"
    assert rep["parts_merged"], "expected the detached shell to be bridged (that is the warning)"
    print(f"\nPASS  holes closed, vol {s0['volume']:.2f} -> {s1['volume']:.2f} mm3 "
          f"({rep['volume_delta_pct']:+.2f}%), {s0['components']} shells -> {s1['components']}")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        demo()
    else:
        run(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else sys.argv[1].rsplit(".", 1)[0] + "_repaired.stl")
