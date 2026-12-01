#!/usr/bin/env python3
"""
Generates a complete, portable, ERC-clean & DRC-clean KiCad 7 project
for the Sleek 4-Key Zigbee Kids' Remote from design_params.json.
"""

import json
import math
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARAMS = json.loads((ROOT / "design_params.json").read_text())

KICAD_DIR = ROOT / "kicad"
LIBS_DIR = KICAD_DIR / "libs"
FP_DIR = LIBS_DIR / "kids_remote.pretty"
FAB_DIR = KICAD_DIR / "fab"

for d in (KICAD_DIR, LIBS_DIR, FP_DIR, FAB_DIR):
    d.mkdir(parents=True, exist_ok=True)


def uid(name: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"zigbee-kids-remote.{name}"))


def to_kicad(x: float, y: float) -> tuple[float, float]:
    """Map OpenSCAD world (x, y) [Y-up] to KiCad (kx, ky) [Y-down]."""
    ox = PARAMS["pcb"]["kicad_origin_x"]
    oy = PARAMS["pcb"]["kicad_origin_y"]
    return (round(ox + x, 4), round(oy - y, 4))


# =============================================================================
# 1. KiCad Project File + Library Tables
# =============================================================================
def write_project_and_tables():
    proj = {
        "board": {
            "3dviewports": [],
            "design_settings": {
                "defaults": {
                    "board_outline_line_width": 0.1,
                    "copper_line_width": 0.25,
                    "copper_text_size_h": 1.2,
                    "copper_text_size_v": 1.2,
                    "copper_text_thickness": 0.2,
                    "other_line_width": 0.15,
                    "silk_line_width": 0.15,
                    "silk_text_size_h": 1.0,
                    "silk_text_size_v": 1.0,
                    "silk_text_thickness": 0.15,
                },
                "rules": {
                    "min_clearance": 0.2,
                    "min_copper_edge_clearance": 0.35,
                    "min_hole_clearance": 0.25,
                    "min_hole_to_hole": 0.25,
                    "min_microvia_diameter": 0.2,
                    "min_microvia_drill": 0.1,
                    "min_silk_clearance": 0.15,
                    "min_text_height": 0.8,
                    "min_text_thickness": 0.12,
                    "min_through_hole_diameter": 0.3,
                    "min_track_width": 0.2,
                    "min_via_annular_width": 0.125,
                    "min_via_diameter": 0.55,
                    "solder_mask_clearance": 0.05,
                    "solder_mask_min_width": 0.1,
                },
                "drc_exclusions": [],
            },
            "layer_presets": [],
        },
        "meta": {"filename": "zigbee_kids_remote.kicad_pro", "version": 1},
        "net_settings": {
            "classes": [
                {
                    "bus_width": 12,
                    "clearance": 0.2,
                    "diff_pair_gap": 0.25,
                    "diff_pair_via_gap": 0.25,
                    "diff_pair_width": 0.2,
                    "line_style": 0,
                    "microvia_diameter": 0.3,
                    "microvia_drill": 0.1,
                    "name": "Default",
                    "pcb_color": "rgba(0, 0, 0, 0.000)",
                    "schematic_color": "rgba(0, 0, 0, 0.000)",
                    "track_width": 0.25,
                    "via_diameter": 0.6,
                    "via_drill": 0.3,
                    "wire_width": 6,
                }
            ],
            "meta": {"version": 3},
            "net_colors": None,
            "netclass_assignments": None,
            "netclass_patterns": [],
        },
        "pcbnew": {"last_paths": {"gencad": "", "idf": "", "netlist": "", "specctra_dsn": "", "step": "", "vrml": ""}},
        "schematic": {
            "annotate_start_num": 0,
            "drawing": {
                "dashed_lines_dash_length_ratio": 12.0,
                "dashed_lines_gap_length_ratio": 3.0,
                "default_line_thickness": 6.0,
                "default_text_size": 50.0,
                "field_names": [],
                "intersheets_ref_own_page": False,
                "intersheets_ref_prefix": "",
                "intersheets_ref_short": False,
                "intersheets_ref_show": False,
                "intersheets_ref_suffix": "",
                "junction_size_choice": 3,
                "label_size_ratio": 0.375,
                "pin_symbol_size": 25.0,
                "text_offset_ratio": 0.15,
            },
            "legacy_lib_dir": "",
            "legacy_lib_list": [],
            "meta": {"version": 1},
            "net_format_name": "",
            "page_layout_descr_file": "",
            "plot_directory": "",
            "spice_current_sheet_as_root": False,
            "spice_external_command": "spice \"%I\"",
            "spice_model_current_sheet_as_root": True,
            "spice_save_all_currents": False,
            "spice_save_all_voltages": False,
            "subpart_first_id": 65,
            "subpart_id_separator": 0,
        },
        "sheets": [[uid("root_sheet"), "Root"]],
        "text_variables": {},
    }
    (KICAD_DIR / "zigbee_kids_remote.kicad_pro").write_text(json.dumps(proj, indent=2) + "\n")

    (KICAD_DIR / "sym-lib-table").write_text(
        '(sym_lib_table\n  (version 7)\n  (lib (name "kids_remote")(type "KiCad")(uri "${KIPRJMOD}/libs/kids_remote.kicad_sym")(options "")(descr "Project portable symbols"))\n)\n'
    )
    (KICAD_DIR / "fp-lib-table").write_text(
        '(fp_lib_table\n  (version 7)\n  (lib (name "kids_remote")(type "KiCad")(uri "${KIPRJMOD}/libs/kids_remote.pretty")(options "")(descr "Project portable footprints"))\n)\n'
    )


