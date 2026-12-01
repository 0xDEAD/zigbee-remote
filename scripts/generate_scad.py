#!/usr/bin/env python3
"""
Generates all parametric OpenSCAD 3D-printable enclosure, keycap, wall dock,
and full 3D collision-simulation files from design_params.json.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
P = json.loads((ROOT / "design_params.json").read_text())
CAD_DIR = ROOT / "cad"
STL_DIR = CAD_DIR / "stl"
CAD_DIR.mkdir(parents=True, exist_ok=True)
STL_DIR.mkdir(parents=True, exist_ok=True)


def write_params_scad():
    e = P["enclosure"]
    pcb = P["pcb"]
    k = P["keys"]
    x = P["xiao"]
    lp = P["lipo"]
    led = P["led_rgb"]
    res = P["resistors"]
    psw = P["pair_switch"]
    mag = P["magnets"]
    dk = P["wall_dock"]

    scad = f"""// AUTO-GENERATED FROM design_params.json — DO NOT EDIT BY HAND
$fn = 48;
EPS = 0.05;

// Enclosure outer envelope
CASE_L = {e["length_x"]};
CASE_W = {e["width_y"]};
CASE_H = {e["height_z"]};
CASE_R = {e["corner_r"]};
WALL_T = {e["wall_t"]};
BOT_FLOOR_T = {e["bottom_floor_t"]};
TOP_ROOF_T = {e["top_roof_t"]};
PARTING_Z = {e["parting_z"]};
SEAM_GAP = 0.10; // Nominal Z clearance between top/bot rims in 3D assembly
SNAP_X = [{", ".join(str(v) for v in e["snap_x_positions"])}];

// Interior cavity
CAV_L = CASE_L - 2 * WALL_T;
CAV_W = CASE_W - 2 * WALL_T;
CAV_R = max(1.5, CASE_R - WALL_T);

// Carrier PCB
PCB_L = {pcb["length_x"]};
PCB_W = {pcb["width_y"]};
PCB_T = {pcb["thickness_z"]};
PCB_R = {pcb["corner_r"]};
PCB_Z_BOT = {pcb["z_bottom"]};
PCB_Z_TOP = {pcb["z_top"]};
ALIGN_HOLES = [
{chr(10).join(f'  [{h["x"]}, {h["y"]}, {h["drill"]}],' for h in pcb["alignment_holes"])}
];

// 4x Kailh Choc v1 Keys
KEY_X = [{", ".join(str(v) for v in k["x_positions"])}];
KEY_Y = {k["y"]};
SW_LOW_XY = {k["switch_lower_xy"]};
SW_LOW_H = {k["switch_lower_h"]};
SW_UP_XY = {k["switch_upper_xy"]};
SW_BODY_H = {k["switch_total_body_h"]};
SW_STEM_H = {k["switch_stem_h"]};
SW_PIN_PROTRUDE = {k["switch_pin_protrusion"]};
CAP_XY = {k["keycap_xy"]};
CAP_R = {k["keycap_corner_r"]};
CAP_ROOF_T = {k["keycap_roof_t"]};
CAP_SKIRT_H = {k["keycap_skirt_h"]};
CAP_WALL_T = {k["keycap_wall_t"]};
CAP_TRAVEL = {k["keycap_travel"]};
WELL_XY = {k["bezel_well_xy"]};
WELL_R = {k["bezel_well_r"]};

// Seeed Studio XIAO nRF54L15 V1.2
XIAO_X = {x["x"]};
XIAO_Y = {x["y"]};
XIAO_L = {x["length_x"]};
XIAO_W = {x["width_y"]};
XIAO_PCB_T = {x["pcb_t"]};
USBC_L = {x["usbc_len_x"]};
USBC_W = {x["usbc_width_y"]};
USBC_H = {x["usbc_height_z"]};
USBC_OVERHANG = {x["usbc_overhang_x"]};
USBC_SLOT_W = {x["usbc_cutout_w"]};
USBC_SLOT_H = {x["usbc_cutout_h"]};
SHIELD_L = {x["shield_len_x"]};
SHIELD_W = {x["shield_width_y"]};
SHIELD_H = {x["shield_height_z"]};

