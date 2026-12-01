# Sleek 4-Key Zigbee Kids' Remote Control — Engineering Design Document

This document captures the finalized, validated hardware, electrical, mechanical, and Zigbee R23 firmware design for an ultra-slim, kid-friendly 4-key remote built around the **Seeed Studio XIAO nRF54L15 (V1.2, non-Sense)**, **Kailh Choc v1 (PG1350)** switches, a **502035 flat 3.7 V LiPo pouch**, and **Home Assistant ZHA**.

---

## 1. Requirements & Locked Design Decisions

| Design Axis | Final Decision | Key Rationale |
| :--- | :--- | :--- |
| **Ecosystem** | **Home Assistant (ZHA)** — hub automations + optional direct binding | Standard ZCL clusters (`Multistate Input 0x0012` + `Power Config 0x0001`) work natively in ZHA without custom quirks. |
| **User Controls** | **4× Kailh Choc v1 (PG1350)** in 1 horizontal row, direct-soldered, flat 3D-printed keycaps | Slimmest Z-profile; each key emits independent `single`, `double`, `hold`, and `release` events. |
| **Status Indicator** | **1× Discrete 1616 Common-Anode SMD RGB LED** (local feedback only) | `0.00 µA` idle draw, zero downlink polling required; shines through a `0.4 mm` blind top-bezel diffuser (zero exterior hole). |
| **Controller & PCB** | **Seeed Studio XIAO nRF54L15 (V1.2, non-Sense)** on a custom `92 × 41 × 1.2 mm` 2-layer carrier PCB | Pre-certified RF antenna, built-in 200 mA USB-C LiPo charger, isolated SAMD11 debugger (`UM3204H` on V1.2), and load-switched `VBAT` ADC. |
| **Power Source** | **Flat 3.7 V 400 mAh LiPo pouch (`502035`, built-in PCM)** | Matches XIAO's native PMIC safely, regulated 3.3 V rail keeps Blue/Green LEDs bright, eliminates battery doors, keeps enclosure `13.0 mm` sleek. |
| **Sleep Architecture** | **Zigbee R23 Sleepy End Device (SED)** in System ON Idle (`~3.5 µA`) | `< 15 ms` keypress wake latency, 30 min keepalive poll, 2 s post-TX fast-poll window for OTA/config. |
| **Pairing & Enclosure** | **Recessed B.Cu pinhole tact switch** (5 s pair / 10 s reset) + **zero-support snap-fit 3D-printed shell** + **magnetic wall dock** | Kids cannot accidentally unpair the remote; 100% watertight zero-support printable STLs with internal blind magnet pockets. |

---

## 2. Critical nRF54L15 Silicon Pin-Planning Rules

1. **Port 2 (`P2.xx`, MCU Domain) has NO `GPIOTE`, NO `SENSE/DETECT`, and NO sleep wake-up.** All 5 switches (`SW1`–`SW5`) are strictly assigned to **Port 1 (`D0`–`D4`)**.
2. **All PWM peripherals (`PWM20`/`PWM21`/`PWM22`) route ONLY to Port 1 (`P1.xx`).** The RGB LED's Common Anode is driven by **`D5` (`P1.11` / `PWM20 CH0`)** for hardware global dimming/breathing while R/G/B cathodes use `D8`–`D10` (`P2.xx`).
3. **Zephyr `sense-edge-mask = <0x04F0>` is mandatory on `&gpio1`** (`P1.04`–`P1.07`, `P1.10`) so interrupts use zero-current `PORT/DETECT` events instead of `~20 µA` GPIOTE IN channels.
4. **Use XIAO nRF54L15 V1.2 (non-Sense):** Verify `v1.2` silkscreen on the rear so `UM3204H` isolates the unpowered SAMD11 debugger during battery cold starts.

---

## 3. Carrier PCB Pinout (`92.0 × 41.0 × 1.2 mm`, 2-Layer FR4)

| XIAO Pin | nRF54L15 Pin | Domain | Net Name | Hardware Connection | Sleep State |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **D0** | `P1.04` | PERI (IRQ) | `KEY_1` | Kailh Choc #1 (`SW1`) → GND | Input, pull-up, `SENSE` low |
| **D1** | `P1.05` | PERI (IRQ) | `KEY_2` | Kailh Choc #2 (`SW2`) → GND | Input, pull-up, `SENSE` low |
| **D2** | `P1.06` | PERI (IRQ) | `KEY_3` | Kailh Choc #3 (`SW3`) → GND | Input, pull-up, `SENSE` low |
| **D3** | `P1.07` | PERI (IRQ) | `KEY_4` | Kailh Choc #4 (`SW4`) → GND | Input, pull-up, `SENSE` low |
| **D4** | `P1.10` | PERI (IRQ) | `BTN_PAIR` | B.Cu Pinhole Switch (`SW5`) → GND | Input, pull-up, `SENSE` low |
| **D5** | `P1.11` | PERI (PWM) | `LED_COM_A` | 1616 RGB Common Anode (`PWM20 CH0`) | `low-power-enable` (High-Z) |
| **D6** | `P2.08` | MCU | `UART_TX_SPARE` | Test Pad `TP1` | Disconnected |
| **D7** | `P2.07` | MCU | `UART_RX_SPARE` | Test Pad `TP2` | Disconnected |
| **D8** | `P2.01` | MCU | `LED_R_N` | `R1 (1.0 kΩ)` → RGB Red (`~1.4 mA`) | Disconnected |
| **D9** | `P2.04` | MCU | `LED_G_N` | `R2 (1.0 kΩ)` → RGB Green (`~0.5 mA`) | Disconnected |
| **D10** | `P2.02` | MCU | `LED_B_N` | `R3 (680 Ω)` → RGB Blue (`~0.74 mA`) | Disconnected |
| **BAT+/BAT-** | *(Rear Pads)* | PMIC | `VBAT_POS` / `VBAT_NEG` | `J1` 2-pin solder pads → `502035` LiPo | Connected to PMIC |
| **Internal** | `P1.14` (`AIN7`) | PERI | `AIN7_VBAT` | Onboard TPS22916 switched divider | OFF (`0 µA`) |

