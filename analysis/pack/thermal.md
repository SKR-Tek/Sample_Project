# Heat: sources, board temperature, thermal vias and stitching

Method: losses per part per corner from `review_config.json` "thermal" (heat.py: I^2 R, converter efficiency, linear drop, given figures, copper loss from the power runs). Temperatures from a steady-state layered solve on this board's copper (thermal_model.py: every copper layer at 0.30 mm cells with nets kept apart, k_cu 385 W/mK, FR4 k 0.30 W/mK between layers, via barrels 20 um plating, each part's heat on its pads, copper loss along each run's copper), cooled from both faces at an effective film coefficient h (convection + radiation) to ambient 40 C. No enclosure air model, no airflow, no heat through wires, cells or mounting: h is the dominant uncertainty, so every temperature is shown at low h = 5 W/m^2K / nominal h = 7 W/m^2K / high h = 10 W/m^2K.

## Coverage and warnings (read first)

- U5 dissipates 0.68 W at some corner but has no psi_jb / theta_jc in thermal.parts: its junction temperature is not estimated (board temperature only) - take them from its datasheet's thermal table
- U1: heat placed on its thermal pad 41 (thermal.parts.U1.pads overrides)
- U5: heat placed on its thermal pad 9 (thermal.parts.U5.pads overrides)

- Candidate heat sources (by structure: ICs, FETs, inductors, fuses, diodes, beads, resistors <= 1 ohm, parts on power-run ends): 31; with a thermal entry: 31.
- Model: 267 x 200 cells per layer, 213454 nodes, 628 vias / plated holes joining layers, solved in 27.8 s.

## Findings, ranked

- **high**: corner mains_avg_duty at h nominal: board average 59 C, peak 100 C (F.Cu near U5; board limit 85 C). Over their limit: no part
- **high**: corner mains_chg_peak at h nominal: board average 73 C, peak 117 C (F.Cu near U5; board limit 85 C). Over their limit: U1 Tj 128 C > 105 C (Tj max), U4 Tj 140 C > 125 C (Tj max)
- **high**: corner batt_wifi_tx at h nominal: board average 54 C, peak 99 C (F.Cu near U1; board limit 85 C). Over their limit: U1 Tj 110 C > 105 C (Tj max)
- **high**: U1 pad 41 (GND, 0.80 W max): 16.1 K from the pad to In1.Cu (solved, mains_chg_peak, h nominal) with 1 via(s) in / 2 beside within 1.0 mm: more vias beside the pad (within 1.0 mm of its edge) or a larger same-net pour with vias; vias in the pad only filled and capped, or tented, by decision (the router refuses an open via in a pad)
- **high**: U5 pad 9 (GND, 0.68 W max): 15.3 K from the pad to In1.Cu (solved, mains_avg_duty, h nominal) with 0 via(s) in / 1 beside within 1.0 mm: more vias beside the pad (within 1.0 mm of its edge) or a larger same-net pour with vias; vias in the pad only filled and capped, or tented, by decision (the router refuses an open via in a pad)
- **medium**: U1 at mains_avg_duty: 18 K above the board average (0.35 W): heat trapped near the part - see its pours and pads
- **medium**: U5 at mains_avg_duty: 41 K above the board average (0.68 W): heat trapped near the part - see its pours and pads
- **medium**: U1 at mains_chg_peak: 43 K above the board average (0.80 W): heat trapped near the part - see its pours and pads
- **medium**: U4 at mains_chg_peak: 35 K above the board average (0.50 W): heat trapped near the part - see its pours and pads
- **medium**: U5 at mains_chg_peak: 44 K above the board average (0.68 W): heat trapped near the part - see its pours and pads
- **medium**: U1 at batt_wifi_tx: 44 K above the board average (0.80 W): heat trapped near the part - see its pours and pads
- **medium**: pour GND on F.Cu under U5 (34.8 mm^2): 8 K between this pour and the layer below (solved, mains_avg_duty, h nominal)
- **medium**: ground stitching every 3.0 mm would lower U5 by 6 K at mains_chg_peak: heat is trapped on the outer layer there
- **info**: edge stitching: 46 ground vias within 3 mm of the edge, gaps up to 36 mm (an EMC finding, checklist s3; for heat see the pours and the what-if)

## Heat sources per corner

### mains_avg_duty: 5 V external input, 500 mA CC 18650 charging + 10% Wi-Fi TX telemetry duty (nominal mission)