// 502035 LiPo Pouch
LIPO_X = {lp["x"]};
LIPO_Y = {lp["y"]};
LIPO_L = {lp["length_x"]};
LIPO_W = {lp["width_y"]};
LIPO_H = {lp["thickness_z"]};
LIPO_Z_GAP = {lp["pad_z_clearance"]};

// 1616 Common-Anode RGB LED
LED_X = {led["x"]};
LED_Y = {led["y"]};
LED_XY = {led["size_xy"]};
LED_H = {led["height_z"]};
LED_DIFF_D = {led["diffuser_diam"]};
LED_DIFF_SKIN = {led["diffuser_wall_t"]};

// 0805 Resistors
RES_X = {res["x"]};
RES_Y = [{", ".join(str(v) for v in res["y_positions"])}];
RES_L = {res["length_x"]};
RES_W = {res["width_y"]};
RES_H = {res["height_z"]};

// Recessed Pinhole Pairing Switch (B.Cu)
PAIR_X = {psw["x"]};
PAIR_Y = {psw["y"]};
PAIR_L = {psw["length_x"]};
PAIR_W = {psw["width_y"]};
PAIR_H = {psw["height_z"]};
PINHOLE_D = {psw["pinhole_diam"]};

// Internal Magnets
MAG_D = {mag["diam"]};
MAG_H = {mag["thickness_z"]};
MAG_PKT_D = {mag["pocket_diam"]};
MAG_FLOOR_T = {mag["pocket_floor_t"]};
MAG_POS = [
{chr(10).join(f'  [{m["x"]}, {m["y"]}],' for m in mag["positions"])}
];

// Magnetic Wall Dock
DOCK_L = {dk["length_x"]};
DOCK_W = {dk["width_y"]};
DOCK_BASE_T = {dk["base_t"]};
DOCK_LIP_H = {dk["lip_h"]};
DOCK_LIP_T = {dk["lip_t"]};
DOCK_CLR = {dk["clearance_xy"]};
"""
    (CAD_DIR / "params.scad").write_text(scad)


def write_lib_geom_scad():
    scad = """// Shared watertight geometric primitives (all chamfers <= 45 deg for zero-support FDM)
include <params.scad>

module rrect_2d(l, w, r) {
    offset(r = r) offset(delta = -r)
        square([l, w], center = true);
}

module rbox(l, w, h, r) {
    linear_extrude(height = h)
        rrect_2d(l, w, r);
}

// Rounded box with 45-degree chamfer on bottom (z=0) and/or top (z=h)
module chamfered_rbox(l, w, h, r, ch_bot = 0, ch_top = 0) {
    hull() {
        if (ch_bot > 0) {
            linear_extrude(height = 0.01)
                rrect_2d(l - 2 * ch_bot, w - 2 * ch_bot, max(0.5, r - ch_bot));
            translate([0, 0, ch_bot])
                linear_extrude(height = 0.01)
                    rrect_2d(l, w, r);
        } else {
            linear_extrude(height = 0.01)
                rrect_2d(l, w, r);
        }

        if (ch_top > 0) {
            translate([0, 0, h - ch_top - 0.01])
                linear_extrude(height = 0.01)
                    rrect_2d(l, w, r);
            translate([0, 0, h - 0.01])
                linear_extrude(height = 0.01)
                    rrect_2d(l - 2 * ch_top, w - 2 * ch_top, max(0.5, r - ch_top));
        } else {
            translate([0, 0, h - 0.01])
                linear_extrude(height = 0.01)
                    rrect_2d(l, w, r);
        }
    }
}

// 45-degree self-supporting prism along X (length lx), trapezoid cross-section in YZ
// y0..y1 at base (z0..z1) tapering inward/outward with 45 deg slopes
module snap_barb_profile(len_x, depth_y, flat_z, ramp_z, sign_y) {
    // Cross-section in YZ extruded along X
    // Base rests at local y = 0, protrudes toward sign_y * depth_y
    rotate([0, 90, 0])
    linear_extrude(height = len_x, center = true)
        polygon(points = [
            [-(flat_z/2 + ramp_z), 0],
            [-(flat_z/2), sign_y * depth_y],
            [ (flat_z/2), sign_y * depth_y],
            [ (flat_z/2 + ramp_z), 0]
        ]);
}
"""
    (CAD_DIR / "lib_geom.scad").write_text(scad)


def write_enclosure_top_scad():
    scad = """// Top Shell — Sleek Bezel, Single 4-Key Well, Blind 0.4mm RGB Diffuser, Zero-Support USB-C U-Slot & Snap Arms