---

## 4. Bill of Materials (Per Remote)

| Qty | Ref | Component | Spec / Recommended Part | Est. Cost |
| :---: | :--- | :--- | :--- | :---: |
| 1 | `U1` | MCU Board | Seeed Studio **XIAO nRF54L15** (non-Sense, **V1.2**) | \$9.90 |
| 4 | `SW1`–`SW4` | Key Switches | **Kailh Choc v1 (PG1350)** — e.g., Ambients Twilight 35g silent linear | \$2.80 |
| 1 | `SW5` | Pinhole Switch | `3 × 4 × 2.0 mm` SMD tactile switch (mounted on `B.Cu`) | \$0.15 |
| 1 | `D1` | RGB LED | `1616` (1.6 × 1.6 mm) Common-Anode SMD RGB LED | \$0.25 |
| 2 | `R1`, `R2` | Resistors | `1.0 kΩ` 0805 1% | \$0.02 |
| 1 | `R3` | Resistor | `680 Ω` 0805 1% | \$0.01 |
| 1 | `BT1` | Battery | **3.7 V 400 mAh `502035` LiPo pouch** (`35 × 20 × 5.0 mm`) w/ built-in PCM | \$4.00 |
| 1 | `PCB1` | Carrier PCB | `92.0 × 41.0 × 1.2 mm` 2-layer FR4 (Gerbers in `kicad/fab/`) | \$1.00 |
| 4 | `MAG1`–`4` | Dock Magnets | Neodymium N52 `Ø10 × 1.5 mm` discs (2 in remote, 2 in dock) | \$0.80 |
| 1 | — | 3D Prints | Top shell, bottom shell, 4× flat keycaps, wall dock (PETG recommended) | \$1.50 |
| | | **Total** | | **~\$20.40** |

---

## 5. Power Budget & Battery Runtime

- **Idle Sleep (System ON SED, RAM retained, `sense-edge-mask` active):** `~3.50 µA`
- **30-min Keepalive Poll (48×/day):** `~0.017 µA`
- **30 Button Presses/day (ZCL TX + 2 s fast-poll + 80 ms Green LED ack):** `~0.062 µA`
- **12-hour VBAT ADC + Report:** `~0.002 µA`
- **Total Average Electrical Draw:** **`~3.58 µA`** (`> 10 years` electrical on 400 mAh; **`~1.8–2.5 years` real-world** per USB-C charge accounting for LiPo self-discharge).

---

## 6. Mechanical Envelope & Zero-Support 3D Printing (`98.0 × 48.0 × 13.0 mm`)

- **Top Shell (`cad/stl/enclosure_top_print.stl`):** Printed upside-down flat on the build plate (`0.00 mm²` overhang > 47°). Features a single continuous chamfered 4-key row opening (`71.6 × 17.6 mm`), a `0.4 mm` blind LED diffuser pocket (zero exterior hole), a `45°` chamfered USB-C U-slot open at the parting seam, an internal LiPo protective divider rib, and 4 perimeter cantilever snap hooks (`35°` root gussets).
- **Bottom Shell (`cad/stl/enclosure_bottom_print.stl`):** Printed flat right-side-up (`0.00 mm²` overhang > 47°). Features 2 sealed blind `Ø10.3 mm` magnet pockets behind a `0.5 mm` solid exterior floor, 3 tapered PCB alignment pins + 6 support standoffs, a `Ø1.6 mm` paperclip guide collar under `SW5`, and 4× `45°` snap-catch pockets.
- **4× Flat Choc v1 Keycaps (`cad/stl/keycap_*_print.stl`):** Printed upside-down flat on the build plate with `0.30 mm` recessed tactile icons (`▲`, `▼`, `☀`, `☾`) and dual Choc v1 stem prongs.
- **Magnetic Wall Dock (`cad/stl/wall_dock_print.stl`):** `103.2 × 53.2 × 5.6 mm` monolithic open-top U-cradle printed flat back-down (`0.00 mm²` overhang > 47°).

---

## 7. Automated Validation Summary

All checks are reproducible via `python3 scripts/validate_all.py` (results stored in `validation/validation_summary.json`):

- **KiCad Schematic & PCB:** `17/17` nets matched identically between schematic and PCB, **`0` DRC violations**, **`0` unconnected pads**, **`0` footprint errors**.
- **3D Printable STLs:** All 7 STLs **100% watertight manifold** (`open_edges = 0`, `non_manifold_edges = 0`), **`0.00 mm²` unsupported overhang** on top shell, bottom shell, and wall dock.
- **Full 3D Collision Simulation (`Manifold3D`):** **`0` collisions across all 90 pairwise body checks** spanning both **rest (`0.0 mm`)** and **fully pressed (`3.0 mm` travel)** states, including the docked wall cradle.
