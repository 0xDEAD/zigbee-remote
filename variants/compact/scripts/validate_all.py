#!/usr/bin/env python3
"""
End-to-End Automated Engineering Verification Suite for Compact Stacked Variant:
  1. KiCad Schematic ERC + Schematic<->PCB Netlist Parity + Native KiCad C++ DRC + Plots
  2. OpenSCAD STL Export (Printable parts incl. Battery Shield + Assembly simulation solids)
  3. Trimesh Watertightness ("without holes") & Overhang/Support Analysis
  4. Exact Manifold3D Pairwise 3D Collision Simulation (Rest, Pressed 3.0mm, Docked)
  5. Multi-angle & Cross-Section Visual Inspection Renders
"""

import json
import re
import subprocess
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent.parent
CAD_DIR = ROOT / "cad"
STL_DIR = CAD_DIR / "stl"
SIM_STL_DIR = CAD_DIR / "stl" / "sim"
VAL_DIR = ROOT / "validation"
KICAD_DIR = ROOT / "kicad"

for d in (STL_DIR, SIM_STL_DIR, VAL_DIR):
    d.mkdir(parents=True, exist_ok=True)


def run(cmd, cwd=ROOT, check=True):
    print(f"  $ {' '.join(str(c) for c in cmd)}")
    res = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if check and res.returncode != 0:
        print("STDOUT:", res.stdout)
        print("STDERR:", res.stderr)
        raise RuntimeError(f"Command failed ({res.returncode}): {cmd}")
    return res


# =============================================================================
# 1. KiCad Schematic ERC + Netlist Parity + Native PCB DRC + Visual Plots
# =============================================================================
def validate_kicad():
    print("\n=== [1/4] KiCad Schematic ERC, Netlist Parity & Native PCB DRC ===")
    sch = KICAD_DIR / "zigbee_kids_remote_compact.kicad_sch"
    pcb = KICAD_DIR / "zigbee_kids_remote_compact.kicad_pcb"
    net_file = VAL_DIR / "schematic.net"
    drc_file = VAL_DIR / "drc_report.txt"

    run(["kicad-cli", "sch", "export", "netlist", "-o", str(net_file), str(sch)])

    # Export schematic & PCB SVGs + PNGs for visual inspection
    run(["kicad-cli", "sch", "export", "svg", "-o", str(VAL_DIR), str(sch)])
    run(["kicad-cli", "pcb", "export", "svg", "-l", "F.Cu,F.SilkS,F.Fab,Edge.Cuts", "--page-size-mode", "2", "-o", str(VAL_DIR / "pcb_top.svg"), str(pcb)])
    run(["kicad-cli", "pcb", "export", "svg", "-l", "B.Cu,B.SilkS,B.Fab,Edge.Cuts", "--mirror", "--page-size-mode", "2", "-o", str(VAL_DIR / "pcb_bot.svg"), str(pcb)])
    run(["rsvg-convert", "-w", "1400", "-b", "white", str(VAL_DIR / "zigbee_kids_remote_compact.svg"), "-o", str(VAL_DIR / "schematic.png")])
    run(["rsvg-convert", "-w", "1400", "-b", "white", str(VAL_DIR / "pcb_top.svg"), "-o", str(VAL_DIR / "pcb_top.png")])
    run(["rsvg-convert", "-w", "1400", "-b", "white", str(VAL_DIR / "pcb_bot.svg"), "-o", str(VAL_DIR / "pcb_bot.png")])

    # Parse KiCad schematic netlist robustly
    txt = net_file.read_text()
    nets_block = txt[txt.index("  (nets") :]
    sch_nets = {}
    unconnected_pins = []
    parts = re.split(r"\n    \(net ", nets_block)[1:]
    for part in parts:
        m_name = re.search(r'\(name "([^"]+)"\)', part)
        nname = m_name.group(1).lstrip("/")
        nodes = re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\).*?\(pintype "([^"]+)"\)', part)
        real_nodes = {(r, p) for r, p, _ in nodes if not r.startswith("#")}
        if nname.startswith("unconnected-"):
            for r, p, pt in nodes:
                if "no_connect" not in pt:
                    unconnected_pins.append((r, p, pt))
        else:
            sch_nets[nname] = real_nodes

    comp_block = txt[txt.index("  (components") : txt.index("  (libparts")]
    fp_missing = []
    for ref, fp in re.findall(r'\(comp \(ref "([^"]+)"\).*?\(footprint "([^"]*)"\)', comp_block, re.S):
        if ref.startswith("#"):
            continue
        if not fp.startswith("kids_remote_compact:"):
            fp_missing.append((ref, fp))
        else:
            mod_name = fp.split(":", 1)[1] + ".kicad_mod"
            if not (KICAD_DIR / "libs" / "kids_remote_compact.pretty" / mod_name).exists():
                fp_missing.append((ref, fp))

    pcb_check_code = f"""
import json, pcbnew
board = pcbnew.LoadBoard({str(pcb)!r})
pcbnew.WriteDRCReport(board, {str(drc_file)!r}, pcbnew.EDA_UNITS_MILLIMETRES, True)
pcb_nets = {{}}
for fp in board.GetFootprints():
    ref = fp.GetReference()
    if ref.startswith('H'):
        continue
    for pad in fp.Pads():
        pnum = pad.GetNumber()
        nname = pad.GetNetname()
        if pnum and nname:
            pcb_nets.setdefault(nname, []).append([ref, pnum])
print(json.dumps(pcb_nets))
"""
    res = run(["/usr/bin/python3", "-c", pcb_check_code])
    pcb_nets_raw = json.loads(res.stdout.strip().splitlines()[-1])
    pcb_nets = {k: {tuple(x) for x in v} for k, v in pcb_nets_raw.items()}

    sch_sets = {frozenset(v): k for k, v in sch_nets.items()}
    pcb_sets = {frozenset(v): k for k, v in pcb_nets.items()}
    missing_in_pcb = [sch_sets[s] for s in (set(sch_sets) - set(pcb_sets))]
    missing_in_sch = [pcb_sets[s] for s in (set(pcb_sets) - set(sch_sets))]
    dangling_nets = [k for k, v in sch_nets.items() if len(v) < 2]

    drc_txt = drc_file.read_text()
    m_v = re.search(r"Found (\d+) DRC violations", drc_txt)
    m_u = re.search(r"Found (\d+) unconnected pads", drc_txt)
    m_f = re.search(r"Found (\d+) Footprint errors", drc_txt)
    drc_viols = int(m_v.group(1)) if m_v else -1
    drc_unconn = int(m_u.group(1)) if m_u else -1
    drc_fp_err = int(m_f.group(1)) if m_f else -1

    report = {
        "schematic_nets": len(sch_nets),
        "pcb_nets": len(pcb_nets),
        "unconnected_unmarked_pins": unconnected_pins,
        "dangling_single_pin_nets": dangling_nets,
        "missing_footprints": fp_missing,
        "missing_in_pcb": missing_in_pcb,
        "missing_in_sch": missing_in_sch,
        "drc_violations": drc_viols,
        "drc_unconnected_pads": drc_unconn,
        "drc_footprint_errors": drc_fp_err,
        "passed": (
            not unconnected_pins
            and not dangling_nets
            and not fp_missing
            and not missing_in_pcb
            and not missing_in_sch
            and drc_viols == 0
            and drc_unconn == 0
            and drc_fp_err == 0
        ),
    }
    print("  KiCad Validation Summary:", json.dumps(report, indent=2))
    return report


