# Sleek 4-Key Zigbee Kids' Remote Control

An ultra-slim (`98 × 48 × 13 mm`), kid-friendly 4-key Zigbee R23 remote control built around the **Seeed Studio XIAO nRF54L15 (V1.2)**, **4× Kailh Choc v1 (PG1350)** mechanical switches with flat 3D-printed tactile keycaps, a **hidden 0.4 mm blind-diffused RGB status LED**, a **400 mAh flat LiPo pouch**, and a **magnetic wall dock** — engineered for **`~3.5 µA` Zigbee Sleepy End Device (SED)** standby current and native **Home Assistant ZHA** integration.

![Assembled Remote](validation/render_assembled_iso.png)

## Highlights

- **Ultra-Low-Power Zigbee R23 SED (`~3.5 µA` idle, `< 15 ms` wake latency):** Runs in nRF54L15 System ON Idle with Port 1 `sense-edge-mask` interrupts (`~2 years` real-world runtime per USB-C charge).
- **Validated KiCad 7 Hardware (`0` ERC / `0` DRC violations):** Custom `92 × 41 × 1.2 mm` 2-layer carrier PCB with portable symbol & footprint libraries, copper-free 2.4 GHz RF keep-out under the XIAO ceramic antenna, filled B.Cu GND plane, and ready-to-order Gerbers + Drill + Pick-and-Place + STEP files in `kicad/fab/`.
- **Zero-Support, Watertight 3D-Printable Enclosure & Wall Dock:** Top shell, bottom shell, 4× flat tactile Choc v1 keycaps (`▲`, `▼`, `☀`, `☾`), and magnetic wall dock verified `watertight=True`, `open_edges=0`, and `0.00 mm²` unsupported overhang on the shells and dock.
- **Full 3D Collision Simulation (`0 / 90` collisions):** Automated `Manifold3D` boolean checks across all 10 bodies in both rest (`0 mm`) and fully depressed (`3.0 mm`) keycap travel states plus magnetic wall docking.

![Exploded View](validation/render_exploded.png)

## Design Variants

Three validated hardware variants share the exact same **Zephyr Zigbee R23 firmware** (`src/`, `boards/`, `prj.conf`) and pinout (`D0`–`D10`):

| Variant | Outer Envelope (`L × W × H`) | Front Area | Volume | PCB Size & Layers | Validation | Interactive / Machining View |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Slim (Default)** (`./`) | `98.0 × 48.0 × 13.0 mm` | `4,704 mm²` | `61.15 cm³` | `92 × 41 mm` (2-Layer) | `0` DRC / `0 / 90` collisions | [`docs/3d_viewer.html`](docs/3d_viewer.html) |
| **Compact Stacked** ([`variants/compact/`](variants/compact/DESIGN.md)) | **`86.0 × 29.0 × 18.8 mm`** | **`2,494 mm²` (`-47.0%`)** | **`46.89 cm³` (`-23.3%`)** | **`81 × 22 mm` (2-Layer)** | `0` DRC / `0 / 110` collisions | [`docs/3d_viewer_compact.html`](docs/3d_viewer_compact.html) |
| **CNC Prototype (1-Sided)** ([`variants/cnc_proto/`](variants/cnc_proto/DESIGN.md)) | *No enclosure (bench prototype)* | — | — | **`96 × 65 mm` (1-Layer `B.Cu`, `0` vias, `>= 0.84 mm` gap)** | `0` CNC-DRC / 60° V-bit & `1/32"` EM verified | [`variants/cnc_proto/validation/cnc_milling_bottom_view.png`](variants/cnc_proto/validation/cnc_milling_bottom_view.png) |

| Compact Stacked — Assembled (`86 × 29 × 18.8 mm`) | Compact Stacked — Pressed Cross-Section |
| :---: | :---: |
| ![Compact Assembled](variants/compact/validation/render_assembled_iso.png) | ![Compact Cross-Section](variants/compact/validation/render_section_keys_pressed.png) |

## Repository Structure

