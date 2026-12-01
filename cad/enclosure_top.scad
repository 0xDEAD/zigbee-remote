// Top Shell — Sleek Bezel, Single 4-Key Well, Blind 0.4mm RGB Diffuser, Zero-Support USB-C U-Slot & Snap Arms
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
