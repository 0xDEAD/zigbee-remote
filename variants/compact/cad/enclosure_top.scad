// Top Shell — Compact Stacked Bezel, 4-Key Well, Blind 0.4mm RGB Diffuser & Zero-Support Snap Arms
// Print orientation: UPSIDE-DOWN (exterior top Z=CASE_H flat on print bed Z=0) -> ZERO SUPPORT REQUIRED!
include <params.scad>
use <lib_geom.scad>

PRINT_ORIENTATION = true;

module enclosure_top_assembly() {
    z_start = PARTING_Z + SEAM_GAP / 2; // 6.85 mm
    shell_h = CASE_H - z_start;         // 11.95 mm
    roof_z_int = CASE_H - TOP_ROOF_T;   // 17.20 mm

    row_slot_l = (KEY_X[3] - KEY_X[0]) + WELL_XY; // 71.6 mm
    row_slot_w = WELL_XY;                         // 17.6 mm

    union() {
        // 1. Main hollowed top shell with 45-deg top chamfer, 4-key opening & blind RGB LED diffuser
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

            // Invisible 0.4mm blind RGB LED diffuser pocket (carved from inside ceiling -> ZERO exterior hole!)
            translate([LED_X, LED_Y, roof_z_int - EPS])
                cylinder(d = LED_DIFF_D, h = TOP_ROOF_T - LED_DIFF_SKIN + EPS);
        }

        // 2. 4x PCB Corner Hold-Down Clamp Posts (bare FR4 corners only, kissing Z = PCB_Z_TOP + 0.10 = 11.50mm)
        clamp_pts = [
            [-38.5, -5.5],
            [-38.5,  8.5],
            [ 38.5, -5.0],
            [ 38.5,  5.0]
        ];
        for (pt = clamp_pts) {
            translate([pt[0], pt[1], PCB_Z_TOP + 0.10])
                cylinder(d = 2.0, h = roof_z_int - (PCB_Z_TOP + 0.10) + 0.2);
        }

        // 3. 4x Perimeter Cantilever Snap-Fit Arms (front & back inner walls, X = +-15 mm; 0.45mm clear of PCB!)
        arm_w = 6.0;
        arm_t = 0.9;
        for (sx = SNAP_X) {
            for (sy = [-1, 1]) {
                // Self-supporting root gusset merging into top shell inner wall (<= 35 deg when printed upside-down!)
                hull() {
                    translate([sx, sy * (CAV_W / 2 + 0.30), 10.6])
                        cube([arm_w, 0.4, 0.4], center = true);
                    translate([sx, sy * (CAV_W / 2 - arm_t / 2 - 0.15), 8.4])
                        cube([arm_w, arm_t, 0.4], center = true);
                    translate([sx, sy * (CAV_W / 2 + 0.30), 8.4])
                        cube([arm_w, 0.4, 0.4], center = true);
                }
                // Vertical cantilever beam (Z from 3.2 to 8.5)
                translate([sx, sy * (CAV_W / 2 - arm_t / 2 - 0.15), 3.2])
                    translate([-arm_w / 2, -arm_t / 2, 0])
                        cube([arm_w, arm_t, 5.3]);
                // 45-degree chamfered snap barb at Z = 4.0
                translate([sx, sy * (CAV_W / 2 - 0.15), 4.0])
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
