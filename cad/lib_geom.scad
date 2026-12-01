// Shared watertight geometric primitives (all chamfers <= 45 deg for zero-support FDM)
include <params.scad>

module rrect_2d(l, w, r) {
    offset(r = r) offset(delta = -r)
        square([l, w], center = true);
}

module rbox(l, w, h, r) {
    linear_extrude(height = h)
        rrect_2d(l, w, r);
}

// Rounded box with 45-degree chamfer on bottom (z=0) and/or top (z=h)
module chamfered_rbox(l, w, h, r, ch_bot = 0, ch_top = 0) {
    hull() {
        if (ch_bot > 0) {
            linear_extrude(height = 0.01)
                rrect_2d(l - 2 * ch_bot, w - 2 * ch_bot, max(0.5, r - ch_bot));
            translate([0, 0, ch_bot])
                linear_extrude(height = 0.01)
                    rrect_2d(l, w, r);
        } else {
            linear_extrude(height = 0.01)
                rrect_2d(l, w, r);
        }

        if (ch_top > 0) {
            translate([0, 0, h - ch_top - 0.01])
                linear_extrude(height = 0.01)
                    rrect_2d(l, w, r);
            translate([0, 0, h - 0.01])
                linear_extrude(height = 0.01)
                    rrect_2d(l - 2 * ch_top, w - 2 * ch_top, max(0.5, r - ch_top));
        } else {
            translate([0, 0, h - 0.01])
                linear_extrude(height = 0.01)
                    rrect_2d(l, w, r);
        }
    }
}

// 45-degree self-supporting prism along X (length lx), trapezoid cross-section in YZ
// y0..y1 at base (z0..z1) tapering inward/outward with 45 deg slopes
module snap_barb_profile(len_x, depth_y, flat_z, ramp_z, sign_y) {
    // Cross-section in YZ extruded along X
    // Base rests at local y = 0, protrudes toward sign_y * depth_y
    rotate([0, 90, 0])
    linear_extrude(height = len_x, center = true)
        polygon(points = [
            [-(flat_z/2 + ramp_z), 0],
            [-(flat_z/2), sign_y * depth_y],
            [ (flat_z/2), sign_y * depth_y],
            [ (flat_z/2 + ramp_z), 0]
        ]);
}