Total known: **1.26 W** (conduction 0.02 W, conversion 1.24 W). By group: conversion 1.24 W, conduction 0.02 W. UNKNOWN: 0.

| Part | What | Kind | Loss (W) | Inputs | Basis |
|---|---|---|---|---|---|
| U5 | TP4056 linear 500 mA Li-ion charger | fixed | 0.680 | given 0.68 W | TP4056.pdf p.12 PD=(VCC-VBAT)*IBAT=(4.96-3.6)*0.5A |
| U1 | ESP32-S3-WROOM-1-N8R8 Wi-Fi module | fixed | 0.350 | given 0.35 W | ESP32-S3-WROOM-1 datasheet avg vs continuous TX burst |
| U4 | TLV75733PDBVR 3.3 V LDO | fixed | 0.160 | given 0.16 W | PD=(VSYS-3.3V)*I_3v3 |
| D1 | SS34 5 V OR Schottky | fixed | 0.050 | given 0.05 W | SS34 Vf*I_load |

- Below the 0.05 W listing threshold: Q3 0.019 W
- Negligible by decision: Q2 (< 1 mW (50 mA * 48 mOhm Rds_on)); Q4 (< 1 mW (80 mA * 48 mOhm Rds_on)); D2 (Reverse-biased in normal operation (< 1 uW)); D3 (Bench USB flashing only (0 mW in field deployment)); D4 (Off-state leakage < 5 uW); D5 (Transient clamp only); D6 (Microamp pull-down load (< 0.3 mW)); D7 (Reverse-biased without USB); D8 (Transient clamp only); D9 (Off-state leakage < 5 uW); FB1 (2 mA * 0.3 Ohm < 2 uW); U2 (< 10 mW (2 mA typ @ 3.3 V)); U3 (< 1 mW (200 uA active @ 3.3 V)); U6 (Leakage < 1 uW); U7 (Leakage < 1 uW); U8 (< 5 mW avg); U9 (Leakage < 1 uW); LED1 (< 1 mW); LED2 (< 3 mW); LED3 (< 3 mW); J1 (Contact R < 15 mOhm (~14 mW)); J2 (Contact R < 20 mOhm (< 6 mW)); J5 (< 5 mW); J7 (< 1 mW); J13 (< 1 mW)

### mains_chg_peak: 5 V external input, 500 mA CC 18650 charging + continuous Wi-Fi TX burst (worst case)

Total known: **2.23 W** (conduction 0.05 W, conversion 2.18 W). By group: conversion 2.18 W, conduction 0.05 W. UNKNOWN: 0.

| Part | What | Kind | Loss (W) | Inputs | Basis |
|---|---|---|---|---|---|
| U1 | ESP32-S3-WROOM-1-N8R8 Wi-Fi module | fixed | 0.800 | given 0.8 W | ESP32-S3-WROOM-1 datasheet avg vs continuous TX burst |
| U5 | TP4056 linear 500 mA Li-ion charger | fixed | 0.680 | given 0.68 W | TP4056.pdf p.12 PD=(VCC-VBAT)*IBAT=(4.96-3.6)*0.5A |
| U4 | TLV75733PDBVR 3.3 V LDO | fixed | 0.500 | given 0.5 W | PD=(VSYS-3.3V)*I_3v3 |
| D1 | SS34 5 V OR Schottky | fixed | 0.200 | given 0.2 W | SS34 Vf*I_load |

- Below the 0.05 W listing threshold: Q3 0.045 W
- Negligible by decision: Q2 (< 1 mW (50 mA * 48 mOhm Rds_on)); Q4 (< 1 mW (80 mA * 48 mOhm Rds_on)); D2 (Reverse-biased in normal operation (< 1 uW)); D3 (Bench USB flashing only (0 mW in field deployment)); D4 (Off-state leakage < 5 uW); D5 (Transient clamp only); D6 (Microamp pull-down load (< 0.3 mW)); D7 (Reverse-biased without USB); D8 (Transient clamp only); D9 (Off-state leakage < 5 uW); FB1 (2 mA * 0.3 Ohm < 2 uW); U2 (< 10 mW (2 mA typ @ 3.3 V)); U3 (< 1 mW (200 uA active @ 3.3 V)); U6 (Leakage < 1 uW); U7 (Leakage < 1 uW); U8 (< 5 mW avg); U9 (Leakage < 1 uW); LED1 (< 1 mW); LED2 (< 3 mW); LED3 (< 3 mW); J1 (Contact R < 15 mOhm (~14 mW)); J2 (Contact R < 20 mOhm (< 6 mW)); J5 (< 5 mW); J7 (< 1 mW); J13 (< 1 mW)

