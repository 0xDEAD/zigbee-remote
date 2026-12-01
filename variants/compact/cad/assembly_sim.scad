// Full 3D Assembly & Cross-Section Simulation View (Compact Stacked)
// Supports: MODE = "assembled" | "exploded" | "section_y" | "section_led" | "section_x" | "docked"
include <params.scad>
use <enclosure_top.scad>
use <enclosure_bottom.scad>
use <lipo_shield.scad>
use <keycaps.scad>
use <wall_dock.scad>
use <components_sim.scad>

MODE = "assembled";
KEY_DEPRESS = 0.0;

module placed_keycaps(travel = 0.0) {
    z_stem_top = PCB_Z_TOP + SW_BODY_H + SW_STEM_H - travel + 0.05;
    for (i = [0:3]) {
        translate([KEY_X[i], KEY_Y, z_stem_top])
            choc_flat_keycap(i);
    }
}

module full_remote_colored(explode = 0.0, travel = 0.0) {
    color([0.92, 0.92, 0.90])
        translate([0, 0, -explode * 1.8])
            enclosure_bottom_assembly();

    color([0.75, 0.78, 0.82])
        translate([0, 0, -explode * 1.35])
            sim_magnets();

    color([0.78, 0.80, 0.85])
        translate([0, 0, -explode * 0.95])
            sim_lipo();

    color([0.15, 0.30, 0.65])
        translate([0, 0, -explode * 0.60])
            sim_xiao();

    color([0.96, 0.72, 0.22])
        translate([0, 0, -explode * 0.35])
            lipo_shield_assembly();

    color([0.10, 0.45, 0.24])
        sim_pcb();

    color([0.95, 0.55, 0.15])
        sim_smd_parts();

    color([0.22, 0.22, 0.26])
        translate([0, 0, explode * 0.45])
            sim_all_switches(travel);

    color([0.88, 0.90, 0.93])
        translate([0, 0, explode * 1.15])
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
            translate([KEY_X[i], KEY_Y, z_stem_top + explode * 1.9])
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
            cube([120, 40 + KEY_Y, 50]);
    }
} else if (MODE == "section_led") {
    difference() {
        full_remote_colored(0.0, KEY_DEPRESS);
        translate([-60, -40, -10])
            cube([120, 40 + LED_Y, 50]);
    }
} else if (MODE == "section_x") {
    difference() {
        full_remote_colored(0.0, KEY_DEPRESS);
        translate([0, -40, -10])
            cube([70, 80, 50]);
    }
} else if (MODE == "docked") {
    full_remote_colored(0.0, 0.0);
    color([0.78, 0.80, 0.84])
        translate([0, 0, -(DOCK_BASE_T + 0.15)])
            wall_dock();
}
