// Accurate 3D Mechanical Simulation Models of PCB & All Electronic Components (Compact Stacked)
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

// XIAO nRF54L15 V1.2 mounted upside-down on B.Cu via 2x7-pin 3.1mm SMD riser headers (USB-C on -X, antenna on +X)
module sim_xiao() {
    z_xiao_top = PCB_Z_BOT - XIAO_RISER_H;            // 7.10 mm (rear of XIAO PCB)
    z_xiao_bot = z_xiao_top - XIAO_PCB_T;             // 5.90 mm (component face of XIAO PCB, facing -Z)

    translate([XIAO_X, XIAO_Y, 0]) {
        // 2x 7-pin 3.1mm SMD riser header strips along Y = +-7.62mm (clears SW1 pins cleanly!)
        for (hy = [-7.62, 7.62]) {
            translate([-8.8, hy - 1.1, z_xiao_top + 0.01])
                cube([17.6, 2.2, XIAO_RISER_H - 0.03]);
        }
        // XIAO main PCB (21.0 x 17.5 x 1.2 mm)
        translate([-XIAO_L / 2, -XIAO_W / 2, z_xiao_bot])
            cube([XIAO_L, XIAO_W, XIAO_PCB_T]);
        // USB-C receptacle on -X end, facing down (-Z)
        translate([-XIAO_L / 2 - USBC_OVERHANG, -USBC_W / 2, z_xiao_bot - USBC_H])
            cube([USBC_L, USBC_W, USBC_H]);
        // RF Shield can facing down (-Z)
        translate([-SHIELD_L / 2 + 1.5, -SHIELD_W / 2, z_xiao_bot - SHIELD_H])
            cube([SHIELD_L, SHIELD_W, SHIELD_H]);
        // 2.4 GHz Ceramic chip antenna on +X end (aligned under PCB RF Keep-Out!)
        translate([XIAO_L / 2 - 3.7, -2.5, z_xiao_bot - 1.4])
            cube([3.2, 5.0, 1.4]);
    }
}

module sim_choc_switch(kx, ky, travel = 0.0) {
    stem_top_z = SW_BODY_H + SW_STEM_H - travel;
    translate([kx, ky, PCB_Z_TOP]) {
        difference() {
            union() {
                translate([-SW_LOW_XY / 2, -SW_LOW_XY / 2, 0])
                    cube([SW_LOW_XY, SW_LOW_XY, SW_LOW_H]);
                translate([-SW_UP_XY / 2, -SW_UP_XY / 2, SW_LOW_H - 0.02])
                    cube([SW_UP_XY, SW_UP_XY, SW_BODY_H - SW_LOW_H + 0.02]);
                if (stem_top_z > SW_BODY_H + 0.02) {
                    translate([-4.6, -2.5, SW_BODY_H - 0.02])
                        cube([9.2, 5.0, stem_top_z - SW_BODY_H + 0.02]);
                }
            }
            for (sx = [-2.85, 2.85]) {
                translate([sx - 0.65, -1.575, stem_top_z - 3.30])
                    cube([1.30, 3.15, 3.45]);
            }
        }
    }
    // Underside posts & soldered pins (strictly below PCB_Z_BOT, clearing Battery Shield & XIAO!)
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
    translate([LIPO_X, LIPO_Y, LIPO_Z_BOT])
        rbox(LIPO_L, LIPO_W, LIPO_H, 1.5);
}

module sim_smd_parts() {
    // 1616 RGB LED on F.Cu
    translate([LED_X - LED_XY / 2, LED_Y - LED_XY / 2, PCB_Z_TOP + 0.02])
        cube([LED_XY, LED_XY, LED_H]);

    // 3x 0805 Resistors on F.Cu
    for (rx = RES_X) {
        translate([rx - RES_L / 2, RES_Y - RES_W / 2, PCB_Z_TOP + 0.02])
            cube([RES_L, RES_W, RES_H]);
    }

    // Recessed Pinhole Tact Switch SW5 on B.Cu
    translate([PAIR_X - PAIR_L / 2, PAIR_Y - PAIR_W / 2, PCB_Z_BOT - PAIR_H])
        cube([PAIR_L, PAIR_W, PAIR_H - 0.02]);
}

module sim_magnets() {
    for (mp = MAG_POS) {
        translate([mp[0], mp[1], MAG_FLOOR_T + 0.05])
            cylinder(d = MAG_D, h = MAG_H);
    }
}