### batt_wifi_tx: 18650 battery backup (3.7 V), Wi-Fi TX burst + buzzer active, charger off

Total known: **0.96 W** (conduction 0.00 W, conversion 0.96 W). By group: conversion 0.96 W. UNKNOWN: 0.

| Part | What | Kind | Loss (W) | Inputs | Basis |
|---|---|---|---|---|---|
| U1 | ESP32-S3-WROOM-1-N8R8 Wi-Fi module | fixed | 0.800 | given 0.8 W | ESP32-S3-WROOM-1 datasheet avg vs continuous TX burst |
| U4 | TLV75733PDBVR 3.3 V LDO | fixed | 0.150 | given 0.15 W | PD=(VSYS-3.3V)*I_3v3 |

- Below the 0.05 W listing threshold: Q1 0.010 W
- Negligible by decision: Q2 (< 1 mW (50 mA * 48 mOhm Rds_on)); Q4 (< 1 mW (80 mA * 48 mOhm Rds_on)); D2 (Reverse-biased in normal operation (< 1 uW)); D3 (Bench USB flashing only (0 mW in field deployment)); D4 (Off-state leakage < 5 uW); D5 (Transient clamp only); D6 (Microamp pull-down load (< 0.3 mW)); D7 (Reverse-biased without USB); D8 (Transient clamp only); D9 (Off-state leakage < 5 uW); FB1 (2 mA * 0.3 Ohm < 2 uW); U2 (< 10 mW (2 mA typ @ 3.3 V)); U3 (< 1 mW (200 uA active @ 3.3 V)); U6 (Leakage < 1 uW); U7 (Leakage < 1 uW); U8 (< 5 mW avg); U9 (Leakage < 1 uW); LED1 (< 1 mW); LED2 (< 3 mW); LED3 (< 3 mW); J1 (Contact R < 15 mOhm (~14 mW)); J2 (Contact R < 20 mOhm (< 6 mW)); J5 (< 5 mW); J7 (< 1 mW); J13 (< 1 mW)

### idle_monitor: Normal 5 V float, ESP32 light sleep + PT100 polling

Total known: **0.22 W** (conduction 0.00 W, conversion 0.22 W). By group: conversion 0.22 W, conduction 0.00 W. UNKNOWN: 0.

| Part | What | Kind | Loss (W) | Inputs | Basis |
|---|---|---|---|---|---|
| U1 | ESP32-S3-WROOM-1-N8R8 Wi-Fi module | fixed | 0.120 | given 0.12 W | ESP32-S3-WROOM-1 datasheet avg vs continuous TX burst |
| U4 | TLV75733PDBVR 3.3 V LDO | fixed | 0.070 | given 0.07 W | PD=(VSYS-3.3V)*I_3v3 |

- Below the 0.05 W listing threshold: D1 0.020 W, U5 0.010 W, Q3 0.000 W
- Negligible by decision: Q2 (< 1 mW (50 mA * 48 mOhm Rds_on)); Q4 (< 1 mW (80 mA * 48 mOhm Rds_on)); D2 (Reverse-biased in normal operation (< 1 uW)); D3 (Bench USB flashing only (0 mW in field deployment)); D4 (Off-state leakage < 5 uW); D5 (Transient clamp only); D6 (Microamp pull-down load (< 0.3 mW)); D7 (Reverse-biased without USB); D8 (Transient clamp only); D9 (Off-state leakage < 5 uW); FB1 (2 mA * 0.3 Ohm < 2 uW); U2 (< 10 mW (2 mA typ @ 3.3 V)); U3 (< 1 mW (200 uA active @ 3.3 V)); U6 (Leakage < 1 uW); U7 (Leakage < 1 uW); U8 (< 5 mW avg); U9 (Leakage < 1 uW); LED1 (< 1 mW); LED2 (< 3 mW); LED3 (< 3 mW); J1 (Contact R < 15 mOhm (~14 mW)); J2 (Contact R < 20 mOhm (< 6 mW)); J5 (< 5 mW); J7 (< 1 mW); J13 (< 1 mW)

### Per part, every corner (W)

