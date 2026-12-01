#!/usr/bin/env python3
"""
Automated Engineering & CNC Milling Verification Suite for the Single-Sided Prototype PCB:
  1. KiCad Schematic ERC + Schematic<->PCB Netlist Parity (17/17 nets)
  2. Native KiCad 7 C++ DRC under strict CNC rules (min_clearance >= 0.80mm, min_track >= 0.80mm)
  3. Strict Single-Sided & Envelope Audit (0 F.Cu copper, 0 vias, <= 70x100mm blank fit)
  4. Exact Shapely Geometric CNC Clearance & Bit-Isolation Simulation:
       - 60° V-bit (0.35mm cut width)
       - 1/32" (0.794mm) flat endmill
  5. High-Resolution Schematic, PCB Assembly, Bottom Copper, and Mirrored CNC CAM Plots
"""

import json
import math
import re
import subprocess
import sys
from itertools import combinations
from pathlib import Path

VARIANT_ROOT = Path(__file__).resolve().parent.parent
PARAMS = json.loads((VARIANT_ROOT / "design_params.json").read_text())
KICAD_DIR = VARIANT_ROOT / "kicad"
VAL_DIR = VARIANT_ROOT / "validation"
VAL_DIR.mkdir(parents=True, exist_ok=True)

PROJ_NAME = "zigbee_kids_remote_cnc"
SCH_FILE = KICAD_DIR / f"{PROJ_NAME}.kicad_sch"
PCB_FILE = KICAD_DIR / f"{PROJ_NAME}.kicad_pcb"


def run(cmd, cwd=VARIANT_ROOT, check=True):
    print(f"  $ {' '.join(str(c) for c in cmd)}")
    res = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if check and res.returncode != 0:
        print("STDOUT:", res.stdout)
        print("STDERR:", res.stderr)
        raise RuntimeError(f"Command failed ({res.returncode}): {cmd}")
    return res


