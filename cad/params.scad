// AUTO-GENERATED FROM design_params.json — DO NOT EDIT BY HAND
$fn = 48;
EPS = 0.05;

// Enclosure outer envelope
CASE_L = 98.0;
CASE_W = 48.0;
CASE_H = 13.0;
CASE_R = 4.0;
WALL_T = 2.0;
BOT_FLOOR_T = 1.4;
TOP_ROOF_T = 1.6;
PARTING_Z = 6.0;
SEAM_GAP = 0.10; // Nominal Z clearance between top/bot rims in 3D assembly
SNAP_X = [-22.0, 22.0];

// Interior cavity
CAV_L = CASE_L - 2 * WALL_T;
CAV_W = CASE_W - 2 * WALL_T;
CAV_R = max(1.5, CASE_R - WALL_T);

// Carrier PCB
PCB_L = 92.0;
PCB_W = 41.0;
PCB_T = 1.2;
PCB_R = 2.5;
PCB_Z_BOT = 4.4;
PCB_Z_TOP = 5.6;
ALIGN_HOLES = [
  [-42.5, -16.5, 2.2],
  [42.5, -16.5, 2.2],
  [-43.0, 17.5, 2.2],
];

// 4x Kailh Choc v1 Keys
KEY_X = [-27.0, -9.0, 9.0, 27.0];
KEY_Y = -11.0;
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

// Seeed Studio XIAO nRF54L15 V1.2
XIAO_X = 35.5;
XIAO_Y = 10.2;
XIAO_L = 21.0;
XIAO_W = 17.5;
XIAO_PCB_T = 1.2;
USBC_L = 7.5;
USBC_W = 9.0;
USBC_H = 3.2;
USBC_OVERHANG = 1.3;
USBC_SLOT_W = 10.4;
USBC_SLOT_H = 4.6;
SHIELD_L = 8.0;
SHIELD_W = 8.0;
SHIELD_H = 1.6;

// 502035 LiPo Pouch
LIPO_X = -22.5;
LIPO_Y = 10.2;
LIPO_L = 35.0;
LIPO_W = 20.0;
LIPO_H = 5.0;
LIPO_Z_GAP = 0.2;

// 1616 Common-Anode RGB LED
LED_X = 0.0;
LED_Y = 10.2;
LED_XY = 1.6;
LED_H = 0.8;
LED_DIFF_D = 3.2;
LED_DIFF_SKIN = 0.4;

// 0805 Resistors
RES_X = 8.0;
RES_Y = [14.0, 10.2, 6.4];
RES_L = 2.0;
RES_W = 1.25;
RES_H = 0.55;

// Recessed Pinhole Pairing Switch (B.Cu)
PAIR_X = -11.0;
PAIR_Y = 10.2;
PAIR_L = 4.0;
PAIR_W = 3.0;
PAIR_H = 2.0;
PINHOLE_D = 1.6;

// Internal Magnets
MAG_D = 10.0;
MAG_H = 1.5;
MAG_PKT_D = 10.3;
MAG_FLOOR_T = 0.5;
MAG_POS = [
  [-26.0, 10.2],
  [8.0, 10.2],
];

// Magnetic Wall Dock
DOCK_L = 103.2;
DOCK_W = 52.8;
DOCK_BASE_T = 3.2;
DOCK_LIP_H = 2.4;
DOCK_LIP_T = 2.2;
DOCK_CLR = 0.4;