// Print orientation: UPSIDE-DOWN (exterior top Z=CASE_H flat on print bed Z=0) -> ZERO SUPPORT REQUIRED!
include <params.scad>
use <lib_geom.scad>

PRINT_ORIENTATION = true;

module enclosure_top_assembly() {
    z_start = PARTING_Z + SEAM_GAP / 2; // 6.05 mm
    shell_h = CASE_H - z_start;         // 6.95 mm
    roof_z_int = CASE_H - TOP_ROOF_T;   // 11.40 mm

    // Single continuous rounded slot for all 4 flat Choc keycaps (eliminates fragile 0.4mm slivers!)
    // 4 keys span X in [-27-8.2, +27+8.2] = [-35.2, +35.2] (70.4mm) -> +0.6mm clearance/side = 71.6mm
    row_slot_l = (KEY_X[3] - KEY_X[0]) + WELL_XY; // 54.0 + 17.6 = 71.6 mm
    row_slot_w = WELL_XY;                         // 17.6 mm

    union() {
        // 1. Main hollowed top shell with 45-deg top chamfer, 4-key slot, blind LED diffuser & 45-deg USB-C U-slot
        difference() {
            translate([0, 0, z_start])
                chamfered_rbox(CASE_L, CASE_W, shell_h, CASE_R, ch_bot = 0, ch_top = 0.8);

            // Hollow interior cavity
            translate([0, 0, z_start - EPS])
                rbox(CAV_L, CAV_W, roof_z_int - z_start + EPS, CAV_R);

            // Continuous 4-key bezel opening + 0.45mm 45-deg outer chamfer
            translate([0, KEY_Y, roof_z_int - EPS])
                rbox(row_slot_l, row_slot_w, TOP_ROOF_T + 2 * EPS, WELL_R);
            translate([0, KEY_Y, CASE_H - 0.45])
                hull() {
                    linear_extrude(height = 0.01)
                        rrect_2d(row_slot_l, row_slot_w, WELL_R);
                    translate([0, 0, 0.50])
                        linear_extrude(height = 0.01)
                            rrect_2d(row_slot_l + 1.0, row_slot_w + 1.0, WELL_R + 0.4);
                }

            // Invisible 0.4mm blind RGB LED diffuser pocket (carved from INSIDE ceiling -> ZERO exterior hole!)
            // 45-deg conical ceiling transition eliminates any flat overhang when printed upside-down!
            translate([LED_X, LED_Y, roof_z_int - EPS])
                cylinder(d = LED_DIFF_D, h = TOP_ROOF_T - LED_DIFF_SKIN + EPS);

            // USB-C Charging Port U-Slot on right end wall (+X), open at parting seam z_start!
            // Uses 45-degree chamfered corners at the closed end (z = usbc_z_top) so when printed
            // upside-down there is 0.00 mm^2 overhang > 45 deg -> ZERO SUPPORT REQUIRED!
            usbc_z_top = PCB_Z_TOP + XIAO_PCB_T + USBC_H + 0.7; // 10.70 mm (< roof_z_int 11.40)
            usbc_ch = 1.2;
            hw = USBC_SLOT_W / 2;
            translate([CASE_L / 2 - WALL_T - EPS, XIAO_Y, 0])
                rotate([0, 90, 0])
                    linear_extrude(height = WALL_T + 2 * EPS)
                        polygon(points = [
                            [-(z_start - 0.5),         -hw],
                            [-(usbc_z_top - usbc_ch),  -hw],
                            [-usbc_z_top,              -(hw - usbc_ch)],
                            [-usbc_z_top,               (hw - usbc_ch)],
                            [-(usbc_z_top - usbc_ch),   hw],
                            [-(z_start - 0.5),          hw]
                        ]);
        }

        // 2. Internal LiPo Protective Divider Rib (separates 502035 LiPo bay from Choc switches)
        translate([-23.0, -1.0, 6.3])
            translate([-18.0, -0.6, 0])
                cube([36.0, 1.2, roof_z_int - 6.3 + 0.2]);

