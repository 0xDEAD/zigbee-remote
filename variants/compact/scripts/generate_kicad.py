#!/usr/bin/env python3
"""
Generates a complete, portable, ERC-clean & DRC-clean KiCad 7 project
for the Compact Stacked 4-Key Zigbee Kids' Remote (electronics behind switches)
from variants/compact/design_params.json.
"""

import json
import math
import subprocess
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARAMS = json.loads((ROOT / "design_params.json").read_text())

KICAD_DIR = ROOT / "kicad"
LIBS_DIR = KICAD_DIR / "libs"
FP_DIR = LIBS_DIR / "kids_remote_compact.pretty"
FAB_DIR = KICAD_DIR / "fab"

for d in (KICAD_DIR, LIBS_DIR, FP_DIR, FAB_DIR):
    d.mkdir(parents=True, exist_ok=True)


def uid(name: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"zigbee-kids-remote-compact.{name}"))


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
        "meta": {"filename": "zigbee_kids_remote_compact.kicad_pro", "version": 1},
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
            "spice_external_command": 'spice "%I"',
            "spice_model_current_sheet_as_root": True,
            "spice_save_all_currents": False,
            "spice_save_all_voltages": False,
            "subpart_first_id": 65,
            "subpart_id_separator": 0,
        },
        "sheets": [[uid("root_sheet"), "Root"]],
        "text_variables": {},
    }
    (KICAD_DIR / "zigbee_kids_remote_compact.kicad_pro").write_text(json.dumps(proj, indent=2) + "\n")

    (KICAD_DIR / "sym-lib-table").write_text(
        '(sym_lib_table\n  (version 7)\n  (lib (name "kids_remote_compact")(type "KiCad")(uri "${KIPRJMOD}/libs/kids_remote_compact.kicad_sym")(options "")(descr "Compact variant portable symbols"))\n)\n'
    )
    (KICAD_DIR / "fp-lib-table").write_text(
        '(fp_lib_table\n  (version 7)\n  (lib (name "kids_remote_compact")(type "KiCad")(uri "${KIPRJMOD}/libs/kids_remote_compact.pretty")(options "")(descr "Compact variant portable footprints"))\n)\n'
    )


