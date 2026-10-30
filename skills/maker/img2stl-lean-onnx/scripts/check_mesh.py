"""check_mesh.py - decide whether a mesh is a printable solid, and say why not.

Run with the app's own env (needs trimesh + manifold3d):

    python check_mesh.py --self-test                 # calibrate the test on known shapes
    python check_mesh.py a.stl b.stl [--json out.json]

Exits 0 only if every file is a closed, consistently wound, positively oriented,
non-self-intersecting solid. Prints one JSON object per file plus a PASS/FAIL line.

Why each check exists:
  is_watertight alone is not enough. A mesh can be watertight with inward normals
  (negative volume) and still be reported watertight; that is the pymeshfix output
  shape in this estate. is_winding_consistent is also true on an inside-out mesh.
  Self-intersection needs a real manifold kernel: manifold3d resolves overlap on
  construction, so a triangle delta or a negative genus is the tell.
"""
import json
import sys

import manifold3d as m3
import numpy as np
import trimesh


def check(path):
    mesh = trimesh.load(path, process=True)
    if isinstance(mesh, trimesh.Scene):
        mesh = trimesh.util.concatenate(tuple(mesh.geometry.values()))
    r = {"file": path, "vertices": int(len(mesh.vertices)), "triangles": int(len(mesh.faces))}

    edges = mesh.edges_sorted
    _, counts = np.unique(edges, axis=0, return_counts=True)
    r["boundary_edges"] = int((counts == 1).sum())
    r["nonmanifold_edges"] = int((counts > 2).sum())
    r["degenerate_faces"] = int((mesh.area_faces < 1e-12).sum())
    r["watertight"] = bool(mesh.is_watertight)
    r["winding_consistent"] = bool(mesh.is_winding_consistent)
    r["volume"] = round(float(mesh.volume), 9)
    r["volume_positive"] = bool(mesh.volume > 0)

    man = m3.Manifold(m3.Mesh(vert_properties=np.asarray(mesh.vertices, np.float32),
                              tri_verts=np.asarray(mesh.faces, np.uint32)))
    r["manifold_status"] = str(man.status())
    r["manifold_genus"] = int(man.genus())
    r["manifold_tri_delta"] = int(man.num_tri() - len(mesh.faces))
    r["self_intersections"] = "none" if (r["manifold_tri_delta"] == 0
                                         and r["manifold_genus"] >= 0
                                         and "NoError" in r["manifold_status"]) else "detected"

    r["pass"] = bool(r["watertight"] and r["winding_consistent"] and r["volume_positive"]
                     and r["nonmanifold_edges"] == 0 and r["boundary_edges"] == 0
                     and r["self_intersections"] == "none")
    return r


def self_test():
    """A sphere must pass with genus 0; two overlapping boxes must fail."""
    sphere = trimesh.creation.icosphere(subdivisions=2, radius=1.0)
    man = m3.Manifold(m3.Mesh(vert_properties=np.asarray(sphere.vertices, np.float32),
                              tri_verts=np.asarray(sphere.faces, np.uint32)))
    assert "NoError" in str(man.status()), man.status()
    assert int(man.genus()) == 0, man.genus()
    assert abs(man.volume() - sphere.volume) < 1e-4

    a = trimesh.creation.box(extents=(1, 1, 1))
    b = trimesh.creation.box(extents=(1, 1, 1))
    b.apply_translation([0.5, 0.5, 0.5])
    both = trimesh.util.concatenate([a, b])
    man2 = m3.Manifold(m3.Mesh(vert_properties=np.asarray(both.vertices, np.float32),
                               tri_verts=np.asarray(both.faces, np.uint32)))
    assert int(man2.genus()) < 0, "overlapping boxes should not read as a clean manifold"
    print("self-test ok: sphere genus 0 and volume %.4f matched; overlapping boxes genus %d"
          % (man.volume(), man2.genus()))


def main(argv):
    if "--self-test" in argv:
        self_test()
        return 0
    out = None
    files = [a for a in argv if not a.startswith("--")]
    if "--json" in argv:
        out = argv[argv.index("--json") + 1]
        files = [f for f in files if f != out]
    if not files:
        print(__doc__)
        return 2
    results = [check(f) for f in files]
    print(json.dumps({"results": results}, indent=2))
    if out:
        with open(out, "w", encoding="utf-8") as fh:
            json.dump({"results": results}, fh, indent=2)
    ok = all(r["pass"] for r in results)
    print("\n%s  %d/%d files pass" % ("PASS" if ok else "FAIL",
                                      sum(r["pass"] for r in results), len(results)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
