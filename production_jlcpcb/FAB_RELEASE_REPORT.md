# JLCPCB Fabrication & Assembly Release Report — Cold-Chain Compliance Auditor V1

**Board:** `Gemini_project` (`80.0 × 60.0 mm`, 4-Layer FR4 `JLC04161H-7628`, `1.606 mm`, Top-Side Economic PCBA)  
**Package Directory:** `production_jlcpcb/`  
**Release Verdict:** **`PASS_WITH_CONDITIONS`** *(verify conditions #1–#4 in JLCPCB online viewer prior to order checkout)*

---

## 1. Exported Manufacturing Deliverables

| File | Description | Verified Count / Spec |
|---|---|---|
| [`ColdChain_Auditor_V1_Gerbers.zip`](file:///E:/Grimlock%20vertion%202.o/kicad/Gemini_project/Gemini_project/production_jlcpcb/ColdChain_Auditor_V1_Gerbers.zip) | Complete 4-layer Protel Gerbers (`F.Cu`, `In1.Cu`, `In2.Cu`, `B.Cu`, `F.Mask`, `B.Mask`, `F.Paste`, `B.Paste`, `F.Silkscreen`, `B.Silkscreen`, `Edge.Cuts`) + Excellon PTH & NPTH drill files (`mm`) + `.gbrjob` | `14` files; `0` Gerber errors (`fab_release_gate.py`: layer completeness & coordinate ranges **PASS**) |
| [`BOM_JLCPCB.csv`](file:///E:/Grimlock%20vertion%202.o/kicad/Gemini_project/Gemini_project/production_jlcpcb/BOM_JLCPCB.csv) | `Comment,Designator,Footprint,LCSC Part #` | `34` grouped lines, `32` unique LCSC SKUs, `89` total SMD parts (`U1` & all DNP/THT excluded) |
| [`CPL_JLCPCB.csv`](file:///E:/Grimlock%20vertion%202.o/kicad/Gemini_project/Gemini_project/production_jlcpcb/CPL_JLCPCB.csv) | `Designator,Mid X,Mid Y,Layer,Rotation` (`Top`/`Bottom`, Gerber-aligned mm coords, JLCPCB rotation offsets applied) | `89` placements (**100% matched to BOM**, `0` orphans) |

---

## 2. JLCPCB Ordering Settings & Cost Estimate (5 Bare / 2 Assembled)

- **PCB Spec:** 4 Layers, `80 × 60 mm`, `1.6 mm` FR4, Impedance control (`JLC04161H-7628` if selected, or standard `JLC04161H-7628` 1 oz outer / 0.5 oz inner), Green solder mask, White silkscreen, LeadFree HASL (or ENIG for flat QFN/USB-C), **Economic PCBA (Top Side)**.
- **Part Tiers (`32` unique SKUs):**
  - **25 Basic (`$0`):** All `R`/`C` passives, `FB1` (`C1002`), `D1`–`D9`, `LED1`–`LED3`, `Q1`–`Q4`, `SW1`–`SW3`, `U8` (`W25Q128JVSIQ`).
  - **2 Preferred Extended (`$0` under Economic PCBA):** `C16581` (`U5 TP4056-42-ESOP8`), `C7420376` (`U6, U7, U9 SRV05-4`).
  - **5 Extended (`$3.00` × 5 = `$15.00`, `<= 5` limit):** `C118474` (`U2`), `C351645` (`R6`), `C9866` (`U3`), `C485517` (`U4`), `C165948` (`J3`).
- **Estimated JLCPCB Ex-Works Total (5 Bare / 2 Assembled, excl. shipping, `U1`, & DNP parts):** **~$67.10 – $74.80** (`$7.00` bare 4L PCBs + `$8.00` Economic PCBA setup + `$15.00` Extended fees [`$21` worst-case if Preferred fee applies] + `~$0.30` assembly joints + `~$36.80–$38.50` BOM parts).

---

## 3. Pre-Order Verification Checklist (JLCPCB Viewer)

1. **USB-C Shield Legs (`J3`, `C165948`):** Confirm JLCPCB keeps `$8` Economic PCBA with `J3`'s 4 oval PTH `SH` shield tabs left unsoldered (customer hand-solders `SH` tabs in India). If JLCPCB forces `$25` Standard PCBA due to `SH`, remove `J3` from BOM/CPL (`Extended = 4`) and hand-solder `J3` locally.
2. **Global Tooling Fiducials:** Enable panel-rail optical fiducials in JLCPCB order options (`PCB has no fiducial footprints because schematic parity is locked`).
3. **`FB1` (`C1002`, `GZ1608D601TF`):** Verify stock (`1,108,608` confirmed by keyword search) shows available in JLCPCB's Parts Manager during BOM import.
4. **CPL Rotation Audit in JLCPCB 3D Viewer** *(verify every row's red Pin-1 / cathode dot before payment)*:

| Refs | Package | KiCad Rot -> CPL Rot | Applied Offset | What to Verify in JLCPCB 3D Viewer |
|---|---|---|---|---|
| `U2` | `TQFN-20-1EP` | `90° -> 0°` | `+270°` | Pin 1 bevel/dot aligned at top-left (`U2.1` toward `R6`) |
| `U3` | `SOIC-16W` | `0° -> 270°` | `+270°` | Pin 1 dot / chamfered edge aligned west/top |
| `U4` | `SOT-23-5` | `0° -> 270°` | `+270°` | 3-pin side west (`IN/GND/EN`), 2-pin side east (`NC/OUT`) |
| `U5` | `SOIC-8-1EP` | `0° -> 270°` | `+270°` | Pin 1 dot (`TEMP`) top-left, `Pins 1-4` west / `5-8` east |
| `U6`, `U9` | `SOT-23-6` | `0° -> 270°` | `+270°` | Pin 1 (`IO1`) at `U6` west (`D-`), `U9` north-west (`DOOR`) |
| `U7` | `SOT-23-6` | `90° -> 0°` | `+270°` | Pin 1 (`IO1`) toward `FORCE+` bottom/west pad |
| `U8` | `SOIC-8` | `0° -> 270°` | `+270°` | Pin 1 (`~CS`) top-left toward `R14` |
| `Q1`–`Q4` | `SOT-23` | `0° -> 270°` | `+270°` | Single Drain/Collector pad faces east (`Q1.3`, `Q3.3`, `Q2.3`, `Q4.3`) |
| `J3` | `TYPE-C-31-M-12` | `0° -> 180°` | `+180°` | USB-C receptacle mouth hangs outward across south board edge (`y = -160`) |
| `D1, D4, D9` | `D_SMA` / `D_SMB` | `90° -> 90°` | `+0°` | Cathode band (`K`, pin 1) faces board silkscreen stripe (south/north check) |
| `D2, D3, D6, D7` | `D_SOD-123` | `0°/90° -> 0°/90°` | `+0°` | Cathode band (`K`, pin 1) matches `D2/D6/D7` west (`+3V3`/`Net-D6-K`), `D3` south (`/VSYS`) |
| `D5, D8` | `D_SOD-323` | `0° -> 0°` | `+0°` | Cathode band (`K`, pin 1) faces west (`/VSYS`) |
| `LED1`–`LED3` | `LED_0805`/`0603` | `0° -> 0°` | `+0°` | Cathode (`GND`, pin 1) faces **west**; anodes face east resistors (`R24/R22/R23`) |
| `SW1`–`SW3` | `SW_Push_1P1T_TS-1187A` | `90°/0° -> 90°/0°` | `+0°` | Switched pin pairs match horizontal/vertical footprint pads |

---

## 4. Hand-Solder Bill of Materials (Excluded from JLCPCB PCBA)

- **Locally Sourced MCU Module:** `U1` (`ESP32-S3-WROOM-1-N8R8`) — hand-solder perimeter castellations + bottom `2.8 mm` plated EPAD thermal hole (`U1.41`).
- **THT Connectors & Coin Cell Holder (13 parts):** `BT1` (`CR2032`), `J1` (`PT-1.5/2-3.5-H`), `J2` (`B2B-XH-A`), `J4` (`PT-1.5/3-3.5-H`), `J5` (`1×4 2.54 mm`), `J6` (`B2B-XH-A`), `J7` (`1×2 2.54 mm`), `J8` (`1×2 2.54 mm`), `J9` (`1×7 2.54 mm`), `J10` (`1×4 2.54 mm`), `J11` (`1×3 2.54 mm`), `J12` (`1×2 2.54 mm`), `J13` (`1×2 2.54 mm`).
- **PCB-Only Structures (13 items):** `TP1`–`TP9` (9 SMD test pads), `H1`–`H4` (4 M3 GND mounting holes).
