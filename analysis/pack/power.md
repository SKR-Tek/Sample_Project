# Power distribution and planes

Method: resistive-grid DC solve per net over the saved copper (zone fills, tracks, pads) on every layer, joined by via barrels (20 um plating) and plated pads. Copper at 20 C (+0.39 %/C). The source pad is 0 V; each sink draws its current; "drop" is the mean voltage over the sink pad. Hotspots: current per mm of copper width above 75 % of a rough IPC-2221 isolated-trace limit (outer 3.2 A/mm, inner 1.6 A/mm), pessimistic for planes. Component drops (fuses, FETs, shunts, connectors) are not included. Heat (these copper losses plus every part's) and temperatures: thermal.md.

## Coverage and warnings (read first)

- In1.Cu ground piece at [100.3, 100.3, 179.7, 159.7]: 87 slots, only the 25 longest are listed
- In2.Cu ground piece at [100.3, 100.3, 179.7, 159.7]: 53 slots, only the 25 longest are listed
- B.Cu ground piece at [100.3, 100.3, 179.7, 159.7]: 38 slots, only the 25 longest are listed

## Runs: inner_17.5um

| Run | What | Copper loss (W) | Worst drop (mV) | R_eff (mOhm) | Busiest via (A) | Hotspots over limit |
|---|---|---|---|---|---|---|
| v5_in_rail | Q3 reverse-polarity FET drain to D1 OR-diode and U5 TP4056 charger (0.95 A total) | 0.00 | 2.9 | 1.8 | 0.51 @ 115.0,111.9 | - |
| vsys_from_5v | D1 SS34 cathode to TLV75733 LDO U4 and J7/J13 alarm outputs (0.58 A total) | 0.00 | 8.0 | 7.4 | 0.43 @ 119.5,114.2 | - |
| vbat_charge | U5 TP4056 BAT pin to J2 18650 connector (0.50 A charging) | 0.01 | 10.9 | 21.6 | 0.37 @ 104.5,132.0 | - |
| vbat_backup | J2 18650 battery to Q1 load-share FET drain (0.55 A backup discharge) | 0.01 | 28.1 | 48.3 | 0.55 @ 121.7,118.5 | - |
| p3v3_rail | U4 TLV75733 output to ESP32-S3 U1, W25Q128 U8, DS3231SN U3, FB1/MAX31865 U2, and headers (0.43 A) | 0.00 | 3.2 | 5.6 | 0.35 @ 129.8,102.8 | - |
| gnd_return | Solid In1.Cu/B.Cu ground return from active loads and low-side FETs to J1 terminal | 0.00 | -0.1 | 0.5 | 0.10 @ 138.5,109.2 | - |

- v5_in_rail per sink (mV): D1.2 1, U5.4 3
- vsys_from_5v per sink (mV): U4.1 4, J7.1 8, J13.1 8
- p3v3_rail per sink (mV): U1.2 3, U8.8 1, U3.2 1, U2.19 1, FB1.2 1, J5.2 3
- gnd_return per sink (mV): U1.41 -0, U4.2 -0, U5.9 -0, Q2.2 -0, Q4.2 -0, U2.21 -19471526

## Ground planes

- F.Cu: 56 mm^2 (1.2 % of board), 3 pieces. Largest piece: 0 slots. Longest: none
- In1.Cu: 4286 mm^2 (89.3 % of board), 1 pieces. Largest piece: 87 slots. Longest: 4.8x2.2 mm slot at [126.1, 155.1, 130.9, 157.3]: 3 vias (Net-(D5-A), /DOOR_REED_EXT); TH pads of J9; 4.3x2.4 mm slot at [141.7, 120.1, 144.2, 124.5]: 6 vias (+3V3, /I2C_SDA); 4.2x2.2 mm slot at [145.3, 106.7, 147.9, 110.9]: 5 vias (/CHG_STDBY, /SPI_MOSI); 4.0x2.9 mm slot at [172.7, 119.0, 175.7, 123.1]: 1 vias (/RTD_DRDY); TH pads of J4; 3.9x2.8 mm slot at [139.1, 127.9, 141.9, 132.1]: 6 vias (+3V3, /I2C_SDA)
- In2.Cu: 2991 mm^2 (62.4 % of board), 73 pieces. Largest piece: 53 slots; other-net pours inside it (deliberate shapes, not cuts): +3V3 704 mm^2 at [124.2, 101.8, 150.2, 146.0], /VSYS 373 mm^2 at [116.4, 113.4, 167.8, 157.6], /V_5V_IN 245 mm^2 at [108.4, 108.5, 122.2, 132.5]. Longest: track corridors 15 mm long, 0.21 mm mean width, 3 mm^2, spanning [127.8, 145.8, 142.1, 146.8]: 4 vias (+3V3, /BUZZER_PWM); 3.8x2.4 mm slot at [121.3, 151.1, 125.0, 153.8]: 1 vias (Net-(J3-CC1)); TH pads of J3; 3.3x1.9 mm slot at [153.1, 140.0, 155.1, 143.4]: 1 vias (/HOOTER_PWM); TH pads of BT1; 3.0x2.1 mm slot at [149.4, 149.4, 151.6, 152.4]: 1 vias (Net-(D8-A)); TH pads of J6; 3.0x3.0 mm slot at [104.1, 117.2, 107.1, 120.2]: small
- B.Cu: 3683 mm^2 (76.8 % of board), 15 pieces. Largest piece: 38 slots. Longest: track corridors 38 mm long, 1.05 mm mean width, 40 mm^2, spanning [113.8, 107.6, 122.2, 134.4]: tracks /V_5V_IN, /VBAT, /VBAT_ADC; 7 vias (/V_5V_IN, /VBAT); track corridors 35 mm long, 1.02 mm mean width, 36 mm^2, spanning [110.0, 120.0, 121.2, 142.2]: tracks +3V3, /USB_VBUS, /VBAT, /LED_NET; 9 vias (+3V3, /USB_VBUS); 12.8x3.6 mm slot at [172.8, 110.2, 176.4, 123.0]: tracks /RTD_DRDY; 2 vias (/RTD_DRDY); TH pads of J4; 9.9x1.0 mm slot at [156.8, 129.6, 164.2, 136.8]: tracks /TAMPER_SW; 2 vias (/TAMPER_SW); 6.4x1.0 mm slot at [115.8, 115.6, 122.2, 117.0]: tracks Net-(D6-K); 2 vias (Net-(D6-K))

- Weakly stitched ground pieces (<2 vias): 9. F.Cu 9 mm^2 at [111.5, 131.1, 117.5, 134.0]; In2.Cu 8 mm^2 at [129.7, 145.8, 141.5, 146.8]; B.Cu 20 mm^2 at [139.9, 126.8, 144.8, 136.6]; B.Cu 7 mm^2 at [138.3, 119.3, 142.2, 123.4]; B.Cu 7 mm^2 at [137.9, 116.6, 140.3, 120.7]; B.Cu 4 mm^2 at [148.8, 106.0, 152.8, 110.0]; B.Cu 4 mm^2 at [137.7, 126.5, 140.0, 131.3]; B.Cu 3 mm^2 at [131.4, 139.8, 132.0, 145.3]
- Edge stitching: 46 ground vias within 3 mm of the edge; gaps over 10 mm: 36 mm from [162.0, 160.0], 21 mm from [126.2, 100.0], 17 mm from [180.0, 152.0], 17 mm from [110.0, 160.0], 17 mm from [100.0, 108.0], 14 mm from [173.0, 100.0], 13 mm from [147.6, 100.0]
