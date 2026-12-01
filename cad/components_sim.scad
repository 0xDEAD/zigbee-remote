// Accurate 3D Mechanical Simulation Models of PCB & All Electronic Components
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