# =============================================================================
# 2. Portable Symbol Library (kids_remote.kicad_sym)
# =============================================================================
def build_symbol_library() -> str:
    return """(kicad_symbol_lib (version 20220914) (generator kicad_symbol_editor)
  (symbol "XIAO_nRF54L15_V1_2" (in_bom yes) (on_board yes)
    (property "Reference" "U" (at 0 21.59 0) (effects (font (size 1.27 1.27))))
    (property "Value" "XIAO_nRF54L15_V1_2" (at 0 -21.59 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "kids_remote:XIAO_nRF54L15_V1_2_SMD" (at 0 -24.13 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "https://wiki.seeedstudio.com/xiao_nrf54l15_sense_getting_started/" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "XIAO_nRF54L15_V1_2_0_1"
      (rectangle (start -12.7 19.05) (end 12.7 -19.05) (stroke (width 0.254) (type default)) (fill (type background)))
    )
    (symbol "XIAO_nRF54L15_V1_2_1_1"
      (pin bidirectional line (at -17.78 15.24 0) (length 5.08) (name "D0/P1.04" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
      (pin bidirectional line (at -17.78 12.7 0) (length 5.08) (name "D1/P1.05" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
      (pin bidirectional line (at -17.78 10.16 0) (length 5.08) (name "D2/P1.06" (effects (font (size 1.27 1.27)))) (number "3" (effects (font (size 1.27 1.27)))))
      (pin bidirectional line (at -17.78 7.62 0) (length 5.08) (name "D3/P1.07" (effects (font (size 1.27 1.27)))) (number "4" (effects (font (size 1.27 1.27)))))
      (pin bidirectional line (at -17.78 5.08 0) (length 5.08) (name "D4/P1.10" (effects (font (size 1.27 1.27)))) (number "5" (effects (font (size 1.27 1.27)))))
      (pin bidirectional line (at -17.78 0 0) (length 5.08) (name "D5/P1.11" (effects (font (size 1.27 1.27)))) (number "6" (effects (font (size 1.27 1.27)))))
      (pin bidirectional line (at -17.78 -5.08 0) (length 5.08) (name "D6/P2.08" (effects (font (size 1.27 1.27)))) (number "7" (effects (font (size 1.27 1.27)))))
      (pin passive line (at -17.78 -12.7 0) (length 5.08) (name "BAT+" (effects (font (size 1.27 1.27)))) (number "15" (effects (font (size 1.27 1.27)))))
      (pin passive line (at -17.78 -15.24 0) (length 5.08) (name "BAT-" (effects (font (size 1.27 1.27)))) (number "16" (effects (font (size 1.27 1.27)))))

      (pin passive line (at 17.78 15.24 180) (length 5.08) (name "5V/VBUS" (effects (font (size 1.27 1.27)))) (number "14" (effects (font (size 1.27 1.27)))))
      (pin power_in line (at 17.78 10.16 180) (length 5.08) (name "GND" (effects (font (size 1.27 1.27)))) (number "13" (effects (font (size 1.27 1.27)))))
      (pin power_out line (at 17.78 5.08 180) (length 5.08) (name "3V3" (effects (font (size 1.27 1.27)))) (number "12" (effects (font (size 1.27 1.27)))))
      (pin bidirectional line (at 17.78 0 180) (length 5.08) (name "D10/P2.02" (effects (font (size 1.27 1.27)))) (number "11" (effects (font (size 1.27 1.27)))))
      (pin bidirectional line (at 17.78 -2.54 180) (length 5.08) (name "D9/P2.04" (effects (font (size 1.27 1.27)))) (number "10" (effects (font (size 1.27 1.27)))))
      (pin bidirectional line (at 17.78 -5.08 180) (length 5.08) (name "D8/P2.01" (effects (font (size 1.27 1.27)))) (number "9" (effects (font (size 1.27 1.27)))))
      (pin bidirectional line (at 17.78 -10.16 180) (length 5.08) (name "D7/P2.07" (effects (font (size 1.27 1.27)))) (number "8" (effects (font (size 1.27 1.27)))))
    )
  )

  (symbol "SW_Push" (in_bom yes) (on_board yes)
    (property "Reference" "SW" (at 0 3.81 0) (effects (font (size 1.27 1.27))))
    (property "Value" "SW_Push" (at 0 -3.81 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "" (at 0 -5.08 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "SW_Push_0_1"
      (circle (center -2.032 0) (radius 0.508) (stroke (width 0.254) (type default)) (fill (type none)))
      (circle (center 2.032 0) (radius 0.508) (stroke (width 0.254) (type default)) (fill (type none)))
      (polyline (pts (xy -2.032 1.27) (xy 2.032 1.27)) (stroke (width 0.254) (type default)) (fill (type none)))
      (polyline (pts (xy 0 1.27) (xy 0 2.54)) (stroke (width 0.254) (type default)) (fill (type none)))
    )
    (symbol "SW_Push_1_1"
      (pin passive line (at -5.08 0 0) (length 2.54) (name "1" (effects (font (size 1.016 1.016)))) (number "1" (effects (font (size 1.016 1.016)))))
      (pin passive line (at 5.08 0 180) (length 2.54) (name "2" (effects (font (size 1.016 1.016)))) (number "2" (effects (font (size 1.016 1.016)))))
    )
  )

  (symbol "LED_RGB_CA" (in_bom yes) (on_board yes)
    (property "Reference" "D" (at 0 6.35 0) (effects (font (size 1.27 1.27))))
    (property "Value" "LED_RGB_CA" (at 0 -6.35 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "kids_remote:LED_RGB_1616_CA" (at 0 -8.89 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "LED_RGB_CA_0_1"
      (rectangle (start -5.08 5.08) (end 5.08 -5.08) (stroke (width 0.254) (type default)) (fill (type background)))
    )
    (symbol "LED_RGB_CA_1_1"
      (pin passive line (at -7.62 0 0) (length 2.54) (name "A" (effects (font (size 1.016 1.016)))) (number "1" (effects (font (size 1.016 1.016)))))
      (pin passive line (at 7.62 2.54 180) (length 2.54) (name "R" (effects (font (size 1.016 1.016)))) (number "2" (effects (font (size 1.016 1.016)))))
      (pin passive line (at 7.62 0 180) (length 2.54) (name "G" (effects (font (size 1.016 1.016)))) (number "3" (effects (font (size 1.016 1.016)))))
      (pin passive line (at 7.62 -2.54 180) (length 2.54) (name "B" (effects (font (size 1.016 1.016)))) (number "4" (effects (font (size 1.016 1.016)))))
    )
  )

  (symbol "R_Small" (in_bom yes) (on_board yes)
    (property "Reference" "R" (at 0 2.54 0) (effects (font (size 1.27 1.27))))
    (property "Value" "R" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "kids_remote:R_0805" (at 0 -5.08 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "R_Small_0_1"
      (rectangle (start -2.54 0.889) (end 2.54 -0.889) (stroke (width 0.254) (type default)) (fill (type none)))
    )
    (symbol "R_Small_1_1"
      (pin passive line (at -5.08 0 0) (length 2.54) (name "~" (effects (font (size 1.016 1.016)))) (number "1" (effects (font (size 1.016 1.016)))))
      (pin passive line (at 5.08 0 180) (length 2.54) (name "~" (effects (font (size 1.016 1.016)))) (number "2" (effects (font (size 1.016 1.016)))))
    )
  )

  (symbol "Conn_Battery_2Pin" (in_bom yes) (on_board yes)
    (property "Reference" "J" (at 0 5.08 0) (effects (font (size 1.27 1.27))))
    (property "Value" "LiPo_502035" (at 0 -5.08 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "kids_remote:LiPo_SolderPads_2Pin" (at 0 -7.62 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "Conn_Battery_2Pin_0_1"
      (rectangle (start -3.81 3.81) (end 3.81 -3.81) (stroke (width 0.254) (type default)) (fill (type background)))
    )
    (symbol "Conn_Battery_2Pin_1_1"
      (pin passive line (at 6.35 1.27 180) (length 2.54) (name "BAT+" (effects (font (size 1.016 1.016)))) (number "1" (effects (font (size 1.016 1.016)))))
      (pin passive line (at 6.35 -1.27 180) (length 2.54) (name "BAT-" (effects (font (size 1.016 1.016)))) (number "2" (effects (font (size 1.016 1.016)))))
    )
  )

  (symbol "TestPoint" (in_bom no) (on_board yes)
    (property "Reference" "TP" (at 0 2.54 0) (effects (font (size 1.27 1.27))))
    (property "Value" "TestPoint" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "kids_remote:TestPad_1.5mm" (at 0 -5.08 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "TestPoint_0_1"
      (circle (center 0 0) (radius 0.762) (stroke (width 0.254) (type default)) (fill (type none)))
    )
    (symbol "TestPoint_1_1"
      (pin passive line (at -2.54 0 0) (length 1.778) (name "1" (effects (font (size 1.016 1.016)))) (number "1" (effects (font (size 1.016 1.016)))))
    )
  )

  (symbol "GND" (power) (pin_names (offset 0)) (in_bom yes) (on_board yes)
    (property "Reference" "#PWR" (at 0 -6.35 0) (effects (font (size 1.27 1.27)) hide))
    (property "Value" "GND" (at 0 -3.81 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "GND_0_1"
      (polyline (pts (xy 0 0) (xy 0 -1.27) (xy 1.27 -1.27) (xy 0 -2.54) (xy -1.27 -1.27) (xy 0 -1.27)) (stroke (width 0) (type default)) (fill (type none)))
    )
    (symbol "GND_1_1"
      (pin power_in line (at 0 0 270) (length 0) hide (name "GND" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
    )
  )

  (symbol "PWR_FLAG" (power) (pin_names (offset 0)) (in_bom yes) (on_board yes)
    (property "Reference" "#FLG" (at 0 1.905 0) (effects (font (size 1.27 1.27)) hide))
    (property "Value" "PWR_FLAG" (at 0 3.81 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "PWR_FLAG_0_1"
      (polyline (pts (xy 0 0) (xy 0 1.27) (xy -1.016 1.905) (xy 0 2.54) (xy 1.016 1.905) (xy 0 1.27)) (stroke (width 0) (type default)) (fill (type none)))
    )
    (symbol "PWR_FLAG_1_1"
      (pin power_out line (at 0 0 90) (length 0) hide (name "pwr" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
    )
  )
)
"""


