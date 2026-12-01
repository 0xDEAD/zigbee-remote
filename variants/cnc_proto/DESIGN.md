# Single-Sided Desktop CNC Prototype PCB — Engineering & Machining Guide

This variant adapts the **initial side-by-side layout** (`4×` Kailh Choc v1 switches along the lower row; `502035` LiPo bay, RGB LED + resistors + pairing button, and **Seeed Studio XIAO nRF54L15 V1.2** across the upper row) into a **100% single-sided (`B.Cu` only), zero-via, zero-jumper prototype PCB** sized at **`96.0 × 65.0 mm`** — engineered specifically for milling on a **Carbide 3D desktop CNC** (Nomad / Shapeoko) out of a standard **`70 × 100 mm`** single-sided copper-clad blank, **before ordering factory 2-layer PCBs**.

No enclosure is needed for bench prototyping: 4× `Ø3.4 mm` M3 standoff holes allow bolting on standard M3 brass/nylon feet so the board sits flat on a workbench without stressing underside solder joints.

![CNC Bottom-Up Machining Preview](validation/cnc_milling_bottom_view.png)

---

## 1. Slim Factory PCB vs. Single-Sided CNC Prototype

| Metric | Production **Slim** (`./`) | **CNC Prototype** (`variants/cnc_proto/`) | Why Changed for Desktop CNC |
| :--- | :---: | :---: | :--- |
| **Copper Layers** | 2-Layer (`F.Cu` + `B.Cu` + plated vias) | **1-Layer (`B.Cu` ONLY — `0` vias, `0` jumpers)** | Eliminates double-sided flip registration & rivets/vias |
| **Board Outline** | `92.0 × 41.0 mm` | **`96.0 × 65.0 mm`** (`<= 100 × 70 mm`) | Leaves **`2.0 mm` X** and **`2.5 mm` Y** margin per side on a `70 × 100 mm` blank for a `1/32"` or `1/16"` cutout endmill |
| **Min Trace Width** | `0.25 mm` (10 mil) | **`0.80 mm` signals / `1.00 mm` VBAT / `1.10 mm` GND** | Survives V-bit Z-depth variation & bare-copper hand soldering without trace lifting |
| **Min Copper Clearance** | `0.20 mm` (8 mil) | **`0.84 mm` measured (`>= 0.80 mm` DRC)** | Wide enough for **60° V-bit** (`+0.49 mm` margin) **AND** even direct **1/32" (`0.794 mm`) endmill** milling! |
| **Component Mounting** | Mixed SMD (`F.Cu` + `B.Cu`) + THT switches | **100% Top-Mounted THT** (soldered on `B.Cu`) | Socketable/reusable XIAO, no unmasked tiny QFN soldering, all switches & LED face UP |
| **Drill Sizes** | `0.3, 1.2, 1.9, 2.2, 3.4 mm` | **Only 4 sizes: `1.0, 1.2, 1.9, 3.4 mm`** | Minimal tool changes (`1.9` & `3.4 mm` can also be interpolated with a `1/32"`/`1/16"` endmill) |
| **Firmware & Pinout** | `src/main.c` (`D0`–`D10`) | **`src/main.c` (`D0`–`D10`)** | **100% identical schematic netlist (`17/17` nets) & binary** |
| **KiCad ERC / DRC** | `0` violations / `0` unconnected | **`0` violations / `0` unconnected (`0.80 mm` DRC!)** | Verified by native KiCad 7 C++ DRC + Shapely bit simulation |

---

## 2. Top Assembly Layout & Single-Sided Bottom Copper

| Top Side (Component Placement — Side-by-Side Layout) | Bottom Side (`B.Cu` Single-Sided Copper, Top-Down X-Ray) |
| :---: | :---: |
| ![Top Assembly](validation/pcb_top_assembly.png) | ![Bottom Copper](validation/pcb_bot_copper.png) |

### Key Single-Sided Routing Highlights
1. **Zero Vias, Zero Wire Jumpers:** All 17 electrical nets route strictly on `B.Cu` with zero crossings:
   - `KEY_1`–`KEY_4` (`D0`–`D3`) nest cleanly around the `+X` (USB-C) side of `U1` and drop in exact planar order into `SW4`→`SW1`.
   - `VBAT_POS` / `VBAT_NEG` (`1.00 mm` wide) exit `U1`'s `+X` corridor between `U1.1` and `U1.14`, running cleanly inside `KEY_1` to `J1`.
   - `GND` (`1.10 mm` wide) leaves `U1.13`, feeds `SW5`, wraps around the `-X` side of `SW1`, and runs along the bottom edge branching up between adjacent switches (`>= 2.05 mm` clear of every Choc plastic peg!).
   - `LED_G_MID` and `LED_R_MID` pass cleanly underneath the `10.16 mm`-span bodies of vertical 1/4W resistors `R3` and `R2` (`>= 1.0 mm` copper clearance on all sides).
