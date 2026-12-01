// AUTO-GENERATED FROM variants/compact/design_params.json — DO NOT EDIT BY HAND
$fn = 48;
EPS = 0.05;

// Enclosure outer envelope (Compact Stacked: 86 x 29 x 18.8 mm)
CASE_L = 86.0;
CASE_W = 29.0;
CASE_H = 18.8;
CASE_R = 4.0;
WALL_T = 2.0;
BOT_FLOOR_T = 1.2;
TOP_ROOF_T = 1.6;
PARTING_Z = 6.8;
SEAM_GAP = 0.10;
SNAP_X = [-15.0, 15.0];

// Interior cavity
CAV_L = CASE_L - 2 * WALL_T;
CAV_W = CASE_W - 2 * WALL_T;
CAV_R = max(1.5, CASE_R - WALL_T);

// Carrier PCB (81 x 22 x 1.2 mm)
PCB_L = 81.0;
PCB_W = 22.0;
PCB_T = 1.2;
PCB_R = 2.0;
PCB_Z_BOT = 10.2;
PCB_Z_TOP = 11.4;
ALIGN_HOLES = [
  [-37.8, -9.4, 2.2],
  [37.8, -8.8, 2.2],
  [37.8, 8.8, 2.2],
];

// 4x Kailh Choc v1 Keys (F.Cu)
KEY_X = [-27.0, -9.0, 9.0, 27.0];
KEY_Y = -1.4;
SW_LOW_XY = 15.0;
SW_LOW_H = 2.2;
SW_UP_XY = 13.8;
SW_BODY_H = 5.0;
SW_STEM_H = 3.0;
SW_PIN_PROTRUDE = 2.65;
CAP_XY = 16.4;
CAP_R = 1.6;
CAP_ROOF_T = 1.6;
CAP_SKIRT_H = 1.4;
CAP_WALL_T = 0.9;
CAP_TRAVEL = 3.0;
WELL_XY = 17.6;
WELL_R = 2.0;

// Seeed Studio XIAO nRF54L15 V1.2 (Mounted upside-down on B.Cu via 3.1mm SMD riser headers, USB-C on -X)
XIAO_X = -29.5;
XIAO_Y = 1.45;
XIAO_RISER_H = 3.1;
XIAO_L = 21.0;
XIAO_W = 17.5;
XIAO_PCB_T = 1.2;
USBC_L = 7.5;
USBC_W = 9.0;
USBC_H = 3.2;
USBC_OVERHANG = 1.3;
USBC_SLOT_W = 10.4;
USBC_SLOT_H = 4.8;
SHIELD_L = 8.0;
SHIELD_W = 8.0;
SHIELD_H = 1.6;

// 502035 LiPo Pouch (Rear bay behind switches)
LIPO_X = 9.5;
LIPO_Y = 0.0;
LIPO_Z_BOT = 1.3;
LIPO_L = 35.0;
LIPO_W = 20.0;
LIPO_H = 5.0;

// Drop-in Rigid Battery Shield Plate (isolates LiPo from Choc underside solder pins)
SHIELD_PLT_X = 9.5;
SHIELD_PLT_Y = 0.0;
SHIELD_PLT_Z_BOT = 6.45;
SHIELD_PLT_L = 35.6;
SHIELD_PLT_W = 21.2;
SHIELD_PLT_T = 0.8;

// 1616 Common-Anode RGB LED (F.Cu top bezel strip)
LED_X = 0.0;
LED_Y = 9.4;
LED_XY = 1.6;
LED_H = 0.8;
LED_DIFF_D = 3.0;
LED_DIFF_SKIN = 0.4;

// 0805 Resistors (F.Cu top bezel strip)
RES_X = [-13.3, -8.9, -4.5];
RES_Y = 9.4;
RES_L = 2.0;
RES_W = 1.25;
RES_H = 0.55;

// Recessed Pinhole Pairing Switch (B.Cu)
PAIR_X = -12.5;
PAIR_Y = -6.2;
PAIR_L = 4.0;
PAIR_W = 3.0;
PAIR_H = 2.0;
PINHOLE_D = 1.6;

// Internal Magnets (symmetric +-34 mm)
MAG_D = 10.0;
MAG_H = 1.5;
MAG_PKT_D = 10.3;
MAG_FLOOR_T = 0.5;
MAG_POS = [
  [-34.0, 0.0],
  [34.0, 0.0],
];

// Compact Magnetic Wall Dock
DOCK_L = 91.2;
DOCK_W = 34.2;
DOCK_BASE_T = 3.2;
DOCK_LIP_H = 2.4;
DOCK_LIP_T = 2.2;
DOCK_CLR = 0.4;