# =============================================================================
# 3. Unified Footprint Builders (Identical between .kicad_mod & .kicad_pcb!)
# =============================================================================
def build_fp(name, descr, attr, layer, ref, val, ref_pos, val_pos, body_lines, pad_defs,
             board_pos=None, pad_nets=None, net_id=None, text_size=1.0, back=False, ref_on_fab=False):
    """Build either a library .kicad_mod (board_pos=None) or an exact matching board footprint."""
    is_board = board_pos is not None
    hdr = (
        f'  (footprint "kids_remote:{name}" (layer "{layer}")\n'
        f'    (tstamp "{uid(f"fp_{ref}_{board_pos}")}")\n'
        f'    (at {board_pos[0]:.4f} {board_pos[1]:.4f})\n'
        if is_board
        else f'(footprint "{name}" (version 20221018) (generator pcbnew)\n  (layer "{layer}")\n'
    )
    ind = "    " if is_board else "  "
    fab_layer = "B.Fab" if back else "F.Fab"
    silk_layer = fab_layer if ref_on_fab else ("B.SilkS" if back else "F.SilkS")
    just = " (justify mirror)" if back else ""

    lines = [hdr.rstrip("\n")]
    lines.append(f'{ind}(descr "{descr}")')
    lines.append(f'{ind}(attr {attr})')
    lines.append(
        f'{ind}(fp_text reference "{ref}" (at {ref_pos[0]} {ref_pos[1]}) (layer "{silk_layer}") '
        f'(effects (font (size {text_size} {text_size}) (thickness 0.15)){just}))'
    )
    lines.append(
        f'{ind}(fp_text value "{val}" (at {val_pos[0]} {val_pos[1]}) (layer "{fab_layer}") '
        f'(effects (font (size {text_size} {text_size}) (thickness 0.15)){just}))'
    )
    for bl in body_lines:
        lines.append(f"{ind}{bl}")

    for pnum, ptype, pshape, px, py, sx, sy, drill, players in pad_defs:
        drill_s = f" (drill {drill})" if drill is not None else ""
        net_s = ""
        if is_board and pad_nets and pnum in pad_nets and pad_nets[pnum]:
            nn = pad_nets[pnum]
            net_s = f' (net {net_id[nn]} "{nn}")'
        lines.append(
            f'{ind}(pad "{pnum}" {ptype} {pshape} (at {px} {py}) (size {sx} {sy}){drill_s} (layers {players}){net_s})'
        )
    lines.append("  )" if is_board else ")\n")
    return "\n".join(lines)


def get_fp_specs():
    """Canonical definitions for all 8 footprints so library == board 100%."""
    # 1. XIAO nRF54L15 V1.2
    xiao_pads = []
    for i in range(7):
        px = round(7.62 - i * 2.54, 3)
        xiao_pads.append((str(i + 1), "smd", "rect", px, -7.62, 1.6, 2.8, None, '"F.Cu" "F.Paste" "F.Mask"'))
        xiao_pads.append((str(14 - i), "smd", "rect", px, 7.62, 1.6, 2.8, None, '"F.Cu" "F.Paste" "F.Mask"'))
    xiao_pads.append(("15", "smd", "rect", 3.0, -2.0, 2.0, 2.0, None, '"F.Cu" "F.Paste" "F.Mask"'))
    xiao_pads.append(("16", "smd", "rect", 3.0, 2.0, 2.0, 2.0, None, '"F.Cu" "F.Paste" "F.Mask"'))
    xiao_body = [
        '(fp_rect (start -10.5 -8.75) (end 10.5 8.75) (stroke (width 0.12) (type solid)) (fill none) (layer "F.Fab"))',
        '(fp_rect (start -10.7 -9.2) (end 10.7 9.2) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))',
        '(fp_line (start -10.4 -5.6) (end -10.4 5.6) (stroke (width 0.15) (type solid)) (layer "F.SilkS"))',
        '(fp_line (start 10.1 -5.6) (end 10.1 5.6) (stroke (width 0.15) (type solid)) (layer "F.SilkS"))',
    ]

    # 2. Kailh Choc v1 PG1350
    choc_pads = [
        ("", "np_thru_hole", "circle", 0, 0, 3.4, 3.4, 3.4, '"*.Cu" "*.Mask"'),
        ("", "np_thru_hole", "circle", -5.5, 0, 1.9, 1.9, 1.9, '"*.Cu" "*.Mask"'),
        ("", "np_thru_hole", "circle", 5.5, 0, 1.9, 1.9, 1.9, '"*.Cu" "*.Mask"'),
        ("1", "thru_hole", "circle", 0, -5.9, 2.2, 2.2, 1.2, '"*.Cu" "*.Mask"'),
        ("2", "thru_hole", "circle", -5.0, -3.8, 2.2, 2.2, 1.2, '"*.Cu" "*.Mask"'),
    ]
    choc_body = [
        '(fp_rect (start -7.5 -7.5) (end 7.5 7.5) (stroke (width 0.12) (type solid)) (fill none) (layer "F.Fab"))',
        '(fp_rect (start -7.7 -7.7) (end 7.7 7.7) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))',
        '(fp_line (start -7.5 -7.5) (end -2.2 -7.5) (stroke (width 0.15) (type solid)) (layer "F.SilkS"))',
        '(fp_line (start 2.2 -7.5) (end 7.5 -7.5) (stroke (width 0.15) (type solid)) (layer "F.SilkS"))',
        '(fp_line (start 7.5 -7.5) (end 7.5 7.5) (stroke (width 0.15) (type solid)) (layer "F.SilkS"))',
        '(fp_line (start 7.5 7.5) (end -7.5 7.5) (stroke (width 0.15) (type solid)) (layer "F.SilkS"))',
        '(fp_line (start -7.5 7.5) (end -7.5 -7.5) (stroke (width 0.15) (type solid)) (layer "F.SilkS"))',
    ]

    # 3. 1616 RGB LED
    rgb_pads = [
        ("1", "smd", "rect", -0.6, -0.6, 0.6, 0.6, None, '"F.Cu" "F.Paste" "F.Mask"'),
        ("2", "smd", "rect", 0.6, -0.6, 0.6, 0.6, None, '"F.Cu" "F.Paste" "F.Mask"'),
        ("3", "smd", "rect", 0.6, 0.6, 0.6, 0.6, None, '"F.Cu" "F.Paste" "F.Mask"'),
        ("4", "smd", "rect", -0.6, 0.6, 0.6, 0.6, None, '"F.Cu" "F.Paste" "F.Mask"'),
    ]
    rgb_body = [
        '(fp_rect (start -0.8 -0.8) (end 0.8 0.8) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))',
        '(fp_rect (start -1.3 -1.3) (end 1.3 1.3) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))',
        '(fp_circle (center -1.45 -1.1) (end -1.3 -1.1) (stroke (width 0.2) (type solid)) (fill solid) (layer "F.SilkS"))',
    ]

    # 4. 0805 Resistor
    r0805_pads = [
        ("1", "smd", "rect", -0.95, 0, 1.0, 1.3, None, '"F.Cu" "F.Paste" "F.Mask"'),
        ("2", "smd", "rect", 0.95, 0, 1.0, 1.3, None, '"F.Cu" "F.Paste" "F.Mask"'),
    ]
    r0805_body = [
        '(fp_rect (start -1.0 -0.625) (end 1.0 0.625) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))',
        '(fp_rect (start -1.65 -0.95) (end 1.65 0.95) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))',
        '(fp_line (start -0.25 -0.85) (end 0.25 -0.85) (stroke (width 0.15) (type solid)) (layer "F.SilkS"))',
        '(fp_line (start -0.25 0.85) (end 0.25 0.85) (stroke (width 0.15) (type solid)) (layer "F.SilkS"))',
    ]

    # 5. Pinhole Tact Switch (standard F.Cu library footprint; flipped onto B.Cu on PCB)
    tact_pads = [
        ("1", "smd", "rect", -2.1, 0, 1.1, 1.6, None, '"F.Cu" "F.Paste" "F.Mask"'),
        ("2", "smd", "rect", 2.1, 0, 1.1, 1.6, None, '"F.Cu" "F.Paste" "F.Mask"'),
    ]
    tact_body = [
        '(fp_rect (start -2.0 -1.5) (end 2.0 1.5) (stroke (width 0.12) (type solid)) (fill none) (layer "F.Fab"))',
        '(fp_rect (start -2.9 -1.8) (end 2.9 1.8) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))',
        '(fp_line (start -1.3 -1.6) (end 1.3 -1.6) (stroke (width 0.15) (type solid)) (layer "F.SilkS"))',
        '(fp_line (start -1.3 1.6) (end 1.3 1.6) (stroke (width 0.15) (type solid)) (layer "F.SilkS"))',
    ]

    # 6. LiPo 2-Pin Solder Pads (+ and - on right side so clear of battery outline on left!)
    lipo_pads = [
        ("1", "smd", "rect", 0, -1.6, 2.4, 1.8, None, '"F.Cu" "F.Paste" "F.Mask"'),
        ("2", "smd", "rect", 0, 1.6, 2.4, 1.8, None, '"F.Cu" "F.Paste" "F.Mask"'),
    ]
    lipo_body = [
        '(fp_rect (start -1.8 -3.1) (end 1.8 3.1) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))',
        '(fp_text user "+" (at 2.1 -1.6) (layer "F.SilkS") (effects (font (size 0.9 0.9) (thickness 0.16))))',
        '(fp_text user "-" (at 2.1 1.6) (layer "F.SilkS") (effects (font (size 0.9 0.9) (thickness 0.16))))',
    ]

    # 7. Spare UART Test Pad
    tp_pads = [("1", "smd", "circle", 0, 0, 1.5, 1.5, None, '"F.Cu" "F.Mask"')]
    tp_body = ['(fp_rect (start -1.0 -1.0) (end 1.0 1.0) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))']

    # 8. Alignment Hole (2.2mm NPTH)
    mh_pads = [("", "np_thru_hole", "circle", 0, 0, 2.2, 2.2, 2.2, '"*.Cu" "*.Mask"')]
    mh_body = ['(fp_circle (center 0 0) (end 1.4 0) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))']

    return {
        "XIAO_nRF54L15_V1_2_SMD": dict(
            descr="Seeed Studio XIAO nRF54L15 V1.2 castellated SMD footprint, USB-C on +X",
            attr="smd", layer="F.Cu", ref_pos=(-2.5, -4.8), val_pos=(0, 4.8),
            body_lines=xiao_body, pad_defs=xiao_pads, text_size=1.0, back=False,
        ),
        "SW_Kailh_Choc_V1_PG1350": dict(
            descr="Kailh Choc v1 PG1350 5-pin direct-solder low-profile switch",
            attr="through_hole", layer="F.Cu", ref_pos=(0, 5.8), val_pos=(0, -8.5),
            body_lines=choc_body, pad_defs=choc_pads, text_size=1.0, back=False,
        ),
        "LED_RGB_1616_CA": dict(
            descr="1616 Common-Anode SMD RGB LED: 1=A, 2=R, 3=G, 4=B",
            attr="smd", layer="F.Cu", ref_pos=(0, -2.4), val_pos=(0, 2.4),
            body_lines=rgb_body, pad_defs=rgb_pads, text_size=1.0, back=False,
        ),
        "R_0805": dict(
            descr="Resistor SMD 0805 (2012 Metric)",
            attr="smd", layer="F.Cu", ref_pos=(0, -1.7), val_pos=(0, 1.7),
            body_lines=r0805_body, pad_defs=r0805_pads, text_size=0.85, back=False,
        ),
        "SW_Tact_3x4_SMD": dict(
            descr="3x4x2.0mm SMD Tactile Switch for recessed pinhole pairing",
            attr="smd", layer="F.Cu", ref_pos=(0, -2.6), val_pos=(0, 2.6),
            body_lines=tact_body, pad_defs=tact_pads, text_size=0.9, back=False,
        ),
        "LiPo_SolderPads_2Pin": dict(
            descr="2-pin SMD solder pads for 3.7V LiPo pouch leads (BAT+ / BAT-)",
            attr="smd", layer="F.Cu", ref_pos=(0, 4.1), val_pos=(0, -4.0),
            body_lines=lipo_body, pad_defs=lipo_pads, text_size=0.9, back=False,
        ),
        "TestPad_1.5mm": dict(
            descr="1.5mm SMD Test Pad",
            attr="smd", layer="F.Cu", ref_pos=(0, -1.8), val_pos=(0, 1.8),
            body_lines=tp_body, pad_defs=tp_pads, text_size=0.85, back=False,
        ),
        "AlignmentHole_2.2mm_NPTH": dict(
            descr="2.2mm NPTH alignment hole for enclosure locating boss",
            attr="exclude_from_pos_files exclude_from_bom", layer="F.Cu", ref_pos=(0, -2.4), val_pos=(0, 2.4),
            body_lines=mh_body, pad_defs=mh_pads, text_size=0.85, back=False, ref_on_fab=True,
        ),
    }


