# Phase 3 PCB Layout Audit (4-Layer Conversion)

- **Project:** `Gemini_project` (`80.0 x 60.0 mm`, 2 mm corner radius, origin `(100, 100)`)
- **Stackup:** JLCPCB Standard 4-Layer `JLC04161H-7628` (`1.606 mm` nominal FR4)
- **Design Rules:** `jlc` 4-layer Economic PCBA (`min_clearance = 0.15 mm`, `min_track_width = 0.15 mm`, `min_via_diameter = 0.45 mm`, `min_through_hole_diameter = 0.20 mm`, `min_hole_to_hole = 0.25 mm`, `min_copper_edge_clearance = 0.30 mm`)
- **Upstream Preservation:** `ARCHITECTURE.md` and `Gemini_project.kicad_sch` remain untouched.

---

## 1. Stackup & Layer Allocation

| Layer | Copper / Material | Thickness | Allocation & Verification |
|---|---|---|---|
| `F.SilkS` / `F.Mask` / `F.Paste` | LPI Mask (`εr = 3.8`) | `0.010 mm` | All SMD assembly + silkscreen (`TP5`, `MUTEJ`, `TMPR` adjusted for zero overlap) |
| `F.Cu` (L1) | 1 oz Copper | `0.035 mm` | All 116 footprints on top; critical short routing (`MAX31865` RTD pair, `R6`, `USB_D_P/D_N`, `SPI`, decoupling caps); `1,430` trace segments; `TP4056` thermal copper island (`GND_TP4056_THERM`) |
| Dielectric 1 | 7628 Prepreg (`εr = 4.4`) | `0.2104 mm` | Tight `0.21 mm` coupling between `F.Cu` critical signals and `In1.Cu` GND reference |
| `In1.Cu` (L2) | 0.5 oz Copper | `0.0152 mm` | Solid, unbroken GND plane (`GND_IN1_PLANE`, `89.3%` coverage in `1` contiguous polygon, `0` tracks) with 4-layer RF antenna keepout (`x = 128..152, y = 93..101`) |
| Dielectric 2 | FR4 Core (`εr = 4.6`) | `1.065 mm` | Core isolation between `In1.Cu` and `In2.Cu` |
| `In2.Cu` (L3) | 0.5 oz Copper | `0.0152 mm` | Dedicated power pours (`PWR_IN2_V5V_IN`, `PWR_IN2_VSYS`, `PWR_IN2_3V3`) + GND fill (`GND_IN2_FILL`, `63.6%` GND coverage); MAX31865 Analog Quiet Zone (`x >= 150.2, y <= 121.3`) kept 100% GND |
| Dielectric 3 | 7628 Prepreg (`εr = 4.4`) | `0.2104 mm` | Tight `0.21 mm` coupling between `B.Cu` low-speed signals and `In2.Cu` power/GND |
| `B.Cu` (L4) | 1 oz Copper | `0.035 mm` | Low-speed routing (`523` trace segments) + stitched GND pour (`GND_BOT_PLANE`, `75.9%` coverage) |

### Net Classes (`Gemini_project.kicad_pro`)
- `Default`: JLC 4L defaults (`0.15 mm` min track/clearance, `0.45 / 0.20 mm` via)
- `Power`: `track = 0.60 mm`, `clearance = 0.15 mm`, `via = 0.80 / 0.40 mm`
- `RTD_Analog`: `track = 0.25 mm`, `clearance = 0.15 mm`, `via = 0.60 / 0.30 mm`
- `USB_Diff`: `track = 0.25 mm`, `clearance = 0.15 mm`, `via = 0.60 / 0.30 mm`

---

## 2. Requested Manufacturing & Layout Updates

### 2.1 `U1` (`ESP32-S3-WROOM-1-N8R8`) DNP & Bottom Hand-Solder Thermal Hole
- **PCB DNP Attribute:** `tools/gen_pcb.py` marks `U1` as `(attr smd dnp)` directly on `Gemini_project.kicad_pcb` (`140.00, 106.75` on `F.Cu`) for JLCPCB Economic PCBA BOM exclusion while preserving `Gemini_project.kicad_sch`.
- **Center Thermal Hand-Solder Hole (`SKR_Local.pretty/ESP32-S3-WROOM-1_2L.kicad_mod` via `tools/setup_local_libs.py`):**
  - Footprint name `ESP32-S3-WROOM-1_2L` retained to match `Gemini_project.kicad_sch` schematic parity.
  - Replaced the previous `12 x 0.30 mm` thermal via array inside Pad 41 with a single **2.8 mm** plated through-hole (`thru_hole circle`, `size 3.50 x 3.50 mm`, `drill 2.80 mm`, `layers *.Cu *.Mask`, `property pad_prop_heatsink`, centered at footprint `(-1.50, +2.46)` -> board `(138.50, 109.21)`), paired with the `3.90 x 3.90 mm` `F.Cu`/`F.Mask` SMD pad and `4` edge `F.Paste` windows (`0.35 x 1.20 mm` / `1.20 x 0.35 mm`, `11%` paste coverage) cleared from the drill barrel.
  - Note for hand assembly: because `pad_prop_heatsink` couples solidly to `In1.Cu`, `In2.Cu`, and `B.Cu`, preheat or use a high-thermal-capacity chisel tip (`350–380 °C`) with flux when feeding solder through the `2.8 mm` bottom hole.