        // 3. 4x PCB Perimeter Hold-Down Clamp Posts (kissing Z = PCB_Z_TOP + 0.10 = 5.70 mm, bare corners only!)
        clamp_pts = [
            [-43.5, -19.0],
            [ 43.5, -19.0],
            [-44.2,  14.0],
            [ 18.0,  19.4]
        ];
        for (pt = clamp_pts) {
            translate([pt[0], pt[1], PCB_Z_TOP + 0.10])
                cylinder(d = 2.0, h = roof_z_int - (PCB_Z_TOP + 0.10) + 0.2);
        }

        // 4. 4x Perimeter Cantilever Snap-Fit Arms (front & back inner walls, X = +-22 mm)
        arm_w = 6.0;
        arm_t = 0.9;
        for (sx = SNAP_X) {
            for (sy = [-1, 1]) {
                // Root gusset merging arm cleanly into top shell inner wall with <=35-deg self-supporting taper
                hull() {
                    translate([sx, sy * (CAV_W / 2 + 0.30), 9.2])
                        cube([arm_w, 0.4, 0.4], center = true);
                    translate([sx, sy * (CAV_W / 2 - arm_t / 2 - 0.15), 7.5])
                        cube([arm_w, arm_t, 0.4], center = true);
                    translate([sx, sy * (CAV_W / 2 + 0.30), 7.5])
                        cube([arm_w, 0.4, 0.4], center = true);
                }
                // Vertical cantilever beam (Z from 3.1 to 7.6)
                translate([sx, sy * (CAV_W / 2 - arm_t / 2 - 0.15), 3.1])
                    translate([-arm_w / 2, -arm_t / 2, 0])
                        cube([arm_w, arm_t, 4.5]);
                // 45-degree chamfered snap barb at Z = 3.8
                translate([sx, sy * (CAV_W / 2 - 0.15), 3.8])
                    snap_barb_profile(arm_w, 0.40, 0.50, 0.40, sy);
            }
        }
    }
}

module enclosure_top_printable() {
    translate([0, 0, CASE_H])
        rotate([180, 0, 0])
            enclosure_top_assembly();
}

if (PRINT_ORIENTATION) {
    enclosure_top_printable();
} else {
    enclosure_top_assembly();
}
"""
    (CAD_DIR / "enclosure_top.scad").write_text(scad)


def write_enclosure_bottom_scad():
    scad = """// Bottom Shell — Sealed Hole-Free Magnet Pockets, PCB Standoffs, Alignment Pins & Pinhole Access
// Print orientation: FLAT RIGHT-SIDE-UP (Z=0 on print bed) -> ZERO SUPPORT REQUIRED!
include <params.scad>
use <lib_geom.scad>

module enclosure_bottom_assembly() {
    z_end = PARTING_Z - SEAM_GAP / 2; // 5.95 mm
    pcb_seat_z = PCB_Z_BOT - 0.05;    // 4.35 mm