# =============================================================================
# 2. Export Printable STLs & Simulation Solids via OpenSCAD
# =============================================================================
def export_stls():
    print("\n=== [2/4] Exporting Printable & Simulation STLs via OpenSCAD ===")
    printable_jobs = [
        ("enclosure_top_print.stl", "enclosure_top.scad", ["-D", "PRINT_ORIENTATION=true"]),
        ("enclosure_bottom_print.stl", "enclosure_bottom.scad", []),
        ("lipo_shield_print.stl", "lipo_shield.scad", ["-D", "PRINT_ORIENTATION=true"]),
        ("keycap_1_up_print.stl", "keycaps.scad", ["-D", "PRINT_ORIENTATION=true", "-D", "ICON_IDX=0"]),
        ("keycap_2_down_print.stl", "keycaps.scad", ["-D", "PRINT_ORIENTATION=true", "-D", "ICON_IDX=1"]),
        ("keycap_3_sun_print.stl", "keycaps.scad", ["-D", "PRINT_ORIENTATION=true", "-D", "ICON_IDX=2"]),
        ("keycap_4_moon_print.stl", "keycaps.scad", ["-D", "PRINT_ORIENTATION=true", "-D", "ICON_IDX=3"]),
        ("keycaps_all4_print.stl", "keycaps.scad", ["-D", "PRINT_ORIENTATION=true", "-D", "ICON_IDX=-1"]),
        ("wall_dock_print.stl", "wall_dock.scad", []),
    ]
    for out_name, scad_name, defs in printable_jobs:
        run(["openscad", "-o", str(STL_DIR / out_name), *defs, str(CAD_DIR / scad_name)])

    sim_wrappers = {
        "sim_top.stl": "use <enclosure_top.scad>; enclosure_top_assembly();",
        "sim_bottom.stl": "use <enclosure_bottom.scad>; enclosure_bottom_assembly();",
        "sim_lipo_shield.stl": "use <lipo_shield.scad>; lipo_shield_assembly();",
        "sim_pcb.stl": "use <components_sim.scad>; sim_pcb();",
        "sim_xiao.stl": "use <components_sim.scad>; sim_xiao();",
        "sim_switches_rest.stl": "use <components_sim.scad>; sim_all_switches(0.0);",
        "sim_switches_pressed.stl": "use <components_sim.scad>; sim_all_switches(3.0);",
        "sim_keycaps_rest.stl": "use <assembly_sim.scad>; placed_keycaps(0.0);",
        "sim_keycaps_pressed.stl": "use <assembly_sim.scad>; placed_keycaps(3.0);",
        "sim_lipo.stl": "use <components_sim.scad>; sim_lipo();",
        "sim_smd.stl": "use <components_sim.scad>; sim_smd_parts();",
        "sim_magnets.stl": "use <components_sim.scad>; sim_magnets();",
        "sim_wall_dock.stl": "include <params.scad>; use <wall_dock.scad>; translate([0, 0, -(DOCK_BASE_T + 0.15)]) wall_dock();",
    }
    tmp_scad = CAD_DIR / "_tmp_sim_export.scad"
    try:
        for out_name, body in sim_wrappers.items():
            tmp_scad.write_text(body + "\n")
            run(["openscad", "-o", str(SIM_STL_DIR / out_name), str(tmp_scad)])
    finally:
        if tmp_scad.exists():
            tmp_scad.unlink()


