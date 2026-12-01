// Flat 3D-Printed Kailh Choc v1 Keycaps with Tactile Icons (UP, DOWN, SUN, MOON)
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