### 2.2 Return Vias & Perimeter / Quiet-Zone GND Stitching
- **4-Layer Antenna Keepout (`ESP32_RF_KEEPOUT_4L`):** Prohibits `copperpour`, `tracks`, and `vias` across `F.Cu`, `In1.Cu`, `In2.Cu`, and `B.Cu` inside `x = 128.0..152.0 mm, y = 93.0..101.0 mm` (under the protruding ESP32-S3 PCB antenna).
- **Signal Layer-Transition GND Return Vias (`0.60 / 0.30 mm`):** Placed beside `/SPI_CLK`, `/SPI_MOSI`, `/SPI_MISO`, `U1.13/14` USB entry, `U6`/`R32`/`R33` USB ESD/damping, `J3` USB-C shield/GND, and `J9` SPI2 connector.
- **Perimeter & Analog Quiet Zone Fence Vias:** Dedicated edge stitching rings (`pitch 4.0 mm` along North/South/West/East edges clearing mounting holes `H1..H4` and antenna keepout), Analog Quiet Zone fence (`y = 103.0..121.2 mm`, `x = 149.8..177.5 mm`), and interior `0.45 / 0.20 mm` GND stitching array (`302` GND vias total out of `557` vias board-wide).

### 2.3 Placement / Silk Fixes Applied During Regeneration
- Shifted `TP5` to `[18.6, 22.0, 0]` (`(118.6, 122.0)`) in `docs/placement.json` to eliminate courtyard overlap (`courtyards_overlap = 0`).
- Repositioned `MUTEJ` (`J8` label) to `dx = 6.6, dy = 0.0` and `TMPR` (`J12` label) to `dx = 1.27, dy = -2.9` in `docs/labels.json` to eliminate silkscreen/pad conflicts.
- Adjusted `PWR_IN2_3V3` east boundary on `In2.Cu` to `x = 149.5 mm` so `/RTD2_CS` (`x = 149.9 mm`) sits cleanly over solid `GND_IN2_FILL`.

---

## 3. Verification Results (Final Build)

### 3.1 KiCad DRC (`kicad-cli pcb drc --refill-zones --save-board --schematic-parity --severity-all`)
- **DRC Report:** `analysis/drc_4l.json`
- **Errors:** **`0`**
- **Unconnected Items:** **`0`** (116 footprints, 78 nets, `1,953` segments, `557` vias, `7` copper zones + `1` keepout)
- **Schematic Parity Issues:** **`1` warning only** (`footprint_symbol_mismatch`: `'Do not populate' settings differ: Footprint U1 @ (140.00, 106.75)`) — expected and intentional because `U1` is marked DNP on the PCB only while keeping `Gemini_project.kicad_sch` unmodified.
- **Other Warnings (`27`):** `via_dangling` (`25`, unused ends of blind/double-sided escape vias) and `track_dangling` (`2`, short `+3V3` stub ends), all non-blocking warnings with `0` clearance/width/hole/edge/thermal violations.

### 3.2 Board Lint (`board_lint.py --hardware-net GND`)
- **Geometry / Fabrication / Silk / Courtyard / Via-in-Pad / Paste Checks:** **`0` problems**.
- **Pre-existing Notices:** `6` `MODEL MISSING` warnings for third-party/KiCad 10 `.step` library paths (`SW1`, `SW2`, `SW3`, `J3`, `BT1`, `U5`), plus `1` `NOTE` on `U1.41` (`11%` paste coverage around the `2.8 mm` bottom hand-solder hole).

### 3.3 Plane & Copper Pour Integrity (`planes.py` & `pour_check.py`)
- **`planes.py` Coverage:**
  - `In1.Cu` GND: **`89.3%`** (`1` contiguous piece — solid ground plane; missing area is solely antenna keepout + thru-hole anti-pads)
  - `In2.Cu` GND: **`63.6%`** (`63` pieces around power splits + solid Analog Quiet Zone fill)
  - `B.Cu` GND: **`75.9%`** (`22` pieces)
- **`pour_check.py`:** `31` copper pour pieces checked; **zero** ungrounded/0-via isolated islands (`7` small/narrow `B.Cu` pockets `0.9–15.6 mm^2` have `1` via vs `2`-via ideal target; all critical `RTD_Analog`, `USB_Diff`, and `SPI_CLK/MOSI/MISO` nets run cleanly over solid `In1.Cu` GND reference with `0` splits).

### 3.4 Visual Inspection Renders
- Top & bottom 3D renders: `analysis/render_3d_top.png`, `analysis/render_3d_bot.png`
- Copper layer rasterized SVGs: `analysis/layer_fcu.png`, `analysis/layer_in1.png`, `analysis/layer_in2.png`, `analysis/layer_bcu.png`
- Verified visually: 4-layer RF keepout under antenna, unbroken `In1.Cu` GND plane, `In2.Cu` `+3V3` / `/VSYS` / `/V_5V_IN` splits with quiet GND under `PT100`/`U2`, crisp silkscreen clearances, and bottom `2.8 mm` plated thermal hole on `U1`.

---

## 4. Next Action (Before Phase 4)
**Stop point reached.** Please open `Gemini_project.kicad_pcb` in KiCad's **3D Viewer** (and inspect `analysis/render_3d_top.png` / `analysis/render_3d_bot.png`) to confirm 3D clearances, `U1` bottom `2.8 mm` hand-solder pad access, and connector orientations before proceeding to Phase 4 (fabrication/BOM/CPL outputs).