# =============================================================================
# 3. Mesh Watertightness & Overhang / Support Analysis
# =============================================================================
def validate_printable_stls():
    print("\n=== [3/4] Validating Printable STLs (Watertightness & Overhangs) ===")
    files = [
        "enclosure_top_print.stl",
        "enclosure_bottom_print.stl",
        "lipo_shield_print.stl",
        "keycap_1_up_print.stl",
        "keycap_2_down_print.stl",
        "keycap_3_sun_print.stl",
        "keycap_4_moon_print.stl",
        "wall_dock_print.stl",
    ]
    results = {}
    all_pass = True

    for fname in files:
        mesh = trimesh.load_mesh(STL_DIR / fname, force="mesh")
        bounds = mesh.bounds
        min_z = float(bounds[0][2])
        size_xyz = [round(float(x), 3) for x in (bounds[1] - bounds[0])]

        faces_per_edge = np.bincount(mesh.edges_unique_inverse)
        open_edges = int(np.sum(faces_per_edge < 2))
        non_manifold_edges = int(np.sum(faces_per_edge > 2))

        centroids = mesh.triangles_center
        normals = mesh.face_normals
        areas = mesh.area_faces
        overhang_mask = (normals[:, 2] < -0.74) & (centroids[:, 2] > 0.25)
        overhang_area = float(np.sum(areas[overhang_mask]))
        total_area = float(mesh.area)
        overhang_pct = (overhang_area / total_area * 100.0) if total_area > 0 else 0.0

        max_allowed_overhang_mm2 = 25.0 if fname.startswith("keycap_") else 1.0
        ok = (
            bool(mesh.is_watertight)
            and bool(mesh.is_winding_consistent)
            and open_edges == 0
            and non_manifold_edges == 0
            and abs(min_z) < 0.05
            and overhang_area <= max_allowed_overhang_mm2
        )
        if not ok:
            all_pass = False

        results[fname] = {
            "watertight": bool(mesh.is_watertight),
            "winding_consistent": bool(mesh.is_winding_consistent),
            "open_boundary_edges": open_edges,
            "non_manifold_edges": non_manifold_edges,
            "volume_mm3": round(float(mesh.volume), 2),
            "bbox_mm": size_xyz,
            "min_z_mm": round(min_z, 4),
            "overhang_gt47deg_mm2": round(overhang_area, 3),
            "overhang_pct": round(overhang_pct, 3),
            "passed": ok,
        }
        status = "PASS" if ok else "FAIL"
        print(
            f"  [{status}] {fname}: watertight={mesh.is_watertight}, open_edges={open_edges}, "
            f"bbox={size_xyz}, overhang(>47deg)={overhang_area:.2f} mm^2 ({overhang_pct:.2f}%)"
        )

    return {"passed": all_pass, "meshes": results}


