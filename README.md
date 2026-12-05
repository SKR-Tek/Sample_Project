# Cold-Chain Compliance Auditor V1 (`Sample_Project`)

**KiCad 10 | 4-Layer JLCPCB FR4 (`JLC04161H-7628`, `80 × 60 mm`, `1.606 mm`) | Top-Side Economic PCBA**

This repository contains the complete, reproducible KiCad 10 hardware project, engineering audits, live-sourced JLCPCB BOM/CPL files, 4-layer Gerbers, and board-review analysis pack for the **SKR Tek Cold-Chain Compliance Auditor V1**, shared for team evaluation and pre-order verification.

---

## Repository Contents for Engineering Review

- **KiCad 10 Design Files:** [`Gemini_project.kicad_pro`](Gemini_project.kicad_pro), [`Gemini_project.kicad_sch`](Gemini_project.kicad_sch), [`Gemini_project.kicad_pcb`](Gemini_project.kicad_pcb), [`fp-lib-table`](fp-lib-table), [`SKR_Local.pretty/`](SKR_Local.pretty/)
- **Architecture & BOM Basis:** [`ARCHITECTURE.md`](ARCHITECTURE.md) and [`docs/`](docs/) (`placement.json`, `labels.json`, `sourcing.json`, `pin-decisions.json`, `netspec.json`, `design-values.json`)
- **Reproducible Generation Scripts:** [`tools/gen_schematic.py`](tools/gen_schematic.py), [`tools/gen_pcb.py`](tools/gen_pcb.py), [`tools/route_plan.py`](tools/route_plan.py)
- **JLCPCB 4-Layer PCBA Manufacturing Package:** [`production_jlcpcb/`](production_jlcpcb/)
  - [`ColdChain_Auditor_V1_Gerbers.zip`](production_jlcpcb/ColdChain_Auditor_V1_Gerbers.zip) (4-layer Protel Gerbers + Excellon PTH/NPTH drills)
  - [`BOM_JLCPCB.csv`](production_jlcpcb/BOM_JLCPCB.csv) (34 lines / 32 unique LCSC SKUs / 89 SMD parts; `U1` & DNP/THT excluded)
  - [`CPL_JLCPCB.csv`](production_jlcpcb/CPL_JLCPCB.csv) (89 `Top`-side placements with JLCPCB rotation offsets)
  - [`FAB_RELEASE_REPORT.md`](production_jlcpcb/FAB_RELEASE_REPORT.md) (ordering checklist, CPL rotation table, cost estimate)
- **Audit Reports & Visuals:**
  - [`audits/PHASE4_MFG_RELEASE_AUDIT.md`](audits/PHASE4_MFG_RELEASE_AUDIT.md) & [`audits/PHASE3_PCB_LAYOUT_AUDIT.md`](audits/PHASE3_PCB_LAYOUT_AUDIT.md)
  - [`analysis/pack/`](analysis/pack/) (`board_overview.md`, `power.md`, `emc.md`, `thermal.md`, `netlist.md`)
  - Layer plots & 3D renders: [`analysis/render_3d_top.png`](analysis/render_3d_top.png), [`analysis/render_3d_bot.png`](analysis/render_3d_bot.png), [`analysis/layer_fcu.png`](analysis/layer_fcu.png), [`analysis/layer_in1.png`](analysis/layer_in1.png), [`analysis/layer_in2.png`](analysis/layer_in2.png), [`analysis/layer_bcu.png`](analysis/layer_bcu.png), [`analysis/schematic.pdf`](analysis/schematic.pdf)
- **Component Datasheets:** [`datasheets/`](datasheets/)

---

## Hardware Summary & Current Verification Status (`PASS_WITH_CONDITIONS`)

- **Core Subsystems:**
  - `ESP32-S3-WROOM-1-N8R8` (`U1`, marked **DNP** for local India sourcing + `2.8 mm` center plated thermal hole for bottom hand-soldering; 4-layer RF antenna keepout `ESP32_RF_KEEPOUT_4L`).
  - `MAX31865ATP+T` (`U2`) 3-wire PT100 RTD AFE + `430 Ω 0.1%` reference (`R6`) + dedicated `SRV05-4` ESD (`U7`) in top-right Analog Quiet Zone (`In1.Cu` solid GND + `In2.Cu` `GND_IN2_FILL`).
  - `DS3231SN#T&R` (`U3`) I2C RTC + `CR2032` backup (`BT1`, DNP) and `W25Q128JVSIQ` (`U8`, 128 Mbit SPI NOR Flash).
  - `TP4056-42-ESOP8` (`U5`) 500 mA Li-ion charger + `AO3401A` (`Q1`, `Q3`) P-MOSFET load-sharing + `TLV75733PDBVR` (`U4`) 1 A 3.3 V LDO.
  - Native USB-C (`J3`: `TYPE-C-31-M-12`) with `22 Ω` damping + `SRV05-4` (`U6`) and `5.1 kΩ` CC pull-downs.
- **Stackup:** `F.Cu` (SMD + critical signals), `In1.Cu` (`89.3%` solid unbroken GND), `In2.Cu` (`+3V3`, `/VSYS`, `/V_5V_IN` pours + GND fill), `B.Cu` (`76.8%` GND pour + low-speed traces).
- **Pre-Fab Gate Results:**
  - **ERC:** `0` violations
  - **DRC (`--refill-zones --schematic-parity`):** `0` errors, `0` unconnected items across `78/78` nets (`1` expected `U1` DNP parity warning)
  - **FEM DC Drop (`17.5 µm` inner Cu):** `<= 28.1 mV` worst drop across all 6 solved rails (`GND` return `0.1 mV`, `0.5 mΩ`)
  - **EMC Pre-Compliance (`analyze_emc.py`):** `77.5 / 100` (`0` `RP-001` return-path errors; `1` `GP-001` `/SPI_CLK` 89% ref coverage advisory)
  - **BOM Tiers (JLCPCB Economic PCBA):** `25` Basic (`$0`), `2` Preferred Extended (`$0`), `5` Extended (`$15` setup, `<= 5` limit)

---

## Key Items for Teammate Evaluation Before Checkout

1. **JLCPCB 3D/2D Viewer Polarity Audit:** Verify Pin-1 / cathode markers against [`production_jlcpcb/FAB_RELEASE_REPORT.md`](production_jlcpcb/FAB_RELEASE_REPORT.md) (`U2`–`U9`, `Q1`–`Q4`, `D1`–`D9`, `LED1`–`LED3`, `J3`, `SW1`–`SW3`).
2. **USB-C `J3` (`C165948`) Shield Legs vs. Economic ($8) Tier:** Confirm JLCPCB treats `J3` as SMD-only (leaving the 4 oval PTH `SH` shield tabs for hand-soldering alongside `U1`), or move `J3` to DNP if JLCPCB enforces a `$25` Standard PCBA upgrade.
3. **Panel Rail Fiducials (`FD-001`) & `FB1` (`C1002`) Stock:** Enable JLCPCB tooling-rail optical fiducials at checkout and confirm `C1002` Basic stock in JLCPCB Cart.
4. **Sealed Enclosure Thermal Duty Cycle:** Keep Wi-Fi TX duty-cycled (`<= 10%` avg during 500 mA fast charge at `>= 40°C` ambient) to stay within `U1`/`U4` thermal margin.
