"""Prepare a downloaded STL for FDM printing: upright, scaled to a target height, decimated.

Requires: numpy, trimesh, fast-simplification, pillow
    uv venv .venv && uv pip install --python .venv/Scripts/python.exe trimesh fast-simplification numpy pillow

Usage:
    python prep_for_print.py --src in.stl --out-dir <dir> --name <base> [--height 200] [--faces 500000]

Writes <out-dir>/<base>_<height>mm.stl and a JSON report on stdout.
"""
import argparse, json, os
import numpy as np
import trimesh
import fast_simplification


def flat_base_scores(V, F):
    """Per-axis area of flat, downward-facing faces sitting on the axis minimum.
    The winning axis is the one a slicer should treat as up."""
    tris = V[F]
    cr = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    area = 0.5 * np.linalg.norm(cr, axis=1)
    n = cr / (2 * area[:, None] + 1e-18)
    scores = {}
    for ax, name in [(0, 'x'), (1, 'y'), (2, 'z')]:
        lo = tris[:, :, ax].min(axis=1)
        at_min = lo < 0.05 * max(np.ptp(V[:, ax]), 1e-9) + 1e-9
        scores[name] = float(area[at_min & (n[:, ax] < -0.99)].sum())
    return scores, area


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True)
    ap.add_argument('--out-dir', required=True)
    ap.add_argument('--name', required=True)
    ap.add_argument('--height', type=float, default=200.0)
    ap.add_argument('--faces', type=int, default=500000)
    a = ap.parse_args()

    rep = {}
    m = trimesh.load(a.src, force='mesh', process=False)
    V = np.asarray(m.vertices, dtype=np.float64)
    F = np.asarray(m.faces, dtype=np.int64)
    rep['source'] = {'file': a.src, 'bytes': os.path.getsize(a.src),
                     'vertices': int(len(V)), 'faces': int(len(F)),
                     'bbox': np.ptp(V, axis=0).round(3).tolist()}

    scores, area = flat_base_scores(V, F)
    rep['flat_downward_area_at_min'] = {k: round(v, 2) for k, v in scores.items()}
    rep['surface_area'] = round(float(area.sum()), 1)
    rep['density_tris_per_area'] = round(len(F) / float(area.sum()), 1)

    axis = max(scores, key=scores.get)
    rep['up_axis_detected'] = axis
    if axis == 'y':
        # +90 about X maps y -> z, putting the base plane at y=min on the bed (z=min).
        # -90 sends y=min to the top and prints the model upside down.
        m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(90), [1, 0, 0]))
        rep['rotation'] = '+90 deg about X (Y-up -> Z-up)'
    elif axis == 'x':
        m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(-90), [0, 1, 0]))
        rep['rotation'] = '-90 deg about Y (X-up -> Z-up)'
    else:
        rep['rotation'] = 'none'

    V = np.asarray(m.vertices, dtype=np.float64)
    rep['scale_factor'] = round(a.height / float(np.ptp(V[:, 2])), 4)
    m.apply_scale(rep['scale_factor'])

    # weld first: STL loads as unwelded soup and quadric simplification on soup
    # collapses triangles independently (loses height, opens the shell)
    m.merge_vertices()
    Vw = np.asarray(m.vertices, dtype=np.float64)
    Fw = np.asarray(m.faces, dtype=np.int64)
    rep['welded'] = {'vertices': int(len(Vw)), 'faces': int(len(Fw))}
    before = len(Fw)
    Vs, Fs = fast_simplification.simplify(Vw.astype(np.float32), Fw.astype(np.int32),
                                         target_count=a.faces, agg=7)
    rep['decimation'] = {'faces_before': before, 'faces_after': int(len(Fs)),
                         'reduction_pct': round(100 * (1 - len(Fs) / before), 1)}

    out = trimesh.Trimesh(vertices=Vs.astype(np.float64), faces=Fs.astype(np.int64), process=True)
    out.remove_unreferenced_vertices()
    V, F = np.asarray(out.vertices), np.asarray(out.faces)
    mn, mx = V.min(axis=0), V.max(axis=0)
    out.apply_translation([-(mn[0] + mx[0]) / 2, -(mn[1] + mx[1]) / 2, -mn[2]])

    _, area2 = flat_base_scores(np.asarray(out.vertices), F)
    rep['result'] = {
        'faces': int(len(F)), 'vertices': int(len(out.vertices)),
        'bbox_LWH': np.ptp(np.asarray(out.vertices), axis=0).round(2).tolist(),
        'trimesh_reports_watertight': bool(out.is_watertight),
        'volume': round(float(abs(out.volume)), 2),
        'surface_area': round(float(area2.sum()), 1),
        'density_tris_per_area': round(len(F) / float(area2.sum()), 1),
    }

    os.makedirs(a.out_dir, exist_ok=True)
    stl = os.path.join(a.out_dir, f"{a.name}_{int(a.height)}mm.stl")
    out.export(stl)
    rep['output_stl'] = {'path': stl, 'bytes': os.path.getsize(stl)}
    print(json.dumps(rep, indent=1))


if __name__ == '__main__':
    main()