| Part | mains_avg_duty | mains_chg_peak | batt_wifi_tx | idle_monitor |
|---|---|---|---|---|
| U1 | 0.350 | 0.800 | 0.800 | 0.120 |
| U5 | 0.680 | 0.680 | 0.000 | 0.010 |
| U4 | 0.160 | 0.500 | 0.150 | 0.070 |
| D1 | 0.050 | 0.200 | 0.000 | 0.020 |
| Q3 | 0.019 | 0.045 | 0.000 | 0.000 |
| Q1 | 0.000 | 0.000 | 0.010 | 0.000 |

## Board temperature

Board average = P / (A x (h_top + h_bottom)) with A = 4797 mm^2 (one face): where every watt must go. The solver's mean face rise must equal it (energy balance); the peak above it is what spreading does not remove. A peak close to the average means the board is nearly isothermal (more copper or vias will not help much: only area, airflow or less loss will); a peak far above it means heat is trapped near its source. Board limit: 85 C. Time constant of the bare board (FR4 + copper, parts add to it): 327 s at h low, 233 s at h nominal, 163 s at h high - a corner that lasts much less than that does not reach these temperatures, one that lasts longer does.

| Corner | h (W/m^2K) | Heat placed (W) | Board average rise (P/2Ah) | Solver mean rise | Peak rise | Peak at | Peak T (C) |
|---|---|---|---|---|---|---|---|
| mains_avg_duty | low 5 | 1.26 | 26.3 K | 26.2 K | 68.8 K | F.Cu (113.0, 128.1) near U5 | 108.8 |
| mains_avg_duty | nominal 7 | 1.26 | 18.8 K | 18.7 K | 60.1 K | F.Cu (113.0, 128.1) near U5 | 100.1 |
| mains_avg_duty | high 10 | 1.26 | 13.1 K | 13.1 K | 53.0 K | F.Cu (113.0, 128.1) near U5 | 93.0 |
| mains_chg_peak | low 5 | 2.23 | 46.4 K | 46.3 K | 92.3 K | F.Cu (113.0, 128.1) near U5 | 132.3 |
| mains_chg_peak | nominal 7 | 2.23 | 33.1 K | 33.1 K | 77.4 K | F.Cu (113.0, 128.1) near U5 | 117.4 |
| mains_chg_peak | high 10 | 2.23 | 23.2 K | 23.2 K | 65.6 K | F.Cu (137.3, 108.2) near U1 | 105.6 |
| batt_wifi_tx | low 5 | 0.96 | 20.0 K | 20.0 K | 65.0 K | F.Cu (137.3, 108.2) near U1 | 105.0 |
| batt_wifi_tx | nominal 7 | 0.96 | 14.3 K | 14.3 K | 58.6 K | F.Cu (137.3, 108.2) near U1 | 98.6 |
| batt_wifi_tx | high 10 | 0.96 | 10.0 K | 10.0 K | 53.4 K | F.Cu (137.3, 108.2) near U1 | 93.4 |
| idle_monitor | low 5 | 0.22 | 4.6 K | 4.6 K | 11.4 K | F.Cu (137.3, 108.2) near U1 | 51.4 |
| idle_monitor | nominal 7 | 0.22 | 3.3 K | 3.3 K | 9.9 K | F.Cu (137.3, 108.2) near U1 | 49.9 |
| idle_monitor | high 10 | 0.22 | 2.3 K | 2.3 K | 8.8 K | F.Cu (137.3, 108.2) near U1 | 48.8 |

## Parts: board temperature at the pads and junction estimate

T board = ambient + the mean rise over the part's pads. Tj = T board + P x psi_JB (datasheet), or pad + P x theta_JC where the case is the soldered pad; otherwise only the board temperature is known (say so, do not guess a junction).