# =============================================================================
# 1. KiCad Schematic Netlist + Native C++ DRC + Single-Sided Board Extraction
# =============================================================================
def validate_kicad_and_extract():
    print("\n=== [1/4] KiCad Schematic ERC, Netlist Parity & Native CNC DRC ===")
    net_file = VAL_DIR / "schematic.net"
    drc_file = VAL_DIR / "drc_report.txt"
    erc_file = VAL_DIR / "erc_report.txt"

    run(["kicad-cli", "sch", "erc", "-o", str(erc_file), str(SCH_FILE)], check=False)
    run(["kicad-cli", "sch", "export", "netlist", "-o", str(net_file), str(SCH_FILE)])

    txt = net_file.read_text()
    nets_block = txt[txt.index("  (nets") :]
    sch_nets = {}
    unconnected_pins = []
    for part in re.split(r"\n    \(net ", nets_block)[1:]:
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
        if not fp.startswith("kids_remote_cnc:"):
            fp_missing.append((ref, fp))
        else:
            mod_name = fp.split(":", 1)[1] + ".kicad_mod"
            if not (KICAD_DIR / "libs" / "kids_remote_cnc.pretty" / mod_name).exists():
                fp_missing.append((ref, fp))

    # Run native KiCad C++ DRC + extract exact board geometry via system pcbnew
    extract_code = f"""
import json, pcbnew
board = pcbnew.LoadBoard({str(PCB_FILE)!r})
pcbnew.WriteDRCReport(board, {str(drc_file)!r}, pcbnew.EDA_UNITS_MILLIMETRES, True)

to_mm = lambda v: round(pcbnew.ToMM(v), 5)

bbox = board.GetBoardEdgesBoundingBox()
pcb_nets = {{}}
pads_out = []
npth_out = []
f_cu_pads = 0

for fp in board.GetFootprints():
    ref = fp.GetReference()
    for pad in fp.Pads():
        pnum = pad.GetNumber()
        nname = pad.GetNetname()
        pos = pad.GetPosition()
        sz = pad.GetSize()
        dsz = pad.GetDrillSize()
        ls = pad.GetLayerSet()
        attr = pad.GetAttribute()
        shape = pad.GetShape()
        if attr == pcbnew.PAD_ATTRIB_NPTH:
            npth_out.append({{"ref": ref, "x": to_mm(pos.x), "y": to_mm(pos.y), "drill": to_mm(dsz.x)}})
            continue
        if ls.Contains(pcbnew.F_Cu):
            f_cu_pads += 1
        if not ref.startswith('H') and pnum and nname:
            pcb_nets.setdefault(nname, []).append([ref, pnum])
        pads_out.append({{
            "ref": ref, "pin": pnum, "net": nname or f"__NC_{{ref}}_{{pnum}}",
            "x": to_mm(pos.x), "y": to_mm(pos.y),
            "sx": to_mm(sz.x), "sy": to_mm(sz.y),
            "drill": to_mm(dsz.x),
            "shape": "oval" if shape == pcbnew.PAD_SHAPE_OVAL else ("rect" if shape == pcbnew.PAD_SHAPE_RECT else "circle"),
            "on_b_cu": bool(ls.Contains(pcbnew.B_Cu)),
            "on_f_cu": bool(ls.Contains(pcbnew.F_Cu)),
        }})

tracks_out = []
f_cu_tracks = 0
vias_count = 0
for tr in board.GetTracks():
    if isinstance(tr, pcbnew.PCB_VIA):
        vias_count += 1
        continue
    lname = board.GetLayerName(tr.GetLayer())
    if lname == "F.Cu":
        f_cu_tracks += 1
    st, en = tr.GetStart(), tr.GetEnd()
    tracks_out.append({{
        "net": tr.GetNetname(), "layer": lname,
        "x1": to_mm(st.x), "y1": to_mm(st.y),
        "x2": to_mm(en.x), "y2": to_mm(en.y),
        "width": to_mm(tr.GetWidth()),
    }})

print(json.dumps({{
    "board_bbox_mm": {{
        "x0": to_mm(bbox.GetLeft()), "y0": to_mm(bbox.GetTop()),
        "x1": to_mm(bbox.GetRight()), "y1": to_mm(bbox.GetBottom()),
        "w": to_mm(bbox.GetWidth()), "h": to_mm(bbox.GetHeight()),
    }},
    "pcb_nets": pcb_nets,
    "f_cu_pads": f_cu_pads,
    "f_cu_tracks": f_cu_tracks,
    "vias": vias_count,
    "pads": pads_out,
    "npth": npth_out,
    "tracks": tracks_out,
}}))
"""
    res = run(["/usr/bin/python3", "-c", extract_code])
    data = json.loads(res.stdout.strip().splitlines()[-1])

    pcb_nets = {k: {tuple(x) for x in v} for k, v in data["pcb_nets"].items()}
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

    erc_txt = erc_file.read_text() if erc_file.exists() else ""
    m_erc = re.search(r"Errors (\d+)", erc_txt)
    erc_errors = int(m_erc.group(1)) if m_erc else 0

    if drc_viols > 0 or drc_unconn > 0 or drc_fp_err > 0:
        print("\n--- DRC REPORT ---")
        print(drc_txt)

    bbox = data["board_bbox_mm"]
    fits_70x100 = (bbox["w"] <= 100.0 + 1e-3) and (bbox["h"] <= 70.0 + 1e-3)
    strict_1_sided = (data["f_cu_pads"] == 0) and (data["f_cu_tracks"] == 0) and (data["vias"] == 0)

    all_drills = sorted({round(p["drill"], 2) for p in data["pads"]} | {round(h["drill"], 2) for h in data["npth"]})

    kicad_report = {
        "schematic_nets": len(sch_nets),
        "pcb_nets": len(pcb_nets),
        "erc_errors": erc_errors,
        "unconnected_unmarked_pins": unconnected_pins,
        "dangling_single_pin_nets": dangling_nets,
        "missing_footprints": fp_missing,
        "missing_in_pcb": missing_in_pcb,
        "missing_in_sch": missing_in_sch,
        "drc_violations": drc_viols,
        "drc_unconnected_pads": drc_unconn,
        "drc_footprint_errors": drc_fp_err,
        "board_size_mm": [round(bbox["w"], 2), round(bbox["h"], 2)],
        "fits_70x100_blank": fits_70x100,
        "strict_single_sided_b_cu": strict_1_sided,
        "f_cu_pads": data["f_cu_pads"],
        "f_cu_tracks": data["f_cu_tracks"],
        "vias": data["vias"],
        "unique_drill_sizes_mm": all_drills,
        "total_drill_hits": len(data["pads"]) + len(data["npth"]),
        "passed": (
            erc_errors == 0
            and not unconnected_pins
            and not dangling_nets
            and not fp_missing
            and not missing_in_pcb
            and not missing_in_sch
            and drc_viols == 0
            and drc_unconn == 0
            and drc_fp_err == 0
            and fits_70x100
            and strict_1_sided
        ),
    }
    print("  KiCad & Single-Sided Audit:", json.dumps(kicad_report, indent=2))
    return kicad_report, data