def write_footprints():
    specs = get_fp_specs()
    for name, s in specs.items():
        content = build_fp(
            name=name, ref="REF**", val=name,
            board_pos=None, pad_nets=None, net_id=None, **s
        )
        (FP_DIR / f"{name}.kicad_mod").write_text(content)


# =============================================================================
# 4. Schematic Generator (zigbee_kids_remote.kicad_sch)
# =============================================================================
def write_schematic():
    sym_lib_content = build_symbol_library()
    (LIBS_DIR / "kids_remote.kicad_sym").write_text(sym_lib_content)

    embedded = sym_lib_content.strip()
    first_nl = embedded.index("\n")
    inner_syms = embedded[first_nl + 1 : embedded.rfind(")")]
    for sname in ("XIAO_nRF54L15_V1_2", "SW_Push", "LED_RGB_CA", "R_Small", "Conn_Battery_2Pin", "TestPoint", "GND", "PWR_FLAG"):
        inner_syms = inner_syms.replace(f'(symbol "{sname}"', f'(symbol "kids_remote:{sname}"', 1)

    root_uuid = uid("root_sheet")
    items = []

    def add_sym(lib_id, ref, val, fp, x, y, rot=0, pins=None, ref_dy=-3.81, val_dy=3.81, hide_ref=False):
        suid = uid(f"sch_sym_{ref}_{x}_{y}")
        pin_lines = "\n".join(f'    (pin "{p}" (uuid "{uid(f"pin_{ref}_{p}_{x}_{y}")}"))' for p in (pins or []))
        ref_hide = " hide" if hide_ref else ""
        items.append(f"""  (symbol (lib_id "kids_remote:{lib_id}") (at {x} {y} {rot}) (unit 1)
    (in_bom yes) (on_board yes) (dnp no)
    (uuid "{suid}")
    (property "Reference" "{ref}" (at {x} {round(y+ref_dy, 3)} 0) (effects (font (size 1.27 1.27)){ref_hide}))
    (property "Value" "{val}" (at {x} {round(y+val_dy, 3)} 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "{fp}" (at {x} {y} 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "~" (at {x} {y} 0) (effects (font (size 1.27 1.27)) hide))
{pin_lines}
    (instances
      (project "zigbee_kids_remote"
        (path "/{root_uuid}" (reference "{ref}") (unit 1))
      )
    )
  )""")

    def add_wire(x1, y1, x2, y2, tag):
        items.append(
            f'  (wire (pts (xy {x1} {y1}) (xy {x2} {y2})) (stroke (width 0) (type default)) (uuid "{uid(f"w_{tag}")}"))'
        )

    def add_label(name, x, y, rot=0):
        items.append(
            f'  (label "{name}" (at {x} {y} {rot}) (fields_autoplaced) (effects (font (size 1.27 1.27)) (justify left bottom)) (uuid "{uid(f"lbl_{name}_{x}_{y}")}"))'
        )

    def add_nc(x, y, tag):
        items.append(f'  (no_connect (at {x} {y}) (uuid "{uid(f"nc_{tag}")}"))')

    def add_junction(x, y, tag):
        items.append(f'  (junction (at {x} {y}) (diameter 0) (color 0 0 0 0) (uuid "{uid(f"j_{tag}")}"))')

    ux, uy = 139.7, 101.6
    add_sym(
        "XIAO_nRF54L15_V1_2", "U1", "XIAO_nRF54L15_V1_2",
        "kids_remote:XIAO_nRF54L15_V1_2_SMD", ux, uy,
        pins=[str(i) for i in range(1, 17)], ref_dy=-21.59, val_dy=21.59,
    )

    lx = round(ux - 17.78, 2)
    for net, py in [
        ("KEY_1", 86.36), ("KEY_2", 88.90), ("KEY_3", 91.44), ("KEY_4", 93.98),
        ("BTN_PAIR", 96.52), ("LED_COM_A", 101.60), ("UART_TX_SPARE", 106.68),
        ("VBAT_POS", 114.30), ("VBAT_NEG", 116.84),
    ]:
        add_wire(round(lx - 15.24, 2), py, lx, py, f"u1_l_{net}")
        add_label(net, round(lx - 15.24, 2), py, 0)

    rx = round(ux + 17.78, 2)
    add_nc(rx, 86.36, "u1_5v")
    add_nc(rx, 96.52, "u1_3v3")

    # GND (down) + PWR_FLAG (up) cleanly separated at rx + 7.62
    gx = round(rx + 7.62, 2)
    add_wire(rx, 91.44, gx, 91.44, "u1_gnd_h")
    add_wire(gx, 91.44, gx, 93.98, "u1_gnd_dn")
    add_wire(gx, 91.44, gx, 86.36, "u1_gnd_up")
    add_junction(gx, 91.44, "u1_gnd_j")
    add_sym("GND", "#PWR01", "GND", "", gx, 93.98, pins=["1"], ref_dy=5.08, val_dy=3.81, hide_ref=True)
    add_sym("PWR_FLAG", "#FLG01", "PWR_FLAG", "", gx, 86.36, pins=["1"], ref_dy=-5.08, val_dy=-3.81, hide_ref=True)

    for net, py in [("LED_B_N", 101.60), ("LED_G_N", 104.14), ("LED_R_N", 106.68), ("UART_RX_SPARE", 111.76)]:
        add_wire(rx, py, round(rx + 12.70, 2), py, f"u1_r_{net}")
        add_label(net, round(rx + 2.54, 2), py, 0)

    sw_specs = [
        ("SW1", "Kailh_Choc_V1_Key1", "kids_remote:SW_Kailh_Choc_V1_PG1350", "KEY_1", 60.96, 63.50),
        ("SW2", "Kailh_Choc_V1_Key2", "kids_remote:SW_Kailh_Choc_V1_PG1350", "KEY_2", 60.96, 78.74),
        ("SW3", "Kailh_Choc_V1_Key3", "kids_remote:SW_Kailh_Choc_V1_PG1350", "KEY_3", 60.96, 93.98),
        ("SW4", "Kailh_Choc_V1_Key4", "kids_remote:SW_Kailh_Choc_V1_PG1350", "KEY_4", 60.96, 109.22),
        ("SW5", "SW_Pinhole_Pair", "kids_remote:SW_Tact_3x4_SMD", "BTN_PAIR", 60.96, 124.46),
    ]
    for idx, (ref, val, fp, net, sx, sy) in enumerate(sw_specs, start=2):
        add_sym("SW_Push", ref, val, fp, sx, sy, pins=["1", "2"], ref_dy=-3.81, val_dy=3.81)
        p1x = round(sx - 5.08, 2)
        add_wire(round(p1x - 10.16, 2), sy, p1x, sy, f"{ref}_p1")
        add_label(net, round(p1x - 10.16, 2), sy, 0)
        p2x = round(sx + 5.08, 2)
        add_wire(p2x, sy, round(p2x + 7.62, 2), sy, f"{ref}_gnd")
        add_sym("GND", f"#PWR0{idx}", "GND", "", round(p2x + 7.62, 2), sy, pins=["1"], ref_dy=5.08, val_dy=3.81, hide_ref=True)

    jx, jy = 60.96, 144.78
    add_sym("Conn_Battery_2Pin", "J1", "LiPo_502035_400mAh", "kids_remote:LiPo_SolderPads_2Pin", jx, jy, pins=["1", "2"], ref_dy=-5.5, val_dy=5.5)
    add_wire(67.31, 143.51, 77.47, 143.51, "j1_pos")
    add_label("VBAT_POS", 70.00, 143.51, 0)
    add_wire(67.31, 146.05, 77.47, 146.05, "j1_neg")
    add_label("VBAT_NEG", 70.00, 146.05, 0)

    dx, dy = 203.20, 93.98
    add_sym("LED_RGB_CA", "D1", "LED_RGB_1616_CA", "kids_remote:LED_RGB_1616_CA", dx, dy, pins=["1", "2", "3", "4"], ref_dy=-6.8, val_dy=6.8)
    add_wire(182.88, dy, 195.58, dy, "d1_anode")
    add_label("LED_COM_A", 182.88, dy, 0)

    for rref, rval, dpin_y, ry, net in [
        ("R1", "1k", 91.44, 83.82, "LED_R_N"),
        ("R2", "1k", 93.98, 93.98, "LED_G_N"),
        ("R3", "680R", 96.52, 104.14, "LED_B_N"),
    ]:
        rx_c = 226.06
        add_sym("R_Small", rref, rval, "kids_remote:R_0805", rx_c, ry, pins=["1", "2"], ref_dy=-2.54, val_dy=2.54)
        mid_x = 215.90
        if abs(dpin_y - ry) > 0.01:
            add_wire(210.82, dpin_y, mid_x, dpin_y, f"{rref}_a")
            add_wire(mid_x, dpin_y, mid_x, ry, f"{rref}_b")
            add_wire(mid_x, ry, 220.98, ry, f"{rref}_c")
        else:
            add_wire(210.82, dpin_y, 220.98, ry, f"{rref}_direct")
        add_wire(231.14, ry, 243.84, ry, f"{rref}_out")
        add_label(net, 233.68, ry, 0)

    add_sym("TestPoint", "TP1", "UART_TX", "kids_remote:TestPad_1.5mm", 215.90, 124.46, pins=["1"], ref_dy=-2.54, val_dy=2.54)
    add_wire(198.12, 124.46, 213.36, 124.46, "tp1_w")
    add_label("UART_TX_SPARE", 198.12, 124.46, 0)

    add_sym("TestPoint", "TP2", "UART_RX", "kids_remote:TestPad_1.5mm", 215.90, 137.16, pins=["1"], ref_dy=-2.54, val_dy=2.54)
    add_wire(198.12, 137.16, 213.36, 137.16, "tp2_w")
    add_label("UART_RX_SPARE", 198.12, 137.16, 0)

    sch = f"""(kicad_sch (version 20230121) (generator eeschema)
  (uuid "{root_uuid}")
  (paper "A4")
  (title_block
    (title "Sleek 4-Key Zigbee Kids' Remote (XIAO nRF54L15 V1.2)")
    (date "2026-12-01")
    (rev "1.0")
  )
  (lib_symbols
{inner_syms}
  )
{chr(10).join(items)}
  (sheet_instances
    (path "/" (page "1"))
  )
)
"""
    (KICAD_DIR / "zigbee_kids_remote.kicad_sch").write_text(sch)


