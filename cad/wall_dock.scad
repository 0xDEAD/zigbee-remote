// Minimalist Magnetic Wall Dock — Full-Width Self-Centering Cradle + 2x N52 Magnet Pockets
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
