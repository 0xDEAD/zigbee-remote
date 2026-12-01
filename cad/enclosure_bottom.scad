// Bottom Shell — Sealed Hole-Free Magnet Pockets, PCB Standoffs, Alignment Pins & Pinhole Access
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