2. **2.4 GHz RF Keep-Out (`0.00 mm²` Copper):** A dedicated `7.0 × 10.6 mm` keep-out window directly under XIAO's ceramic chip antenna is marked on `Eco1.User` (`zigbee_kids_remote_cnc-User_Eco1.gbr`) and in the KiCad rule area. **If using isolation-only milling (without full copper rub-out), mill a shallow rub-out pocket over this rectangle** so floating background copper does not detune the 2.4 GHz Zigbee radio.

---

## 3. Carbide Desktop CNC Fabrication Files & Workflow

All ready-to-machine files live in [`kicad/fab/`](kicad/fab/):

| File | Purpose in Carbide Copper / FlatCAM |
| :--- | :--- |
| `zigbee_kids_remote_cnc-B_Cu.gbl` | **Bottom Copper Gerber** — single copper layer to mill (remember: CAM mirrors X automatically for bottom layer!) |
| `zigbee_kids_remote_cnc-Edge_Cuts.gm1` | **Board Outline Gerber** (`96.0 × 65.0 mm`, `R = 2.5 mm` corners) |
| `zigbee_kids_remote_cnc.drl` | **Merged Excellon Drill File** (all 58 holes — best single-file import for Carbide Copper / FlatCAM) |
| `zigbee_kids_remote_cnc-PTH.drl` / `-NPTH.drl` | **Split Drill Files** (use if you prefer drilling `1.0/1.2 mm` component pins & helically milling `1.9/3.4 mm` NPTH holes) |
| `zigbee_kids_remote_cnc-User_Eco1.gbr` | **RF Keep-Out Pocket Outline** (`7.0 × 10.6 mm` copper rub-out reference under XIAO antenna) |
| `zigbee_kids_remote_cnc.step` | **3D STEP Model** for inspection or future prototype jigging |

### Recommended Tooling & Operations (Carbide 3D Nomad / Shapeoko)

