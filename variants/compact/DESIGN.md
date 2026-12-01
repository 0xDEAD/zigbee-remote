# Compact Stacked 4-Key Zigbee Kids' Remote — Engineering Design Document

This document specifies the **Compact Stacked** alternative hardware and mechanical design for the 4-key Zigbee Kids' Remote, where the **XIAO nRF54L15 (V1.2)**, **502035 400 mAh LiPo pouch**, and **pinhole pairing switch** sit **directly behind the 4× Kailh Choc v1 switches**.

Compared to the original **Slim** layout (`98 × 48 × 13.0 mm`), folding the electronics bay behind the switches adds **`+5.8 mm`** of thickness (`18.8 mm` total) while **cutting the front face area almost in half (`-47.0%`)**, shrinking the PCB by **`-52.8%`**, and reducing overall enclosure volume by **`-23.3%`** — while preserving **100% firmware and pinout compatibility** (`D0`–`D10`) and the exact same 400 mAh ~2-year battery runtime.

---

## 1. Slim vs. Compact Stacked Comparison

| Metric | Original **Slim** Variant (`./`) | **Compact Stacked** Variant (`variants/compact/`) | Delta |
| :--- | :---: | :---: | :---: |
| **Outer Dimensions (`L × W × H`)** | `98.0 × 48.0 × 13.0 mm` | **`86.0 × 29.0 × 18.8 mm`** | `-12 mm L`, `-19 mm W`, `+5.8 mm H` |
| **Front Face Area (`L × W`)** | `4,704 mm²` | **`2,494 mm²`** | **`-47.0%` (nearly half!)** |
| **Enclosure Volume** | `61.15 cm³` | **`46.89 cm³`** | **`-23.3%`** |
| **Carrier PCB Size & Area** | `92.0 × 41.0 × 1.2 mm` (`3,772 mm²`) | **`81.0 × 22.0 × 1.2 mm` (`1,782 mm²`)** | **`-52.8%` PCB area** |
| **Wall Dock Footprint** | `103.2 × 53.2 × 5.6 mm` (`5,490 mm²`) | **`91.2 × 34.2 × 5.6 mm` (`3,119 mm²`)** | **`-43.2%` wall area** |
| **User Controls & Layout** | 4× Kailh Choc v1 (`18 mm` pitch, 1×4 row) | 4× Kailh Choc v1 (`18 mm` pitch, 1×4 row) | Identical tactile feel |
| **Battery & Runtime** | `502035` 400 mAh LiPo (`~2 yr` @ `3.58 µA`) | `502035` 400 mAh LiPo (`~2 yr` @ `3.58 µA`) | Identical |
| **Firmware & Pinout** | `src/main.c` (`D0`–`D10`) | `src/main.c` (`D0`–`D10`) | **100% shared binary** |
| **KiCad ERC / DRC** | `0` violations / `0` unconnected | **`0` violations / `0` unconnected** | Identical rigor |
| **3D Collision Simulation** | `0 / 90` collisions | **`0 / 110` collisions** (11 bodies, rest & 3 mm pressed) | Zero collisions |

---

## 2. Mechanical Z-Stack Architecture (`18.8 mm` Total Height)

Stacking electronics behind through-hole Kailh Choc v1 switches (`2.65 mm` underside pin/post protrusion) requires strict electrical, mechanical, thermal/safety, and RF isolation:

| Z Range (`mm`) | Layer / Component | Engineering Clearance & Safety Rationale |
| :---: | :--- | :--- |
| `0.00 – 0.50` | **Bottom Shell Exterior Skin** | Solid watertight PETG base — zero exterior magnet holes. |
| `0.55 – 2.05` | **2× N52 Dock Magnets (`Ø10 × 1.5 mm`)** | Symmetric at **`X = ±34.0 mm, Y = 0.0`** (outside the LiPo footprint so magnets add `0 mm` to the LiPo Z-stack!). |
| `0.00 – 1.20` | **Bottom Shell LiPo Bed Floor** | Solid `1.20 mm` floor directly beneath the `502035` LiPo pouch (`X in [-8.0, +27.0]`). |
| `1.30 – 6.30` | **502035 LiPo Pouch (`35 × 20 × 5.0 mm`)** | Sits flat behind `SW2`–`SW4`; retained laterally by an integral `-X` rib (`X = -9.3`) and right magnet boss (`+27.8`); `11.0 mm` clear of XIAO RF antenna. |
| `2.70 – 7.10` | **XIAO nRF54L15 V1.2 (Flipped on `B.Cu`)** | Mounted upside-down (`USB-C` facing `-X` & `-Z` at `Z = 2.70..5.90 mm`, clearing left magnet boss `2.20 mm` by `0.50 mm`). Open-top USB-C U-slot in bottom shell wall (`Z = 2.00..6.75 mm`, `0.00 mm²` overhang). |
| `6.45 – 7.25` | **Drop-In Rigid Battery Shield Plate (`0.8 mm`)** | Zero-support flat 3D-printed PETG barrier seated on 4 molded bottom-shell ledges (`Z = 6.40 mm`). Physically isolates the soft LiPo pouch from sharp Choc underside solder leads (`0.15 mm` above LiPo, `0.30 mm` below Choc pins). |
| `7.10 – 10.20` | **2× 7-Pin `3.1 mm` SMD Riser Headers** | Connects XIAO's two outer rows (`Y = +1.45 ± 7.62 mm`) cleanly onto `B.Cu` pads — **`2.0+ mm` clear** of all `SW1` through-hole posts/pins (`Y in [-3.1, +5.6]`), elevating XIAO `0.45 mm` clear of `SW1`'s `2.65 mm` pins. |
| `7.55 – 10.20` | **Choc v1 Underside Posts & Solder Pins** | `2.65 mm` protrusion below `PCB_Z_BOT`; `0.30 mm` clear of Battery Shield Plate and `0.45 mm` clear of XIAO PCB back. |
| `10.20 – 11.40` | **2-Layer Carrier PCB (`81 × 22 × 1.2 mm`)** | `SW1`–`SW4`, `D1`, `R1`–`R3`, `TP1`–`TP2` on `F.Cu`; `U1`, `SW5`, `J1` on `B.Cu`. |
| `11.40 – 17.20` | **Choc v1 Switch Bodies + Top Cavity** | `5.0 mm` switch bodies + `0.8 mm` internal clearance; `D1` RGB LED shines into `0.4 mm` blind bezel diffuser at `(0.0, +9.4)`. |
| `17.20 – 18.80` | **Top Shell Bezel Roof (`1.6 mm`)** | Continuous chamfered 4-key opening (`71.6 × 17.6 mm`); keycaps sit `2.25 mm` proud at rest (`21.05 mm`) and travel `3.0 mm` cleanly. |

---

## 3. RF Antenna & Pin-Planning Integrity

1. **Mirrored XIAO Orientation (`-X` USB-C, `+X` Ceramic Antenna):**
   Flipping the XIAO onto `B.Cu` around the Y-axis places its USB-C receptacle on the left end wall (`-X`) and points its **2.4 GHz ceramic chip antenna** toward `+X` (`X in [-22.5, -18.5]`). Because Kailh Choc v1's metal contact leaf and solder pins sit on the **`-X` side** of each switch (`SW1` pins at `X = -27.0` and `-32.0`), the ceramic antenna sits directly under a **metal-free, copper-free `F.Cu + B.Cu` RF Keep-Out window** between `SW1` and `SW2` (`11.0 mm` from the LiPo foil and `> 6.3 mm` from `MAG1`).
2. **Identical nRF54L15 Pinout (`D0`–`D10`):**
   Every signal (`KEY_1`–`KEY_4` on `D0`–`D3`, `BTN_PAIR` on `D4`, `LED_COM_A` PWM20 on `D5`, `LED_R/G/B_N` on `D8`–`D10`, spare UART on `D6`–`D7`, and `VBAT_POS`/`VBAT_NEG` via `J1` → `U1.15`/`U1.16` jumper pads) matches the original schematic 1-to-1. The existing Zephyr Zigbee R23 firmware flashes without modification.

---

## 4. Bill of Materials (Per Remote)