| Part | Corner | Loss (W) | T board / Tj at h low | T board / Tj at h nominal | T board / Tj at h high | Junction method | Limit |
|---|---|---|---|---|---|---|---|
| U1 ESP32-S3-WROOM-1-N8R8 | mains_avg_duty | 0.350 | 85 / 90 | 77 / 82 | 71 / 76 | board + P x psi_JB 15.0 C/W | Tj max 105 C: ok |
| U1 ESP32-S3-WROOM-1-N8R8 | mains_chg_peak | 0.800 | 130 / 142 | 116 / 128 | 105 / 117 | board + P x psi_JB 15.0 C/W | Tj max 105 C: **OVER at nominal h** |
| U1 ESP32-S3-WROOM-1-N8R8 | batt_wifi_tx | 0.800 | 105 / 117 | 98 / 110 | 93 / 105 | board + P x psi_JB 15.0 C/W | Tj max 105 C: **OVER at nominal h** |
| U1 ESP32-S3-WROOM-1-N8R8 | idle_monitor | 0.120 | 51 / 53 | 50 / 52 | 49 / 51 | board + P x psi_JB 15.0 C/W | Tj max 105 C: ok |
| U5 TP4056-42-ESOP8 | mains_avg_duty | 0.680 | 108 / - | 100 / - | 93 / - | no psi_JB / theta_JC given: board temperature only | Tj max 145 C: ok |
| U5 TP4056-42-ESOP8 | mains_chg_peak | 0.680 | 132 / - | 117 / - | 105 / - | no psi_JB / theta_JC given: board temperature only | Tj max 145 C: ok |
| U4 TLV75733PDBVR | mains_avg_duty | 0.160 | 82 / 92 | 73 / 84 | 67 / 77 | board + P x psi_JB 63.8 C/W | Tj max 125 C: ok |
| U4 TLV75733PDBVR | mains_chg_peak | 0.500 | 123 / 155 | 108 / 140 | 97 / 129 | board + P x psi_JB 63.8 C/W | Tj max 125 C: **OVER at nominal h** |
| U4 TLV75733PDBVR | batt_wifi_tx | 0.150 | 69 / 78 | 63 / 72 | 58 / 68 | board + P x psi_JB 63.8 C/W | Tj max 125 C: ok |
| U4 TLV75733PDBVR | idle_monitor | 0.070 | 49 / 53 | 48 / 52 | 46 / 51 | board + P x psi_JB 63.8 C/W | Tj max 125 C: ok |
| D1 SS34 | mains_avg_duty | 0.050 | 78 / - | 70 / - | 63 / - | no psi_JB / theta_JC given: board temperature only | - |
| D1 SS34 | mains_chg_peak | 0.200 | 113 / - | 98 / - | 86 / - | no psi_JB / theta_JC given: board temperature only | - |

## Exposed pads and thermal vias

Every pad of 1 mm^2 or more that is at least twice its footprint's median pad (exposed pads, FET drain tabs). Vias count when they are in the pad or beside it within 1.0 mm of its edge (thermal.via_beside_mm): the router refuses open vias in pads, so vias beside the pad are the default and via-in-pad (filled and capped, or tented) is a decision. The finding is judged on the solved temperature step from the pad to the next layer at the part's worst corner; the via count from the datasheet pattern or a rule of thumb is shown for reference. Via conductance is the barrel (k_cu x pi x drill x plating / span) to the nearest layer where the via lands on its own net; dT vias is the drop if all of the part's worst-corner loss went through them (an upper bound).

| Part | Pad | Net | Area mm^2 | In pad / beside | Reference count | R vias (K/W) | Solved step to next layer | dT vias at max loss | Part max W | Finding |
|---|---|---|---|---|---|---|---|---|---|---|
| U1 ESP32-S3-WROOM-1-N8R8 | 41 | GND | 15.2 | 1 / 2 | 1 | 3.0 | 16.1 K | 2.4 K | 0.80 | **high**: 16.1 K from the pad to In1.Cu (solved, mains_chg_peak, h nominal) with 1 via(s) in / 2 beside within 1.0 mm: more vias beside the pad (within 1.0 mm of its edge) or a larger same-net pour with vias; vias in the pad only filled and capped, or tented, by decision (the router refuses an open via in a pad) |
| U5 TP4056-42-ESOP8 | 9 | GND | 8.0 | 0 / 1 | 1 | 32.5 | 15.3 K | 22.1 K | 0.68 | **high**: 15.3 K from the pad to In1.Cu (solved, mains_avg_duty, h nominal) with 0 via(s) in / 1 beside within 1.0 mm: more vias beside the pad (within 1.0 mm of its edge) or a larger same-net pour with vias; vias in the pad only filled and capped, or tented, by decision (the router refuses an open via in a pad) |
| U2 MAX31865ATP+T | 21 | GND | 9.6 | 0 / 2 | 1 | 16.2 | - | - | 0.00 | ok |

## Pours under hot parts (stitching for heat)

For every part at or above 0.25 W at some corner, each pour (zone fill) its pads sit on: the same-net vias on the pour that join it to another layer (plated pad holes of the net counted with them and named; tracks leaving the pour are not part of it), the FR4 under it, and from the solve at the part's worst corner (h nominal) the temperature step from the pour to the layer below and the heat that crosses it (through vias / in total). A pour that only FR4 drains, with a step of many kelvin, is where stitching vias - to a plane of the same net - lower the part's temperature.

