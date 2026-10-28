#!/usr/bin/env python3
"""Analyze an STL/3MF/OBJ mesh for FlashForge AD5X print-setting decisions.

Usage: python analyze_mesh.py <path-to-mesh>
Prints a single JSON object to stdout.

Tries trimesh+numpy first (accurate overhang/volume analysis). Falls back to
a dependency-free binary-STL header parser (bounding box + triangle count
only) if trimesh is unavailable or the format isn't supported.
"""
import sys
import json
import struct
import os

AD5X_BUILD_VOLUME_MM = (220.0, 220.0, 220.0)


def analyze_with_trimesh(path):
    import trimesh
    import numpy as np

    mesh = trimesh.load(path, force='mesh')
    if isinstance(mesh, trimesh.Scene):
        # multi-object file (e.g. multi-color 3MF): merge for bbox, count bodies separately
        geoms = list(mesh.geometry.values())
        is_multibody = len(geoms)
        mesh = trimesh.util.concatenate(geoms) if geoms else mesh.dump(concatenate=True)
    else:
        is_multibody = len(mesh.split(only_watertight=False))

    bbox = mesh.bounding_box.extents  # [x,y,z] mm (assumes STL units = mm, common convention)
    volume_mm3 = abs(mesh.volume) if mesh.is_volume else None
    surface_area_mm2 = mesh.area

    normals = mesh.face_normals
    # angle from +Z (up). 0 = flat ceiling-up, 90 = vertical wall, >90 = overhang underside
    z = normals[:, 2]
    # facets pointing downward with z < 0 are candidate overhangs; angle from horizontal plane
    import numpy as np
    angle_from_up = np.degrees(np.arccos(np.clip(z, -1, 1)))  # 0=up,180=down
    # "overhang" = downward-facing surface whose angle from vertical exceeds threshold
    # convert to "degrees from horizontal, downward-facing only"
    downward = z < -0.01
    overhang_angle_from_horizontal = 90 - np.degrees(np.arccos(np.clip(np.abs(z[downward]), 0, 1))) if downward.any() else np.array([])
    total_faces = len(normals)
    overhang_pct_30 = float(100.0 * np.sum(overhang_angle_from_horizontal > 0) / total_faces) if total_faces else 0.0
    # simpler, robust definition: facet overhangs the AD5X slicer would flag at threshold T
    # (normal within T degrees of straight-down counts as needing support)
    def overhang_pct(threshold_deg):
        if not downward.any():
            return 0.0
        down_z = z[downward]
        ang_from_down = np.degrees(np.arccos(np.clip(-down_z, -1, 1)))  # 0 = straight down
        flagged = np.sum(ang_from_down < (90 - threshold_deg))
        return float(100.0 * flagged / total_faces)

    volume_cm3 = (volume_mm3 / 1000.0) if volume_mm3 else None
    surface_area_cm2 = surface_area_mm2 / 100.0
    thin_wall_flag = False
    if volume_cm3 and volume_cm3 > 0:
        # low volume relative to surface area => thin shell (e.g. vase)
        ratio = volume_cm3 / surface_area_cm2
        thin_wall_flag = ratio < 0.15

    result = {
        "file": os.path.basename(path),
        "bbox_mm": [round(float(v), 2) for v in bbox],
        "max_dim_mm": round(float(max(bbox)), 2),
        "exceeds_build_volume": any(bbox[i] > AD5X_BUILD_VOLUME_MM[i] for i in range(3)),
        "volume_cm3": round(volume_cm3, 2) if volume_cm3 else None,
        "surface_area_cm2": round(surface_area_cm2, 2),
        "triangle_count": int(total_faces),
        "overhang_pct_30": round(overhang_pct(30), 1),
        "overhang_pct_45": round(overhang_pct(45), 1),
        "thin_wall_flag": thin_wall_flag,
        "is_multibody": int(is_multibody),
        "method": "trimesh",
    }
    return result


def analyze_binary_stl_fallback(path):
    """Dependency-free binary STL parser: bbox + triangle count only."""
    with open(path, 'rb') as f:
        header = f.read(80)
        if header[:5] == b'solid':
            raise ValueError("ASCII STL detected; install trimesh for full analysis (pip install trimesh numpy)")
        count_bytes = f.read(4)
        if len(count_bytes) < 4:
            raise ValueError("File too short to be a valid binary STL")
        (tri_count,) = struct.unpack('<I', count_bytes)
        xs, ys, zs = [], [], []
        for _ in range(tri_count):
            data = f.read(50)
            if len(data) < 50:
                break
            vals = struct.unpack('<12fH', data)
            # vals[0:3] = normal, vals[3:12] = 3 vertices (x,y,z each)
            for i in range(3):
                vx, vy, vz = vals[3 + i*3: 6 + i*3]
                xs.append(vx); ys.append(vy); zs.append(vz)
        if not xs:
            raise ValueError("No triangle data read")
        bbox = [max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)]
        return {
            "file": os.path.basename(path),
            "bbox_mm": [round(v, 2) for v in bbox],
            "max_dim_mm": round(max(bbox), 2),
            "exceeds_build_volume": any(bbox[i] > AD5X_BUILD_VOLUME_MM[i] for i in range(3)),
            "volume_cm3": None,
            "surface_area_cm2": None,
            "triangle_count": tri_count,
            "overhang_pct_30": None,
            "overhang_pct_45": None,
            "thin_wall_flag": None,
            "is_multibody": None,
            "method": "binary_stl_header_fallback",
            "note": "trimesh not available; overhang/volume/thin-wall analysis skipped. Install trimesh+numpy for full analysis.",
        }


def main():
    if len(sys.argv) < 2:
        print(json.dumps({"error": "usage: analyze_mesh.py <path-to-mesh>"}))
        sys.exit(1)
    path = sys.argv[1]
    if not os.path.isfile(path):
        print(json.dumps({"error": f"file not found: {path}"}))
        sys.exit(1)

    try:
        result = analyze_with_trimesh(path)
    except ImportError:
        try:
            result = analyze_binary_stl_fallback(path)
        except Exception as e2:
            print(json.dumps({"error": f"trimesh unavailable and fallback failed: {e2}"}))
            sys.exit(1)
    except Exception as e:
        try:
            result = analyze_binary_stl_fallback(path)
            result["note"] = f"trimesh analysis failed ({e}); used fallback."
        except Exception as e2:
            print(json.dumps({"error": f"trimesh failed ({e}) and fallback failed ({e2})"}))
            sys.exit(1)

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