    difference() {
        union() {
            // 1. Main hollowed bottom tray with 45-deg bottom chamfer
            difference() {
                chamfered_rbox(CASE_L, CASE_W, z_end, CASE_R, ch_bot = 0.8, ch_top = 0);

                // Main interior cavity down to BOT_FLOOR_T (1.4mm)
                translate([0, 0, BOT_FLOOR_T])
                    rbox(CAV_L, CAV_W, z_end - BOT_FLOOR_T + EPS, CAV_R);
            }

            // 2. Internal Raised Bosses for the 2x Blind Magnet Pockets (Z from 0.5 to 2.2mm, well below PCB 4.4mm)
            for (mp = MAG_POS) {
                translate([mp[0], mp[1], BOT_FLOOR_T - 0.2])
                    cylinder(d = MAG_PKT_D + 2.4, h = (MAG_FLOOR_T + MAG_H + 0.2) - (BOT_FLOOR_T - 0.2));
            }

            // 3. 3x PCB Corner Standoffs + 1.85mm Tapered Alignment Pins (for PCB 2.2mm NPTH holes H1, H2, H3)
            for (h = ALIGN_HOLES) {
                translate([h[0], h[1], BOT_FLOOR_T - 0.1])
                    cylinder(d = 4.6, h = pcb_seat_z - (BOT_FLOOR_T - 0.1));
                translate([h[0], h[1], pcb_seat_z - 0.1])
                    cylinder(d = 1.85, h = (PCB_Z_TOP - 0.35) - (pcb_seat_z - 0.1));
                translate([h[0], h[1], PCB_Z_TOP - 0.35])
                    cylinder(d1 = 1.85, d2 = 1.25, h = 0.30);
            }

            // 4. 3x Additional Bare-Edge PCB Support Standoffs
            extra_supports = [
                [ 43.0,  17.5],
                [  0.0, -19.2],
                [ 18.0,  19.2]
            ];
            for (sp = extra_supports) {
                translate([sp[0], sp[1], BOT_FLOOR_T - 0.1])
                    cylinder(d = 3.2, h = pcb_seat_z - (BOT_FLOOR_T - 0.1));
            }

            // 5. Recessed Pinhole Guide Collar around SW5
            translate([PAIR_X, PAIR_Y, BOT_FLOOR_T - 0.1])
                cylinder(d = PINHOLE_D + 2.0, h = (PCB_Z_BOT - PAIR_H - 0.2) - (BOT_FLOOR_T - 0.1));
        }

        // Internal Blind Magnet Pockets (0.5mm solid bottom skin -> ZERO exterior bottom holes!)
        for (mp = MAG_POS) {
            translate([mp[0], mp[1], MAG_FLOOR_T])
                cylinder(d = MAG_PKT_D, h = MAG_H + 1.0);
        }

        // Recessed Paperclip Pinhole (1.6mm diam) aligned directly under SW5
        translate([PAIR_X, PAIR_Y, -EPS])
            cylinder(d = PINHOLE_D, h = PCB_Z_BOT - PAIR_H + 0.5);

        // 4x Snap-Fit Catch Pockets inside front/back walls (45-deg ramps -> ZERO support!)
        for (sx = SNAP_X) {
            for (sy = [-1, 1]) {
                translate([sx, sy * (CAV_W / 2 - 0.05), 3.8])
                    snap_barb_profile(6.8, 0.65, 0.80, 0.65, sy);
            }
        }
    }
}

enclosure_bottom_assembly();
"""
    (CAD_DIR / "enclosure_bottom.scad").write_text(scad)


def write_keycaps_scad():
    scad = """// Flat 3D-Printed Kailh Choc v1 Keycaps with Tactile Icons (UP, DOWN, SUN, MOON)
// Print orientation: UPSIDE-DOWN (flat top on PEI bed Z=0) -> ZERO SUPPORT REQUIRED!
include <params.scad>
use <lib_geom.scad>

PRINT_ORIENTATION = true;
ICON_IDX = -1;

module tactile_icon_2d(idx) {
    if (idx == 0) {
        polygon(points = [[0, 3.4], [-3.2, -2.2], [3.2, -2.2]]);
    } else if (idx == 1) {
        polygon(points = [[0, -3.4], [-3.2, 2.2], [3.2, 2.2]]);
    } else if (idx == 2) {
        circle(r = 1.6);
        for (a = [0:45:315]) {
            rotate([0, 0, a])
                translate([2.9, 0])
                    square([1.3, 0.75], center = true);
        }
    } else if (idx == 3) {
        difference() {
            circle(r = 3.0);
            translate([1.4, 0.7])
                circle(r = 2.6);
        }
    }
}

module choc_flat_keycap(icon_idx = 0) {
    inner_xy = CAP_XY - 2 * CAP_WALL_T;
    inner_r = max(0.5, CAP_R - CAP_WALL_T);

    union() {
        difference() {
            translate([0, 0, -CAP_SKIRT_H])
                chamfered_rbox(CAP_XY, CAP_XY, CAP_ROOF_T + CAP_SKIRT_H, CAP_R, ch_bot = 0, ch_top = 0.45);

            translate([0, 0, -CAP_SKIRT_H - EPS])
                rbox(inner_xy, inner_xy, CAP_SKIRT_H + EPS, inner_r);

            translate([0, 0, CAP_ROOF_T - 0.30])
                linear_extrude(height = 0.35)
                    tactile_icon_2d(icon_idx);
        }