| Path | Contents |
| :--- | :--- |
| [`DESIGN.md`](DESIGN.md) & [`design_params.json`](design_params.json) | Full engineering blueprint & single-source-of-truth coordinate/dimension spec (Slim variant) |
| [`variants/compact/`](variants/compact/) | Complete **Compact Stacked** alternative design (`DESIGN.md`, `design_params.json`, KiCad 7 + Gerbers/STEP, OpenSCAD + STLs, 110-pair collision validation & renders) |
| [`variants/cnc_proto/`](variants/cnc_proto/) | **Single-Sided Desktop CNC Prototype** (`96 × 65 mm <= 70 × 100 mm`, `B.Cu` only, `0` vias/jumpers, `>= 0.84 mm` clearance for 60° V-bit & `1/32"` endmill, Gerbers + merged/split Excellon drills + machining guide) |
| [`src/`](src/), [`boards/`](boards/), [`prj.conf`](prj.conf), [`CMakeLists.txt`](CMakeLists.txt) | Shared **nRF Connect SDK (Zephyr + Zigbee R23)** firmware for `xiao_nrf54l15/nrf54l15/cpuapp` |
| [`kicad/`](kicad/) | Portable KiCad 7 project (`zigbee_kids_remote.kicad_pro/.kicad_sch/.kicad_pcb`), libraries, and `fab/` Gerbers/STEP |
| [`cad/`](cad/) | Parametric OpenSCAD sources (`enclosure_top.scad`, `enclosure_bottom.scad`, `keycaps.scad`, `wall_dock.scad`, `assembly_sim.scad`) and ready-to-slice `cad/stl/*.stl` |
| [`scripts/`](scripts/) | Reproducible generators (`generate_kicad.py`, `generate_scad.py`, `build_3d_viewer.py`) & end-to-end verifier (`validate_all.py`) |
| [`docs/3d_viewer.html`](docs/3d_viewer.html) & [`docs/3d_viewer_compact.html`](docs/3d_viewer_compact.html) | Self-contained interactive WebGL 3D exploded CAD viewers for both variants (explode/key-travel/section-cutaway sliders, X-ray shell & click-to-inspect) |
| [`validation/`](validation/) | KiCad DRC report, netlist, `validation_summary.json`, schematic/PCB plots, and 3D cross-section renders |

---

## Cross-Section & PCB Verification Views (Slim Variant)

| Keys Pressed (`3.0 mm` Travel) | Upper Bay (LiPo, LED Diffuser, Magnets, SW5, XIAO) |
| :---: | :---: |
| ![Keys Pressed](validation/render_section_keys_pressed.png) | ![Upper Bay](validation/render_section_upper.png) |

| Schematic | PCB Top (`F.Cu`) | PCB Bottom (`B.Cu` + RF Keep-Out) |
| :---: | :---: | :---: |
| ![Schematic](validation/schematic.png) | ![PCB Top](validation/pcb_top.png) | ![PCB Bottom](validation/pcb_bot.png) |

---

## Reproducing Build & Validation

```bash
# --- Slim Variant (98 × 48 × 13 mm) ---
python3 scripts/generate_kicad.py
python3 scripts/generate_scad.py
python3 scripts/validate_all.py
python3 scripts/build_3d_viewer.py

# --- Compact Stacked Variant (86 × 29 × 18.8 mm) ---
python3 variants/compact/scripts/generate_kicad.py
python3 variants/compact/scripts/generate_scad.py
python3 variants/compact/scripts/validate_all.py
python3 variants/compact/scripts/build_3d_viewer.py

# --- Single-Sided CNC Prototype Variant (96 × 65 mm, B.Cu only) ---
python3 variants/cnc_proto/scripts/generate_kicad.py
python3 variants/cnc_proto/scripts/validate_cnc.py
```

## Flashing Firmware (nRF Connect SDK + Zigbee R23 Add-on)

1. Install **nRF Connect SDK** with the **Zigbee R23 Add-on** (`Zigbee R23 nRF Connect`) and clone Seeed's board definitions:
   ```bash
   git clone https://github.com/Seeed-Studio/platform-seeedboards.git
   ```
2. Build & flash the production low-power build (`~3.5 µA` idle):
   ```bash
   west build -p always -b xiao_nrf54l15/nrf54l15/cpuapp . -- -DBOARD_ROOT=/path/to/platform-seeedboards/zephyr
   west flash
   ```
   *(Add `-DOVERLAY_CONFIG=prj_debug.conf` for bench RTT logging.)*

## Pairing with Home Assistant (ZHA)

1. In Home Assistant, open **Settings → Devices & Services → Zigbee Home Automation → Add Device**.
2. Insert a paperclip into the rear pinhole and **hold for 5 seconds** until the status LED smoothly breathes **blue** (hold **10 seconds** to factory-reset).
3. Each key reports on its own endpoint (`endpoint_id: 1..4`) via `Multistate Input (0x0012)` attribute `0x0055` (`PresentValue`): `1` = single, `2` = double, `0` = hold (`450 ms`), `255` = release.

```yaml
alias: "Kids Room Remote — Key 1 Shutter Up / Stop"
trigger:
  - platform: event
    event_type: zha_event
    event_data:
      device_ieee: "aa:bb:cc:dd:ee:ff:00:11"
      endpoint_id: 1
      command: "attribute_updated"
      args:
        attribute_id: 85
        value: 1
action:
  - choose:
      - conditions:
          - condition: state
            entity_id: cover.kids_room_shutter
            state: ["opening", "closing"]
        sequence:
          - service: cover.stop_cover
            target: { entity_id: cover.kids_room_shutter }
    default:
      - service: cover.open_cover
        target: { entity_id: cover.kids_room_shutter }
```