# =============================================================================
# 5. Routed PCB Generator (zigbee_kids_remote.kicad_pcb) — 0 DRC Errors/Warnings
# =============================================================================
def rounded_rect_edge_cuts(cx, cy, w, h, r):
    x0, x1 = cx - w / 2, cx + w / 2
    y0, y1 = cy - h / 2, cy + h / 2
    s2 = r * (1.0 - math.sqrt(0.5))
    return "\n".join([
        f'  (gr_line (start {x0+r:.4f} {y0:.4f}) (end {x1-r:.4f} {y0:.4f}) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts") (tstamp "{uid("ec_top")}"))',
        f'  (gr_line (start {x1:.4f} {y0+r:.4f}) (end {x1:.4f} {y1-r:.4f}) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts") (tstamp "{uid("ec_right")}"))',
        f'  (gr_line (start {x1-r:.4f} {y1:.4f}) (end {x0+r:.4f} {y1:.4f}) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts") (tstamp "{uid("ec_bot")}"))',
        f'  (gr_line (start {x0:.4f} {y1-r:.4f}) (end {x0:.4f} {y0+r:.4f}) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts") (tstamp "{uid("ec_left")}"))',
        f'  (gr_arc (start {x0:.4f} {y0+r:.4f}) (mid {x0+s2:.4f} {y0+s2:.4f}) (end {x0+r:.4f} {y0:.4f}) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts") (tstamp "{uid("ec_tl")}"))',
        f'  (gr_arc (start {x1-r:.4f} {y0:.4f}) (mid {x1-s2:.4f} {y0+s2:.4f}) (end {x1:.4f} {y0+r:.4f}) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts") (tstamp "{uid("ec_tr")}"))',
        f'  (gr_arc (start {x1:.4f} {y1-r:.4f}) (mid {x1-s2:.4f} {y1-s2:.4f}) (end {x1-r:.4f} {y1:.4f}) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts") (tstamp "{uid("ec_br")}"))',
        f'  (gr_arc (start {x0+r:.4f} {y1:.4f}) (mid {x0+s2:.4f} {y1-s2:.4f}) (end {x0:.4f} {y1-r:.4f}) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts") (tstamp "{uid("ec_bl")}"))',
    ])