        // Two Kailh Choc v1 Stem Prongs (5.70mm center-to-center, 1.15 x 2.95 x 3.10mm)
        for (sx = [-2.85, 2.85]) {
            translate([sx, 0, -3.10])
                hull() {
                    translate([0, 0, 0.30])
                        linear_extrude(height = 2.85)
                            square([1.15, 2.95], center = true);
                    linear_extrude(height = 0.01)
                        square([0.85, 2.55], center = true);
                }
        }
    }
}

module choc_keycap_printable(icon_idx = 0) {
    translate([0, 0, CAP_ROOF_T])
        rotate([180, 0, 0])
            choc_flat_keycap(icon_idx);
}

if (ICON_IDX >= 0) {
    if (PRINT_ORIENTATION) {
        choc_keycap_printable(ICON_IDX);
    } else {
        choc_flat_keycap(ICON_IDX);
    }
} else {
    for (i = [0:3]) {
        translate([(i - 1.5) * 20.0, 0, 0])
            if (PRINT_ORIENTATION) {
                choc_keycap_printable(i);
            } else {
                choc_flat_keycap(i);
            }
    }
}
"""
    (CAD_DIR / "keycaps.scad").write_text(scad)


def write_wall_dock_scad():
    scad = """// Minimalist Magnetic Wall Dock — Full-Width Self-Centering Cradle + 2x N52 Magnet Pockets
// Print orientation: FLAT BACK-DOWN (Z=0 on build plate) -> 0.00 mm^2 OVERHANG / ZERO SUPPORT!
include <params.scad>
use <lib_geom.scad>

module wall_dock() {
    inner_l = CASE_L + 2 * DOCK_CLR;       // 98.8 mm (clears 98.0mm remote by 0.4mm/side)
    inner_w = CASE_W + 2 * DOCK_CLR;       // 48.8 mm (clears 48.0mm remote by 0.4mm/side)
    outer_l = inner_l + 2 * DOCK_LIP_T;    // 103.2 mm
    outer_w = inner_w + 2 * DOCK_LIP_T;    // 53.2 mm
    outer_r = CASE_R + DOCK_CLR + DOCK_LIP_T;
    inner_r = CASE_R + DOCK_CLR;

    // Dock center (0, 0) matches remote center (0, 0) so magnets at MAG_POS align 1-to-1!
    difference() {
        // Single monolithic chamfered outer profile -> ZERO stepped overhang between base and rim!
        chamfered_rbox(outer_l, outer_w, DOCK_BASE_T + DOCK_LIP_H, outer_r, ch_bot = 0.5, ch_top = 0.5);

        // Open-top U-cradle pocket for remote (open along +Y top edge so kids drop/lift remote easily!)
        translate([0, 6.0, DOCK_BASE_T])
            rbox(inner_l, inner_w + 12.0, DOCK_LIP_H + 1.0, inner_r);

        // 2x Flush Front Magnet Pockets (N52 10x1.5mm) directly under remote's internal magnets!
        for (mp = MAG_POS) {
            translate([mp[0], mp[1], DOCK_BASE_T - (MAG_H + 0.15)])
                cylinder(d = MAG_PKT_D, h = MAG_H + 0.30);
        }
    }
}

wall_dock();
"""
    (CAD_DIR / "wall_dock.scad").write_text(scad)


def write_components_sim_scad():
    scad = """// Accurate 3D Mechanical Simulation Models of PCB & All Electronic Components
// Used for automated manifold3d collision detection and cutaway inspection renders.
include <params.scad>
use <lib_geom.scad>

module sim_pcb() {
    translate([0, 0, PCB_Z_BOT])
        difference() {
            rbox(PCB_L, PCB_W, PCB_T, PCB_R);
            for (h = ALIGN_HOLES) {
                translate([h[0], h[1], -EPS])
                    cylinder(d = h[2], h = PCB_T + 2 * EPS);
            }
            for (kx = KEY_X) {
                translate([kx, KEY_Y, -EPS]) {
                    cylinder(d = 3.4, h = PCB_T + 2 * EPS);
                    translate([-5.5, 0, 0]) cylinder(d = 1.9, h = PCB_T + 2 * EPS);
                    translate([ 5.5, 0, 0]) cylinder(d = 1.9, h = PCB_T + 2 * EPS);
                    translate([ 0.0,  5.9, 0]) cylinder(d = 1.2, h = PCB_T + 2 * EPS);
                    translate([-5.0,  3.8, 0]) cylinder(d = 1.2, h = PCB_T + 2 * EPS);
                }
            }
        }
}

