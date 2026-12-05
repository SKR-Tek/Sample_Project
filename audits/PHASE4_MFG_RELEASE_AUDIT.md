# Phase 4 Manufacturing Release Audit — `Gemini_project` (Cold-Chain Compliance Auditor V1)

**Date:** 2026-12-05  
**Target Design:** `Gemini_project.kicad_sch` / `Gemini_project.kicad_pcb` (`80.0 × 60.0 mm`, 4-Layer `JLC04161H-7628` FR4, `1.606 mm`, ENIG/HASL, Top-Side Economic PCBA)  
**Production Output:** [`production_jlcpcb/`](file:///E:/Grimlock%20vertion%202.o/kicad/Gemini_project/Gemini_project/production_jlcpcb/)  
**Release Verdict:** **`PASS_WITH_CONDITIONS`**

---

## 1. Executive Summary & Release Verdict

The 4-layer redesign (`F.Cu` SMD + critical short traces, `In1.Cu` unbroken GND reference plane, `In2.Cu` split power pours `+3V3` / `/VSYS` / `/V_5V_IN` + GND fill, `B.Cu` low-speed routing + stitched GND pour) passes electrical ERC (`0` errors), PCB DRC (`0` errors, `0` unconnected items across `78/78` nets), Gerber completeness, and FEM DC voltage-drop verification (`<= 28.1 mV` worst-case rail drop at `17.5 µm` inner copper).

**Verdict: `PASS_WITH_CONDITIONS`** — All Critical/High layout defects surfaced during pre-fab review were resolved (`C8`/`TP8`/`TP9` edge clearance, `ESP32_RF_KEEPOUT_4L` violation, `J3` NPTH hole clearance, `SPI_CLK` missing return vias, and `J9` / `D5` / `D8` / `+3V3` routing). Five manufacturing/operational conditions must be verified during JLCPCB cart checkout and firmware bring-up:

1. **USB-C `J3` (`C165948`) Shield Tabs vs. `$8` Economic PCBA:** `J3` includes 4 oval `thru_hole` shield legs (`SH`). Instruct JLCPCB to keep **Economic Top-Side SMT** (leave the 4 `SH` tabs unsoldered for in-house hand-soldering alongside `U1` & THT headers) — otherwise JLCPCB's manual TH soldering add-on can trigger an upgrade to **$25 Standard PCBA**.
2. **JLCPCB 3D/2D Viewer Polarity & Offset Verification:** Visually verify Pin-1 / cathode markers in the JLCPCB PCBA viewer for all rotated ICs/MOSFETs/connectors (`Q1..Q4`, `U2..U9`, `J3`) and zero-offset diodes/LEDs/switches (`D1..D9`, `LED1..LED3`, `SW1..SW3`).
3. **Panel Rail Fiducials (`FD-001`):** No fiducials are placed on `Gemini_project.kicad_pcb` because [`Gemini_project.kicad_sch`](file:///E:/Grimlock%20vertion%202.o/kicad/Gemini_project/Gemini_project/Gemini_project.kicad_sch) is locked (`schematic-parity`); enable JLCPCB's standard panel tooling-rail fiducials when ordering PCBA.
4. **Ferrite Bead `FB1` (`C1002`, `GZ1608D601TF`) Cart Stock Check:** Live keyword search confirmed **1,108,608** Basic stock (`$0.0189`), while direct code lookup reported `0` in `jlcsearch`; confirm `C1002` availability directly in the JLCPCB Parts Manager before checkout.
5. **Enclosed Thermal Envelope (`TP4056` + `TLV75733` + `ESP32-S3`):** Duty-cycled Wi-Fi telemetry (`mains_avg_duty`, `Ta = 40°C` enclosed) stays within junction limits (`board avg 59°C`), whereas continuous `100%` Wi-Fi TX during `500 mA` CC charging pushes `U4` (`TLV75733`) & `U1` above `Tj_max`. Maintain burst Wi-Fi upload duty cycle (`<= 10%` avg during fast-charge) or add enclosure ventilation if sustained `> 40°C` ambient operation is required.

---

## 2. Pre-Fab Audit Evidence Summary

| Check / Tool | Scope & Command Result | Errors | Warnings | Notes |
|---|---|---|---|---|
| **KiCad Schematic ERC** | `kicad-cli sch erc --severity-all` -> [`erc_p4.json`](file:///E:/Grimlock%20vertion%202.o/kicad/Gemini_project/Gemini_project/analysis/erc_p4.json) | **0** | **0** | Clean; schematic untouched per constraint |
| **KiCad PCB DRC + Parity** | `kicad-cli pcb drc --refill-zones --schematic-parity --severity-all` -> [`drc_p4.json`](file:///E:/Grimlock%20vertion%202.o/kicad/Gemini_project/Gemini_project/analysis/drc_p4.json) | **0** | **30** | `0` unconnected items; `29` benign `via_dangling` (single-layer stitched escape vias); `1` expected `footprint_symbol_mismatch` (`U1` DNP on PCB only) |
| **KiCad Structural Lint** | `board_lint.py` (`116` footprints) | **0** | **0** *(structural)* | `0` overlaps/silk errors; `6` `MODEL MISSING` (`${KICAD10_3DMODEL_DIR}` env not populated); `U1.41` paste `11%` expected (hand-solder TH) |
| **KiCad PCB Analyzer** | `analyze_pcb.py --full --proximity` -> [`p4_pcb.json`](file:///E:/Grimlock%20vertion%202.o/kicad/Gemini_project/Gemini_project/analysis/p4_pcb.json) | **1** | **3** | `FD-001` (no on-board fiducials); `TE-001` (7/76 nets w/ TPs); `TV-001` (`U2` & `U5` pad vias `1/5` heuristic — see thermal section) |
| **Cross-Domain Analysis** | `cross_analysis.py` -> [`p4_cross.json`](file:///E:/Grimlock%20vertion%202.o/kicad/Gemini_project/Gemini_project/analysis/p4_cross.json) | **0** | **1** | `RP-002` (`/SPI_CLK` 89% reference plane coverage); `EG-001` info (`J3` unused `SBU1/SBU2` + VBUS); `DA-001` info (`+3V3` 6 caps / 7 ICs) |
| **EMC Pre-Compliance** | `analyze_emc.py` (FCC Class B) -> [`p4_emc.json`](file:///E:/Grimlock%20vertion%202.o/kicad/Gemini_project/Gemini_project/analysis/p4_emc.json) | **1** | **18** | Score **`77.5 / 100`** (`RP-001` on `/SPI_CLK` **0 errors** after return-via fix; `1` `GP-001` error: `/SPI_CLK` 89% ref coverage over `100.1 mm`) |
| **Gerber Completeness** | `analyze_gerbers.py` -> [`p4_gerbers.json`](file:///E:/Grimlock%20vertion%202.o/kicad/Gemini_project/Gemini_project/analysis/p4_gerbers.json) | **0** | **1** | `14` fab files verified; `GR-004` warning expected (`313` SMD paste apertures vs `941` copper flashes incl. `582` via pads) |
| **Fab Release Gate** | `fab_release_gate.py` -> [`p4_fab_gate.json`](file:///E:/Grimlock%20vertion%202.o/kicad/Gemini_project/Gemini_project/analysis/p4_fab_gate.json) | **0 Fail** | **2** | `9 pass, 2 warn, 0 fail, 1 skip`; CONSISTENCY diff `1` (`U1` PCB DNP vs SCH), EMC advisory `77.5` |

---

## 3. Specific Manufacturing & Layout Checks Required for Sign-Off

### 3.1 Unintentional Via-in-SMD-Pad Overlaps (`V_5V_IN` & IC Pads)
- **Status:** **PASS (`0` unintentional overlaps)**
- Verified across all SMD footprints (`< 0.05 mm` threshold): nearest via to `U3.6` is `0.295 mm` dog-bone; `U5.9` (`TP4056` EPAD `2.41 × 3.3 mm`) keeps **0 vias overlapping its 4 `F.Paste` windows** (avoiding solder-wicking voids), with 4 perimeter GND thermal vias placed cleanly `0.85 mm` outside the north/south pad edges inside `GND_TP4056_THERM`.
- `U1.41` contains **1 intentional `2.8 mm` plated thermal hole** (`SKR_Local.pretty/ESP32-S3-WROOM-1_2L.kicad_mod`) per user manufacturing specification for bottom-side hand-soldering.

### 3.2 ESP32-S3 4-Layer RF Antenna Keepout (`ESP32_RF_KEEPOUT_4L`)
- **Status:** **PASS (`0` keepout violations)**
- `ESP32_RF_KEEPOUT_4L` spans `x = 128.0..152.0 mm, y = 93.0..101.0 mm` across all 4 copper layers (`F.Cu`, `In1.Cu`, `In2.Cu`, `B.Cu`) with `forbid=(copperpour, tracks, vias)`.
- Earlier `KO-001` violation at `(129.3, 101.2)` and `PM-002` edge-clearance error (`C8` at `0.42 mm`) were both fixed: `C8` was rotated horizontally to `[28.3, 2.0, 180]` (`>= 1.0 mm` from north board edge, `0` overlap with `U1`/`SW1`) and its GND via placed strictly west of the keepout at `(126.2, 102.0)`. `TP8`/`TP9` were shifted to `y = 2.35 mm` (`1.10 mm` from north edge).

### 3.3 `MAX31865` 3-Wire PT100 Analog Quiet Zone Isolation
- **Status:** **PASS**
- Top-right quadrant houses `U2` (`MAX31865ATP+T`), `R6` (`430 Ω 0.1%`), `R34`/`R35`/`C14` RTD filter, `U7` (`SRV05-4` dedicated RTD ESD), and `J4` (`PT100_3WIRE`).
- `In1.Cu` is an unbroken `GND` plane beneath the entire Analog Quiet Zone (`89.3%` board coverage, 1 contiguous piece).
- `In2.Cu` floods `GND_IN2_FILL` directly under the Analog Quiet Zone (`PWR_IN2_3V3` terminates at `x = 150.2 mm`, west of `U2`), and `AVDD` is filtered through `FB1` (`600 Ω @ 100 MHz`) + `C16` (`1 µF`) + `C10` (`100 nF`, `2.6 mm` direct `F.Cu` path to `U2.20`).

### 3.4 `USB-C` Connector (`J3`, `C165948`) Shield Legs vs. Economic PCBA Tier
- **Status:** **PASS_WITH_CONDITIONS**
- Inspection of `J3` (`TYPE-C-31-M-12`, LCSC `C165948`, `335,620` stock) confirms `16` SMD signal/power pins, `2` NPTH alignment posts (`0.65 mm` — cleared by `> 0.82 mm` from all vias after adding a J3 NPTH guard in [`tools/route_plan.py`](file:///E:/Grimlock%20vertion%202.o/kicad/Gemini_project/Gemini_project/tools/route_plan.py)), and **4 `thru_hole oval` `SH` shield tabs** (`0.6 × 1.7 mm` / `0.6 × 1.2 mm`, no `F.Paste`).
- **Action at JLCPCB Checkout:** Keep `J3` in `BOM_JLCPCB.csv` & `CPL_JLCPCB.csv` for SMD PnP (`Extended = 5 <= 5`) and specify **Economic PCBA — do not hand-solder TH pins** (solder the 4 `SH` tabs in-house), OR remove `J3` (`Extended = 4`) if JLCPCB forces Standard PCBA (`$25`).

### 3.5 Issues Fixed During Phase 4 Pre-Fab Audit
- **J9 SPI2 Expansion & Buzzer/Relay Routing:** Fixed 3 blocked nets (`J9.4 /SPI_MISO`, `J9.5 /SPI_CLK`, `Net-(D5-A) D5.2->J7.2`) plus `/ONEWIRE_IO` & `Net-(D8-A)` by expanding `PWR_IN2_VSYS` neck (`x = 55.4..59.4`), extending `PWR_IN2_3V3` (`x = 50.2, y = 46.0`) to cover `J11.1` / `J5.2` without cross-board `+3V3` straps, and adjusting Block 4/5 route ordering.
- **`SPI_CLK` Return-Path Stitching (`RP-001`):** Expanded the high-speed return-via loop in [`tools/route_plan.py`](file:///E:/Grimlock%20vertion%202.o/kicad/Gemini_project/Gemini_project/tools/route_plan.py) to `32` angles (`0.70..0.98 mm`) with a `J3` NPTH exclusion zone, eliminating all `RP-001` errors on `/SPI_CLK` (`analyze_emc.py` score improved to **`77.5 / 100`**).
- **`U5` (`TP4056`) & `C8` Placement/Thermal:** Moved `C8` (`[28.3, 2.0, 180]`), `TP8`/`TP9` (`y = 2.35`), and added perimeter thermal stitching vias around `U5.9` (`0` paste overlap) and `U4` (`TLV75733`).

---

## 4. Copper Planes, EMC, DC Voltage-Drop & Thermal Summary (`kicad-board-review`)

Detailed outputs: [`board_overview.md`](file:///E:/Grimlock%20vertion%202.o/kicad/Gemini_project/Gemini_project/analysis/pack/board_overview.md), [`power.md`](file:///E:/Grimlock%20vertion%202.o/kicad/Gemini_project/Gemini_project/analysis/pack/power.md), [`emc.md`](file:///E:/Grimlock%20vertion%202.o/kicad/Gemini_project/Gemini_project/analysis/pack/emc.md), [`thermal.md`](file:///E:/Grimlock%20vertion%202.o/kicad/Gemini_project/Gemini_project/analysis/pack/thermal.md).

### 4.1 Layer Copper & Pour Continuity (`planes.py`, `pour_check.py`)
- **`F.Cu`:** `2,295 mm` routed tracks; `56 mm²` (`1.2%`, 3 pieces) local GND pours (`U5` thermal pour, `U1` EPAD, `U2` guard).
- **`In1.Cu` (`GND_IN1_PLANE`):** `4,280 mm²` (**`89.3%` of board, `1` unbroken contiguous piece**).
- **`In2.Cu`:** `2,986 mm²` `GND_IN2_FILL` (`62.4%`) + `+3V3` (`703 mm²`, `14.6%`, 1 piece) + `/VSYS` (`373 mm²`, `7.8%`, 1 piece) + `/V_5V_IN` (`245 mm²`, `5.1%`, 1 piece).
- **`B.Cu` (`GND_BOT_PLANE`):** `3,598 mm²` (**`76.8%`**, 15 pieces) + `1,095 mm` low-speed tracks. Total `582` vias (`242` × `0.45/0.2 mm`, `330` × `0.6/0.3 mm` signal/power/stitching; note `board_overview.md` counts `582` vias total across nets). `8` small (`2.5–20.2 mm²`) isolated `GND` sub-islands on `B.Cu`/`In2.Cu` carry 1 via instead of 2 (advisory, low impact given solid `In1.Cu`).

### 4.2 EMC & High-Speed Signal Integrity (`emc.py`)
- **Edge radiation:** `0` fast nets within `1.0 mm` of board edge (`46` perimeter GND stitching vias).
- **USB differential pair (`/USB_D_P`, `/USB_D_N`):** Lengths `30.62 mm` / `29.69 mm` (**skew `0.93 mm`**), estimated edge-coupled microstrip `Zdiff ≈ 110 Ω` (`w = 0.25 mm, s = 0.25 mm, h = 0.21 mm`); partial coplanar coupling lowers impedance toward USB-FS `90 Ω` (`22 Ω` series resistors `R32`/`R33` + `U6` ESD at connector). Appropriate for ESP32-S3 Full-Speed USB (12 Mbps).
- **SPI reference transitions:** Most `F.Cu` spans sit solidly over `In1.Cu` GND; `B.Cu` branches of `/SPI_MISO`, `/SPI_MOSI`, and `/SPI_CLK` traverse short `0.15–0.20 mm` `In2.Cu` antipad voids and `PWR_IN2_3V3`/`PWR_IN2_VSYS` zones (`GP-001` advisory on `/SPI_CLK`, `89%` coverage). Mitigated by `<= 0.98 mm` GND return stitching vias and solid `In1.Cu` GND coupling; configure SPI2 clock `<= 10 MHz` (`MAX31865` max `5 MHz`) with clean slew.

### 4.3 FEM DC Voltage-Drop Solver (`power.py --inner-um 17.5`, JLCPCB 0.5 oz Inner Copper)

| Run | Net | Load / Path | Copper Loss (W) | Worst Drop (mV) | `R_eff` (`mΩ`) | Busiest Via (A) | Hotspots |
|---|---|---|---|---|---|---|---|
| `v5_in_rail` | `/V_5V_IN` | `Q3.2 -> D1.2 (0.45 A) + U5.4 (0.50 A)` | `0.00` | **2.9** | `1.8` | `0.51` | None |
| `vsys_from_5v` | `/VSYS` | `D1.1 -> U4.1 (0.45 A) + J7/J13 (0.13 A)` | `0.00` | **8.0** | `7.4` | `0.43` | None |
| `vbat_charge` | `/VBAT` | `U5.5 -> J2.1 (0.50 A)` | `0.01` | **10.9** | `21.6` | `0.37` | None |
| `vbat_backup` | `/VBAT` | `J2.1 -> Q1.3 (0.55 A)` | `0.01` | **28.1** | `48.3` | `0.55` | None |
| `p3v3_rail` | `+3V3` | `U4.5 -> U1/U8/U3/U2/FB1/J5 (0.43 A)` | `0.00` | **3.2** | `5.6` | `0.35` | None |
| `gnd_return` | `GND` | `Solid In1/B.Cu return -> J1.2` | `0.00` | **0.1** | `0.5` | `0.10` | None |

### 4.4 Thermal Solve (`thermal.py`, Sealed Enclosure `h = 7 W/m²K`, `Ta = 40°C`, `31/31` Sources Covered)

| Corner | Total Loss | Board Avg (`h_nom`) | Peak (`h_nom`) | Junction Check |
|---|---|---|---|---|
| `mains_avg_duty` (`5V`, `500 mA` chg + `10%` TX duty) | `1.26 W` | **`59 °C`** | `100 °C` (`U5` loc) | **No parts over `Tj_max`** (`U1/U4 < limit`; `U5` thermal-regulates at `145°C`) |
| `mains_chg_peak` (`5V`, `500 mA` chg + continuous Wi-Fi TX) | `2.23 W` | `73 °C` | `117 °C` (`U5` loc) | Over limit under steady-state CW TX (`U1 128°C > 105°C`, `U4 140°C > 125°C`) |
| `batt_wifi_tx` (`3.7 V` battery + continuous TX) | `0.96 W` | `54 °C` | `99 °C` (`U1` loc) | Over limit only under steady-state CW TX (`U1 110°C > 105°C`) |
| `idle_monitor` (`5V` float, sleep + PT100 poll) | `0.22 W` | `< 45 °C` | `< 55 °C` | Well within all limits |

*Engineering note on `TV-001` (`U2`/`U5` `1/5` pad vias):* Adding vias inside the solder-paste corners of `U2.21` or `U5.9` triggers `PASTE ON HOLE` fabrication errors; `U2` dissipates `< 10 mW` (`θJA = 29°C/W`, zero thermal risk), while `U5` (`TP4056`) is ringed by 4 perimeter GND thermal vias `0.85 mm` outside pad 9 plus its `34.8 mm²` `F.Cu` copper heat spreader.

---

## 5. Exact BOM Tier Breakdown & Cost Estimate (`5 Bare / 2 Assembled`)

- **JLCPCB Assembled BOM:** **34 lines / 32 unique LCSC SKUs / 89 top-side SMD parts** (strictly excluding `U1`, `BT1`, `J1`, `J2`, `J4..J13`, `TP1..TP9`, `H1..H4`).
- **Basic Parts (25 unique SKUs, `$0` setup fee):** `C15849`, `C14663`, `C96446`, `C45783`, `C8678`, `C8598`, `C7420377`, `C2128`, `C1002`, `C2297`, `C2290`, `C2286`, `C15127`, `C20917`, `C4190`, `C25804`, `C22809`, `C25803`, `C21190`, `C23162`, `C23186`, `C22775`, `C23345`, `C318884`, `C97521`.
- **Preferred Extended Parts (2 unique SKUs, `$0` promotional fee on JLCPCB Economic PCBA):** `C16581` (`U5`, `128,765` stock), `C7420376` (`U6, U7, U9`, `522,150` stock). *(Note: `jlcsearch` API does not separate Preferred Extended from Extended and reports `is_basic=false` for both.)*
- **Fee-Bearing Extended Parts (`5` unique SKUs `<= 5` limit, `$3.00` each = `$15.00`):**
  1. `C118474` — `U2 MAX31865ATP+T` (`16,298` stock, `$4.2722`)
  2. `C351645` — `R6 PTFR0603B430RP9` (`2,715` stock, `$0.1246`)
  3. `C9866` — `U3 DS3231SN#T&R` (`1,246` stock, `$9.0401`)
  4. `C485517` — `U4 TLV75733PDBVR` (`73,165` stock, `$0.2164`)
  5. `C165948` — `J3 TYPE-C-31-M-12` (`335,620` stock, `$0.1873`)

### Estimated JLCPCB Order Cost (5 Bare 4-Layer PCBs / 2 Assembled Top-Side Boards)
- Bare 4-layer FR4 (`80 × 60 mm`, 5 pcs, `JLC04161H-7628`, LeadFree HASL, Green): **~$7.00**
- Economic PCBA Setup (Top-side, incl. stencil): **$8.00**
- Extended Part Setup (`5 × $3.00`, assuming Preferred tier fee waiver on `C16581`/`C7420376`): **$15.00** *(worst case `$21.00` if Preferred waiver does not apply)*
- SMT Placement Joints (`89 × 2 = 178` joints @ `~$0.0017`): **~$0.30**
- LCSC BOM Parts (`2 × $18.40` live unit sum): **~$36.80** *(plus minimal reel/attrition allowance ~$1.50)*
- **Estimated Total (Ex-Works JLCPCB, before shipping/taxes/U1/THT):** **~$67.10 – $74.80**

---

## 6. Complete DNP & Hand-Solder Assembly Checklist (India Lab)

| Ref | Value / Part | Footprint | MPN | Hand-Solder Notes |
|---|---|---|---|---|
| **`U1`** | `ESP32-S3-WROOM-1-N8R8` | `ESP32-S3-WROOM-1_2L` | `ESP32-S3-WROOM-1-N8R8` | **Sourced locally in India.** Solder perimeter castellations from top; reflow/flow solder center EPAD (`U1.41`) from **bottom** through the `2.8 mm` plated thermal hole. |
| **`BT1`** | `CR2032` Holder | `BatteryHolder_MYOUNG_BS-07-A1BJ001_CR2032` | `BS-07-A1BJ001` | SMD coin-cell holder for `DS3231SN` `VBAT` backup; install CR2032 cell after cleaning. |
| **`J1`** | `5V_IN_EXT` | `TerminalBlock_Phoenix_PT-1,5-2-3.5-H_1x02` | `PT-1.5/2-3.5-H` | 2-pin 3.5 mm screw terminal (`Pin 1 = +5V`, `Pin 2 = GND`). |
| **`J2`** | `BAT_18650` | `JST_XH_B2B-XH-A_1x02_P2.50mm` | `B2B-XH-A` | 2-pin JST-XH vertical (`Pin 1 = VBAT+`, `Pin 2 = GND`); verify 1S 18650 polarity! |
| **`J4`** | `PT100_3WIRE` | `TerminalBlock_Phoenix_PT-1,5-3-3.5-H_1x03` | `PT-1.5/3-3.5-H` | 3-pin 3.5 mm screw terminal (`1=FORCE+`, `2=RTDIN+`, `3=RTDIN-`). |
| **`J5`** | `OLED_I2C` | `PinHeader_1x04_P2.54mm_Vertical` | `PinHeader_1x04_2.54mm` | `1=GND, 2=+3V3, 3=I2C_SCL, 4=I2C_SDA`. |
| **`J6`** | `DOOR_REED` | `JST_XH_B2B-XH-A_1x02_P2.50mm` | `B2B-XH-A` | `1=DOOR_REED_EXT, 2=GND`. |
| **`J7`** | `BUZZER_85DB` | `PinHeader_1x02_P2.54mm_Vertical` | `PinHeader_1x02_2.54mm` | `1=VSYS (+), 2=Q2 Drain (-)` (Active buzzer). |
| **`J8`** | `MUTE_EXT` | `PinHeader_1x02_P2.54mm_Vertical` | `PinHeader_1x02_2.54mm` | `1=MUTE_BTN_EXT, 2=GND`. |
| **`J9`** | `EXP_SPI_RTD2` | `PinHeader_1x07_P2.54mm_Vertical` | `PinHeader_1x07_2.54mm` | `1=+3V3, 2=GND, 3=MOSI, 4=MISO, 5=CLK, 6=CS2, 7=DRDY2`. |
| **`J10`** | `EXP_UART1_4G` | `PinHeader_1x04_P2.54mm_Vertical` | `PinHeader_1x04_2.54mm` | `1=VSYS, 2=GND, 3=UART1_TX, 4=UART1_RX`. |
| **`J11`** | `EXP_1WIRE` | `PinHeader_1x03_P2.54mm_Vertical` | `PinHeader_1x03_2.54mm` | `1=+3V3, 2=ONEWIRE_IO, 3=GND`. |
| **`J12`** | `EXP_TAMPER` | `PinHeader_1x02_P2.54mm_Vertical` | `PinHeader_1x02_2.54mm` | `1=TAMPER_SW, 2=GND`. |
| **`J13`** | `RELAY_HOOTER` | `PinHeader_1x02_P2.54mm_Vertical` | `PinHeader_1x02_2.54mm` | `1=VSYS (+), 2=Q4 Drain (-)`. |
| **`J3` (tabs)** | `SH` shield legs | `USB_C_Receptacle_HRO_TYPE-C-31-M-12` | `TYPE-C-31-M-12` | **If SMT-only ordered at JLCPCB:** solder the 4 oval `SH` shield tabs from bottom/top for mechanical strength. |

---

## 7. Not Performed / Scope Disclosures

- **Automated Datasheet Cache (`datasheets/extracted/`):** Not generated (`NO_EXTRACTED`); key IC thermal/pin parameters (`MAX31865ATP+T.pdf`, `TLV75733PDBVR.pdf`, `TP4056.pdf`, `DS3231SN.pdf`, `AO3401A.pdf`) were read directly from `datasheets/*.pdf`.
- **SPICE Analog Simulation:** Not executed (`MAX31865` RC RTD filter and dividers verified arithmetically in Phase 1/2).
- **Physical 3D STEP Viewer & JLCPCB Online Viewer Check:** Deferred to user inspection before pushing to GitHub (`board_lint.py` reported 6 missing local KiCad STEP paths due to unset `${KICAD10_3DMODEL_DIR}`).
