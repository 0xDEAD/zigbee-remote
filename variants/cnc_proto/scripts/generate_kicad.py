#!/usr/bin/env python3
"""
Generates a complete, portable, ERC-clean & CNC-DRC-clean single-sided (B.Cu only)
KiCad 7 prototype project for desktop CNC milling (Carbide Nomad / Shapeoko) using
the initial side-by-side placement layout.

Key CNC-First Engineering Constraints Enforced:
  - Single copper layer ONLY (B.Cu): 0 F.Cu tracks, 0 F.Cu pads, 0 vias, 0 jumpers
  - Board outline: 96.0 x 65.0 mm (strictly <= 70 x 100 mm copper blank w/ >= 2mm edge margin)
  - Minimum copper-to-copper clearance: >= 0.80 mm (> 1/32" = 0.794 mm endmill & 60° V-bit)
  - Minimum trace width: 0.80 mm signals, 1.00 mm VBAT power, 1.10 mm GND bus
  - All components top-mounted THT (soldered on B.Cu), 100% firmware/pinout compatible
  - Only 4 drill diameters: 1.0 mm, 1.2 mm, 1.9 mm, 3.4 mm
  - Explicit copper-free 2.4 GHz RF Keep-Out under XIAO ceramic chip antenna
"""

import json
import math
import subprocess
import uuid
from pathlib import Path

VARIANT_ROOT = Path(__file__).resolve().parent.parent
PARAMS = json.loads((VARIANT_ROOT / "design_params.json").read_text())

KICAD_DIR = VARIANT_ROOT / "kicad"
LIBS_DIR = KICAD_DIR / "libs"
FP_DIR = LIBS_DIR / "kids_remote_cnc.pretty"
FAB_DIR = KICAD_DIR / "fab"

PROJ_NAME = "zigbee_kids_remote_cnc"

for d in (KICAD_DIR, LIBS_DIR, FP_DIR, FAB_DIR):
    d.mkdir(parents=True, exist_ok=True)


def uid(name: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"zigbee-kids-remote-cnc.{name}"))


def to_kicad(x: float, y: float) -> tuple[float, float]:
    """Map world (x, y) [Y-up] to KiCad (kx, ky) [Y-down]."""
    ox = PARAMS["pcb"]["kicad_origin_x"]
    oy = PARAMS["pcb"]["kicad_origin_y"]
    return (round(ox + x, 4), round(oy - y, 4))