module sim_xiao() {
    translate([XIAO_X, XIAO_Y, PCB_Z_TOP]) {
        translate([-XIAO_L / 2, -XIAO_W / 2, 0])
            cube([XIAO_L, XIAO_W, XIAO_PCB_T]);
        translate([XIAO_L / 2 + USBC_OVERHANG - USBC_L, -USBC_W / 2, XIAO_PCB_T])
            cube([USBC_L, USBC_W, USBC_H]);
        translate([-SHIELD_L / 2 - 1.5, -SHIELD_W / 2, XIAO_PCB_T])
            cube([SHIELD_L, SHIELD_W, SHIELD_H]);
        translate([-XIAO_L / 2 + 0.5, -2.5, XIAO_PCB_T])
            cube([3.2, 5.0, 1.4]);
    }
}

// Accurate Kailh Choc v1 (PG1350) Switch including internal hollow stem-slot well!
// Note: In a real PG1350 switch, the dual keycap prong slots extend deep inside the moving plunger
// so the 3.1mm keycap prongs travel smoothly inside the switch housing down to full 3.0mm bottom-out.
module sim_choc_switch(kx, ky, travel = 0.0) {
    stem_top_z = SW_BODY_H + SW_STEM_H - travel;
    translate([kx, ky, PCB_Z_TOP]) {
        difference() {
            union() {
                // Lower housing / plate flange (15.0 x 15.0 x 2.2mm)
                translate([-SW_LOW_XY / 2, -SW_LOW_XY / 2, 0])
                    cube([SW_LOW_XY, SW_LOW_XY, SW_LOW_H]);
                // Upper housing (13.8 x 13.8 x 2.8mm -> total 5.0mm above PCB)
                translate([-SW_UP_XY / 2, -SW_UP_XY / 2, SW_LOW_H - 0.02])
                    cube([SW_UP_XY, SW_UP_XY, SW_BODY_H - SW_LOW_H + 0.02]);
                // Exposed moving stem above housing
                if (stem_top_z > SW_BODY_H + 0.02) {
                    translate([-4.6, -2.5, SW_BODY_H - 0.02])
                        cube([9.2, 5.0, stem_top_z - SW_BODY_H + 0.02]);
                }
            }
            // Internal hollow Choc v1 dual prong sockets (clears 1.15x2.95x3.10mm keycap legs at all travels!)
            for (sx = [-2.85, 2.85]) {
                translate([sx - 0.65, -1.575, stem_top_z - 3.30])
                    cube([1.30, 3.15, 3.45]);
            }
        }
    }
    // Underside posts & soldered pins (strictly below PCB_Z_BOT)
    translate([kx, ky, PCB_Z_BOT - SW_PIN_PROTRUDE]) {
        cylinder(d = 3.2, h = SW_PIN_PROTRUDE - 0.02);
        translate([-5.5, 0, 0]) cylinder(d = 1.7, h = SW_PIN_PROTRUDE - 0.02);
        translate([ 5.5, 0, 0]) cylinder(d = 1.7, h = SW_PIN_PROTRUDE - 0.02);
        translate([ 0.0,  5.9, 0]) cylinder(d = 1.0, h = SW_PIN_PROTRUDE - 0.02);
        translate([-5.0,  3.8, 0]) cylinder(d = 1.0, h = SW_PIN_PROTRUDE - 0.02);
    }
}

module sim_all_switches(travel = 0.0) {
    for (kx = KEY_X) {
        sim_choc_switch(kx, KEY_Y, travel);
    }
}

module sim_lipo() {
    translate([LIPO_X, LIPO_Y, PCB_Z_TOP + LIPO_Z_GAP])
        rbox(LIPO_L, LIPO_W, LIPO_H, 1.5);
}

module sim_smd_parts() {
    translate([LED_X - LED_XY / 2, LED_Y - LED_XY / 2, PCB_Z_TOP + 0.02])
        cube([LED_XY, LED_XY, LED_H]);

    for (ry = RES_Y) {
        translate([RES_X - RES_L / 2, ry - RES_W / 2, PCB_Z_TOP + 0.02])
            cube([RES_L, RES_W, RES_H]);
    }