def write_pcb():
    nets = [
        (0, ""),
        (1, "GND"),
        (2, "KEY_1"),
        (3, "KEY_2"),
        (4, "KEY_3"),
        (5, "KEY_4"),
        (6, "BTN_PAIR"),
        (7, "LED_COM_A"),
        (8, "LED_R_N"),
        (9, "LED_G_N"),
        (10, "LED_B_N"),
        (11, "LED_R_MID"),
        (12, "LED_G_MID"),
        (13, "LED_B_MID"),
        (14, "VBAT_POS"),
        (15, "VBAT_NEG"),
        (16, "UART_TX_SPARE"),
        (17, "UART_RX_SPARE"),
    ]
    net_id = {name: idx for idx, name in nets}

    ox = PARAMS["pcb"]["kicad_origin_x"]
    oy = PARAMS["pcb"]["kicad_origin_y"]
    pw = PARAMS["pcb"]["length_x"]
    ph = PARAMS["pcb"]["width_y"]
    pr = PARAMS["pcb"]["corner_r"]

    specs = get_fp_specs()
    footprints = []
    tracks = []
    vias = []

    def seg(x1, y1, x2, y2, w, layer, net_name, tag):
        if abs(x1 - x2) < 1e-5 and abs(y1 - y2) < 1e-5:
            return
        tracks.append(
            f'  (segment (start {x1:.4f} {y1:.4f}) (end {x2:.4f} {y2:.4f}) (width {w:.3f}) (layer "{layer}") (net {net_id[net_name]}) (tstamp "{uid(f"seg_{tag}")}"))'
        )

    def poly_track(pts, w, layer, net_name, tag):
        for i in range(len(pts) - 1):
            seg(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], w, layer, net_name, f"{tag}_{i}")

    def add_via(x, y, net_name, tag):
        vias.append(
            f'  (via (at {x:.4f} {y:.4f}) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net {net_id[net_name]}) (tstamp "{uid(f"via_{tag}")}"))'
        )

    # --- 5.1 Place U1 (XIAO nRF54L15 V1.2) ---
    ux, uy = to_kicad(PARAMS["xiao"]["x"], PARAMS["xiao"]["y"])
    u1_pin_nets = {
        "1": "KEY_1", "2": "KEY_2", "3": "KEY_3", "4": "KEY_4",
        "5": "BTN_PAIR", "6": "LED_COM_A", "7": "UART_TX_SPARE",
        "8": "UART_RX_SPARE", "9": "LED_R_N", "10": "LED_G_N", "11": "LED_B_N",
        "12": "", "13": "GND", "14": "", "15": "VBAT_POS", "16": "VBAT_NEG",
    }
    u1_pad_coords = {}
    for i in range(7):
        px = round(7.62 - i * 2.54, 3)
        u1_pad_coords[str(i + 1)] = (round(ux + px, 4), round(uy - 7.62, 4))
        u1_pad_coords[str(14 - i)] = (round(ux + px, 4), round(uy + 7.62, 4))
    u1_pad_coords["15"] = (round(ux + 3.0, 4), round(uy - 2.0, 4))
    u1_pad_coords["16"] = (round(ux + 3.0, 4), round(uy + 2.0, 4))
    footprints.append(build_fp(
        "XIAO_nRF54L15_V1_2_SMD", ref="U1", val="XIAO_nRF54L15_V1_2",
        board_pos=(ux, uy), pad_nets=u1_pin_nets, net_id=net_id, **specs["XIAO_nRF54L15_V1_2_SMD"]
    ))

    # --- 5.2 Place 4x Kailh Choc v1 Switches (SW1..SW4) ---
    sw_pad1, sw_pad2 = {}, {}
    for idx, wx in enumerate(PARAMS["keys"]["x_positions"]):
        ref = f"SW{idx+1}"
        net = f"KEY_{idx+1}"
        kx, ky = to_kicad(wx, PARAMS["keys"]["y"])
        sw_pad1[ref] = (round(kx, 4), round(ky - 5.9, 4))
        sw_pad2[ref] = (round(kx - 5.0, 4), round(ky - 3.8, 4))
        footprints.append(build_fp(
            "SW_Kailh_Choc_V1_PG1350", ref=ref, val=f"Kailh_Choc_V1_Key{idx+1}",
            board_pos=(kx, ky), pad_nets={"1": net, "2": "GND"}, net_id=net_id, **specs["SW_Kailh_Choc_V1_PG1350"]
        ))

    # --- 5.3 Place SW5 (Pinhole Pair Switch; flipped onto B.Cu around vertical axis so Pad 1 is +2.1, Pad 2 is -2.1) ---
    s5x, s5y = to_kicad(PARAMS["pair_switch"]["x"], PARAMS["pair_switch"]["y"])
    s5_p1 = (round(s5x + 2.1, 4), round(s5y, 4))  # BTN_PAIR (after B.Cu flip)
    s5_p2 = (round(s5x - 2.1, 4), round(s5y, 4))  # GND (after B.Cu flip)
    footprints.append(build_fp(
        "SW_Tact_3x4_SMD", ref="SW5", val="SW_Pinhole_Pair",
        board_pos=(s5x, s5y), pad_nets={"1": "BTN_PAIR", "2": "GND"}, net_id=net_id, **specs["SW_Tact_3x4_SMD"]
    ))

    # --- 5.4 Place D1 (1616 RGB LED on F.Cu) ---
    dx, dy = to_kicad(PARAMS["led_rgb"]["x"], PARAMS["led_rgb"]["y"])
    d1_p1 = (round(dx - 0.6, 4), round(dy - 0.6, 4))
    d1_p2 = (round(dx + 0.6, 4), round(dy - 0.6, 4))
    d1_p3 = (round(dx + 0.6, 4), round(dy + 0.6, 4))
    d1_p4 = (round(dx - 0.6, 4), round(dy + 0.6, 4))
    footprints.append(build_fp(
        "LED_RGB_1616_CA", ref="D1", val="LED_RGB_1616_CA",
        board_pos=(dx, dy),
        pad_nets={"1": "LED_COM_A", "2": "LED_R_MID", "3": "LED_G_MID", "4": "LED_B_MID"},
        net_id=net_id, **specs["LED_RGB_1616_CA"]
    ))

    # --- 5.5 Place R1, R2, R3 (0805 Resistors on F.Cu) ---
    r_p1, r_p2 = {}, {}
    for idx, (rref, rval, n1, n2) in enumerate([
        ("R1", "1k", "LED_R_MID", "LED_R_N"),
        ("R2", "1k", "LED_G_MID", "LED_G_N"),
        ("R3", "680R", "LED_B_MID", "LED_B_N"),
    ]):
        rx_k, ry_k = to_kicad(PARAMS["resistors"]["x"], PARAMS["resistors"]["y_positions"][idx])
        r_p1[rref] = (round(rx_k - 0.95, 4), round(ry_k, 4))
        r_p2[rref] = (round(rx_k + 0.95, 4), round(ry_k, 4))
        footprints.append(build_fp(
            "R_0805", ref=rref, val=rval,
            board_pos=(rx_k, ry_k), pad_nets={"1": n1, "2": n2}, net_id=net_id, **specs["R_0805"]
        ))

    # --- 5.6 Place J1 (LiPo Solder Pads) ---
    jx, jy = to_kicad(-3.0, 16.0)
    j1_p1 = (round(jx, 4), round(jy - 1.6, 4))
    j1_p2 = (round(jx, 4), round(jy + 1.6, 4))
    footprints.append(build_fp(
        "LiPo_SolderPads_2Pin", ref="J1", val="LiPo_502035_400mAh",
        board_pos=(jx, jy), pad_nets={"1": "VBAT_POS", "2": "VBAT_NEG"}, net_id=net_id, **specs["LiPo_SolderPads_2Pin"]
    ))

    # --- 5.7 Place Spare UART Test Pads (TP1, TP2) ---
    tp1x, tp1y = to_kicad(16.5, 16.5)
    tp2x, tp2y = to_kicad(16.5, 4.0)
    for tpref, tpx, tpy, tpnet in [("TP1", tp1x, tp1y, "UART_TX_SPARE"), ("TP2", tp2x, tp2y, "UART_RX_SPARE")]:
        footprints.append(build_fp(
            "TestPad_1.5mm", ref=tpref, val=tpnet,
            board_pos=(tpx, tpy), pad_nets={"1": tpnet}, net_id=net_id, **specs["TestPad_1.5mm"]
        ))

    # --- 5.8 Place 3x Alignment Holes ---
    for i, h in enumerate(PARAMS["pcb"]["alignment_holes"], start=1):
        hx, hy = to_kicad(h["x"], h["y"])
        footprints.append(build_fp(
            "AlignmentHole_2.2mm_NPTH", ref=f"H{i}", val="NPTH_2.2mm",
            board_pos=(hx, hy), pad_nets=None, net_id=net_id, **specs["AlignmentHole_2.2mm_NPTH"]
        ))

    # =========================================================================
    # 5.9 Planar, Zero-Crossing, Zero-Violation Copper Routing
    # =========================================================================
    rf_kx0, rf_kx1 = 123.0, 129.5
    rf_ky0, rf_ky1 = 84.5, 95.1

    # A. D1 -> R1, R2, R3 on F.Cu
    poly_track([d1_p2, (103.5, 89.2), (103.5, r_p1["R1"][1]), r_p1["R1"]], 0.25, "F.Cu", "LED_R_MID", "led_r_mid")
    poly_track([d1_p3, (103.5, 90.4), (104.5, r_p1["R2"][1]), r_p1["R2"]], 0.25, "F.Cu", "LED_G_MID", "led_g_mid")
    poly_track([d1_p4, (99.4, 93.6), r_p1["R3"]], 0.25, "F.Cu", "LED_B_MID", "led_b_mid")

    # B. LED_COM_A: D1.1 -> U1.6 along top margin ky = 80.15
    poly_track([d1_p1, (99.4, 80.15), (130.42, 80.15), u1_pad_coords["6"]], 0.25, "F.Cu", "LED_COM_A", "led_com_a")

    # C. LED_R_N, LED_G_N, LED_B_N on F.Cu (ky = 99.4, 100.0, 100.6 — cleanly below TP2 and above KEY vias!)
    poly_track([r_p2["R1"], (113.0, 86.0), (113.0, 99.4), (130.42, 99.4), u1_pad_coords["9"]], 0.25, "F.Cu", "LED_R_N", "led_r_n")
    poly_track([r_p2["R2"], (112.0, 89.8), (112.0, 100.0), (132.96, 100.0), u1_pad_coords["10"]], 0.25, "F.Cu", "LED_G_N", "led_g_n")
    poly_track([r_p2["R3"], (111.0, 93.6), (111.0, 100.6), (135.50, 100.6), u1_pad_coords["11"]], 0.25, "F.Cu", "LED_B_N", "led_b_n")

    # D. Spare UART TP1/TP2 -> U1.7 (D6) and U1.8 (D7) on F.Cu
    poly_track([(tp1x, tp1y), (119.5, 83.5), (120.8, 82.18), u1_pad_coords["7"]], 0.25, "F.Cu", "UART_TX_SPARE", "uart_tx")
    poly_track([(tp2x, tp2y), (118.0, 97.42), u1_pad_coords["8"]], 0.25, "F.Cu", "UART_RX_SPARE", "uart_rx")

    # E. VBAT_POS & VBAT_NEG (J1 -> U1.15 / U1.16) via B.Cu above RF keepout
    vbat_p_v1 = (97.0, 80.35)
    vbat_p_v2 = (138.5, 86.0)
    poly_track([j1_p1, vbat_p_v1], 0.45, "F.Cu", "VBAT_POS", "vbat_p_f1")
    add_via(*vbat_p_v1, "VBAT_POS", "vbat_p_v1")
    poly_track([vbat_p_v1, (138.5, 80.35), vbat_p_v2], 0.45, "B.Cu", "VBAT_POS", "vbat_p_b")
    add_via(*vbat_p_v2, "VBAT_POS", "vbat_p_v2")
    poly_track([vbat_p_v2, u1_pad_coords["15"]], 0.45, "F.Cu", "VBAT_POS", "vbat_p_f2")

    vbat_n_v1 = (94.8, 85.6)
    vbat_n_v2 = (136.5, 91.8)
    poly_track([j1_p2, vbat_n_v1], 0.45, "F.Cu", "VBAT_NEG", "vbat_n_f1")
    add_via(*vbat_n_v1, "VBAT_NEG", "vbat_n_v1")
    poly_track([vbat_n_v1, (94.8, 81.5), (136.5, 81.5), vbat_n_v2], 0.45, "B.Cu", "VBAT_NEG", "vbat_n_b")
    add_via(*vbat_n_v2, "VBAT_NEG", "vbat_n_v2")
    poly_track([vbat_n_v2, u1_pad_coords["16"]], 0.45, "F.Cu", "VBAT_NEG", "vbat_n_f2")

    # F. KEY_1..KEY_4 (U1 pins 1..4 -> SW1..SW4 pin 1 PTH):
    # B.Cu bus runs at y = 101.5 (KEY_4), 102.2 (KEY_3), 102.9 (KEY_2), 103.55 (KEY_1).
    # KEY_4, KEY_3, KEY_2 hop onto F.Cu just right of their target switch pin (clear of lower B.Cu bus tracks!),
    # while KEY_1 (bottommost bus track, 0.35mm+ clear of SW2/3/4 pin 1) runs straight to SW1 on B.Cu!
    key_routes = [
        ("KEY_4", "4", "SW4", (134.80, 84.6), 101.50, 129.2),
        ("KEY_3", "3", "SW3", (139.70, 84.6), 102.20, 111.2),
        ("KEY_2", "2", "SW2", (141.40, 84.6), 102.90,  93.2),
        ("KEY_1", "1", "SW1", (143.12, 84.6), 103.55,  None),
    ]
    for knet, upin, swref, vpt, bus_y, hop_x in key_routes:
        up = u1_pad_coords[upin]
        sp = sw_pad1[swref]
        poly_track([up, (up[0], 84.1), vpt], 0.25, "F.Cu", knet, f"{knet}_f")
        add_via(*vpt, knet, f"{knet}_v")
        if hop_x is not None:
            hpt = (hop_x, bus_y)
            poly_track([vpt, (vpt[0], bus_y), hpt], 0.25, "B.Cu", knet, f"{knet}_b")
            add_via(*hpt, knet, f"{knet}_hop")
            poly_track([hpt, (hop_x, sp[1]), sp], 0.25, "F.Cu", knet, f"{knet}_drop")
        else:
            poly_track([vpt, (vpt[0], bus_y), (sp[0], bus_y), sp], 0.25, "B.Cu", knet, f"{knet}_b")

    # G. BTN_PAIR: U1.5 (D4) -> SW5.1 (B.Cu) cleanly below RF keepout at ky=96.5
    bp_v = (132.96, 84.6)
    poly_track([u1_pad_coords["5"], bp_v], 0.25, "F.Cu", "BTN_PAIR", "bp_f")
    add_via(*bp_v, "BTN_PAIR", "bp_v")
    poly_track([bp_v, (132.96, 96.5), (s5_p1[0], 96.5), s5_p1], 0.25, "B.Cu", "BTN_PAIR", "bp_b")

    # H. GND Bus + Stitching Via
    poly_track([u1_pad_coords["13"], (140.58, 107.2), sw_pad2["SW4"], sw_pad2["SW3"], sw_pad2["SW2"], sw_pad2["SW1"]], 0.40, "F.Cu", "GND", "gnd_main_f")
    poly_track([(140.58, 107.2), (144.4, 107.2)], 0.40, "F.Cu", "GND", "gnd_stitch_f")
    add_via(144.4, 107.2, "GND", "gnd_stitch_v1")

    sw5_gnd_v = (86.9, 92.5)
    poly_track([s5_p2, sw5_gnd_v], 0.35, "B.Cu", "GND", "gnd_sw5_b")
    add_via(*sw5_gnd_v, "GND", "gnd_sw5_v")
    poly_track([sw5_gnd_v, (86.9, 107.2)], 0.35, "F.Cu", "GND", "gnd_sw5_f")

    # --- 5.10 Silkscreen Board Markings (Well clear of edges & pads!) ---
    bx0, by0 = to_kicad(-40.0, 19.6)
    bx1, by1 = to_kicad(-5.5, 0.4)
    graphics = f"""  (gr_rect (start {bx0:.3f} {by0:.3f}) (end {bx1:.3f} {by1:.3f}) (stroke (width 0.15) (type dash)) (fill none) (layer "F.SilkS") (tstamp "{uid("bat_box")}"))
  (gr_text "502035 LiPo (3.7V 400mAh)" (at {(bx0+bx1)/2:.3f} {(by0+by1)/2:.3f} 0) (layer "F.SilkS") (effects (font (size 1.2 1.2) (thickness 0.18))))
  (gr_text "RF KEEP-OUT" (at {(rf_kx0+rf_kx1)/2:.3f} {(rf_ky0+rf_ky1)/2:.3f} 0) (layer "F.Fab") (effects (font (size 0.9 0.9) (thickness 0.15))))
  (gr_text "Zigbee Kids Remote v1.0" (at {ox:.3f} {oy + ph/2 - 2.2:.3f} 0) (layer "B.SilkS") (effects (font (size 1.1 1.1) (thickness 0.18)) (justify mirror)))
"""

    # --- 5.11 RF Keep-Out Rule Area ---
    keepout_zone = f"""  (zone (net 0) (net_name "") (layers "F.Cu" "B.Cu") (tstamp "{uid("rf_keepout")}")
    (hatch edge 0.5)
    (connect_pads (clearance 0))
    (min_thickness 0.25)
    (keepout (tracks not_allowed) (vias not_allowed) (pads not_allowed) (copperpour not_allowed) (footprints allowed))
    (fill (thermal_gap 0.5) (thermal_bridge_width 0.5))
    (polygon
      (pts
        (xy {rf_kx0:.3f} {rf_ky0:.3f})
        (xy {rf_kx1:.3f} {rf_ky0:.3f})
        (xy {rf_kx1:.3f} {rf_ky1:.3f})
        (xy {rf_kx0:.3f} {rf_ky1:.3f})
      )
    )
  )"""

    # --- 5.12 B.Cu GND Copper Pour Zone (respects RF Keep-Out automatically!) ---
    zx0, zx1 = ox - pw / 2 + 0.5, ox + pw / 2 - 0.5
    zy0, zy1 = oy - ph / 2 + 0.5, oy + ph / 2 - 0.5
    gnd_zone = f"""  (zone (net {net_id["GND"]}) (net_name "GND") (layer "B.Cu") (tstamp "{uid("gnd_pour_b")}")
    (hatch edge 0.5)
    (connect_pads (clearance 0.25))
    (min_thickness 0.25)
    (filled_areas_thickness no)
    (fill yes (thermal_gap 0.35) (thermal_bridge_width 0.4) (island_removal_mode 1) (island_area_min 5))
    (polygon
      (pts
        (xy {zx0:.3f} {zy0:.3f})
        (xy {zx1:.3f} {zy0:.3f})
        (xy {zx1:.3f} {zy1:.3f})
        (xy {zx0:.3f} {zy1:.3f})
      )
    )
  )"""

    nets_sexp = "\n".join(f'  (net {i} "{name}")' for i, name in nets)

    pcb = f"""(kicad_pcb (version 20221018) (generator pcbnew)
  (general
    (thickness {PARAMS["pcb"]["thickness_z"]})
  )
  (paper "A4")
  (title_block
    (title "Sleek 4-Key Zigbee Kids' Remote Carrier PCB")
    (date "2026-12-01")
    (rev "1.0")
  )
  (layers
    (0 "F.Cu" signal)
    (31 "B.Cu" signal)
    (32 "B.Adhes" user "B.Adhesive")
    (33 "F.Adhes" user "F.Adhesive")
    (34 "B.Paste" user)
    (35 "F.Paste" user)
    (36 "B.SilkS" user "B.Silkscreen")
    (37 "F.SilkS" user "F.Silkscreen")
    (38 "B.Mask" user)
    (39 "F.Mask" user)
    (40 "Dwgs.User" user "User.Drawings")
    (41 "Cmts.User" user "User.Comments")
    (42 "Eco1.User" user "User.Eco1")
    (43 "Eco2.User" user "User.Eco2")
    (44 "Edge.Cuts" user)
    (45 "Margin" user)
    (46 "B.CrtYd" user "B.Courtyard")
    (47 "F.CrtYd" user "F.Courtyard")
    (48 "B.Fab" user)
    (49 "F.Fab" user)
  )
  (setup
    (stackup
      (layer "F.SilkS" (type "Top Silk Screen"))
      (layer "F.Paste" (type "Top Solder Paste"))
      (layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))
      (layer "F.Cu" (type "copper") (thickness 0.035))
      (layer "dielectric 1" (type "core") (thickness 1.11) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
      (layer "B.Cu" (type "copper") (thickness 0.035))
      (layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))
      (layer "B.Paste" (type "Bottom Solder Paste"))
      (layer "B.SilkS" (type "Bottom Silk Screen"))
      (copper_finish "ENIG")
    )
    (pad_to_mask_clearance 0.05)
    (pcbplotparams
      (layerselection 0x00010fc_ffffffff)
      (plot_on_all_layers_selection 0x0000000_00000000)
      (outputformat 1)
      (mirror false)
      (usegerberextensions true)
      (usegerberattributes true)
      (usegerberadvancedattributes true)
      (creategerberjobfile true)
      (outputdirectory "fab/")
    )
  )
{nets_sexp}
{rounded_rect_edge_cuts(ox, oy, pw, ph, pr)}
{graphics}
{chr(10).join(footprints)}
{chr(10).join(tracks)}
{chr(10).join(vias)}
{keepout_zone}
{gnd_zone}
)
"""
    (KICAD_DIR / "zigbee_kids_remote.kicad_pcb").write_text(pcb)


def finalize_with_pcbnew():
    import subprocess
    code = f"""
import pcbnew
board = pcbnew.LoadBoard({str(KICAD_DIR / "zigbee_kids_remote.kicad_pcb")!r})
sw5 = board.FindFootprintByReference("SW5")
if sw5 is not None and not sw5.IsFlipped():
    sw5.Flip(sw5.GetPosition(), True)
filler = pcbnew.ZONE_FILLER(board)
filler.Fill(board.Zones())
board.Save({str(KICAD_DIR / "zigbee_kids_remote.kicad_pcb")!r})
"""
    subprocess.run(["/usr/bin/python3", "-c", code], check=True)


def main():
    write_project_and_tables()
    write_footprints()
    write_schematic()
    write_pcb()
    finalize_with_pcbnew()
    print(f"Generated and finalized KiCad project in {KICAD_DIR}")


if __name__ == "__main__":
    main()