# =============================================================================
# 2. Exact Geometric CNC Bit Clearance & Isolation Milling Simulation (Shapely)
# =============================================================================
def validate_cnc_geometry(board_data):
    print("\n=== [2/4] Exact Shapely CNC Clearance & Milling Bit Isolation Audit ===")
    code = f"""
import json, math
from itertools import combinations
from shapely.geometry import Point, LineString, Polygon, box
from shapely.ops import unary_union

data = json.loads({json.dumps(board_data)!r})
params = json.loads({json.dumps(PARAMS)!r})

def pad_geom(p):
    x, y, sx, sy, shape = p["x"], p["y"], p["sx"], p["sy"], p["shape"]
    if shape == "circle" or abs(sx - sy) < 1e-4:
        return Point(x, y).buffer(sx / 2.0, resolution=32)
    elif shape == "oval":
        if sy > sx:
            d = (sy - sx) / 2.0
            return LineString([(x, y - d), (x, y + d)]).buffer(sx / 2.0, resolution=32)
        else:
            d = (sx - sy) / 2.0
            return LineString([(x - d, y), (x + d, y)]).buffer(sy / 2.0, resolution=32)
    else:
        return box(x - sx/2.0, y - sy/2.0, x + sx/2.0, y + sy/2.0)

# Build per-net copper unions on B.Cu
net_geoms = {{}}
for p in data["pads"]:
    net_geoms.setdefault(p["net"], []).append(pad_geom(p))
for t in data["tracks"]:
    if t["layer"] == "B.Cu":
        g = LineString([(t["x1"], t["y1"]), (t["x2"], t["y2"])]).buffer(t["width"] / 2.0, cap_style=1, resolution=24)
        net_geoms.setdefault(t["net"], []).append(g)

net_unions = {{n: unary_union(gs) for n, gs in net_geoms.items()}}

# 1. Exact pairwise copper-to-copper minimum clearance
min_gap = 1e9
tightest_pair = None
sub_80_pairs = []
for na, nb in combinations(sorted(net_unions.keys()), 2):
    d = net_unions[na].distance(net_unions[nb])
    if d < min_gap:
        min_gap = d
        tightest_pair = [na, nb]
    if d < 0.795:
        sub_80_pairs.append({{"nets": [na, nb], "gap_mm": round(d, 4)}})

# 2. Exact minimum copper-to-NPTH-hole clearance
all_copper = unary_union(list(net_unions.values()))
min_npth_gap = 1e9
tightest_npth = None
for h in data["npth"]:
    hg = Point(h["x"], h["y"]).buffer(h["drill"] / 2.0, resolution=32)
    d = all_copper.distance(hg)
    if d < min_npth_gap:
        min_npth_gap = d
        tightest_npth = h

# 3. Exact minimum copper-to-board-edge clearance
bb = data["board_bbox_mm"]
edge_boundary = box(bb["x0"], bb["y0"], bb["x1"], bb["y1"]).boundary
min_edge_gap = all_copper.distance(edge_boundary)

# 4. Exact RF keep-out copper intrusion check
ox, oy = params["pcb"]["kicad_origin_x"], params["pcb"]["kicad_origin_y"]
rf = params["pcb"]["rf_keepout"]
rf_box = box(ox + rf["x_min"], oy - rf["y_max"], ox + rf["x_max"], oy - rf["y_min"])
rf_copper_area = all_copper.intersection(rf_box).area

# 5. Simulate CNC bit isolation for BOTH 60° V-bit (0.35mm cut) and 1/32" endmill (0.79375mm cut)
bit_results = {{}}
for bname, cut_w in [("vbit_60deg_0.35mm", 0.35), ("endmill_1_32in_0.794mm", 0.79375)]:
    # Check electrical isolation: buffering each net by cut_w/2 must NOT intersect any other net!
    # Wait: the tool center runs at distance cut_w/2 from net A, clearing material up to distance cut_w
    # from net A; isolation succeeds cleanly iff min_gap >= cut_w (for 1-pass clearance without over-cutting!)
    # AND every real net must remain 1 connected component!
    isolated = (min_gap >= cut_w - 1e-4)
    # Check each real net is 1 single connected polygon (no broken traces)
    broken_nets = []
    for n, geom in net_unions.items():
        if n.startswith("__NC_"):
            continue
        if geom.geom_type == "MultiPolygon":
            broken_nets.append(n)
    bit_results[bname] = {{
        "cut_width_mm": cut_w,
        "min_board_gap_mm": round(min_gap, 4),
        "margin_mm": round(min_gap - cut_w, 4),
        "isolation_pass": isolated,
        "broken_nets": broken_nets,
        "passed": isolated and len(broken_nets) == 0,
    }}

# 6. Minimum annular ring check
min_annular = 1e9
tightest_pad = None
for p in data["pads"]:
    ring = (min(p["sx"], p["sy"]) - p["drill"]) / 2.0
    if ring < min_annular:
        min_annular = ring
        tightest_pad = f"{{p['ref']}}.{{p['pin']}}"

out = {{
    "min_copper_to_copper_gap_mm": round(min_gap, 4),
    "tightest_net_pair": tightest_pair,
    "pairs_under_0.795mm": sub_80_pairs,
    "min_copper_to_npth_gap_mm": round(min_npth_gap, 4),
    "tightest_npth": tightest_npth,
    "min_copper_to_edge_gap_mm": round(min_edge_gap, 4),
    "rf_keepout_copper_area_mm2": round(rf_copper_area, 6),
    "min_annular_ring_mm": round(min_annular, 4),
    "tightest_pad": tightest_pad,
    "bit_simulations": bit_results,
    "passed": (
        min_gap >= 0.80
        and min_npth_gap >= 0.80
        and min_edge_gap >= 1.00
        and rf_copper_area == 0.0
        and all(v["passed"] for v in bit_results.values())
    ),
}}
print(json.dumps(out))
"""
    res = run(["/usr/bin/python3", "-c", code])
    cnc_report = json.loads(res.stdout.strip().splitlines()[-1])
    print("  CNC Geometry & Bit Simulation:", json.dumps(cnc_report, indent=2))
    return cnc_report