| Step | Operation | Tool | Depth / Parameters (FR1 / FR4 1 oz Clad) | Notes |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **Isolation Milling** *(Recommended)* | **60° V-Bit** (e.g., Carbide #502 or `0.15 mm` tip V-bit) | DOC `0.10 – 0.14 mm` (`0.27 – 0.35 mm` kerf); 1 or 2 passes (`50%` stepover) | `+0.49 mm` clearance margin even on tightest XIAO header pads (`0.84 mm` gap). Auto-level / Z-probe blank or use fresh flat double-sided tape! |
| **1b** | *Alternative Isolation + Rub-Out* | **1/32" (`0.794 mm`) Flat Endmill** (e.g., Carbide #122) | DOC `0.10 – 0.12 mm`; plunge `75 mm/min`, feed `250 – 350 mm/min` | Because min copper gap is **`0.840 mm > 0.794 mm`**, a 1/32" endmill can isolate the ENTIRE board and clear background copper in one tool! |
| **2** | **RF Keep-Out Rub-Out** | **1/32"** or **1/16"** Flat Endmill | DOC `0.10 – 0.12 mm` across `Eco1.User` pocket | Mandatory if Step 1 used single-pass V-bit isolation without full-board rub-out. |
| **3** | **Component Pin Drilling (`PTH`)** | **Ø1.0 mm** PCB drill (40 holes) + **Ø1.2 mm** PCB drill (8 Choc pin holes) | Peck drill `0.5 mm`, plunge `100 – 150 mm/min`, `10k–12k RPM`, through `1.6 mm` + `0.3 mm` into wasteboard | `1.0 mm` covers `U1`, `D1`, `R1`–`R3`, `SW5`, `J1`, `TP1`–`TP2` (1 bit!). |
| **4** | **Switch Peg & Foot Holes (`NPTH`)** | **Ø1.9 mm** drill (8 Choc side pegs) + **Ø3.4 mm** drill (4 Choc center + 4 M3 feet) | Drill directly **OR** helically interpolate both with `1/32"` (`1.9 mm`) & `1/16"` (`3.4 mm`) endmills | Helical milling with `1/32"`/`1/16"` cuts tool changes down to just **2 drill bits**! |
| **5** | **Perimeter Board Cutout** | **1/32"** (`0.794 mm`) or **1/16"** (`1.588 mm`) Flat Endmill | Outside contour on `Edge_Cuts.gm1`; `0.4 mm` stepdown, 4 passes + 4 holding tabs (or painter's tape + CA glue) | Fits inside `70 × 100 mm` blank with `>= 2.0 mm` margin on all 4 edges! |

### Ready-to-Run Carbide Motion G-Code (`kicad-to-carbide`)

Pre-generated Carbide Motion GRBL 1.1 G-code (full copper rubout, BitSetter multi-tool sequence, zero warnings under `--strict`) lives in [`carbide/`](carbide/):

- **G-code:** [`carbide/bottom.nc`](carbide/bottom.nc) (`FR1`, `1.60 mm`, `0.10 mm` copper depth, `X/Y=0` at bottom-left of `Edge.Cuts`, `Z=0` at top of copper, auto-mirrored for face-up milling)
- **Toolpath Preview SVG:** [`carbide/bottom_preview.svg`](carbide/bottom_preview.svg)
- **CAM Report:** [`carbide/report.json`](carbide/report.json)
- **Minimum Stock Required:** **`99.6 × 68.6 mm`** (fits cleanly inside a `100 × 70 mm` blank!)
- **Optimized Tool Sequence (3 tools, only 2 tool changes, est. `40m 17s`, `0` V-bit needed):**
  1. **`T122` — `1/32"` Flat Endmill (`#122`):** fine copper rubout/isolation (`120` rubout + `19` contour passes) + `8×` `Ø1.20 mm` helical bore (Choc switch pins)
  2. **`T410` — `1.0 mm` PCB Drill (`#410`):** `34×` `Ø1.00 mm` peck drill (XIAO headers, `BAT+/BAT-`, `D1`, `R1`–`R3`, `SW5`, `J1`, `TP1`–`TP2`)
  3. **`T112` — `1/16"` Flat Endmill (`#112`):** bulk copper rubout (`100` passes, clears RF Keep-Out completely) + `8×` `Ø1.90 mm` & `8×` `Ø3.40 mm` helical bore + perimeter cutout

Regenerate with [`0xDEAD/kicad-to-carbide`](https://github.com/0xDEAD/kicad-to-carbide) (add `--material fr4` if milling FR4, or `--tabs` if not using tape hold-down):
```bash
uv run kicad-to-carbide \
  --back variants/cnc_proto/kicad/fab/zigbee_kids_remote_cnc-B_Cu.gbl \
  --edge variants/cnc_proto/kicad/fab/zigbee_kids_remote_cnc-Edge_Cuts.gm1 \
  --drill variants/cnc_proto/kicad/fab/zigbee_kids_remote_cnc-PTH.drl \
  --drill variants/cnc_proto/kicad/fab/zigbee_kids_remote_cnc-NPTH.drl \
  --strict \
  -o variants/cnc_proto/carbide/
```

![Carbide Motion Toolpath Preview](carbide/bottom_preview.svg)

> [!TIP]
> **FR1 vs. FR4 Safety Note:** If milling **FR4** fiberglass instead of **FR1** phenolic paper, re-run `kicad-to-carbide` with `--material fr4`, and use dust extraction / wet-milling (or light mineral oil film) and a respirator — fiberglass dust is abrasive to lungs and carbide edges. FR1 single-sided `70 × 100 mm` blanks mill cleanly and extend tool life dramatically.

---

## 4. Prototype Bill of Materials (100% Firmware-Compatible)

| Qty | Ref | Component | CNC Prototype Part Spec |
| :---: | :--- | :--- | :--- |
| 1 | `U1` | MCU Board | Seeed Studio **XIAO nRF54L15** (non-Sense, **V1.2**) |
| 2 | — | MCU Headers | **1×7-pin `2.54 mm` female (or male) THT pin headers** *(female lets you unplug & reuse XIAO on final PCBs!)* |
| 4 | `SW1`–`SW4` | Key Switches | **Kailh Choc v1 (PG1350)** (same switches as final build) |
| 1 | `SW5` | Pairing Switch | Standard **`6 × 6 mm` 4-pin THT tactile switch** (`6.5 × 4.5 mm` pin pitch) |
| 1 | `D1` | RGB Status LED | Standard **`5 mm` 4-pin Common-Anode THT RGB LED** (`R–A–G–B` lead order; gently splay leads into staggered pads) |
| 2 | `R1`, `R2` | Resistors | **`1.0 kΩ`** 1/4W Axial THT (`10.16 mm` bent lead pitch) |
| 1 | `R3` | Resistor | **`680 Ω`** 1/4W Axial THT (`10.16 mm` bent lead pitch) |
| 1 | `J1` | Battery Header | 2-pin `2.54 mm` THT header (or direct-soldered LiPo leads) |
| 1 | `BT1` | Battery | **3.7 V 400 mAh `502035` LiPo pouch** (or bench supply during testing) |
| 4 | `H1`–`H4` | Bench Feet *(opt.)* | M3 × 8–10 mm nylon/brass standoffs + nuts |
| 1 | `PCB1` | Blank Stock | **`70 × 100 × 1.6 mm`** single-sided 1 oz copper-clad FR1 or FR4 blank |

---

## 5. Assembly Notes (All Parts Top-Mounted, Soldered on `B.Cu`)

1. **Inspect & Deburr:** Lightly buff `B.Cu` with 600-grit wet/dry paper or Scotch-Brite and verify zero shorts between adjacent XIAO pads (`U1.1`–`U1.14`) with a multimeter continuity beep test.
2. **Solder Low-Profile THT Parts First:** Insert `R1`–`R3` (`1k`, `1k`, `680R`), `SW5`, `J1`, and optional `TP1`/`TP2` pins from the **top (non-copper) side**, solder on `B.Cu`, and trim leads flush.
3. **Orient `D1` (5mm Common-Anode RGB LED):** Rotate the flat side (**Red**, pin 2) toward the **bottom** (toward `SW1`–`SW4`), so from top-to-bottom the 4 leads enter **Blue → Green → Common Anode (longest leg, staggered left) → Red (bottom)**.
4. **Mount `U1` (XIAO nRF54L15) + `BAT+`/`BAT-`:**
   - Solder the two `1×7` `2.54 mm` headers onto `U1`'s outer rows (USB-C pointing **`+X` right**, ceramic antenna pointing **`-X` left** over the copper-free RF Keep-Out).
   - Solder two short (`~15 mm`) insulated 28–30 AWG leads from XIAO's rear `BAT+` and `BAT-` pads down through the two dedicated `B+` (`U1.15`) and `B-` (`U1.16`) through-holes and solder on `B.Cu` (double-check polarity before attaching LiPo!).
5. **Solder `SW1`–`SW4` (Kailh Choc v1):** Seat all 4 switches flat from the top and solder their 2 pins on `B.Cu`.
6. **Attach M3 Standoffs (`H1`–`H4`) & Flash Firmware:** Flash the exact shared firmware from [`../../src/main.c`](../../src/main.c) — zero pinout changes required!

---

## 6. Automated Validation Summary

Reproducible via:
```bash
python3 variants/cnc_proto/scripts/generate_kicad.py
python3 variants/cnc_proto/scripts/validate_cnc.py
```

- **KiCad ERC & Netlist Parity:** **`0` ERC errors**, **`17 / 17` nets** matched identically between schematic and PCB.
- **Native KiCad 7 C++ DRC (`0.80 mm` clearance / `0.80 mm` track rules):** **`0` DRC violations**, **`0` unconnected pads**, **`0` footprint errors**.
- **Strict Single-Sided & Envelope Audit:** `F.Cu` pads = `0`, `F.Cu` tracks = `0`, vias = `0`, board size = **`96.0 × 65.0 mm`** (`<= 100 × 70 mm`).
- **Exact Shapely Geometric CNC Clearance Audit (`validation/validation_summary.json`):**
  - Minimum copper-to-copper gap: **`0.8400 mm`** (`+0.490 mm` margin for `0.35 mm` 60° V-bit; `+0.046 mm` margin for `1/32"` endmill!)
  - Minimum copper-to-NPTH-hole gap: **`1.4833 mm`**
  - Minimum copper-to-board-edge gap: **`1.4500 mm`**
  - RF Keep-Out copper area: **`0.0000 mm²`**
  - Minimum pad annular ring: **`0.35 mm`** (side of 2.54 mm oval pads; `0.90 mm` longitudinal fillet; `0.60–0.80 mm` on all other pads)