| Part | Net | Layer | Corner | Pour mm^2 | Vias | G vias / G FR4 (W/K) | Step to layer below (K) | Heat down: vias / total (W) | Under it (next layer) | Finding |
|---|---|---|---|---|---|---|---|---|---|---|
| U5 | GND | F.Cu | mains_avg_duty | 34.8 | 4 | 0.092 / 0.050 | 7.9 | 0.19 / 0.57 | GND 100% | **medium**: 8 K between this pour and the layer below (solved, mains_avg_duty, h nominal) |

## Ground stitching

- Ground vias: 328 (6.84 per cm^2 of board). Per 10 mm square (rows top to bottom, -1 = outside the board): 4 10 7 4 6 2 12 6 0 / 7 5 6 3 4 8 4 6 0 / 12 9 4 7 4 12 6 10 0 / 8 10 7 6 4 6 16 7 0 / 9 6 5 8 6 8 16 7 0 / 5 5 6 4 3 4 9 5 0 / 0 0 0 0 0 0 0 0 -1
- Edge: 46 ground vias or plated ground holes within 3 mm of the edge on a 277 mm perimeter; gaps over 10 mm: 36 mm ([162.0, 160.0] to [126.0, 160.0]), 21 mm ([126.2, 100.0] to [147.6, 100.0]), 17 mm ([180.0, 152.0] to [170.0, 160.0]), 17 mm ([110.0, 160.0] to [100.0, 152.0]), 17 mm ([100.0, 108.0] to [110.0, 100.0]), 14 mm ([173.0, 100.0] to [180.0, 108.0]), 13 mm ([147.6, 100.0] to [161.0, 100.0])
- Weakly stitched ground pieces (fewer than 2 vias): 9.
  - F.Cu 9.4 mm^2 at [111.5, 131.1, 117.5, 134.0], 1 via(s); parts on it: C18 0.00 W, TP4 0.00 W
  - In2.Cu 8.0 mm^2 at [129.7, 145.8, 141.5, 146.8], 1 via(s); parts on it: none
  - B.Cu 20.2 mm^2 at [139.9, 126.8, 144.8, 136.6], 1 via(s); parts on it: none
  - B.Cu 7.1 mm^2 at [138.3, 119.3, 142.2, 123.4], 1 via(s); parts on it: none
  - B.Cu 6.8 mm^2 at [137.9, 116.6, 140.3, 120.7], 1 via(s); parts on it: none
  - B.Cu 4.5 mm^2 at [148.8, 106.0, 152.8, 110.0], 1 via(s); parts on it: none
  - B.Cu 4.2 mm^2 at [137.7, 126.5, 140.0, 131.3], 1 via(s); parts on it: none
  - B.Cu 2.8 mm^2 at [131.4, 139.8, 132.0, 145.3], 1 via(s); parts on it: none
  - B.Cu 2.5 mm^2 at [149.0, 140.6, 151.2, 142.8], 1 via(s); parts on it: none

## What-if: ground stitching vias every 3.0 mm

4 virtual 0.3 mm ground vias where the outer ground pour leaves room (0.45 mm from other copper), solved at h nominal:

| Corner | Peak rise before / after (K) | Hot parts: board rise before / after (K) |
|---|---|---|
| mains_avg_duty | 60.1 / 54.3 | U1 36.8 / 36.7, U4 33.4 / 33.4, U5 59.6 / 53.8 |
| mains_chg_peak | 77.4 / 76.6 | U1 76.2 / 76.2, U4 68.4 / 68.4, U5 76.9 / 71.1 |
| batt_wifi_tx | 58.6 / 58.6 | U1 58.3 / 58.2, U4 22.8 / 22.8, U5 13.9 / 13.9 |
| idle_monitor | 9.9 / 9.9 | U1 9.9 / 9.9, U4 7.5 / 7.5, U5 4.3 / 4.2 |

A small change means the stitching is not what limits the temperature here (area, h and the loss are); a large one means heat is trapped on the outer layer and vias are a cheap fix.

## Limits

- See `analysis-limits.md` (heat). Steady state only; no enclosure air or wall model, no airflow, no heat through wires, cells, connectors or mounting screws; parts' bodies and their own convection are not modelled (heat enters the board at the pads); copper resistance is not iterated with temperature; h is uniform over each face.