| Qty | Ref | Component | Spec / Recommended Part | Est. Cost |
| :---: | :--- | :--- | :--- | :---: |
| 1 | `U1` | MCU Board | Seeed Studio **XIAO nRF54L15** (non-Sense, **V1.2**) | \$9.90 |
| 2 | — | Riser Headers | **1×7-pin `2.54 mm` SMD male/female riser header** (`3.1 mm` standoff height) | \$0.30 |
| 4 | `SW1`–`SW4` | Key Switches | **Kailh Choc v1 (PG1350)** — e.g., Ambients Twilight 35g silent linear | \$2.80 |
| 1 | `SW5` | Pinhole Switch | `3 × 4 × 2.0 mm` SMD tactile switch (mounted on `B.Cu`) | \$0.15 |
| 1 | `D1` | RGB LED | `1616` (`1.6 × 1.6 mm`) Common-Anode SMD RGB LED (`F.Cu`) | \$0.25 |
| 2 | `R1`, `R2` | Resistors | `1.0 kΩ` 0805 1% (`F.Cu`) | \$0.02 |
| 1 | `R3` | Resistor | `680 Ω` 0805 1% (`F.Cu`) | \$0.01 |
| 1 | `BT1` | Battery | **3.7 V 400 mAh `502035` LiPo pouch** (`35 × 20 × 5.0 mm`) w/ built-in PCM | \$4.00 |
| 1 | `PCB1` | Carrier PCB | `81.0 × 22.0 × 1.2 mm` 2-layer FR4 (Gerbers in `variants/compact/kicad/fab/`) | \$0.80 |
| 4 | `MAG1`–`4` | Dock Magnets | Neodymium N52 `Ø10 × 1.5 mm` discs (2 in remote, 2 in dock) | \$0.80 |
| 1 | — | 3D Prints | Top shell, bottom shell, battery shield plate, 4× keycaps, compact wall dock (PETG) | \$1.40 |
| | | **Total** | | **~\$20.43** |

---

## 5. Assembly Order

1. **Solder SMD parts:** Reflow/hand-solder `D1`, `R1`–`R3` on `F.Cu`, and `SW5` + two `1×7` `3.1 mm` SMD riser headers on `B.Cu`.
2. **Solder Choc switches:** Seat `SW1`–`SW4` flush on `F.Cu` and solder pins on `B.Cu` (trim flush to `<= 2.65 mm`).
3. **Attach XIAO & LiPo:** Solder two short insulated jumpers from `U1.15/16` (`BAT+`/`BAT-` PCB pads at `X = -36 mm`) to XIAO's rear `BAT+`/`BAT-` pads, solder XIAO onto the `2×7` `3.1 mm` riser headers (USB-C pointing `-X`, facing away from PCB), and solder the `502035` LiPo leads to `J1` (`B.Cu`).
4. **Drop-in mechanical stack:** Press 2× N52 magnets into the bottom shell's blind pockets (`±34 mm`) → lay the `502035` LiPo flat into its bay → drop the **0.8 mm Battery Shield Plate** onto the 4 side ledges over the LiPo → lower the populated PCB onto the 3 tapered alignment pins (`H1`–`H3`) → snap on the Top Shell (`4×` perimeter snap hooks) → press on the 4 tactile Choc keycaps (`▲`, `▼`, `☀`, `☾`).

---

## 6. Automated Verification Summary

All checks are reproducible via `python3 variants/compact/scripts/validate_all.py` (results in `variants/compact/validation/validation_summary.json`):

- **KiCad Schematic & PCB:** `17/17` nets matched identically between schematic and PCB, **`0` DRC violations**, **`0` unconnected pads**, **`0` footprint errors**.
- **3D Printable STLs (8 parts):** Top shell, bottom shell, battery shield plate, 4× keycaps, and compact wall dock are **100% watertight manifold** (`open_edges = 0`, `non_manifold_edges = 0`), with **`0.00 mm²` unsupported overhang** on top shell, bottom shell, battery shield plate, and wall dock.
- **Full 3D Collision Simulation (`Manifold3D`):** **`0` collisions across all 110 pairwise body checks** (11 bodies in both **rest `0.0 mm`** and **fully pressed `3.0 mm`** states, including the docked wall cradle).
