// Bottom Shell — Rear Electronics Bay, Blind Magnet Pockets, Open-Top USB-C U-Slot, Battery Shield Ledges & Pinhole Collar
// Print orientation: FLAT RIGHT-SIDE-UP (Z=0 on print bed) -> ZERO SUPPORT REQUIRED!
include <params.scad>
use <lib_geom.scad>

module enclosure_bottom_assembly() {
    z_end = PARTING_Z - SEAM_GAP / 2; // 6.75 mm
    pcb_seat_z = PCB_Z_BOT - 0.05;    // 10.15 mm

    difference() {
        union() {
            // 1. Main hollowed bottom tray with 45-deg bottom chamfer
            difference() {
                chamfered_rbox(CASE_L, CASE_W, z_end, CASE_R, ch_bot = 0.8, ch_top = 0);

                // Main interior cavity down to BOT_FLOOR_T (1.2mm)
                translate([0, 0, BOT_FLOOR_T])
                    rbox(CAV_L, CAV_W, z_end - BOT_FLOOR_T + EPS, CAV_R);

                // Open-top USB-C U-Slot on left end wall (-X), aligned with upside-down XIAO USB-C!
                // Open at top rim z_end -> 0.00 mm^2 overhang when printed right-side-up!
                usbc_z_bot = PCB_Z_BOT - XIAO_RISER_H - XIAO_PCB_T - USBC_H - 0.70; // 2.00 mm
                usbc_ch = 1.0;
                hw = USBC_SLOT_W / 2;
                translate([-CASE_L / 2 - EPS, XIAO_Y, 0])
                    rotate([0, 90, 0])
                        linear_extrude(height = WALL_T + 2 * EPS)
                            polygon(points = [
                                [-(z_end + 0.5),            -hw],
                                [-(usbc_z_bot + usbc_ch),   -hw],
                                [-usbc_z_bot,               -(hw - usbc_ch)],
                                [-usbc_z_bot,                (hw - usbc_ch)],
                                [-(usbc_z_bot + usbc_ch),    hw],
                                [-(z_end + 0.5),             hw]
                            ]);
            }

            // 2. Internal Raised Bosses for 2x Blind Magnet Pockets (symmetric at +-34mm; Z=0.5..2.20mm)
            for (mp = MAG_POS) {
                translate([mp[0], mp[1], BOT_FLOOR_T - 0.2])
                    cylinder(d = MAG_PKT_D + 2.1, h = (MAG_FLOOR_T + MAG_H + 0.20) - (BOT_FLOOR_T - 0.2));
            }

            // 3. 3x PCB Corner Standoffs + 1.85mm Tapered Alignment Pins (for H1, H2, H3)
            for (h = ALIGN_HOLES) {
                translate([h[0], h[1], BOT_FLOOR_T - 0.1])
                    cylinder(d = 3.4, h = pcb_seat_z - (BOT_FLOOR_T - 0.1));
                translate([h[0], h[1], pcb_seat_z - 0.1])
                    cylinder(d = 1.85, h = (PCB_Z_TOP - 0.35) - (pcb_seat_z - 0.1));
                translate([h[0], h[1], PCB_Z_TOP - 0.35])
                    cylinder(d1 = 1.85, d2 = 1.25, h = 0.30);
            }

            // 4. Additional Bare-Edge PCB Support Standoffs (clear of XIAO, LiPo, Shield & Snap Arms!)
            // Top-left slim vertical rib supporting PCB edge Y=+10.4..+11.0 (0.20mm clear of XIAO +10.20)
            translate([-39.2, 10.45, BOT_FLOOR_T - 0.1])
                cube([3.2, 1.35, pcb_seat_z - (BOT_FLOOR_T - 0.1)]);
            // Mid-left & mid-right perimeter posts
            extra_supports = [
                [-10.0,  9.8],
                [ 29.5, -9.8]
            ];
            for (sp = extra_supports) {
                translate([sp[0], sp[1], BOT_FLOOR_T - 0.1])
                    cylinder(d = 2.4, h = pcb_seat_z - (BOT_FLOOR_T - 0.1));
            }

            // 5. 4x Stepped Support Ledges for the Drop-In Battery Shield Plate (Z top = 6.40mm, clear of snap arms +-15mm!)
            ledge_spans = [
                [-6.5,  8.0],
                [21.0, 26.5]
            ];
            for (xs = ledge_spans) {
                for (sy = [-1, 1]) {
                    translate([xs[0], sy > 0 ? 10.20 : -CAV_W / 2 - 0.2, BOT_FLOOR_T - 0.1])
                        cube([xs[1] - xs[0], CAV_W / 2 - 10.20 + 0.2, (SHIELD_PLT_Z_BOT - 0.05) - (BOT_FLOOR_T - 0.1)]);
                }
            }

            // 6. LiPo Left-End Retention Rib (separates 502035 LiPo at X=-8.0 from SW5/XIAO bay)
            translate([-9.3, -6.0, BOT_FLOOR_T - 0.1])
                cube([0.9, 12.0, (SHIELD_PLT_Z_BOT - 0.10) - (BOT_FLOOR_T - 0.1)]);

            // 7. Recessed Pinhole Guide Collar aligned directly under SW5 (B.Cu at Z=8.20mm)
            translate([PAIR_X, PAIR_Y, BOT_FLOOR_T - 0.1])
                cylinder(d = PINHOLE_D + 1.8, h = (PCB_Z_BOT - PAIR_H - 0.20) - (BOT_FLOOR_T - 0.1));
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
                translate([sx, sy * (CAV_W / 2 - 0.05), 4.0])
                    snap_barb_profile(6.8, 0.65, 0.80, 0.65, sy);
            }
        }
    }
}

enclosure_bottom_assembly();