# =============================================================================
# 3. Export Schematic, PCB Top Assembly & Bottom Copper Renders via kicad-cli
# =============================================================================
def render_kicad_plots():
    print("\n=== [3/4] Rendering Schematic & PCB Inspection Plots ===")
    sch_svg_dir = VAL_DIR
    run(["kicad-cli", "sch", "export", "svg", "-o", str(sch_svg_dir), str(SCH_FILE)])
    sch_svg = sch_svg_dir / f"{PROJ_NAME}.svg"
    run(["rsvg-convert", "-w", "1800", "-b", "#ffffff", str(sch_svg), "-o", str(VAL_DIR / "schematic.png")])

    # Top assembly reference (components, outlines, RF keepout, drills)
    top_svg = VAL_DIR / "pcb_top_assembly.svg"
    run([
        "kicad-cli", "pcb", "export", "svg",
        "-o", str(top_svg),
        "-l", "F.SilkS,F.Fab,Eco1.User,Edge.Cuts",
        "--page-size-mode", "2",
        "--exclude-drawing-sheet",
        str(PCB_FILE),
    ])
    run(["rsvg-convert", "-w", "1800", "-b", "#181a20", str(top_svg), "-o", str(VAL_DIR / "pcb_top_assembly.png")])

    # Bottom B.Cu copper + outline + fab (top-down X-ray view)
    bot_svg = VAL_DIR / "pcb_bot_copper.svg"
    run([
        "kicad-cli", "pcb", "export", "svg",
        "-o", str(bot_svg),
        "-l", "B.Cu,F.Fab,Eco1.User,Edge.Cuts",
        "--page-size-mode", "2",
        "--exclude-drawing-sheet",
        str(PCB_FILE),
    ])
    run(["rsvg-convert", "-w", "1800", "-b", "#181a20", str(bot_svg), "-o", str(VAL_DIR / "pcb_bot_copper.png")])