# =============================================================================
# 1. KiCad Project File + Library Tables (Strict CNC Milling DRC Rules!)
# =============================================================================
def write_project_and_tables():
    rules = PARAMS["cnc_rules"]
    proj = {
        "board": {
            "3dviewports": [],
            "design_settings": {
                "defaults": {
                    "board_outline_line_width": 0.1,
                    "copper_line_width": rules["signal_track_width_mm"],
                    "copper_text_size_h": 1.5,
                    "copper_text_size_v": 1.5,
                    "copper_text_thickness": 0.25,
                    "other_line_width": 0.15,
                    "silk_line_width": 0.15,
                    "silk_text_size_h": 1.0,
                    "silk_text_size_v": 1.0,
                    "silk_text_thickness": 0.15,
                },
                "rules": {
                    "min_clearance": rules["min_clearance_mm"],
                    "min_copper_edge_clearance": rules["min_copper_edge_clearance_mm"],
                    "min_hole_clearance": rules["min_hole_clearance_mm"],
                    "min_hole_to_hole": 0.5,
                    "min_microvia_diameter": 0.2,
                    "min_microvia_drill": 0.1,
                    "min_silk_clearance": 0.15,
                    "min_text_height": 0.8,
                    "min_text_thickness": 0.12,
                    "min_through_hole_diameter": 0.8,
                    "min_track_width": rules["min_track_width_mm"],
                    "min_via_annular_width": 0.35,
                    "min_via_diameter": 1.7,
                    "solder_mask_clearance": 0.05,
                    "solder_mask_min_width": 0.1,
                },
                "drc_exclusions": [],
            },
            "layer_presets": [],
        },
        "meta": {"filename": f"{PROJ_NAME}.kicad_pro", "version": 1},
        "net_settings": {
            "classes": [
                {
                    "bus_width": 12,
                    "clearance": rules["min_clearance_mm"],
                    "diff_pair_gap": 0.8,
                    "diff_pair_via_gap": 0.8,
                    "diff_pair_width": 0.8,
                    "line_style": 0,
                    "microvia_diameter": 0.3,
                    "microvia_drill": 0.1,
                    "name": "Default",
                    "pcb_color": "rgba(0, 0, 0, 0.000)",
                    "schematic_color": "rgba(0, 0, 0, 0.000)",
                    "track_width": rules["signal_track_width_mm"],
                    "via_diameter": 1.7,
                    "via_drill": 1.0,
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
    (KICAD_DIR / f"{PROJ_NAME}.kicad_pro").write_text(json.dumps(proj, indent=2) + "\n")

    (KICAD_DIR / "sym-lib-table").write_text(
        '(sym_lib_table\n  (version 7)\n  (lib (name "kids_remote_cnc")(type "KiCad")(uri "${KIPRJMOD}/libs/kids_remote_cnc.kicad_sym")(options "")(descr "CNC prototype portable symbols"))\n)\n'
    )
    (KICAD_DIR / "fp-lib-table").write_text(
        '(fp_lib_table\n  (version 7)\n  (lib (name "kids_remote_cnc")(type "KiCad")(uri "${KIPRJMOD}/libs/kids_remote_cnc.pretty")(options "")(descr "CNC prototype single-sided THT footprints"))\n)\n'
    )


# =============================================================================
# 2. Portable Symbol Library (100% Electrically Identical to Production Design!)
# =============================================================================
def build_symbol_library() -> str:
    return """(kicad_symbol_lib (version 20220914) (generator kicad_symbol_editor)
  (symbol "XIAO_nRF54L15_V1_2" (in_bom yes) (on_board yes)
    (property "Reference" "U" (at 0 21.59 0) (effects (font (size 1.27 1.27))))
    (property "Value" "XIAO_nRF54L15_V1_2" (at 0 -21.59 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "kids_remote_cnc:XIAO_nRF54L15_V1_2_THT_CNC" (at 0 -24.13 0) (effects (font (size 1.27 1.27)) hide))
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
    (property "Footprint" "kids_remote_cnc:LED_RGB_5mm_CA_THT_CNC" (at 0 -8.89 0) (effects (font (size 1.27 1.27)) hide))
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
    (property "Footprint" "kids_remote_cnc:R_Axial_P10.16mm_V_CNC" (at 0 -5.08 0) (effects (font (size 1.27 1.27)) hide))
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
    (property "Footprint" "kids_remote_cnc:LiPo_Header_2Pin_THT_CNC" (at 0 -7.62 0) (effects (font (size 1.27 1.27)) hide))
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
    (property "Footprint" "kids_remote_cnc:TestPad_THT_1.0mm_CNC" (at 0 -5.08 0) (effects (font (size 1.27 1.27)) hide))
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
# 3. Single-Sided (B.Cu ONLY!) CNC-Friendly Through-Hole Footprint Builders
# =============================================================================
def build_fp(name, descr, attr, layer, ref, val, ref_pos, val_pos, body_lines, pad_defs,
             board_pos=None, pad_nets=None, net_id=None, text_size=1.0, ref_on_fab=False):
    """Build either a library .kicad_mod (board_pos=None) or an exact matching board footprint."""
    is_board = board_pos is not None
    hdr = (
        f'  (footprint "kids_remote_cnc:{name}" (layer "{layer}")\n'
        f'    (tstamp "{uid(f"fp_{ref}_{board_pos}")}")\n'
        f'    (at {board_pos[0]:.4f} {board_pos[1]:.4f})\n'
        if is_board
        else f'(footprint "{name}" (version 20221018) (generator pcbnew)\n  (layer "{layer}")\n'
    )
    ind = "    " if is_board else "  "
    silk_layer = "F.Fab" if ref_on_fab else "F.SilkS"

    lines = [hdr.rstrip("\n")]
    lines.append(f'{ind}(descr "{descr}")')
    lines.append(f'{ind}(attr {attr})')
    lines.append(
        f'{ind}(fp_text reference "{ref}" (at {ref_pos[0]} {ref_pos[1]}) (layer "{silk_layer}") '
        f'(effects (font (size {text_size} {text_size}) (thickness 0.15))))'
    )
    lines.append(
        f'{ind}(fp_text value "{val}" (at {val_pos[0]} {val_pos[1]}) (layer "F.Fab") '
        f'(effects (font (size {text_size} {text_size}) (thickness 0.15))))'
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
    """
    Canonical definitions for all 8 single-sided CNC footprints.
    Every conductive pad uses (layers "B.Cu" "B.Mask") ONLY -> zero F.Cu copper!
    Every pad-to-pad clearance is >= 0.84 mm (> 1/32" = 0.794 mm).
    """
    # 1. XIAO nRF54L15 V1.2 THT (2x7 2.54mm headers, oval 1.70x2.80mm pads -> 0.84mm gap!)
    #    Plus 2x 1.0mm THT wire pads (2.40mm OD) aligned with XIAO's rear BAT+/BAT- pads.
    xiao_pads = []
    for i in range(7):
        px = round(7.62 - i * 2.54, 3)
        xiao_pads.append((str(i + 1), "thru_hole", "oval", px, -7.62, 1.70, 2.80, 1.0, '"B.Cu" "B.Mask"'))
        xiao_pads.append((str(14 - i), "thru_hole", "oval", px, 7.62, 1.70, 2.80, 1.0, '"B.Cu" "B.Mask"'))
    xiao_pads.append(("15", "thru_hole", "circle", 3.0, -2.2, 2.40, 2.40, 1.0, '"B.Cu" "B.Mask"'))
    xiao_pads.append(("16", "thru_hole", "circle", 3.0, 2.2, 2.40, 2.40, 1.0, '"B.Cu" "B.Mask"'))
    xiao_body = [
        '(fp_rect (start -10.5 -8.75) (end 10.5 8.75) (stroke (width 0.15) (type solid)) (fill none) (layer "F.Fab"))',
        '(fp_rect (start -10.7 -9.2) (end 10.7 9.2) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))',
        '(fp_line (start -10.4 -5.6) (end -10.4 5.6) (stroke (width 0.15) (type solid)) (layer "F.SilkS"))',
        '(fp_line (start 10.4 -5.6) (end 10.4 5.6) (stroke (width 0.15) (type solid)) (layer "F.SilkS"))',
        '(fp_text user "USB-C" (at 8.2 0 90) (layer "F.Fab") (effects (font (size 0.9 0.9) (thickness 0.15))))',
        '(fp_text user "B+" (at 0.7 -2.2) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.14))))',
        '(fp_text user "B-" (at 0.7 2.2) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.14))))',
    ]

    # 2. Kailh Choc v1 PG1350 (generous 2.80mm B.Cu pads around 1.2mm drill -> 0.80mm annular ring!)
    choc_pads = [
        ("", "np_thru_hole", "circle", 0, 0, 3.4, 3.4, 3.4, '"*.Cu" "*.Mask"'),
        ("", "np_thru_hole", "circle", -5.5, 0, 1.9, 1.9, 1.9, '"*.Cu" "*.Mask"'),
        ("", "np_thru_hole", "circle", 5.5, 0, 1.9, 1.9, 1.9, '"*.Cu" "*.Mask"'),
        ("1", "thru_hole", "circle", 0, -5.9, 2.80, 2.80, 1.2, '"B.Cu" "B.Mask"'),
        ("2", "thru_hole", "circle", -5.0, -3.8, 2.80, 2.80, 1.2, '"B.Cu" "B.Mask"'),
    ]
    choc_body = [
        '(fp_rect (start -7.5 -7.5) (end 7.5 7.5) (stroke (width 0.15) (type solid)) (fill none) (layer "F.Fab"))',
        '(fp_rect (start -7.7 -7.7) (end 7.7 7.7) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))',
        '(fp_rect (start -7.5 -7.5) (end 7.5 7.5) (stroke (width 0.15) (type solid)) (fill none) (layer "F.SilkS"))',
    ]

    # 3. 5mm 4-pin Common-Anode THT RGB LED (staggered leads, 180-deg: B top -> G -> A left -> R bottom)
    #    Min center-to-center distance = sqrt(1.27^2 + 2.80^2) = 3.075mm; 2.20mm pads -> 0.875mm gap!
    rgb_pads = [
        ("4", "thru_hole", "circle", 1.27, -4.20, 2.20, 2.20, 1.0, '"B.Cu" "B.Mask"'),  # Blue (top)
        ("3", "thru_hole", "circle", 0.00, -1.40, 2.20, 2.20, 1.0, '"B.Cu" "B.Mask"'),  # Green
        ("1", "thru_hole", "circle", -1.27, 1.40, 2.20, 2.20, 1.0, '"B.Cu" "B.Mask"'),  # Common Anode (longest, left)
        ("2", "thru_hole", "circle", 1.27, 4.20, 2.20, 2.20, 1.0, '"B.Cu" "B.Mask"'),   # Red (flat side, bottom)
    ]
    rgb_body = [
        '(fp_circle (center 0 0) (end 2.5 0) (stroke (width 0.15) (type solid)) (fill none) (layer "F.Fab"))',
        '(fp_circle (center 0 0) (end 2.8 0) (stroke (width 0.15) (type solid)) (fill none) (layer "F.SilkS"))',
        '(fp_line (start -1.8 2.4) (end 1.8 2.4) (stroke (width 0.2) (type solid)) (layer "F.SilkS"))',
        '(fp_rect (start -3.0 -5.6) (end 3.0 5.6) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))',
    ]

    # 4. 1/4W Axial THT Resistor (Vertical, 10.16mm lead pitch, 2.40mm circular pads, 1.0mm drill)
    #    7.76mm open copper corridor between pads allows wide CNC traces underneath resistor body!
    res_pads = [
        ("1", "thru_hole", "circle", 0, -5.08, 2.40, 2.40, 1.0, '"B.Cu" "B.Mask"'),
        ("2", "thru_hole", "circle", 0, 5.08, 2.40, 2.40, 1.0, '"B.Cu" "B.Mask"'),
    ]
    res_body = [
        '(fp_rect (start -1.25 -3.2) (end 1.25 3.2) (stroke (width 0.15) (type solid)) (fill none) (layer "F.Fab"))',
        '(fp_rect (start -1.25 -3.2) (end 1.25 3.2) (stroke (width 0.15) (type solid)) (fill none) (layer "F.SilkS"))',
        '(fp_line (start 0 -5.08) (end 0 -3.2) (stroke (width 0.15) (type solid)) (layer "F.Fab"))',
        '(fp_line (start 0 3.2) (end 0 5.08) (stroke (width 0.15) (type solid)) (layer "F.Fab"))',
        '(fp_rect (start -1.55 -6.5) (end 1.55 6.5) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))',
    ]

    # 5. 6x6mm 4-Pin THT Tactile Switch (Omron B3F style: 6.5x4.5mm pin spacing, top-mounted)
    #    Top pair ("1", "1") internally shorted; bottom pair ("2", "2") internally shorted.
    tact_pads = [
        ("1", "thru_hole", "circle", -3.25, -2.25, 2.40, 2.40, 1.0, '"B.Cu" "B.Mask"'),
        ("1", "thru_hole", "circle", 3.25, -2.25, 2.40, 2.40, 1.0, '"B.Cu" "B.Mask"'),
        ("2", "thru_hole", "circle", -3.25, 2.25, 2.40, 2.40, 1.0, '"B.Cu" "B.Mask"'),
        ("2", "thru_hole", "circle", 3.25, 2.25, 2.40, 2.40, 1.0, '"B.Cu" "B.Mask"'),
    ]
    tact_body = [
        '(fp_rect (start -3.0 -3.0) (end 3.0 3.0) (stroke (width 0.15) (type solid)) (fill none) (layer "F.Fab"))',
        '(fp_circle (center 0 0) (end 1.75 0) (stroke (width 0.15) (type solid)) (fill none) (layer "F.Fab"))',
        '(fp_rect (start -3.0 -3.0) (end 3.0 3.0) (stroke (width 0.15) (type solid)) (fill none) (layer "F.SilkS"))',
        '(fp_rect (start -4.7 -3.8) (end 4.7 3.8) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))',
    ]

    # 6. LiPo 2-Pin THT Header / Solder Pads (2.54mm vertical pitch, 2.80x1.70mm horizontal ovals -> 0.84mm gap!)
    #    Pad 2 (BAT-) on top (-1.27), Pad 1 (BAT+) on bottom (+1.27) matching planar bus order!
    lipo_pads = [
        ("2", "thru_hole", "oval", 0, -1.27, 2.80, 1.70, 1.0, '"B.Cu" "B.Mask"'),
        ("1", "thru_hole", "oval", 0, 1.27, 2.80, 1.70, 1.0, '"B.Cu" "B.Mask"'),
    ]
    lipo_body = [
        '(fp_rect (start -1.4 -2.54) (end 1.4 2.54) (stroke (width 0.15) (type solid)) (fill none) (layer "F.Fab"))',
        '(fp_rect (start -1.8 -2.8) (end 1.8 2.8) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))',
        '(fp_text user "-" (at -2.4 -1.27) (layer "F.SilkS") (effects (font (size 1.0 1.0) (thickness 0.18))))',
        '(fp_text user "+" (at -2.4 1.27) (layer "F.SilkS") (effects (font (size 1.0 1.0) (thickness 0.18))))',
    ]

    # 7. Spare UART THT Test Pad (1.0mm drill, 2.40mm B.Cu pad)
    tp_pads = [("1", "thru_hole", "circle", 0, 0, 2.40, 2.40, 1.0, '"B.Cu" "B.Mask"')]
    tp_body = [
        '(fp_circle (center 0 0) (end 1.3 0) (stroke (width 0.12) (type solid)) (fill none) (layer "F.SilkS"))',
        '(fp_rect (start -1.5 -1.5) (end 1.5 1.5) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))',
    ]

    # 8. M3 Bench Standoff Mounting Hole (3.4mm NPTH — shares drill size with Choc center pegs!)
    mh_pads = [("", "np_thru_hole", "circle", 0, 0, 3.4, 3.4, 3.4, '"*.Cu" "*.Mask"')]
    mh_body = [
        '(fp_circle (center 0 0) (end 2.4 0) (stroke (width 0.12) (type solid)) (fill none) (layer "F.Fab"))',
        '(fp_circle (center 0 0) (end 2.5 0) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))',
    ]

    return {
        "XIAO_nRF54L15_V1_2_THT_CNC": dict(
            descr="Seeed XIAO nRF54L15 V1.2 2x7 THT header (B.Cu only, 0.84mm gap) + BAT+/BAT- wire holes",
            attr="through_hole", layer="F.Cu", ref_pos=(-2.0, -4.5), val_pos=(0, 4.5),
            body_lines=xiao_body, pad_defs=xiao_pads, text_size=1.0,
        ),
        "SW_Kailh_Choc_V1_PG1350_CNC": dict(
            descr="Kailh Choc v1 PG1350 5-pin switch with oversized 2.8mm B.Cu CNC solder pads",
            attr="through_hole", layer="F.Cu", ref_pos=(0, 5.4), val_pos=(0, -8.5),
            body_lines=choc_body, pad_defs=choc_pads, text_size=1.0,
        ),
        "LED_RGB_5mm_CA_THT_CNC": dict(
            descr="5mm 4-pin Common-Anode THT RGB LED, staggered CNC pads (B-G-A-R top-to-bottom)",
            attr="through_hole", layer="F.Cu", ref_pos=(0, -6.5), val_pos=(0, 6.5),
            body_lines=rgb_body, pad_defs=rgb_pads, text_size=1.0,
        ),
        "R_Axial_P10.16mm_V_CNC": dict(
            descr="1/4W Axial THT Resistor, 10.16mm vertical lead pitch, 2.4mm B.Cu CNC pads",
            attr="through_hole", layer="F.Cu", ref_pos=(0, 0), val_pos=(0, 7.2),
            body_lines=res_body, pad_defs=res_pads, text_size=0.80,
        ),
        "SW_Tact_6x6mm_4Pin_THT_CNC": dict(
            descr="6x6mm 4-pin THT tactile switch (6.5x4.5mm), 2.4mm B.Cu CNC pads",
            attr="through_hole", layer="F.Cu", ref_pos=(-6.2, 0), val_pos=(0, 4.5),
            body_lines=tact_body, pad_defs=tact_pads, text_size=0.9,
        ),
        "LiPo_Header_2Pin_THT_CNC": dict(
            descr="2-pin 2.54mm THT battery header / solder holes (B.Cu only, 0.84mm gap)",
            attr="through_hole", layer="F.Cu", ref_pos=(-4.8, 0), val_pos=(0, 3.6),
            body_lines=lipo_body, pad_defs=lipo_pads, text_size=0.9,
        ),
        "TestPad_THT_1.0mm_CNC": dict(
            descr="1.0mm THT test point / 0.1-in header pin pad (B.Cu only)",
            attr="through_hole", layer="F.Cu", ref_pos=(0, -2.2), val_pos=(0, 2.2),
            body_lines=tp_body, pad_defs=tp_pads, text_size=0.85,
        ),
        "MountingHole_3.4mm_M3_NPTH": dict(
            descr="3.4mm NPTH M3 bench standoff hole (same drill size as Choc center peg)",
            attr="exclude_from_pos_files exclude_from_bom", layer="F.Cu", ref_pos=(0, -3.2), val_pos=(0, 3.2),
            body_lines=mh_body, pad_defs=mh_pads, text_size=0.85, ref_on_fab=True,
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
# 4. Schematic Generator (100% Identical Electrical Connectivity!)
# =============================================================================
def write_schematic():
    sym_lib_content = build_symbol_library()
    (LIBS_DIR / "kids_remote_cnc.kicad_sym").write_text(sym_lib_content)

    embedded = sym_lib_content.strip()
    first_nl = embedded.index("\n")
    inner_syms = embedded[first_nl + 1 : embedded.rfind(")")]
    for sname in ("XIAO_nRF54L15_V1_2", "SW_Push", "LED_RGB_CA", "R_Small", "Conn_Battery_2Pin", "TestPoint", "GND", "PWR_FLAG"):
        inner_syms = inner_syms.replace(f'(symbol "{sname}"', f'(symbol "kids_remote_cnc:{sname}"', 1)

    root_uuid = uid("root_sheet")
    items = []

    def add_sym(lib_id, ref, val, fp, x, y, rot=0, pins=None, ref_dy=-3.81, val_dy=3.81, hide_ref=False):
        suid = uid(f"sch_sym_{ref}_{x}_{y}")
        pin_lines = "\n".join(f'    (pin "{p}" (uuid "{uid(f"pin_{ref}_{p}_{x}_{y}")}"))' for p in (pins or []))
        ref_hide = " hide" if hide_ref else ""
        items.append(f"""  (symbol (lib_id "kids_remote_cnc:{lib_id}") (at {x} {y} {rot}) (unit 1)
    (in_bom yes) (on_board yes) (dnp no)
    (uuid "{suid}")
    (property "Reference" "{ref}" (at {x} {round(y+ref_dy, 3)} 0) (effects (font (size 1.27 1.27)){ref_hide}))
    (property "Value" "{val}" (at {x} {round(y+val_dy, 3)} 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "{fp}" (at {x} {y} 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "~" (at {x} {y} 0) (effects (font (size 1.27 1.27)) hide))
{pin_lines}
    (instances
      (project "{PROJ_NAME}"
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
        "kids_remote_cnc:XIAO_nRF54L15_V1_2_THT_CNC", ux, uy,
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
        ("SW1", "Kailh_Choc_V1_Key1", "kids_remote_cnc:SW_Kailh_Choc_V1_PG1350_CNC", "KEY_1", 60.96, 63.50),
        ("SW2", "Kailh_Choc_V1_Key2", "kids_remote_cnc:SW_Kailh_Choc_V1_PG1350_CNC", "KEY_2", 60.96, 78.74),
        ("SW3", "Kailh_Choc_V1_Key3", "kids_remote_cnc:SW_Kailh_Choc_V1_PG1350_CNC", "KEY_3", 60.96, 93.98),
        ("SW4", "Kailh_Choc_V1_Key4", "kids_remote_cnc:SW_Kailh_Choc_V1_PG1350_CNC", "KEY_4", 60.96, 109.22),
        ("SW5", "SW_Tact_Pair", "kids_remote_cnc:SW_Tact_6x6mm_4Pin_THT_CNC", "BTN_PAIR", 60.96, 124.46),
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
    add_sym("Conn_Battery_2Pin", "J1", "LiPo_502035_400mAh", "kids_remote_cnc:LiPo_Header_2Pin_THT_CNC", jx, jy, pins=["1", "2"], ref_dy=-5.5, val_dy=5.5)
    add_wire(67.31, 143.51, 77.47, 143.51, "j1_pos")
    add_label("VBAT_POS", 70.00, 143.51, 0)
    add_wire(67.31, 146.05, 77.47, 146.05, "j1_neg")
    add_label("VBAT_NEG", 70.00, 146.05, 0)

    dx, dy = 203.20, 93.98
    add_sym("LED_RGB_CA", "D1", "LED_RGB_5mm_CA", "kids_remote_cnc:LED_RGB_5mm_CA_THT_CNC", dx, dy, pins=["1", "2", "3", "4"], ref_dy=-6.8, val_dy=6.8)
    add_wire(182.88, dy, 195.58, dy, "d1_anode")
    add_label("LED_COM_A", 182.88, dy, 0)

    for rref, rval, dpin_y, ry, net in [
        ("R1", "1k", 91.44, 83.82, "LED_R_N"),
        ("R2", "1k", 93.98, 93.98, "LED_G_N"),
        ("R3", "680R", 96.52, 104.14, "LED_B_N"),
    ]:
        rx_c = 226.06
        add_sym("R_Small", rref, rval, "kids_remote_cnc:R_Axial_P10.16mm_V_CNC", rx_c, ry, pins=["1", "2"], ref_dy=-2.54, val_dy=2.54)
        mid_x = 215.90
        if abs(dpin_y - ry) > 0.01:
            add_wire(210.82, dpin_y, mid_x, dpin_y, f"{rref}_a")
            add_wire(mid_x, dpin_y, mid_x, ry, f"{rref}_b")
            add_wire(mid_x, ry, 220.98, ry, f"{rref}_c")
        else:
            add_wire(210.82, dpin_y, 220.98, ry, f"{rref}_direct")
        add_wire(231.14, ry, 243.84, ry, f"{rref}_out")
        add_label(net, 233.68, ry, 0)

    add_sym("TestPoint", "TP1", "UART_TX", "kids_remote_cnc:TestPad_THT_1.0mm_CNC", 215.90, 124.46, pins=["1"], ref_dy=-2.54, val_dy=2.54)
    add_wire(198.12, 124.46, 213.36, 124.46, "tp1_w")
    add_label("UART_TX_SPARE", 198.12, 124.46, 0)

    add_sym("TestPoint", "TP2", "UART_RX", "kids_remote_cnc:TestPad_THT_1.0mm_CNC", 215.90, 137.16, pins=["1"], ref_dy=-2.54, val_dy=2.54)
    add_wire(198.12, 137.16, 213.36, 137.16, "tp2_w")
    add_label("UART_RX_SPARE", 198.12, 137.16, 0)

    sch = f"""(kicad_sch (version 20230121) (generator eeschema)
  (uuid "{root_uuid}")
  (paper "A4")
  (title_block
    (title "4-Key Zigbee Remote — 1-Sided CNC Proto")
    (date "2026-12-01")
    (rev "1.0-CNC")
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
    (KICAD_DIR / f"{PROJ_NAME}.kicad_sch").write_text(sch)


# =============================================================================
# 5. Single-Sided (B.Cu ONLY!) Planar Routed PCB Generator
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

    w_sig = PARAMS["cnc_rules"]["signal_track_width_mm"]   # 0.80 mm
    w_pwr = PARAMS["cnc_rules"]["power_track_width_mm"]    # 1.00 mm
    w_gnd = PARAMS["cnc_rules"]["gnd_track_width_mm"]      # 1.10 mm

    specs = get_fp_specs()
    footprints = []
    tracks = []

    def seg(x1, y1, x2, y2, w, net_name, tag):
        """Add a B.Cu ONLY copper segment."""
        if abs(x1 - x2) < 1e-5 and abs(y1 - y2) < 1e-5:
            return
        tracks.append(
            f'  (segment (start {x1:.4f} {y1:.4f}) (end {x2:.4f} {y2:.4f}) (width {w:.3f}) (layer "B.Cu") (net {net_id[net_name]}) (tstamp "{uid(f"seg_{tag}")}"))'
        )

    def poly_track(pts, w, net_name, tag):
        for i in range(len(pts) - 1):
            seg(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], w, net_name, f"{tag}_{i}")

    # --- 5.1 Place U1 (XIAO nRF54L15 V1.2 via 2x7 THT headers) ---
    ux, uy = to_kicad(PARAMS["xiao"]["x"], PARAMS["xiao"]["y"])  # (127.2, 84.8)
    u1_pin_nets = {
        "1": "KEY_1", "2": "KEY_2", "3": "KEY_3", "4": "KEY_4",
        "5": "BTN_PAIR", "6": "LED_COM_A", "7": "UART_TX_SPARE",
        "8": "UART_RX_SPARE", "9": "LED_R_N", "10": "LED_G_N", "11": "LED_B_N",
        "12": "", "13": "GND", "14": "", "15": "VBAT_POS", "16": "VBAT_NEG",
    }
    u1_pad = {}
    for i in range(7):
        px = round(7.62 - i * 2.54, 3)
        u1_pad[str(i + 1)] = (round(ux + px, 4), round(uy - 7.62, 4))
        u1_pad[str(14 - i)] = (round(ux + px, 4), round(uy + 7.62, 4))
    u1_pad["15"] = (round(ux + 3.0, 4), round(uy - 2.2, 4))
    u1_pad["16"] = (round(ux + 3.0, 4), round(uy + 2.2, 4))
    footprints.append(build_fp(
        "XIAO_nRF54L15_V1_2_THT_CNC", ref="U1", val="XIAO_nRF54L15_V1_2",
        board_pos=(ux, uy), pad_nets=u1_pin_nets, net_id=net_id, **specs["XIAO_nRF54L15_V1_2_THT_CNC"]
    ))

    # --- 5.2 Place 4x Kailh Choc v1 Switches (SW1..SW4, side-by-side 18mm pitch) ---
    sw_pad1, sw_pad2 = {}, {}
    sw_centers = {}
    for idx, wx in enumerate(PARAMS["keys"]["x_positions"]):
        ref = f"SW{idx+1}"
        net = f"KEY_{idx+1}"
        kx, ky = to_kicad(wx, PARAMS["keys"]["y"])  # ky = 122.0
        sw_centers[ref] = (kx, ky)
        sw_pad1[ref] = (round(kx, 4), round(ky - 5.9, 4))
        sw_pad2[ref] = (round(kx - 5.0, 4), round(ky - 3.8, 4))
        footprints.append(build_fp(
            "SW_Kailh_Choc_V1_PG1350_CNC", ref=ref, val=f"Kailh_Choc_V1_Key{idx+1}",
            board_pos=(kx, ky), pad_nets={"1": net, "2": "GND"}, net_id=net_id, **specs["SW_Kailh_Choc_V1_PG1350_CNC"]
        ))

    # --- 5.3 Place SW5 (6x6mm 4-pin THT Pairing Tact Switch, top-mounted) ---
    s5x, s5y = to_kicad(PARAMS["pair_switch"]["x"], PARAMS["pair_switch"]["y"])  # (78.0, 94.5)
    s5_p1_l = (round(s5x - 3.25, 4), round(s5y - 2.25, 4))
    s5_p1_r = (round(s5x + 3.25, 4), round(s5y - 2.25, 4))
    s5_p2_l = (round(s5x - 3.25, 4), round(s5y + 2.25, 4))
    s5_p2_r = (round(s5x + 3.25, 4), round(s5y + 2.25, 4))
    footprints.append(build_fp(
        "SW_Tact_6x6mm_4Pin_THT_CNC", ref="SW5", val="SW_Tact_Pair",
        board_pos=(s5x, s5y), pad_nets={"1": "BTN_PAIR", "2": "GND"}, net_id=net_id, **specs["SW_Tact_6x6mm_4Pin_THT_CNC"]
    ))

    # --- 5.4 Place D1 (5mm Common-Anode THT RGB LED) ---
    dx, dy = to_kicad(PARAMS["led_rgb"]["x"], PARAMS["led_rgb"]["y"])  # (97.0, 84.8)
    d1_p4 = (round(dx + 1.27, 4), round(dy - 4.20, 4))  # Blue (top)
    d1_p3 = (round(dx + 0.00, 4), round(dy - 1.40, 4))  # Green
    d1_p1 = (round(dx - 1.27, 4), round(dy + 1.40, 4))  # Common Anode (left)
    d1_p2 = (round(dx + 1.27, 4), round(dy + 4.20, 4))  # Red (bottom)
    footprints.append(build_fp(
        "LED_RGB_5mm_CA_THT_CNC", ref="D1", val="LED_RGB_5mm_CA",
        board_pos=(dx, dy),
        pad_nets={"1": "LED_COM_A", "2": "LED_R_MID", "3": "LED_G_MID", "4": "LED_B_MID"},
        net_id=net_id, **specs["LED_RGB_5mm_CA_THT_CNC"]
    ))

    # --- 5.5 Place R1, R2, R3 (Vertical 1/4W Axial THT Resistors, 10.16mm pitch) ---
    r_p1, r_p2 = {}, {}
    for idx, (rref, rval, n1, n2) in enumerate([
        ("R1", "1k", "LED_R_MID", "LED_R_N"),
        ("R2", "1k", "LED_G_MID", "LED_G_N"),
        ("R3", "680R", "LED_B_MID", "LED_B_N"),
    ]):
        rx_k, ry_k = to_kicad(PARAMS["resistors"]["x_positions"][idx], PARAMS["resistors"]["y"])
        r_p1[rref] = (round(rx_k, 4), round(ry_k - 5.08, 4))
        r_p2[rref] = (round(rx_k, 4), round(ry_k + 5.08, 4))
        footprints.append(build_fp(
            "R_Axial_P10.16mm_V_CNC", ref=rref, val=rval,
            board_pos=(rx_k, ry_k), pad_nets={"1": n1, "2": n2}, net_id=net_id, **specs["R_Axial_P10.16mm_V_CNC"]
        ))

    # --- 5.6 Place J1 (LiPo 2-Pin THT Header / Solder Pads) ---
    jx, jy = to_kicad(PARAMS["lipo_header"]["x"], PARAMS["lipo_header"]["y"])  # (90.0, 104.23)
    j1_p2 = (round(jx, 4), round(jy - 1.27, 4))  # VBAT_NEG (top)
    j1_p1 = (round(jx, 4), round(jy + 1.27, 4))  # VBAT_POS (bottom)
    footprints.append(build_fp(
        "LiPo_Header_2Pin_THT_CNC", ref="J1", val="LiPo_502035_400mAh",
        board_pos=(jx, jy), pad_nets={"1": "VBAT_POS", "2": "VBAT_NEG"}, net_id=net_id, **specs["LiPo_Header_2Pin_THT_CNC"]
    ))

    # --- 5.7 Place Spare UART THT Test Points (TP1, TP2) ---
    tp1x, tp1y = to_kicad(PARAMS["test_points"]["tp1"]["x"], PARAMS["test_points"]["tp1"]["y"])
    tp2x, tp2y = to_kicad(PARAMS["test_points"]["tp2"]["x"], PARAMS["test_points"]["tp2"]["y"])
    for tpref, tpx, tpy, tpnet in [("TP1", tp1x, tp1y, "UART_TX_SPARE"), ("TP2", tp2x, tp2y, "UART_RX_SPARE")]:
        footprints.append(build_fp(
            "TestPad_THT_1.0mm_CNC", ref=tpref, val=tpnet,
            board_pos=(tpx, tpy), pad_nets={"1": tpnet}, net_id=net_id, **specs["TestPad_THT_1.0mm_CNC"]
        ))

    # --- 5.8 Place 4x M3 Standoff Mounting Holes (3.4mm NPTH) ---
    for h in PARAMS["pcb"]["mounting_holes"]:
        hx, hy = to_kicad(h["x"], h["y"])
        footprints.append(build_fp(
            "MountingHole_3.4mm_M3_NPTH", ref=h["ref"], val="M3_NPTH_3.4mm",
            board_pos=(hx, hy), pad_nets=None, net_id=net_id, **specs["MountingHole_3.4mm_M3_NPTH"]
        ))

    # =========================================================================
    # 5.9 100% Planar, Single-Sided (B.Cu ONLY), Zero-Via, Zero-Jumper Routing
    #     Every copper-to-copper gap >= 0.84 mm (> 1/32" endmill & 60° V-bit!)
    # =========================================================================

    # A. KEY_1..KEY_4 (U1 pins 1..4 -> wrap top & right -> bus -> SW1..SW4 pin 1)
    #    Completely nested: 0 crossings, >= 0.90 mm trace-to-trace clearance!
    key_specs = [
        ("KEY_1", "1", "SW1", 74.4, 141.1, 108.2),
        ("KEY_2", "2", "SW2", 72.7, 142.8, 109.9),
        ("KEY_3", "3", "SW3", 71.0, 144.5, 111.6),
        ("KEY_4", "4", "SW4", 69.3, 146.2, 113.3),
    ]
    for knet, upin, swref, y_top, x_right, y_bus in key_specs:
        up = u1_pad[upin]
        sp = sw_pad1[swref]
        poly_track([
            up,
            (up[0], y_top),
            (x_right, y_top),
            (x_right, y_bus),
            (sp[0], y_bus),
            sp,
        ], w_sig, knet, knet.lower())

    # B. BTN_PAIR: U1.5 -> top corridor (left of KEY_4) -> drop between LiPo & D1 -> SW5 top pads
    poly_track([
        u1_pad["5"],
        (u1_pad["5"][0], 69.3),
        (90.8, 69.3),
        (90.8, s5_p1_r[1]),
        s5_p1_r,
        s5_p1_l,
    ], w_sig, "BTN_PAIR", "btn_pair")

    # C. LED_COM_A: U1.6 -> below BTN_PAIR -> drop left of D1 -> D1.1 (Common Anode)
    poly_track([
        u1_pad["6"],
        (u1_pad["6"][0], 71.2),
        (92.8, 71.2),
        (92.8, d1_p1[1]),
        d1_p1,
    ], w_sig, "LED_COM_A", "led_com_a")

    # D. Spare UART Test Points: U1.7 -> TP1 and U1.8 -> TP2 (straight short horizontal stubs!)
    poly_track([u1_pad["7"], (tp1x, tp1y)], w_sig, "UART_TX_SPARE", "uart_tx")
    poly_track([u1_pad["8"], (tp2x, tp2y)], w_sig, "UART_RX_SPARE", "uart_rx")

    # E. D1 (R, G, B) -> R1, R2, R3 top pads (routing G & R cleanly through 7.76mm axial resistor spans!)
    #    - Blue (D1.4, top) -> R3.1 (leftmost resistor, x=103.5)
    poly_track([d1_p4, (100.8, d1_p4[1]), (100.8, r_p1["R3"][1]), r_p1["R3"]], w_sig, "LED_B_MID", "led_b_mid")
    #    - Green (D1.3, upper-mid) -> under R3 body at y=83.4 -> up to R2.1 (middle resistor, x=107.0)
    poly_track([d1_p3, (107.0, d1_p3[1]), r_p1["R2"]], w_sig, "LED_G_MID", "led_g_mid")
    #    - Red (D1.2, bottom) -> up-right under R3 & R2 bodies at y=86.2 -> up to R1.1 (rightmost resistor, x=110.5)
    poly_track([d1_p2, (100.8, d1_p2[1]), (100.8, 86.2), (110.5, 86.2), r_p1["R1"]], w_sig, "LED_R_MID", "led_r_mid")

    # F. R1, R2, R3 bottom pads -> U1.9 (R), U1.10 (G), U1.11 (B)
    poly_track([r_p2["R1"], (r_p2["R1"][0], 95.4), (u1_pad["9"][0], 95.4), u1_pad["9"]], w_sig, "LED_R_N", "led_r_n")
    poly_track([r_p2["R2"], (r_p2["R2"][0], 97.1), (u1_pad["10"][0], 97.1), u1_pad["10"]], w_sig, "LED_G_N", "led_g_n")
    poly_track([r_p2["R3"], (r_p2["R3"][0], 98.8), (u1_pad["11"][0], 98.8), u1_pad["11"]], w_sig, "LED_B_N", "led_b_n")

    # G. VBAT_NEG & VBAT_POS: U1.16/U1.15 -> exit +X between U1 rows -> drop inside KEY_1 -> left to J1!
    poly_track([
        u1_pad["16"],
        (137.2, u1_pad["16"][1]),
        (137.2, j1_p2[1]),
        j1_p2,
    ], w_pwr, "VBAT_NEG", "vbat_neg")
    poly_track([
        u1_pad["15"],
        (139.2, u1_pad["15"][1]),
        (139.2, j1_p1[1]),
        j1_p1,
    ], w_pwr, "VBAT_POS", "vbat_pos")

    # H. GND Bus (1.10 mm wide!): U1.13 -> below LED_B_N -> above J1 -> SW5.2 -> around LEFT of SW1 -> bottom rail -> SW1..SW4.2!
    gnd_y_mid = 100.6
    gnd_x_left = 62.0
    gnd_y_bot = 126.0
    poly_track([
        u1_pad["13"],
        (u1_pad["13"][0], gnd_y_mid),
        (gnd_x_left, gnd_y_mid),
        (gnd_x_left, gnd_y_bot),
        (118.0, gnd_y_bot),
    ], w_gnd, "GND", "gnd_trunk")

    # SW5 GND branch (both bottom pads of 4-pin tact switch tied cleanly to GND trunk)
    poly_track([s5_p2_l, s5_p2_r, (s5_p2_r[0], gnd_y_mid)], w_gnd, "GND", "gnd_sw5")

    # SW1..SW4 Pin 2 GND branches (passing cleanly through the 5.1mm corridor between adjacent switches!)
    poly_track([(gnd_x_left, sw_pad2["SW1"][1]), sw_pad2["SW1"]], w_gnd, "GND", "gnd_sw1")
    for swref, bx in [("SW2", 82.0), ("SW3", 100.0), ("SW4", 118.0)]:
        sp2 = sw_pad2[swref]
        poly_track([(bx, gnd_y_bot), (bx, sp2[1]), sp2], w_gnd, "GND", f"gnd_{swref.lower()}")

    # --- 5.10 Silkscreen & Fab Markings (Assembly Reference for Top Side) ---
    rf_kx0, rf_ky0 = to_kicad(PARAMS["pcb"]["rf_keepout"]["x_min"], PARAMS["pcb"]["rf_keepout"]["y_max"])
    rf_kx1, rf_ky1 = to_kicad(PARAMS["pcb"]["rf_keepout"]["x_max"], PARAMS["pcb"]["rf_keepout"]["y_min"])
    lipo = PARAMS["lipo"]
    bx0, by0 = to_kicad(lipo["x"] - lipo["length_x"] / 2, lipo["y"] + lipo["width_y"] / 2)
    bx1, by1 = to_kicad(lipo["x"] + lipo["length_x"] / 2, lipo["y"] - lipo["width_y"] / 2)

    graphics = f"""  (gr_rect (start {bx0:.3f} {by0:.3f}) (end {bx1:.3f} {by1:.3f}) (stroke (width 0.15) (type dash)) (fill none) (layer "F.SilkS") (tstamp "{uid("bat_box")}"))
  (gr_text "502035 LiPo (3.7V 400mAh)" (at {(bx0+bx1)/2:.3f} {(by0+by1)/2:.3f} 0) (layer "F.SilkS") (effects (font (size 1.2 1.2) (thickness 0.18))))
  (gr_rect (start {rf_kx0:.3f} {rf_ky0:.3f}) (end {rf_kx1:.3f} {rf_ky1:.3f}) (stroke (width 0.15) (type dash)) (fill none) (layer "Eco1.User") (tstamp "{uid("rf_eco")}"))
  (gr_text "RF KEEP-OUT" (at {(rf_kx0+rf_kx1)/2:.3f} {(rf_ky0+rf_ky1)/2:.3f} 90) (layer "F.Fab") (effects (font (size 0.85 0.85) (thickness 0.14))))
  (gr_text "Zigbee Remote v1.0 CNC-1L (96x65mm)" (at {ox:.3f} {oy + ph/2 - 1.4:.3f} 0) (layer "F.SilkS") (effects (font (size 0.9 0.9) (thickness 0.15))))
"""

    # --- 5.11 RF Keep-Out Rule Area (Enforces 0 Copper Under XIAO Ceramic Antenna) ---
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

    nets_sexp = "\n".join(f'  (net {i} "{name}")' for i, name in nets)

    pcb = f"""(kicad_pcb (version 20221018) (generator pcbnew)
  (general
    (thickness {PARAMS["pcb"]["thickness_z"]})
  )
  (paper "A4")
  (title_block
    (title "4-Key Zigbee Kids' Remote — Single-Sided CNC Prototype PCB (96x65mm)")
    (date "2026-12-01")
    (rev "1.0-CNC")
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
      (layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))
      (layer "dielectric 1" (type "core") (thickness 1.54) (material "FR1/FR4 Single-Sided") (epsilon_r 4.5) (loss_tangent 0.02))
      (layer "B.Cu" (type "copper") (thickness 0.035))
      (layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))
      (layer "B.SilkS" (type "Bottom Silk Screen"))
      (copper_finish "Bare Copper (CNC Milled)")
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
{keepout_zone}
)
"""
    (KICAD_DIR / f"{PROJ_NAME}.kicad_pcb").write_text(pcb)


def export_fab_outputs():
    """Export CNC-ready Gerbers, Merged + Split Excellon Drills, and 3D STEP."""
    pcb = KICAD_DIR / f"{PROJ_NAME}.kicad_pcb"

    # 1. Gerbers (B.Cu, Edge.Cuts, Eco1.User RF keepout, F.SilkS, F.Fab) — absolute origin matching drills!
    subprocess.run([
        "kicad-cli", "pcb", "export", "gerbers",
        "-o", str(FAB_DIR),
        "-l", "B.Cu,Edge.Cuts,F.SilkS,F.Fab,Eco1.User",
        str(pcb),
    ], check=True)

    # 2. Merged Excellon Drill file (ideal for Carbide Copper & FlatCAM — single .drl file!)
    subprocess.run([
        "kicad-cli", "pcb", "export", "drill",
        "-o", str(FAB_DIR) + "/",
        "--format", "excellon",
        "--drill-origin", "absolute",
        "--excellon-units", "mm",
        "--generate-map",
        "--map-format", "gerberx2",
        str(pcb),
    ], check=True)

    # 3. Also export split PTH / NPTH drill files (helpful if user wants to drill 1.0/1.2mm & mill 1.9/3.4mm!)
    subprocess.run([
        "kicad-cli", "pcb", "export", "drill",
        "-o", str(FAB_DIR) + "/",
        "--format", "excellon",
        "--drill-origin", "absolute",
        "--excellon-units", "mm",
        "--excellon-separate-th",
        str(pcb),
    ], check=True)

    # 4. 3D STEP model
    subprocess.run([
        "kicad-cli", "pcb", "export", "step",
        "-o", str(FAB_DIR / f"{PROJ_NAME}.step"),
        "--subst-models",
        str(pcb),
    ], check=True)


def main():
    write_project_and_tables()
    write_footprints()
    write_schematic()
    write_pcb()
    export_fab_outputs()
    print(f"Generated CNC single-sided KiCad project & fab outputs in {KICAD_DIR}")


if __name__ == "__main__":
    main()