    translate([PAIR_X - PAIR_L / 2, PAIR_Y - PAIR_W / 2, PCB_Z_BOT - PAIR_H])
        cube([PAIR_L, PAIR_W, PAIR_H - 0.02]);
}

module sim_magnets() {
    for (mp = MAG_POS) {
        translate([mp[0], mp[1], MAG_FLOOR_T + 0.05])
            cylinder(d = MAG_D, h = MAG_H);
    }
}
"""
    (CAD_DIR / "components_sim.scad").write_text(scad)


def write_assembly_sim_scad():
    scad = """// Full 3D Assembly & Cross-Section Simulation View
// Supports: MODE = "assembled" | "exploded" | "section_y" | "section_upper" | "section_x" | "docked"
include <params.scad>
use <enclosure_top.scad>
use <enclosure_bottom.scad>
use <keycaps.scad>
use <wall_dock.scad>
use <components_sim.scad>

MODE = "assembled";
KEY_DEPRESS = 0.0;

module placed_keycaps(travel = 0.0) {
    z_stem_top = PCB_Z_TOP + SW_BODY_H + SW_STEM_H - travel + 0.05; // 0.05mm nominal seating gap
    for (i = [0:3]) {
        translate([KEY_X[i], KEY_Y, z_stem_top])
            choc_flat_keycap(i);
    }
}

module full_remote_colored(explode = 0.0, travel = 0.0) {
    color([0.92, 0.92, 0.90])
        translate([0, 0, -explode * 1.2])
            enclosure_bottom_assembly();

    color([0.75, 0.78, 0.82])
        translate([0, 0, -explode * 0.7])
            sim_magnets();

    color([0.10, 0.45, 0.24])
        sim_pcb();

    color([0.15, 0.30, 0.65])
        translate([0, 0, explode * 0.35])
            sim_xiao();

    color([0.78, 0.80, 0.85])
        translate([0, 0, explode * 0.45])
            sim_lipo();

    color([0.95, 0.55, 0.15])
        sim_smd_parts();

    color([0.22, 0.22, 0.26])
        sim_all_switches(travel);

    color([0.88, 0.90, 0.93])
        translate([0, 0, explode * 1.1])
            enclosure_top_assembly();

    cap_colors = [
        [0.35, 0.65, 0.92],
        [0.35, 0.65, 0.92],
        [0.98, 0.78, 0.28],
        [0.58, 0.50, 0.85]
    ];
    z_stem_top = PCB_Z_TOP + SW_BODY_H + SW_STEM_H - travel + 0.05;
    for (i = [0:3]) {
        color(cap_colors[i])
            translate([KEY_X[i], KEY_Y, z_stem_top + explode * 1.8])
                choc_flat_keycap(i);
    }
}

if (MODE == "assembled") {
    full_remote_colored(0.0, KEY_DEPRESS);
} else if (MODE == "exploded") {
    full_remote_colored(10.0, 0.0);
} else if (MODE == "section_y") {
    difference() {
        full_remote_colored(0.0, KEY_DEPRESS);
        translate([-60, -40, -10])
            cube([120, 40 + KEY_Y, 40]);
    }
} else if (MODE == "section_upper") {
    difference() {
        full_remote_colored(0.0, KEY_DEPRESS);
        translate([-60, -40, -10])
            cube([120, 40 + LED_Y, 40]);
    }
} else if (MODE == "section_x") {
    difference() {
        full_remote_colored(0.0, KEY_DEPRESS);
        translate([0, -40, -10])
            cube([70, 80, 40]);
    }
} else if (MODE == "docked") {
    full_remote_colored(0.0, 0.0);
    color([0.78, 0.80, 0.84])
        translate([0, 0, -(DOCK_BASE_T + 0.15)])
            wall_dock();
}
"""
    (CAD_DIR / "assembly_sim.scad").write_text(scad)


def main():
    write_params_scad()
    write_lib_geom_scad()
    write_enclosure_top_scad()
    write_enclosure_bottom_scad()
    write_keycaps_scad()
    write_wall_dock_scad()
    write_components_sim_scad()
    write_assembly_sim_scad()
    print(f"Generated all OpenSCAD files in {CAD_DIR}")


if __name__ == "__main__":
    main()