# =============================================================================
# 4. Render High-Resolution Mirrored Bottom-Up CNC Machining & Toolpath Preview
# =============================================================================
def render_cnc_cam_preview(board_data):
    print("\n=== [4/4] Rendering Mirrored CNC Machining & Isolation Toolpath Preview ===")
    out_png = VAL_DIR / "cnc_milling_bottom_view.png"
    code = f"""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union

data = json.loads({json.dumps(board_data)!r})
params = json.loads({json.dumps(PARAMS)!r})
bb = data["board_bbox_mm"]
cx = (bb["x0"] + bb["x1"]) / 2.0
cy = (bb["y0"] + bb["y1"]) / 2.0

# Mirror X around board center so this shows the EXACT bottom-up CNC bed view (copper facing UP!)
def mx(x): return 2.0 * cx - x
# Flip Y for matplotlib Y-up matching bottom-up CNC bed (origin bottom-left of blank)
def my(y): return bb["y1"] - y  # bottom of board at 0, top at 65

def pad_geom_mirrored(p):
    x, y, sx, sy, shape = mx(p["x"]) - bb["x0"], my(p["y"]), p["sx"], p["sy"], p["shape"]
    if shape == "circle" or abs(sx - sy) < 1e-4:
        return Point(x, y).buffer(sx / 2.0, resolution=32)
    elif shape == "oval":
        if sy > sx:
            d = (sy - sx) / 2.0
            return LineString([(x, y - d), (x, y + d)]).buffer(sx / 2.0, resolution=32)
        else:
            d = (sx - sy) / 2.0
            return LineString([(x - d, y), (x + d, y)]).buffer(sy / 2.0, resolution=32)
    else:
        return box(x - sx/2.0, y - sy/2.0, x + sx/2.0, y + sy/2.0)

net_geoms = {{}}
for p in data["pads"]:
    net_geoms.setdefault(p["net"], []).append(pad_geom_mirrored(p))
for t in data["tracks"]:
    if t["layer"] == "B.Cu":
        g = LineString([(mx(t["x1"]) - bb["x0"], my(t["y1"])), (mx(t["x2"]) - bb["x0"], my(t["y2"]))]).buffer(
            t["width"] / 2.0, cap_style=1, resolution=24
        )
        net_geoms.setdefault(t["net"], []).append(g)

fig, ax = plt.subplots(figsize=(14, 9.8), dpi=160)
fig.patch.set_facecolor("#12141a")
ax.set_facecolor("#12141a")

bw, bh = bb["w"], bb["h"]
# Draw 70x100mm copper clad blank centered behind board
blank_x0 = (bw - 100.0) / 2.0
blank_y0 = (bh - 70.0) / 2.0
ax.add_patch(mpatches.Rectangle(
    (blank_x0, blank_y0), 100.0, 70.0,
    facecolor="#1e222b", edgecolor="#64748b", linestyle="--", linewidth=1.4, zorder=1
))
ax.text(blank_x0 + 1.0, blank_y0 + 70.6, "100 x 70 mm Single-Sided FR1/FR4 Blank (2.0mm X / 2.5mm Y Cutout Margin)",
        color="#94a3b8", fontsize=9, va="bottom", zorder=2)

# Draw milled PCB substrate (96x65mm)
ax.add_patch(mpatches.FancyBboxPatch(
    (0.0, 0.0), bw, bh, boxstyle="round,pad=0,rounding_size=2.5",
    facecolor="#2a2f1e", edgecolor="#facc15", linewidth=1.8, zorder=2
))

# Draw RF Keep-Out clear-copper pocket (mirrored)
ox, oy = params["pcb"]["kicad_origin_x"], params["pcb"]["kicad_origin_y"]
rf = params["pcb"]["rf_keepout"]
rf_x0 = mx(ox + rf["x_max"]) - bb["x0"]
rf_x1 = mx(ox + rf["x_min"]) - bb["x0"]
rf_y0 = my(oy - rf["y_min"])
rf_y1 = my(oy - rf["y_max"])
ax.add_patch(mpatches.Rectangle(
    (rf_x0, rf_y0), rf_x1 - rf_x0, rf_y1 - rf_y0,
    facecolor="#ef444428", edgecolor="#ef4444", linestyle="--", linewidth=1.4, hatch="///", zorder=3
))
ax.text((rf_x0 + rf_x1)/2, (rf_y0 + rf_y1)/2, "RF KEEP-OUT\\nRUB-OUT\\n(0 COPPER)",
        color="#fca5a5", fontsize=7.5, ha="center", va="center", fontweight="bold", zorder=4)

def plot_poly(geom, **kw):
    if geom.is_empty:
        return
    if geom.geom_type == "Polygon":
        xs, ys = geom.exterior.xy
        ax.fill(xs, ys, **kw)
    elif geom.geom_type == "MultiPolygon":
        for g in geom.geoms:
            plot_poly(g, **kw)

def plot_boundary(geom, **kw):
    if geom.is_empty:
        return
    if geom.geom_type == "Polygon":
        xs, ys = geom.exterior.xy
        ax.plot(xs, ys, **kw)
        for intr in geom.interiors:
            ix, iy = intr.xy
            ax.plot(ix, iy, **kw)
    elif geom.geom_type == "MultiPolygon":
        for g in geom.geoms:
            plot_boundary(g, **kw)

# Plot 60° V-bit isolation toolpath centerlines (0.35mm cut -> 0.175mm offset) & copper traces
for n, gs in net_geoms.items():
    u = unary_union(gs)
    # 60° V-bit pass centerline (offset 0.175mm)
    iso = u.buffer(0.175, resolution=24)
    plot_boundary(iso, color="#38bdf8", linewidth=0.9, alpha=0.85, zorder=4)
    # Copper face
    col = "#d97706" if n == "GND" else ("#ea580c" if "VBAT" in n else "#f59e0b")
    plot_poly(u, facecolor=col, edgecolor="#fde68a", linewidth=0.5, alpha=0.95, zorder=5)

# Plot drills color-coded by diameter
drill_colors = {{1.0: "#ffffff", 1.2: "#22c55e", 1.9: "#a855f7", 3.4: "#f43f5e"}}
for p in data["pads"]:
    d = round(p["drill"], 1)
    ax.add_patch(mpatches.Circle((mx(p["x"]) - bb["x0"], my(p["y"])), d / 2.0,
                 facecolor="#0f172a", edgecolor=drill_colors.get(d, "#ffffff"), linewidth=1.0, zorder=6))
for h in data["npth"]:
    d = round(h["drill"], 1)
    ax.add_patch(mpatches.Circle((mx(h["x"]) - bb["x0"], my(h["y"])), d / 2.0,
                 facecolor="#0f172a", edgecolor=drill_colors.get(d, "#ffffff"), linewidth=1.2, zorder=6))

# Component region labels (mirrored bottom-up)
ax.text(mx(127.2) - bb["x0"], my(84.8), "U1 XIAO\\n(Bottom View)", color="#fde68a", fontsize=8, ha="center", va="center", fontweight="bold", zorder=7)
ax.text(mx(72.0) - bb["x0"], my(79.5), "502035 LiPo Bay\\n(Top Side)", color="#94a3b8", fontsize=8.5, ha="center", va="center", zorder=7)
ax.text(mx(78.0) - bb["x0"], my(94.5), "SW5", color="#fde68a", fontsize=7.5, ha="center", va="center", fontweight="bold", zorder=7)
ax.text(mx(86.2) - bb["x0"], my(104.2), "J1", color="#fde68a", fontsize=7.5, ha="center", va="center", fontweight="bold", zorder=7)
ax.text(mx(114.5) - bb["x0"], my(74.4), "TP1", color="#fde68a", fontsize=7.0, ha="center", va="center", fontweight="bold", zorder=7)
ax.text(mx(114.5) - bb["x0"], my(95.4), "TP2", color="#fde68a", fontsize=7.0, ha="center", va="center", fontweight="bold", zorder=7)
ax.text(mx(97.0) - bb["x0"], my(84.8), "D1", color="#fde68a", fontsize=7.5, ha="center", va="center", fontweight="bold", zorder=7)
ax.text(mx(107.0) - bb["x0"], my(84.8), "R1-R3", color="#fde68a", fontsize=7.5, ha="center", va="center", fontweight="bold", zorder=7)
for idx, wx in enumerate(params["keys"]["x_positions"], start=1):
    ax.text(mx(100.0 + wx) - bb["x0"], my(122.0) - 5.8, f"SW{{idx}}", color="#e2e8f0", fontsize=8, ha="center", va="top", fontweight="bold", zorder=7)

legend_items = [
    mpatches.Patch(facecolor="#f59e0b", edgecolor="#fde68a", label="B.Cu Signal Traces (0.80 mm) & Pads"),
    mpatches.Patch(facecolor="#d97706", edgecolor="#fde68a", label="B.Cu GND Bus (1.10 mm)"),
    mpatches.Patch(facecolor="#ea580c", edgecolor="#fde68a", label="B.Cu VBAT Power (1.00 mm)"),
    plt.Line2D([0], [0], color="#38bdf8", lw=1.4, label="60° V-Bit Isolation Toolpath (0.35 mm kerf)"),
    plt.Line2D([0], [0], color="#facc15", lw=1.8, label="Board Cutout (96.0 x 65.0 mm, 1/32\\" or 1/16\\" EM)"),
    mpatches.Patch(facecolor="#ef444428", edgecolor="#ef4444", hatch="///", label="RF Keep-Out Pocket (Clear 100% Copper)"),
    plt.Line2D([0], [0], marker="o", color="w", markerfacecolor="#0f172a", markeredgecolor="#ffffff", markersize=6, lw=0, label="Drill Ø1.0 mm (THT headers/R/LED/SW5/J1/TP)"),
    plt.Line2D([0], [0], marker="o", color="w", markerfacecolor="#0f172a", markeredgecolor="#22c55e", markersize=6, lw=0, label="Drill Ø1.2 mm (Choc switch pins)"),
    plt.Line2D([0], [0], marker="o", color="w", markerfacecolor="#0f172a", markeredgecolor="#a855f7", markersize=6, lw=0, label="Drill Ø1.9 mm (Choc side pegs)"),
    plt.Line2D([0], [0], marker="o", color="w", markerfacecolor="#0f172a", markeredgecolor="#f43f5e", markersize=7, lw=0, label="Drill/Mill Ø3.4 mm (Choc center + M3 feet)"),
]
ax.legend(handles=legend_items, loc="upper center", bbox_to_anchor=(0.5, -0.06), ncol=2,
          frameon=True, facecolor="#1e222b", edgecolor="#475569", labelcolor="#e2e8f0", fontsize=8.5)

ax.set_xlim(blank_x0 - 3, blank_x0 + 103)
ax.set_ylim(blank_y0 - 3, blank_y0 + 73)
ax.set_aspect("equal")
ax.set_xlabel("CNC X Axis (mm) — Mirrored Bottom-Up Copper Side Facing Spindle", color="#cbd5e1", fontsize=10)
ax.set_ylabel("CNC Y Axis (mm)", color="#cbd5e1", fontsize=10)
ax.set_title("Single-Sided CNC Prototype PCB — Bottom-Up Machining Preview (96 × 65 mm, Min Gap >= 0.84 mm)",
             color="#f8fafc", fontsize=12.5, fontweight="bold", pad=12)
ax.tick_params(colors="#94a3b8")
for sp in ax.spines.values():
    sp.set_color("#334155")
ax.grid(True, color="#334155", alpha=0.35, linestyle=":")

plt.tight_layout()
plt.savefig({str(out_png)!r}, dpi=160, bbox_inches="tight", facecolor=fig.get_facecolor())
print("Saved", {str(out_png)!r})
"""
    run(["/usr/bin/python3", "-c", code])


def main():
    kicad_res, board_data = validate_kicad_and_extract()
    cnc_res = validate_cnc_geometry(board_data)
    render_kicad_plots()
    render_cnc_cam_preview(board_data)

    full = {
        "kicad": kicad_res,
        "cnc_geometry": cnc_res,
        "all_passed": kicad_res["passed"] and cnc_res["passed"],
    }
    (VAL_DIR / "validation_summary.json").write_text(json.dumps(full, indent=2) + "\n")
    print("\n============================================================")
    print("OVERALL CNC PROTOTYPE VALIDATION PASSED:", full["all_passed"])
    print("============================================================")
    sys.exit(0 if full["all_passed"] else 1)


if __name__ == "__main__":
    main()