# =============================================================================
# 4. Exact Manifold3D Full 3D Collision Simulation (11 bodies -> 110 pairs!)
# =============================================================================
def validate_3d_collisions():
    print("\n=== [4/4] Full 3D Assembly Collision Simulation (Manifold3D) ===")
    part_names = [
        "sim_top",
        "sim_bottom",
        "sim_lipo_shield",
        "sim_pcb",
        "sim_xiao",
        "sim_lipo",
        "sim_smd",
        "sim_magnets",
        "sim_wall_dock",
        "sim_switches_rest",
        "sim_keycaps_rest",
        "sim_switches_pressed",
        "sim_keycaps_pressed",
    ]
    meshes = {}
    for name in part_names:
        m = trimesh.load_mesh(SIM_STL_DIR / f"{name}.stl", force="mesh")
        assert m.is_watertight, f"Simulation solid {name} is not watertight!"
        meshes[name] = m

    base_parts = [
        "sim_top",
        "sim_bottom",
        "sim_lipo_shield",
        "sim_pcb",
        "sim_xiao",
        "sim_lipo",
        "sim_smd",
        "sim_magnets",
        "sim_wall_dock",
    ]
    states = {
        "rest_0mm": base_parts + ["sim_switches_rest", "sim_keycaps_rest"],
        "pressed_3mm": base_parts + ["sim_switches_pressed", "sim_keycaps_pressed"],
    }

    collisions = []
    checked_pairs = 0
    for state_name, plist in states.items():
        print(f"  Checking state: {state_name} ({len(plist)} bodies -> {len(plist)*(len(plist)-1)//2} pairs)")
        for a_name, b_name in combinations(plist, 2):
            checked_pairs += 1
            ma, mb = meshes[a_name], meshes[b_name]
            if np.any(ma.bounds[1] <= mb.bounds[0] - 1e-6) or np.any(mb.bounds[1] <= ma.bounds[0] - 1e-6):
                continue
            inter = trimesh.boolean.intersection([ma, mb], engine="manifold")
            vol = float(inter.volume) if (inter is not None and len(inter.faces) > 0) else 0.0
            if vol > 0.01:
                collisions.append({
                    "state": state_name,
                    "part_a": a_name,
                    "part_b": b_name,
                    "intersection_volume_mm3": round(vol, 4),
                    "intersection_bounds": [[round(float(v), 2) for v in row] for row in inter.bounds],
                })
                print(f"    [COLLISION] {state_name}: {a_name} <-> {b_name} = {vol:.4f} mm^3 @ {inter.bounds.tolist()}")

    passed = len(collisions) == 0
    print(f"  Checked {checked_pairs} body pairs across rest & pressed states -> {len(collisions)} collisions.")
    return {"passed": passed, "checked_pairs": checked_pairs, "collisions": collisions}


# =============================================================================
# 5. Multi-Angle & Cross-Section Visual Verification Renders
# =============================================================================
def render_visuals():
    print("\n=== [Bonus] Rendering Multi-Angle & Cross-Section 3D Inspection PNGs ===")
    renders = [
        ("render_assembled_iso.png", "assembly_sim.scad", ["-D", 'MODE="assembled"', "--camera=72,-92,72,0,0,9"]),
        ("render_exploded.png", "assembly_sim.scad", ["-D", 'MODE="exploded"', "--camera=95,-115,85,0,0,10"]),
        ("render_section_keys_rest.png", "assembly_sim.scad", ["-D", 'MODE="section_y"', "-D", "KEY_DEPRESS=0.0", "--camera=0,-115,18,0,-1.4,10"]),
        ("render_section_keys_pressed.png", "assembly_sim.scad", ["-D", 'MODE="section_y"', "-D", "KEY_DEPRESS=3.0", "--camera=0,-115,18,0,-1.4,10"]),
        ("render_section_led.png", "assembly_sim.scad", ["-D", 'MODE="section_led"', "--camera=0,-115,18,0,9.4,11"]),
        ("render_docked.png", "assembly_sim.scad", ["-D", 'MODE="docked"', "--camera=75,-95,62,0,0,7"]),
        ("render_top_print_bed.png", "enclosure_top.scad", ["-D", "PRINT_ORIENTATION=true", "--camera=68,-86,68,0,0,6"]),
        ("render_bottom_print_bed.png", "enclosure_bottom.scad", ["--camera=68,-86,68,0,0,4"]),
    ]
    for out_png, scad_name, extra in renders:
        run([
            "xvfb-run", "-a", "openscad",
            "--imgsize=1200,800", "--colorscheme=Tomorrow Night",
            *extra,
            "-o", str(VAL_DIR / out_png),
            str(CAD_DIR / scad_name),
        ])


def main():
    kicad_res = validate_kicad()
    export_stls()
    stl_res = validate_printable_stls()
    coll_res = validate_3d_collisions()
    render_visuals()

    full_report = {
        "kicad": kicad_res,
        "printable_stls": stl_res,
        "collision_simulation": coll_res,
        "all_passed": kicad_res["passed"] and stl_res["passed"] and coll_res["passed"],
    }
    (VAL_DIR / "validation_summary.json").write_text(json.dumps(full_report, indent=2) + "\n")
    print("\n============================================================")
    print("OVERALL VALIDATION PASSED:", full_report["all_passed"])
    print("============================================================")
    sys.exit(0 if full_report["all_passed"] else 1)


if __name__ == "__main__":
    main()
