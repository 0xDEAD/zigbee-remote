#!/usr/bin/env python3
"""Build self-contained WebGL 3D exploded CAD viewer for the Compact Stacked variant.

Exports all 16 individual mechanical/electronic bodies from variants/compact/cad/*.scad
using OpenSCAD, quantizes vertices to 0.02 mm int16 + uint16 triangle indices,
and injects the base64 payload into variants/compact/scripts/viewer_template.html
-> docs/3d_viewer_compact.html.
"""
from __future__ import annotations

import argparse
import base64
import gzip
import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import trimesh

VARIANT_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = VARIANT_ROOT.parent.parent
CAD_DIR = VARIANT_ROOT / "cad"
TEMPLATE_PATH = VARIANT_ROOT / "scripts" / "viewer_template.html"
DEFAULT_OUT = REPO_ROOT / "docs" / "3d_viewer_compact.html"
PLACEHOLDER = "/*__VIEWER_PAYLOAD__*/null"
QUANT_SCALE = 50.0

# Exact 16 individual OpenSCAD component expressions matching variants/compact/cad/assembly_sim.scad
PARTS: list[tuple[str, str]] = [
    ("wall_dock", "translate([0, 0, -(DOCK_BASE_T + 0.15)]) wall_dock();"),
    ("bottom", "enclosure_bottom_assembly();"),
    ("magnets", "sim_magnets();"),
    ("lipo", "sim_lipo();"),
    ("xiao", "sim_xiao();"),
    ("lipo_shield", "lipo_shield_assembly();"),
    (
        "pair_sw",
        "translate([PAIR_X - PAIR_L / 2, PAIR_Y - PAIR_W / 2, PCB_Z_BOT - PAIR_H]) "
        "cube([PAIR_L, PAIR_W, PAIR_H - 0.02]);",
    ),
    ("pcb", "sim_pcb();"),
    ("switches", "sim_all_switches(0.0);"),
    (
        "led_rgb",
        "translate([LED_X - LED_XY / 2, LED_Y - LED_XY / 2, PCB_Z_TOP + 0.02]) "
        "cube([LED_XY, LED_XY, LED_H]);",
    ),
    (
        "resistors",
        "for (rx = RES_X) translate([rx - RES_L / 2, RES_Y - RES_W / 2, PCB_Z_TOP + 0.02]) "
        "cube([RES_L, RES_W, RES_H]);",
    ),
    ("top", "enclosure_top_assembly();"),
    (
        "cap_up",
        "translate([KEY_X[0], KEY_Y, PCB_Z_TOP + SW_BODY_H + SW_STEM_H + 0.05]) "
        "choc_flat_keycap(0);",
    ),
    (
        "cap_down",
        "translate([KEY_X[1], KEY_Y, PCB_Z_TOP + SW_BODY_H + SW_STEM_H + 0.05]) "
        "choc_flat_keycap(1);",
    ),
    (
        "cap_sun",
        "translate([KEY_X[2], KEY_Y, PCB_Z_TOP + SW_BODY_H + SW_STEM_H + 0.05]) "
        "choc_flat_keycap(2);",
    ),
    (
        "cap_moon",
        "translate([KEY_X[3], KEY_Y, PCB_Z_TOP + SW_BODY_H + SW_STEM_H + 0.05]) "
        "choc_flat_keycap(3);",
    ),
]


def export_and_pack_meshes(fn: int = 28) -> dict:
    manifest: list[dict] = []
    blob = bytearray()

    with tempfile.TemporaryDirectory(prefix="zigbee_compact_viewer_") as tmpdir:
        tmp = Path(tmpdir)
        for part_id, expr in PARTS:
            scad_file = tmp / f"{part_id}.scad"
            stl_file = tmp / f"{part_id}.stl"
            scad_file.write_text(
                f"include <{CAD_DIR / 'params.scad'}>\n"
                f"use <{CAD_DIR / 'enclosure_top.scad'}>\n"
                f"use <{CAD_DIR / 'enclosure_bottom.scad'}>\n"
                f"use <{CAD_DIR / 'lipo_shield.scad'}>\n"
                f"use <{CAD_DIR / 'keycaps.scad'}>\n"
                f"use <{CAD_DIR / 'wall_dock.scad'}>\n"
                f"use <{CAD_DIR / 'components_sim.scad'}>\n"
                f"{expr}\n",
                encoding="utf-8",
            )
            subprocess.run(
                ["openscad", "-D", f"$fn={fn}", "-o", str(stl_file), str(scad_file)],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
            )

            mesh = trimesh.load_mesh(stl_file, force="mesh")
            verts = np.asarray(mesh.vertices, dtype=np.float64)
            faces = np.asarray(mesh.faces, dtype=np.uint32)
            if len(verts) > 65535:
                raise ValueError(f"Part {part_id} exceeds uint16 vertex limit: {len(verts)}")

            qverts = np.rint(verts * QUANT_SCALE).astype("<i2")
            qfaces = faces.astype("<u2")

            vo = len(blob)
            blob.extend(np.ascontiguousarray(qverts.T).tobytes())
            fo = len(blob)
            blob.extend(np.ascontiguousarray(qfaces.T).tobytes())

            bmin = [round(float(v), 3) for v in verts.min(axis=0)]
            bmax = [round(float(v), 3) for v in verts.max(axis=0)]
            manifest.append(
                {
                    "id": part_id,
                    "vc": int(len(verts)),
                    "fc": int(len(faces)),
                    "vo": vo,
                    "fo": fo,
                    "bbox": [bmin, bmax],
                }
            )

    gz = gzip.compress(bytes(blob), compresslevel=9)
    b64 = base64.b64encode(gz).decode("ascii")
    print(
        f"Packed {len(manifest)} exact Compact CAD meshes ($fn={fn}, 0.02mm): "
        f"raw={len(blob):,} B -> gzip={len(gz):,} B -> b64={len(b64):,} chars"
    )
    return {"manifest": manifest, "b64": b64}


def inject_payload(template_html: str, payload: dict) -> str:
    if PLACEHOLDER not in template_html:
        raise RuntimeError(f"Placeholder {PLACEHOLDER!r} not found in template")
    payload_json = json.dumps(payload, separators=(",", ":"))
    return template_html.replace(PLACEHOLDER, payload_json, 1)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fn", type=int, default=28, help="OpenSCAD $fn tessellation")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="Primary output HTML path")
    parser.add_argument("--extra-out", type=Path, help="Optional second output HTML path")
    args = parser.parse_args()

    payload = export_and_pack_meshes(fn=args.fn)
    template_html = TEMPLATE_PATH.read_text(encoding="utf-8")
    final_html = inject_payload(template_html, payload)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(final_html, encoding="utf-8")
    print(f"Wrote {args.out} ({len(final_html):,} bytes)")

    if args.extra_out:
        args.extra_out.parent.mkdir(parents=True, exist_ok=True)
        args.extra_out.write_text(final_html, encoding="utf-8")
        print(f"Wrote {args.extra_out} ({len(final_html):,} bytes)")


if __name__ == "__main__":
    main()