# =============================================================================
# 2. Portable Symbol Library (kids_remote_compact.kicad_sym)
# =============================================================================
def build_symbol_library() -> str:
    return """(kicad_symbol_lib (version 20220914) (generator kicad_symbol_editor)
  (symbol "XIAO_nRF54L15_V1_2" (in_bom yes) (on_board yes)
    (property "Reference" "U" (at 0 21.59 0) (effects (font (size 1.27 1.27))))
    (property "Value" "XIAO_nRF54L15_V1_2" (at 0 -21.59 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "kids_remote_compact:XIAO_nRF54L15_V1_2_Header_SMD" (at 0 -24.13 0) (effects (font (size 1.27 1.27)) hide))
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
    (property "Footprint" "kids_remote_compact:LED_RGB_1616_CA" (at 0 -8.89 0) (effects (font (size 1.27 1.27)) hide))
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
    (property "Footprint" "kids_remote_compact:R_0805" (at 0 -5.08 0) (effects (font (size 1.27 1.27)) hide))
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
    (property "Footprint" "kids_remote_compact:LiPo_SolderPads_2Pin_Horiz" (at 0 -7.62 0) (effects (font (size 1.27 1.27)) hide))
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
    (property "Footprint" "kids_remote_compact:TestPad_1.5mm" (at 0 -5.08 0) (effects (font (size 1.27 1.27)) hide))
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
# 3. Unified Footprint Builders (Identical between .kicad_mod & .kicad_pcb)
# =============================================================================
def build_fp(name, descr, attr, layer, ref, val, ref_pos, val_pos, body_lines, pad_defs,
             board_pos=None, pad_nets=None, net_id=None, text_size=1.0, back=False, ref_on_fab=False):
    is_board = board_pos is not None
    hdr = (
        f'  (footprint "kids_remote_compact:{name}" (layer "{layer}")\n'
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
    # 1. XIAO nRF54L15 V1.2 (2x7 SMD 3.1mm riser header + side BAT+/- jumper pads; flipped onto B.Cu on PCB)
    xiao_pads = []
    for i in range(7):
        px = round(7.62 - i * 2.54, 3)
        xiao_pads.append((str(i + 1), "smd", "rect", px, -7.62, 1.5, 2.2, None, '"F.Cu" "F.Paste" "F.Mask"'))
        xiao_pads.append((str(14 - i), "smd", "rect", px, 7.62, 1.5, 2.2, None, '"F.Cu" "F.Paste" "F.Mask"'))
    # Battery jumper solder pads clear of SW1 holes when flipped onto B.Cu (land at world X=-36.0, Y=+3.45/-0.55)
    xiao_pads.append(("15", "smd", "rect", 6.5, -2.0, 1.6, 1.6, None, '"F.Cu" "F.Paste" "F.Mask"'))
    xiao_pads.append(("16", "smd", "rect", 6.5, 2.0, 1.6, 1.6, None, '"F.Cu" "F.Paste" "F.Mask"'))
    xiao_body = [
        '(fp_rect (start -10.5 -8.75) (end 10.5 8.75) (stroke (width 0.12) (type solid)) (fill none) (layer "F.Fab"))',
        '(fp_rect (start -10.5 -8.85) (end 10.5 8.85) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))',
        '(fp_line (start -10.3 -5.6) (end -10.3 5.6) (stroke (width 0.15) (type solid)) (layer "F.SilkS"))',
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

    # 3. 1616 RGB LED (F.Cu)
    rgb_pads = [
        ("1", "smd", "rect", -0.6, -0.6, 0.6, 0.6, None, '"F.Cu" "F.Paste" "F.Mask"'),
        ("2", "smd", "rect", 0.6, -0.6, 0.6, 0.6, None, '"F.Cu" "F.Paste" "F.Mask"'),
        ("3", "smd", "rect", 0.6, 0.6, 0.6, 0.6, None, '"F.Cu" "F.Paste" "F.Mask"'),
        ("4", "smd", "rect", -0.6, 0.6, 0.6, 0.6, None, '"F.Cu" "F.Paste" "F.Mask"'),
    ]
    rgb_body = [
        '(fp_rect (start -0.8 -0.8) (end 0.8 0.8) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))',
        '(fp_rect (start -1.2 -1.2) (end 1.2 1.2) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))',
        '(fp_circle (center -1.35 -1.0) (end -1.2 -1.0) (stroke (width 0.2) (type solid)) (fill solid) (layer "F.SilkS"))',
    ]

    # 4. 0805 Resistor (F.Cu)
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

    # 6. Horizontal LiPo 2-Pin Solder Pads (flipped onto B.Cu on PCB)
    lipo_pads = [
        ("1", "smd", "rect", -1.6, 0, 1.8, 2.2, None, '"F.Cu" "F.Paste" "F.Mask"'),
        ("2", "smd", "rect", 1.6, 0, 1.8, 2.2, None, '"F.Cu" "F.Paste" "F.Mask"'),
    ]
    lipo_body = [
        '(fp_rect (start -2.8 -1.5) (end 2.8 1.5) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))',
        '(fp_text user "+" (at -1.6 -1.9) (layer "F.SilkS") (effects (font (size 0.85 0.85) (thickness 0.15))))',
        '(fp_text user "-" (at 1.6 -1.9) (layer "F.SilkS") (effects (font (size 0.85 0.85) (thickness 0.15))))',
    ]

    # 7. Spare UART Test Pad
    tp_pads = [("1", "smd", "circle", 0, 0, 1.4, 1.4, None, '"F.Cu" "F.Mask"')]
    tp_body = ['(fp_rect (start -0.8 -0.8) (end 0.8 0.8) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))']

    # 8. Alignment Hole (2.2mm NPTH)
    mh_pads = [("", "np_thru_hole", "circle", 0, 0, 2.2, 2.2, 2.2, '"*.Cu" "*.Mask"')]
    mh_body = ['(fp_circle (center 0 0) (end 1.3 0) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))']

    return {
        "XIAO_nRF54L15_V1_2_Header_SMD": dict(
            descr="Seeed Studio XIAO nRF54L15 V1.2 on 3.1mm SMD riser headers + BAT+/- jumper pads (B.Cu)",
            attr="smd", layer="F.Cu", ref_pos=(0, -4.6), val_pos=(0, 4.6),
            body_lines=xiao_body, pad_defs=xiao_pads, text_size=0.95, back=False, ref_on_fab=True,
        ),
        "SW_Kailh_Choc_V1_PG1350": dict(
            descr="Kailh Choc v1 PG1350 5-pin direct-solder low-profile switch",
            attr="through_hole", layer="F.Cu", ref_pos=(0, 5.4), val_pos=(0, -8.5),
            body_lines=choc_body, pad_defs=choc_pads, text_size=0.95, back=False,
        ),
        "LED_RGB_1616_CA": dict(
            descr="1616 Common-Anode SMD RGB LED: 1=A, 2=R, 3=G, 4=B",
            attr="smd", layer="F.Cu", ref_pos=(2.8, 0), val_pos=(0, 2.2),
            body_lines=rgb_body, pad_defs=rgb_pads, text_size=0.85, back=False,
        ),
        "R_0805": dict(
            descr="Resistor SMD 0805 (2012 Metric)",
            attr="smd", layer="F.Cu", ref_pos=(0, 1.6), val_pos=(0, -1.6),
            body_lines=r0805_body, pad_defs=r0805_pads, text_size=0.8, back=False, ref_on_fab=True,
        ),
        "SW_Tact_3x4_SMD": dict(
            descr="3x4x2.0mm SMD Tactile Switch for recessed pinhole pairing",
            attr="smd", layer="F.Cu", ref_pos=(0, -2.5), val_pos=(0, 2.5),
            body_lines=tact_body, pad_defs=tact_pads, text_size=0.85, back=False, ref_on_fab=True,
        ),
        "LiPo_SolderPads_2Pin_Horiz": dict(
            descr="Horizontal 2-pin SMD solder pads for 3.7V LiPo pouch leads (BAT+ / BAT-)",
            attr="smd", layer="F.Cu", ref_pos=(0, -2.2), val_pos=(0, 2.2),
            body_lines=lipo_body, pad_defs=lipo_pads, text_size=0.85, back=False, ref_on_fab=True,
        ),
        "TestPad_1.5mm": dict(
            descr="1.4mm SMD Test Pad",
            attr="smd", layer="F.Cu", ref_pos=(0, -1.6), val_pos=(0, 1.6),
            body_lines=tp_body, pad_defs=tp_pads, text_size=0.8, back=False, ref_on_fab=True,
        ),
        "AlignmentHole_2.2mm_NPTH": dict(
            descr="2.2mm NPTH alignment hole for enclosure locating boss",
            attr="exclude_from_pos_files exclude_from_bom", layer="F.Cu", ref_pos=(0, -2.0), val_pos=(0, 2.0),
            body_lines=mh_body, pad_defs=mh_pads, text_size=0.8, back=False, ref_on_fab=True,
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
# 4. Schematic Generator (zigbee_kids_remote_compact.kicad_sch)
# =============================================================================
def write_schematic():
    sym_lib_content = build_symbol_library()
    (LIBS_DIR / "kids_remote_compact.kicad_sym").write_text(sym_lib_content)

    embedded = sym_lib_content.strip()
    first_nl = embedded.index("\n")
    inner_syms = embedded[first_nl + 1 : embedded.rfind(")")]
    for sname in ("XIAO_nRF54L15_V1_2", "SW_Push", "LED_RGB_CA", "R_Small", "Conn_Battery_2Pin", "TestPoint", "GND", "PWR_FLAG"):
        inner_syms = inner_syms.replace(f'(symbol "{sname}"', f'(symbol "kids_remote_compact:{sname}"', 1)

    root_uuid = uid("root_sheet")
    items = []

    def add_sym(lib_id, ref, val, fp, x, y, rot=0, pins=None, ref_dy=-3.81, val_dy=3.81, hide_ref=False):
        suid = uid(f"sch_sym_{ref}_{x}_{y}")
        pin_lines = "\n".join(f'    (pin "{p}" (uuid "{uid(f"pin_{ref}_{p}_{x}_{y}")}"))' for p in (pins or []))
        ref_hide = " hide" if hide_ref else ""
        items.append(f"""  (symbol (lib_id "kids_remote_compact:{lib_id}") (at {x} {y} {rot}) (unit 1)
    (in_bom yes) (on_board yes) (dnp no)
    (uuid "{suid}")
    (property "Reference" "{ref}" (at {x} {round(y+ref_dy, 3)} 0) (effects (font (size 1.27 1.27)){ref_hide}))
    (property "Value" "{val}" (at {x} {round(y+val_dy, 3)} 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "{fp}" (at {x} {y} 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "~" (at {x} {y} 0) (effects (font (size 1.27 1.27)) hide))
{pin_lines}
    (instances
      (project "zigbee_kids_remote_compact"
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
        "kids_remote_compact:XIAO_nRF54L15_V1_2_Header_SMD", ux, uy,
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
        ("SW1", "Kailh_Choc_V1_Key1", "kids_remote_compact:SW_Kailh_Choc_V1_PG1350", "KEY_1", 60.96, 63.50),
        ("SW2", "Kailh_Choc_V1_Key2", "kids_remote_compact:SW_Kailh_Choc_V1_PG1350", "KEY_2", 60.96, 78.74),
        ("SW3", "Kailh_Choc_V1_Key3", "kids_remote_compact:SW_Kailh_Choc_V1_PG1350", "KEY_3", 60.96, 93.98),
        ("SW4", "Kailh_Choc_V1_Key4", "kids_remote_compact:SW_Kailh_Choc_V1_PG1350", "KEY_4", 60.96, 109.22),
        ("SW5", "SW_Pinhole_Pair", "kids_remote_compact:SW_Tact_3x4_SMD", "BTN_PAIR", 60.96, 124.46),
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
    add_sym("Conn_Battery_2Pin", "J1", "LiPo_502035_400mAh", "kids_remote_compact:LiPo_SolderPads_2Pin_Horiz", jx, jy, pins=["1", "2"], ref_dy=-5.5, val_dy=5.5)
    add_wire(67.31, 143.51, 77.47, 143.51, "j1_pos")
    add_label("VBAT_POS", 70.00, 143.51, 0)
    add_wire(67.31, 146.05, 77.47, 146.05, "j1_neg")
    add_label("VBAT_NEG", 70.00, 146.05, 0)

    dx, dy = 203.20, 93.98
    add_sym("LED_RGB_CA", "D1", "LED_RGB_1616_CA", "kids_remote_compact:LED_RGB_1616_CA", dx, dy, pins=["1", "2", "3", "4"], ref_dy=-6.8, val_dy=6.8)
    add_wire(182.88, dy, 195.58, dy, "d1_anode")
    add_label("LED_COM_A", 182.88, dy, 0)

    for rref, rval, dpin_y, ry, net in [
        ("R1", "1k", 91.44, 83.82, "LED_R_N"),
        ("R2", "1k", 93.98, 93.98, "LED_G_N"),
        ("R3", "680R", 96.52, 104.14, "LED_B_N"),
    ]:
        rx_c = 226.06
        add_sym("R_Small", rref, rval, "kids_remote_compact:R_0805", rx_c, ry, rot=180, pins=["1", "2"], ref_dy=-2.54, val_dy=2.54)
        mid_x = 215.90
        if abs(dpin_y - ry) > 0.01:
            add_wire(210.82, dpin_y, mid_x, dpin_y, f"{rref}_a")
            add_wire(mid_x, dpin_y, mid_x, ry, f"{rref}_b")
            add_wire(mid_x, ry, 220.98, ry, f"{rref}_c")
        else:
            add_wire(210.82, dpin_y, 220.98, ry, f"{rref}_direct")
        add_wire(231.14, ry, 243.84, ry, f"{rref}_out")
        add_label(net, 233.68, ry, 0)

    add_sym("TestPoint", "TP1", "UART_TX", "kids_remote_compact:TestPad_1.5mm", 215.90, 124.46, pins=["1"], ref_dy=-2.54, val_dy=2.54)
    add_wire(198.12, 124.46, 213.36, 124.46, "tp1_w")
    add_label("UART_TX_SPARE", 198.12, 124.46, 0)

    add_sym("TestPoint", "TP2", "UART_RX", "kids_remote_compact:TestPad_1.5mm", 215.90, 137.16, pins=["1"], ref_dy=-2.54, val_dy=2.54)
    add_wire(198.12, 137.16, 213.36, 137.16, "tp2_w")
    add_label("UART_RX_SPARE", 198.12, 137.16, 0)

    sch = f"""(kicad_sch (version 20230121) (generator eeschema)
  (uuid "{root_uuid}")
  (paper "A4")
  (title_block
    (title "Compact Stacked 4-Key Zigbee Kids' Remote (XIAO nRF54L15 V1.2)")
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
    (KICAD_DIR / "zigbee_kids_remote_compact.kicad_sch").write_text(sch)


# =============================================================================
# 5. Routed PCB Generator (zigbee_kids_remote_compact.kicad_pcb)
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

    # --- 5.1 Place U1 (XIAO on B.Cu; flipped around Y in finalize_with_pcbnew so x -> -x, y -> +y!) ---
    ux, uy = to_kicad(PARAMS["xiao"]["x"], PARAMS["xiao"]["y"])  # (70.5, 98.55)
    u1_pin_nets = {
        "1": "KEY_1", "2": "KEY_2", "3": "KEY_3", "4": "KEY_4",
        "5": "BTN_PAIR", "6": "LED_COM_A", "7": "UART_TX_SPARE",
        "8": "UART_RX_SPARE", "9": "LED_R_N", "10": "LED_G_N", "11": "LED_B_N",
        "12": "", "13": "GND", "14": "", "15": "VBAT_POS", "16": "VBAT_NEG",
    }
    # Post-flip B.Cu coordinates of U1 pads (flip around Y mirrors local x -> -x):
    u1_pad_coords = {}
    for i in range(7):
        px = round(-(7.62 - i * 2.54), 3)  # Pin 1 at -7.62 ... Pin 7 at +7.62
        u1_pad_coords[str(i + 1)] = (round(ux + px, 4), round(uy - 7.62, 4))
        u1_pad_coords[str(14 - i)] = (round(ux + px, 4), round(uy + 7.62, 4))
    u1_pad_coords["15"] = (round(ux - 6.5, 4), round(uy - 2.0, 4))  # (64.0, 96.55)
    u1_pad_coords["16"] = (round(ux - 6.5, 4), round(uy + 2.0, 4))  # (64.0, 100.55)
    footprints.append(build_fp(
        "XIAO_nRF54L15_V1_2_Header_SMD", ref="U1", val="XIAO_nRF54L15_V1_2",
        board_pos=(ux, uy), pad_nets=u1_pin_nets, net_id=net_id, **specs["XIAO_nRF54L15_V1_2_Header_SMD"]
    ))

    # --- 5.2 Place 4x Kailh Choc v1 Switches (SW1..SW4 on F.Cu) ---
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

    # --- 5.3 Place SW5 (Pinhole Pair Switch; flipped onto B.Cu so Pad 1 at +2.1, Pad 2 at -2.1) ---
    s5x, s5y = to_kicad(PARAMS["pair_switch"]["x"], PARAMS["pair_switch"]["y"])  # (86.5, 106.2)
    s5_p1 = (round(s5x + 2.1, 4), round(s5y, 4))  # (88.6, 106.2) BTN_PAIR
    s5_p2 = (round(s5x - 2.1, 4), round(s5y, 4))  # (84.4, 106.2) GND
    footprints.append(build_fp(
        "SW_Tact_3x4_SMD", ref="SW5", val="SW_Pinhole_Pair",
        board_pos=(s5x, s5y), pad_nets={"1": "BTN_PAIR", "2": "GND"}, net_id=net_id, **specs["SW_Tact_3x4_SMD"]
    ))

    # --- 5.4 Place D1 (1616 RGB LED on F.Cu at world (0.0, +9.4) -> KiCad (100.0, 90.6)) ---
    dx, dy = to_kicad(PARAMS["led_rgb"]["x"], PARAMS["led_rgb"]["y"])
    d1_p1 = (round(dx - 0.6, 4), round(dy - 0.6, 4))  # (99.4, 90.0) LED_COM_A
    d1_p2 = (round(dx + 0.6, 4), round(dy - 0.6, 4))  # (100.6, 90.0) LED_R_MID
    d1_p3 = (round(dx + 0.6, 4), round(dy + 0.6, 4))  # (100.6, 91.2) LED_G_MID
    d1_p4 = (round(dx - 0.6, 4), round(dy + 0.6, 4))  # (99.4, 91.2) LED_B_MID
    footprints.append(build_fp(
        "LED_RGB_1616_CA", ref="D1", val="LED_RGB_1616_CA",
        board_pos=(dx, dy),
        pad_nets={"1": "LED_COM_A", "2": "LED_R_MID", "3": "LED_G_MID", "4": "LED_B_MID"},
        net_id=net_id, **specs["LED_RGB_1616_CA"]
    ))

    # --- 5.5 Place R1, R2, R3 (0805 Resistors on F.Cu along top bezel strip Y=+9.4) ---
    r_p1, r_p2 = {}, {}
    for idx, (rref, rval, n1, n2) in enumerate([
        ("R1", "1k", "LED_R_N", "LED_R_MID"),
        ("R2", "1k", "LED_G_N", "LED_G_MID"),
        ("R3", "680R", "LED_B_N", "LED_B_MID"),
    ]):
        rx_k, ry_k = to_kicad(PARAMS["resistors"]["x_positions"][idx], PARAMS["resistors"]["y"])
        r_p1[rref] = (round(rx_k - 0.95, 4), round(ry_k, 4))  # Left pad -> toward U1 (LED_*_N)
        r_p2[rref] = (round(rx_k + 0.95, 4), round(ry_k, 4))  # Right pad -> toward D1 (LED_*_MID)
        footprints.append(build_fp(
            "R_0805", ref=rref, val=rval,
            board_pos=(rx_k, ry_k), pad_nets={"1": n1, "2": n2}, net_id=net_id, **specs["R_0805"]
        ))

    # --- 5.6 Place J1 (Horizontal LiPo Solder Pads on B.Cu at world (-4.0, -8.8) -> KiCad (96.0, 108.8)) ---
    jx, jy = to_kicad(-4.0, -8.8)  # (96.0, 108.8)
    j1_p1 = (round(jx + 1.6, 4), round(jy, 4))  # (97.6, 108.8) VBAT_POS (after Y-flip)
    j1_p2 = (round(jx - 1.6, 4), round(jy, 4))  # (94.4, 108.8) VBAT_NEG (after Y-flip)
    footprints.append(build_fp(
        "LiPo_SolderPads_2Pin_Horiz", ref="J1", val="LiPo_502035_400mAh",
        board_pos=(jx, jy), pad_nets={"1": "VBAT_POS", "2": "VBAT_NEG"}, net_id=net_id, **specs["LiPo_SolderPads_2Pin_Horiz"]
    ))

    # --- 5.7 Place Spare UART Test Pads (TP1, TP2 on F.Cu in open gaps clear of SW1/SW2) ---
    tp1x, tp1y = to_kicad(-19.0, 9.07)   # (81.0, 90.93) on F.Cu
    tp2x, tp2y = to_kicad(-18.0, -2.60)  # (82.0, 102.6) on F.Cu (centered in 2.6mm SW1-SW2 gap!)
    for tpref, tpx, tpy, tpnet in [("TP1", tp1x, tp1y, "UART_TX_SPARE"), ("TP2", tp2x, tp2y, "UART_RX_SPARE")]:
        footprints.append(build_fp(
            "TestPad_1.5mm", ref=tpref, val=tpnet,
            board_pos=(tpx, tpy), pad_nets={"1": tpnet}, net_id=net_id, **specs["TestPad_1.5mm"]
        ))

    # --- 5.8 Place 3x Alignment Holes (H1, H2, H3) ---
    for i, h in enumerate(PARAMS["pcb"]["alignment_holes"], start=1):
        hx, hy = to_kicad(h["x"], h["y"])
        footprints.append(build_fp(
            "AlignmentHole_2.2mm_NPTH", ref=f"H{i}", val="NPTH_2.2mm",
            board_pos=(hx, hy), pad_nets=None, net_id=net_id, **specs["AlignmentHole_2.2mm_NPTH"]
        ))

    # =========================================================================
    # 5.9 Planar, Zero-Crossing, Zero-Violation Copper Routing
    # =========================================================================
    rf = PARAMS["pcb"]["rf_keepout"]
    rf_kx0, rf_ky0 = to_kicad(rf["x_min"], rf["y_max"])  # (77.5, 95.8)
    rf_kx1, rf_ky1 = to_kicad(rf["x_max"], rf["y_min"])  # (81.5, 100.2)

    # A. LED_COM_A: U1.6 (75.58, 90.93) [B.Cu] -> via (75.58, 89.75) -> F.Cu top edge ky=89.50 -> D1.1 (99.4, 90.0)
    v_led_a = (75.58, 89.75)
    poly_track([u1_pad_coords["6"], v_led_a], 0.25, "B.Cu", "LED_COM_A", "led_a_b")
    add_via(*v_led_a, "LED_COM_A", "led_a_v")
    poly_track([v_led_a, (75.58, 89.50), (99.4, 89.50), d1_p1], 0.25, "F.Cu", "LED_COM_A", "led_a_f")

    # B. D1 -> R3 (Blue, 95.5), R2 (Green, 91.1), R1 (Red, 86.7) on F.Cu (zero crossings, >=0.25mm above KEY_4!)
    poly_track([d1_p4, (98.0, 91.2), (97.4, 90.6), r_p2["R3"]], 0.25, "F.Cu", "LED_B_MID", "led_b_mid")
    poly_track([d1_p3, (100.6, 91.85), (92.05, 91.85), r_p2["R2"]], 0.25, "F.Cu", "LED_G_MID", "led_g_mid")
    poly_track([d1_p2, (101.6, 90.0), (101.6, 92.32), (87.65, 92.32), r_p2["R1"]], 0.25, "F.Cu", "LED_R_MID", "led_r_mid")

    # C. LED_R_N, LED_G_N, LED_B_N: R1/R2/R3 left pads -> vias -> strictly orthogonal planar B.Cu bus -> U1.9/10/11
    v_r = (84.75, 90.6)
    v_g = (89.15, 90.6)
    v_b = (93.55, 90.6)

    poly_track([r_p1["R1"], v_r], 0.25, "F.Cu", "LED_R_N", "led_r_f")
    add_via(*v_r, "LED_R_N", "led_r_v")
    poly_track([v_r, (82.2, 90.6), (82.2, 108.15), (75.58, 108.15), u1_pad_coords["9"]], 0.25, "B.Cu", "LED_R_N", "led_r_b")

    poly_track([r_p1["R2"], v_g], 0.25, "F.Cu", "LED_G_N", "led_g_f")
    add_via(*v_g, "LED_G_N", "led_g_v")
    poly_track([v_g, (89.15, 91.8), (82.9, 91.8), (82.9, 108.85), (73.04, 108.85), u1_pad_coords["10"]], 0.25, "B.Cu", "LED_G_N", "led_g_b")

    poly_track([r_p1["R3"], v_b], 0.25, "F.Cu", "LED_B_N", "led_b_f")
    add_via(*v_b, "LED_B_N", "led_b_v")
    poly_track([v_b, (93.55, 92.5), (83.6, 92.5), (83.6, 109.55), (70.50, 109.55), u1_pad_coords["11"]], 0.25, "B.Cu", "LED_B_N", "led_b_b")

    # D. Spare UART TP1/TP2 (F.Cu) -> vias -> U1.7 and U1.8 (B.Cu)
    v_tx = (79.7, 90.93)
    poly_track([u1_pad_coords["7"], v_tx], 0.25, "B.Cu", "UART_TX_SPARE", "uart_tx_b")
    add_via(*v_tx, "UART_TX_SPARE", "uart_tx_v")
    poly_track([v_tx, (tp1x, tp1y)], 0.25, "F.Cu", "UART_TX_SPARE", "uart_tx_f")

    v_rx = (80.6, 102.6)
    poly_track([u1_pad_coords["8"], (80.6, 106.17), v_rx], 0.25, "B.Cu", "UART_RX_SPARE", "uart_rx_b")
    add_via(*v_rx, "UART_RX_SPARE", "uart_rx_v")
    poly_track([v_rx, (tp2x, tp2y)], 0.25, "F.Cu", "UART_RX_SPARE", "uart_rx_f")

    # E. KEY_1..KEY_4 (planar zero-crossing order: vias at 92.55/93.25/93.95 -> tracks at 92.85/93.40/93.95!)
    poly_track([u1_pad_coords["1"], (62.88, 94.85), (73.0, 94.85), sw_pad1["SW1"]], 0.25, "B.Cu", "KEY_1", "key1_b")

    for knet, upin, swref, vpt, bus_y in [
        ("KEY_4", "4", "SW4", (70.50, 92.55), 92.85),
        ("KEY_3", "3", "SW3", (67.96, 93.25), 93.40),
        ("KEY_2", "2", "SW2", (65.42, 93.95), 93.95),
    ]:
        up = u1_pad_coords[upin]
        sp = sw_pad1[swref]
        poly_track([up, vpt], 0.25, "B.Cu", knet, f"{knet}_b")
        add_via(*vpt, knet, f"{knet}_v")
        poly_track([vpt, (vpt[0] + 1.0, bus_y), (sp[0], bus_y), sp], 0.25, "F.Cu", knet, f"{knet}_f")

    # F. BTN_PAIR: U1.5 (73.04, 90.93) [B.Cu] -> down to 92.60 -> right to kx=75.8 -> down to via (75.8, 104.2)
    # -> F.Cu right across B.Cu LED bus to via (89.6, 104.2) -> B.Cu -> SW5.1 (89.6, 106.2)
    bp_v1 = (75.8, 104.2)
    bp_v2 = (89.6, 104.2)
    poly_track([u1_pad_coords["5"], (73.04, 92.60), (75.8, 92.60), bp_v1], 0.25, "B.Cu", "BTN_PAIR", "bp_b1")
    add_via(*bp_v1, "BTN_PAIR", "bp_v1")
    poly_track([bp_v1, bp_v2], 0.25, "F.Cu", "BTN_PAIR", "bp_f")
    add_via(*bp_v2, "BTN_PAIR", "bp_v2")
    poly_track([bp_v2, s5_p1], 0.25, "B.Cu", "BTN_PAIR", "bp_b2")

    # G. VBAT_POS & VBAT_NEG: J1 (97.6/94.4, 108.8) [B.Cu] -> vias -> F.Cu ky=106.6 / 105.6 -> left edge kx=60.8 / 61.8 -> vias -> U1.15/16
    vp_v1 = (97.6, 106.6)
    vp_v2 = (60.8, 96.55)
    poly_track([j1_p1, vp_v1], 0.45, "B.Cu", "VBAT_POS", "vp_b1")
    add_via(*vp_v1, "VBAT_POS", "vp_v1")
    poly_track([vp_v1, (60.8, 106.6), vp_v2], 0.45, "F.Cu", "VBAT_POS", "vp_f")
    add_via(*vp_v2, "VBAT_POS", "vp_v2")
    poly_track([vp_v2, u1_pad_coords["15"]], 0.45, "B.Cu", "VBAT_POS", "vp_b2")

    vn_v1 = (94.4, 105.6)
    vn_v2 = (61.8, 100.55)
    poly_track([j1_p2, vn_v1], 0.45, "B.Cu", "VBAT_NEG", "vn_b1")
    add_via(*vn_v1, "VBAT_NEG", "vn_v1")
    poly_track([vn_v1, (61.8, 105.6), vn_v2], 0.45, "F.Cu", "VBAT_NEG", "vn_f")
    add_via(*vn_v2, "VBAT_NEG", "vn_v2")
    poly_track([vn_v2, u1_pad_coords["16"]], 0.45, "B.Cu", "VBAT_NEG", "vn_b2")

    # H. GND Bus + Stitching Vias (zero crossings with VBAT/BTN_PAIR!)
    # SW1.2 (68.0, 97.6) -> F.Cu to (65.42, 104.2) -> via -> B.Cu -> U1.13 (65.42, 106.17)
    gnd_u1_v = (65.42, 104.2)
    poly_track([u1_pad_coords["13"], gnd_u1_v], 0.40, "B.Cu", "GND", "gnd_u1_b")
    add_via(*gnd_u1_v, "GND", "gnd_u1_v")
    poly_track([gnd_u1_v, (65.42, 97.6), sw_pad2["SW1"]], 0.40, "F.Cu", "GND", "gnd_sw1_f")

    # SW2.2 -> SW3.2 -> SW4.2 on F.Cu ky=97.6, plus B.Cu tie from SW2.2 to SW5.2 (via pour + explicit B.Cu track)
    poly_track([sw_pad2["SW2"], sw_pad2["SW3"], sw_pad2["SW4"]], 0.40, "F.Cu", "GND", "gnd_sw234_f")
    poly_track([sw_pad2["SW2"], (87.6, 97.6), (87.6, 103.0), (85.4, 103.0), s5_p2], 0.35, "B.Cu", "GND", "gnd_sw2_sw5_b")

    # Bridge SW5.2 (85.4, 106.2) -> via (85.4, 108.2) -> F.Cu ky=108.2 -> via (65.42, 108.2) -> U1.13 (65.42, 106.17)
    gnd_sw5_v = (85.4, 108.2)
    poly_track([s5_p2, gnd_sw5_v], 0.35, "B.Cu", "GND", "gnd_sw5_b")
    add_via(*gnd_sw5_v, "GND", "gnd_sw5_v")
    gnd_u1_v2 = (65.42, 108.2)
    poly_track([gnd_sw5_v, gnd_u1_v2], 0.40, "F.Cu", "GND", "gnd_bot_bridge_f")
    add_via(*gnd_u1_v2, "GND", "gnd_u1_v2")
    poly_track([gnd_u1_v2, u1_pad_coords["13"]], 0.40, "B.Cu", "GND", "gnd_u1_b2")
    add_via(132.0, 97.6, "GND", "gnd_stitch_r")
    poly_track([sw_pad2["SW4"], (132.0, 97.6)], 0.40, "F.Cu", "GND", "gnd_stitch_rf")

    # --- 5.10 Silkscreen & Fab Markings ---
    graphics = f"""  (gr_text "RF KEEP-OUT" (at {(rf_kx0+rf_kx1)/2:.3f} {(rf_ky0+rf_ky1)/2:.3f} 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.14))))
  (gr_text "Compact Stacked v1.0" (at {ox + 18.0:.3f} {oy + ph/2 - 1.6:.3f} 0) (layer "B.SilkS") (effects (font (size 0.9 0.9) (thickness 0.15)) (justify mirror)))
"""

    # --- 5.11 RF Keep-Out Rule Area (F.Cu + B.Cu) ---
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

    # --- 5.12 B.Cu GND Copper Pour Zone ---
    zx0, zx1 = ox - pw / 2 + 0.45, ox + pw / 2 - 0.45
    zy0, zy1 = oy - ph / 2 + 0.45, oy + ph / 2 - 0.45
    gnd_zone = f"""  (zone (net {net_id["GND"]}) (net_name "GND") (layer "B.Cu") (tstamp "{uid("gnd_pour_b")}")
    (hatch edge 0.5)
    (connect_pads (clearance 0.25))
    (min_thickness 0.25)
    (filled_areas_thickness no)
    (fill yes (thermal_gap 0.35) (thermal_bridge_width 0.4) (island_removal_mode 0))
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
    (title "Compact Stacked 4-Key Zigbee Kids' Remote Carrier PCB")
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
    (KICAD_DIR / "zigbee_kids_remote_compact.kicad_pcb").write_text(pcb)


def finalize_with_pcbnew():
    pcb_path = KICAD_DIR / "zigbee_kids_remote_compact.kicad_pcb"
    code = f"""
import pcbnew
board = pcbnew.LoadBoard({str(pcb_path)!r})
for ref in ("U1", "SW5", "J1"):
    fp = board.FindFootprintByReference(ref)
    if fp is not None and not fp.IsFlipped():
        fp.Flip(fp.GetPosition(), True)
filler = pcbnew.ZONE_FILLER(board)
filler.Fill(board.Zones())
board.Save({str(pcb_path)!r})
"""
    subprocess.run(["/usr/bin/python3", "-c", code], check=True)


def export_fab():
    pcb_path = KICAD_DIR / "zigbee_kids_remote_compact.kicad_pcb"
    subprocess.run(["kicad-cli", "pcb", "export", "gerbers", "-o", f"{FAB_DIR}/", str(pcb_path)], check=True)
    subprocess.run(["kicad-cli", "pcb", "export", "drill", "-o", f"{FAB_DIR}/", str(pcb_path)], check=True)
    subprocess.run(["kicad-cli", "pcb", "export", "pos", "--format", "csv", "--units", "mm", "-o", str(FAB_DIR / "zigbee_kids_remote_compact-pos.csv"), str(pcb_path)], check=True)
    subprocess.run(["kicad-cli", "pcb", "export", "step", "--subst-models", "-o", str(FAB_DIR / "zigbee_kids_remote_compact.step"), str(pcb_path)], check=True)


def main():
    write_project_and_tables()
    write_footprints()
    write_schematic()
    write_pcb()
    finalize_with_pcbnew()
    export_fab()
    print(f"Generated and finalized Compact KiCad project + fab files in {KICAD_DIR}")


if __name__ == "__main__":
    main()
