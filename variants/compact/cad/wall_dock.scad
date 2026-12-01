// Compact Magnetic Wall Dock — Self-Centering Cradle + 2x Symmetric N52 Magnet Pockets (+-34mm)
// Print orientation: FLAT BACK-DOWN (Z=0 on build plate) -> 0.00 mm^2 OVERHANG / ZERO SUPPORT!
include <params.scad>
use <lib_geom.scad>

module wall_dock() {
    inner_l = CASE_L + 2 * DOCK_CLR;       // 86.8 mm
    inner_w = CASE_W + 2 * DOCK_CLR;       // 29.8 mm
    outer_l = inner_l + 2 * DOCK_LIP_T;    // 91.2 mm
    outer_w = inner_w + 2 * DOCK_LIP_T;    // 34.2 mm
    outer_r = CASE_R + DOCK_CLR + DOCK_LIP_T;
    inner_r = CASE_R + DOCK_CLR;

    difference() {
        chamfered_rbox(outer_l, outer_w, DOCK_BASE_T + DOCK_LIP_H, outer_r, ch_bot = 0.5, ch_top = 0.5);

        // Open-top U-cradle pocket for remote (open along +Y top edge)
        translate([0, 6.0, DOCK_BASE_T])
            rbox(inner_l, inner_w + 12.0, DOCK_LIP_H + 1.0, inner_r);

        // 2x Flush Front Magnet Pockets aligned 1-to-1 with remote's internal magnets (+-34mm, 0)
        for (mp = MAG_POS) {
            translate([mp[0], mp[1], DOCK_BASE_T - (MAG_H + 0.15)])
                cylinder(d = MAG_PKT_D, h = MAG_H + 0.30);
        }
    }
}

wall_dock();
