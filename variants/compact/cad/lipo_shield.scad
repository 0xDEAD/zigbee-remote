// Drop-In Rigid Battery Shield Plate — Physically Isolates 502035 LiPo from Choc Underside Solder Pins
// Print orientation: FLAT ON BED (Z=0) -> 0.00 mm^2 OVERHANG / ZERO SUPPORT!
include <params.scad>
use <lib_geom.scad>

PRINT_ORIENTATION = true;

module lipo_shield_assembly() {
    translate([SHIELD_PLT_X, SHIELD_PLT_Y, SHIELD_PLT_Z_BOT])
        rbox(SHIELD_PLT_L, SHIELD_PLT_W, SHIELD_PLT_T, 1.2);
}

module lipo_shield_printable() {
    rbox(SHIELD_PLT_L, SHIELD_PLT_W, SHIELD_PLT_T, 1.2);
}

if (PRINT_ORIENTATION) {
    lipo_shield_printable();
} else {
    lipo_shield_assembly();
}
