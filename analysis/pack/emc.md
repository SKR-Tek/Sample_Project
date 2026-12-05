# EMC and signal integrity (geometry heuristics)

Notes: Hammerstad microstrip over the nearest copper layer (zero thickness); inner layers treated the same way, so stripline Z0 is overstated; coupling k = 1/(1+(D/h)^2), D centre spacing, h height over the reference; saturated backward crosstalk ~ k/4

## Coverage and warnings (read first)

- diff pair /USB_D_P//USB_D_N on F.Cu: same-layer copper 0.23 mm from the pair at [128.55, 129.26] (median 0.83 mm; it stops mattering beyond about 0.63 mm = max(2 w, 3 h)): the line is partly coplanar and its impedance is LOWER than the edge-coupled 110 ohm (grounded-coplanar estimate at that gap: Z0 63 ohm vs microstrip 65). Keep the pour back along the run (a keepout or a clearance rule) or design it as coplanar, and confirm with the fab's impedance calculator for this stackup
- diff pair /USB_D_P//USB_D_N on F.Cu: Zdiff about 110 ohm vs target 90 (estimate: verify with the fab's calculator)
- same-net isolation NOT CHECKED: no "islands" in review_config.json. A single-point or quiet ground merged into the main pour is same-net copper, invisible to DRC and to the hot-loop table; declare each island (net, layer, its pads, allowed joins) from the datasheet layout rules

## What was classified

- Routed nets per class: analog 8, i2c 2, power 7, slow 26, slow_ext 13, spi 3 (fast), usb 4 (fast)
- Fell through to "slow" (no reference, crosstalk or edge checks), longest first: /RTD_DRDY 109 mm, /LED_ALARM 76 mm, /HOOTER_PWM 71 mm, /MUTE_BTN 65 mm, /BUZZER_PWM 65 mm, /RTC_INT 64 mm, /VBAT_ADC 56 mm, /CHG_STAT 56 mm, /LED_NET 55 mm, /CHG_STDBY 53 mm, /DOOR_REED 46 mm, /MAINS_SENSE 40 mm, /RTD_CS 35 mm, /FLASH_CS 34 mm, /ESP_EN 31 mm
- Switch nodes derived from the netlist: none
- Switching ICs: none

## Fast nets off their reference plane, by severity

- Counts: high 2, medium 1, low 5

### High: Over nothing (void): a slot under the signal, fix first

| Net | Class | Layer | Ref | Length mm | Off ground (what, mm) | Spans |
|---|---|---|---|---|---|---|
| /SPI_MISO | spi | B.Cu | In2.Cu | 50.1 | void 0.7, GND_edge 0.7, +3V3 22.6, /VSYS 3.6 | 0.2 mm over void at [134.9, 146.04], coplanar ground 100 %; 0.2 mm over void at [134.9, 146.85], coplanar ground 100 %; 0.2 mm over void at [137.79, 121.87] |
| /SPI_MOSI | spi | B.Cu | In2.Cu | 46.0 | void 0.4, GND_edge 0.7, +3V3 21.9, /VSYS 3.6 | 0.2 mm over void at [137.4, 146.86]; 18.2 mm over +3V3 at [137.4, 127.8] (nearest +3V3-GND cap C11 8.0 mm), coplanar ground 27 %; 3.8 mm over +3V3 at [137.4, 123.04] (nearest +3V3-GND cap C13 6.3 mm), coplanar ground 3 % |

### Medium: Over another net's plane: the return goes through that plane's decoupling - check a cap sits near each end

| Net | Class | Layer | Ref | Length mm | Off ground (what, mm) | Spans |
|---|---|---|---|---|---|---|
| /SPI_CLK | spi | B.Cu | In2.Cu | 8.7 | +3V3 2.5, GND_edge 0.5 | 2.4 mm over +3V3 at [148.3, 123.7] (nearest +3V3-GND cap C13 17.1 mm); 0.5 mm over GND_edge at [151.5, 138.7] |

### Low: Ground edge only, or another net's plane with ground pour on both sides on the same layer

| Net | Class | Layer | Ref | Length mm | Off ground (what, mm) | Spans |
|---|---|---|---|---|---|---|
| /SPI_MISO | spi | F.Cu | In1.Cu | 41.7 | GND_edge 6.4, void 0.2 | 0.9 mm over GND_edge at [144.67, 128.3]; 0.9 mm over GND_edge at [137.0, 127.9]; 0.9 mm over GND_edge at [138.1, 127.9] |
| /SPI_CLK | spi | F.Cu | In1.Cu | 91.4 | void 0.1, GND_edge 5.9 | 0.8 mm over GND_edge at [143.79, 125.14]; 0.8 mm over GND_edge at [139.15, 123.93]; 0.7 mm over GND_edge at [150.55, 121.4] |
| /USB_D_N | usb | F.Cu | In1.Cu | 29.7 | GND_edge 3.9 | 0.9 mm over GND_edge at [128.55, 129.66]; 0.8 mm over GND_edge at [128.55, 127.06]; 0.8 mm over GND_edge at [128.55, 123.45] |
| /USB_D_P | usb | F.Cu | In1.Cu | 30.6 | GND_edge 2.9 | 0.7 mm over GND_edge at [129.05, 142.79]; 0.7 mm over GND_edge at [129.05, 140.38]; 0.5 mm over GND_edge at [129.05, 135.16] |
| /SPI_MOSI | spi | F.Cu | In1.Cu | 35.6 | GND_edge 1.8, void 0.1 | 0.5 mm over GND_edge at [144.42, 111.1]; 0.5 mm over GND_edge at [141.45, 113.95]; 0.5 mm over GND_edge at [145.93, 110.07] |

## Crosstalk (top 30 by coupled length x k)


| Net | Other | Layers | Kind | Coupled mm | Centre mm | k | NEXT est % | At |
|---|---|---|---|---|---|---|---|---|
| /USB_D_P | /USB_D_N | F.Cu/F.Cu | edge | 25.0 | 0.500 | 0.15 | 3.8 | [129.05, 145.2] |
| /SPI_CLK | /RTD2_CS | F.Cu/F.Cu | edge | 15.7 | 0.450 | 0.18 | 4.5 | [150.9, 129.1] |
| /SPI_MOSI | /SPI_CLK | F.Cu/F.Cu | edge | 11.7 | 0.400 | 0.22 | 5.4 | [153.1, 105.5] |
| /SPI_CLK | /MUTE_BTN | F.Cu/F.Cu | edge | 10.9 | 0.400 | 0.22 | 5.4 | [150.9, 129.1] |
| /SPI_CLK | /TAMPER_SW | F.Cu/F.Cu | edge | 9.4 | 0.400 | 0.22 | 5.4 | [150.9, 129.1] |
| /SPI_MOSI | /UART1_TX | F.Cu/F.Cu | edge | 6.2 | 0.400 | 0.22 | 5.4 | [153.1, 105.5] |
| /SPI_MISO | /I2C_SDA | B.Cu/B.Cu | edge | 11.1 | 0.665 | 0.09 | 2.3 | [135.7, 129.1] |
| /SPI_CLK | /TAMPER_SW | B.Cu/B.Cu | edge | 8.4 | 0.600 | 0.11 | 2.7 | [151.5, 137.5] |
| /SPI_MISO | /HOOTER_PWM | B.Cu/B.Cu | edge | 3.8 | 0.400 | 0.22 | 5.4 | [152.3, 123.5] |
| /SPI_MOSI | /UART1_RX | F.Cu/F.Cu | edge | 6.2 | 0.590 | 0.11 | 2.8 | [153.1, 105.5] |
| /SPI_CLK | Net-(D5-A) | F.Cu/F.Cu | edge | 6.0 | 0.600 | 0.11 | 2.7 | [141.1, 157.7] |
| Net-(U6-IO1) | Net-(U6-IO2) | F.Cu/F.Cu | edge | 4.0 | 0.500 | 0.15 | 3.8 | [119.25, 149.5] |
| /SPI_MISO | /LED_NET | B.Cu/B.Cu | edge | 7.7 | 0.753 | 0.07 | 1.8 | [135.7, 129.1] |
| /SPI_MOSI | /UART1_TX | B.Cu/B.Cu | edge | 5.7 | 0.671 | 0.09 | 2.2 | [147.3, 109.7] |
| /SPI_MOSI | /UART1_RX | B.Cu/B.Cu | edge | 5.2 | 0.707 | 0.08 | 2.0 | [148.5, 109.7] |
| /SPI_MOSI | /RTD_CS | F.Cu/F.Cu | edge | 4.1 | 0.707 | 0.08 | 2.0 | [138.1, 117.3] |
| /SPI_MOSI | /LED_ALARM | B.Cu/B.Cu | edge | 2.2 | 0.500 | 0.15 | 3.8 | [137.4, 123.05] |
| /SPI_MISO | /DOOR_REED_EXT | B.Cu/B.Cu | edge | 4.2 | 0.721 | 0.08 | 2.0 | [133.1, 137.9] |
| /SPI_MOSI | /CHG_STDBY | F.Cu/F.Cu | edge | 9.9 | 1.273 | 0.03 | 0.7 | [138.1, 117.3] |
| /SPI_MOSI | /HOOTER_PWM | B.Cu/B.Cu | edge | 3.0 | 0.700 | 0.08 | 2.1 | [137.4, 127.3] |
| /SPI_CLK | /MUTE_BTN | B.Cu/B.Cu | edge | 2.2 | 0.600 | 0.11 | 2.7 | [151.5, 137.5] |
| /SPI_CLK | /RTD_AVDD | F.Cu/F.Cu | edge | 2.2 | 0.650 | 0.10 | 2.4 | [150.55, 121.8] |
| /SPI_MOSI | /RTC_INT | B.Cu/B.Cu | edge | 2.0 | 0.700 | 0.08 | 2.1 | [137.4, 127.3] |
| /SPI_MOSI | /CHG_STAT | F.Cu/F.Cu | edge | 7.9 | 1.980 | 0.01 | 0.3 | [138.1, 117.3] |
| /SPI_MOSI | /UART0_RX | B.Cu/B.Cu | edge | 3.3 | 1.556 | 0.02 | 0.4 | [148.5, 109.7] |
| /SPI_MOSI | /RTD_CS | B.Cu/B.Cu | edge | 5.1 | 2.828 | 0.01 | 0.1 | [148.5, 109.7] |
| /SPI_MISO | /LED_ALARM | B.Cu/B.Cu | edge | 3.5 | 3.065 | 0.01 | 0.1 | [140.63, 119.03] |
| /SPI_MISO | /CHG_STDBY | B.Cu/B.Cu | edge | 3.1 | 3.864 | 0.00 | 0.1 | [140.63, 119.03] |

## Fast-net layer changes that switch reference, farthest from a ground via first

- /SPI_MISO (spi) at [135.8, 123.86], layers ['F.Cu', 'B.Cu'], nearest ground via 2.54 mm
- /SPI_CLK (spi) at [151.5, 137.5], layers ['F.Cu', 'B.Cu'], nearest ground via 2.24 mm
- /SPI_MOSI (spi) at [147.3, 109.7], layers ['F.Cu', 'B.Cu'], nearest ground via 1.77 mm
- /SPI_MOSI (spi) at [152.9, 105.3], layers ['F.Cu', 'B.Cu'], nearest ground via 1.59 mm
- /SPI_MISO (spi) at [135.7, 127.7], layers ['F.Cu', 'B.Cu'], nearest ground via 1.30 mm
- /SPI_CLK (spi) at [147.6, 123.8], layers ['F.Cu', 'B.Cu'], nearest ground via 0.82 mm
- /SPI_MISO (spi) at [152.1, 111.5], layers ['F.Cu', 'B.Cu'], nearest ground via 0.82 mm
- /SPI_CLK (spi) at [148.5, 126.5], layers ['F.Cu', 'B.Cu'], nearest ground via 0.75 mm
- /SPI_MOSI (spi) at [137.9, 120.7], layers ['F.Cu', 'B.Cu'], nearest ground via 0.70 mm
- /SPI_MOSI (spi) at [137.4, 127.3], layers ['F.Cu', 'B.Cu'], nearest ground via 0.70 mm
- /SPI_MOSI (spi) at [138.09, 122.35], layers ['F.Cu', 'B.Cu'], nearest ground via 0.70 mm
- /SPI_MOSI (spi) at [137.9, 117.3], layers ['F.Cu', 'B.Cu'], nearest ground via 0.70 mm
- /SPI_CLK (spi) at [151.5, 142.5], layers ['F.Cu', 'B.Cu'], nearest ground via 0.70 mm
- /SPI_MISO (spi) at [152.3, 123.5], layers ['F.Cu', 'B.Cu'], nearest ground via 0.70 mm
- /SPI_MISO (spi) at [134.9, 153.1], layers ['F.Cu', 'B.Cu'], nearest ground via 0.70 mm
- /SPI_MISO (spi) at [140.63, 117.0], layers ['F.Cu', 'B.Cu'], nearest ground via 0.70 mm

## Fast nets within 1 mm of the board edge

- none

## Switching nodes (copper mm^2 per layer)

- **none found**: no net is classed "switch" and no switch node was derived from the netlist (see coverage)

## Hot loops: one row per loop

Source "derived" = taken from the netlist because no configured loop checked that IC: confirm it is a real hot loop in the datasheet layout section. The nearest capacitor is not necessarily the one the datasheet asks for at that pin: compare the value with its typical application.

Electrical columns: a 1 A DC solve from the IC pins to the nearest capacitor (ground return / supply side): path resistance, share of the current that leaves the component layer through vias, share in the busiest via. A short loop whose return dives through one via is not a short loop. Neither column can see a same-net merge (a single-point or quiet ground joined to the main pour is legal copper): that is the "Same-net isolation" table below.

| IC | Loop | Source | Status | Nearest cap (value, pin-cap mm, area mm^2) | Smallest cap (value, mm) | Gnd return (mOhm, via %, top via %) | Supply side (mOhm, via %, top via %) | Flags |
|---|---|---|---|---|---|---|---|---|
| - | none configured or derived | | | | | | | |

### Every capacitor in each loop (IC pin -> cap -> IC ground)

| IC | Loop | Cap | Value | Pin-cap mm | Gnd-cap mm | Loop area mm^2 |
|---|---|---|---|---|---|---|

## Same-net isolation: declared islands (filled copper)

Each island declared in review_config.json "islands" (a single-point or quiet ground, a local pour) on the filled copper: one piece, no other pad of its net in it, and no more joins to other layers than allowed. DRC and the hot-loop table cannot see a same-net merge; without declarations this check did not run.

- **NOT CHECKED**: no islands declared (see coverage)

## Decoupling: nearest capacitor per IC supply pin, by copper path

Path along the net's own copper from the pin to the nearest capacitor between that net and ground: track length, length across a filled plane or pour, via hops, and an inductance estimate (path along the net's copper as KiCad connects it (tracks, vias, straight lines across filled pieces); inductance from microstrip per-length L on each track and the via barrels; plane spreading and the capacitor's own mounting are not included). Flag: more than 5.0 mm of track, or the capacitor's ground pad far from a ground via. Pins with no capacitor on their net: U2.1 (Net-(U2-BIAS)): no capacitor between it and ground; U2.9 (/RTD_IN_N): no capacitor between it and ground.

| IC | Pin | Net | Plane? | Nearest cap | Path mm (track / plane / vias) | Est. nH | Caps within limit | Cap gnd via mm | Status |
|---|---|---|---|---|---|---|---|---|---|
| U7 | 5 VP | +3V3 | yes | C9 100n | 26.1 (23.0 / 0.0 / 6) | 10.97 | 0 of 6 | 0.92 | FLAG: 23.0 mm of track to the nearest capacitor (limit 5.0) |
| U6 | 5 VP | /USB_VBUS | no | C24 100n | 23.7 (20.6 / 0.0 / 6) | 10.45 | 0 of 2 | 0.92 | FLAG: 20.6 mm of track to the nearest capacitor (limit 5.0) |
| U2 | 19 DVDD | +3V3 | yes | C9 100n | 14.6 (11.5 / 0.0 / 6) | 6.58 | 0 of 6 | 0.92 | FLAG: 11.5 mm of track to the nearest capacitor (limit 5.0) |
| U9 | 5 VP | +3V3 | yes | C11 100n | 17.9 (5.4 / 9.8 / 4) | 3.67 | 0 of 6 | 0.93 | FLAG: 5.4 mm of track to the nearest capacitor (limit 5.0) |
| U8 | 8 VCC | +3V3 | yes | C13 100n | 21.6 (5.3 / 13.7 / 4) | 3.90 | 0 of 6 | 0.92 | FLAG: 5.3 mm of track to the nearest capacitor (limit 5.0) |
| U5 | 5 BAT | /VBAT | no | C18 10u | 4.4 (4.4 / 0.0 / 0) | 1.16 | 1 of 1 | 0.92 | ok |
| U3 | 2 VCC | +3V3 | yes | C11 100n | 3.9 (3.9 / 0.0 / 0) | 1.45 | 1 of 6 | 0.93 | ok |
| U3 | 14 VBAT | /CR2032_VBAT | no | C12 100n | 3.8 (3.8 / 0.0 / 0) | 1.49 | 1 of 1 | 0.93 | ok |
| U4 | 1 IN | /VSYS | yes | C22 22u | 3.8 (3.8 / 0.0 / 0) | 1.01 | 1 of 3 | 1.17 | ok |
| U4 | 5 OUT | +3V3 | yes | C20 22u | 3.1 (3.1 / 0.0 / 0) | 1.27 | 1 of 6 | 1.17 | ok |
| U2 | 20 VDD | /RTD_AVDD | no | C10 100n | 2.6 (2.6 / 0.0 / 0) | 1.00 | 1 of 2 | 0.92 | ok |
| U1 | 2 3V3 | +3V3 | yes | C8 100n | 2.5 (2.5 / 0.0 / 0) | 0.72 | 1 of 6 | 1.33 | ok |
| U5 | 4 V_{CC} | /V_5V_IN | yes | C17 10u | 11.8 (2.3 / 6.9 / 4) | 2.43 | 0 of 1 | 0.92 | ok |

## Fast-net inventory

| Net | Class | Pins | Length mm | Per layer | Vias | Z0 (layer@width: ohm) |
|---|---|---|---|---|---|---|
| /SPI_CLK | spi | J9.5 TP6.1 U1.20 U2.12 U8.6 | 100.1 | {'F.Cu': 91.4, 'B.Cu': 8.7} | 4 | {'F.Cu@0.22': 68.9, 'F.Cu@0.2': 72.3, 'B.Cu@0.2': 72.3, 'B.Cu@0.22': 68.9} |
| /SPI_MISO | spi | J9.4 U1.21 U2.14 U8.2 | 91.8 | {'F.Cu': 41.7, 'B.Cu': 50.1} | 7 | {'F.Cu@0.22': 68.9, 'F.Cu@0.2': 72.3, 'B.Cu@0.22': 68.9} |
| /SPI_MOSI | spi | J9.3 U1.19 U2.11 U8.5 | 81.6 | {'F.Cu': 35.6, 'B.Cu': 46.0} | 7 | {'F.Cu@0.22': 68.9, 'F.Cu@0.2': 72.3, 'B.Cu@0.22': 68.9} |
| /USB_D_N | usb | R32.2 U1.13 | 29.7 | {'F.Cu': 29.7} | 0 | {'F.Cu@0.25': 64.8} |
| /USB_D_P | usb | R33.2 U1.14 | 30.6 | {'F.Cu': 30.6} | 0 | {'F.Cu@0.25': 64.8} |
| Net-(U6-IO1) | usb | J3.A7 J3.B7 R32.1 U6.1 | 18.5 | {'F.Cu': 18.5} | 0 | {'F.Cu@0.22': 68.9, 'F.Cu@0.16': 80.0} |
| Net-(U6-IO2) | usb | J3.A6 J3.B6 R33.1 U6.3 | 16.3 | {'F.Cu': 16.3} | 0 | {'F.Cu@0.22': 68.9, 'F.Cu@0.16': 80.0} |

## Differential pairs

Zdiff: edge-coupled microstrip estimate from the measured width and gap (an estimate: confirm with the fab's impedance calculator for the exact stackup). Pour gap: from the pair's edge to the nearest other same-layer copper; below about max(2 w, 3 h) the line is partly coplanar and its impedance is lower.

- /USB_D_P / /USB_D_N: lengths [30.62, 29.69] mm, skew 0.93 mm, target 90 ohm
  - F.Cu: w 0.250, gap 0.250, h 0.210 mm, coupled 29.2 mm: Z0 65, Zdiff 110 ohm; pour gap min 0.227 / median 0.826 mm - **same-layer copper 0.23 mm from the pair at [128.55, 129.26] (median 0.83 mm; it stops mattering beyond about 0.63 mm = max(2 w, 3 h)): the line is partly coplanar and its impedance is LOWER than the edge-coupled 110 ohm (grounded-coplanar estimate at that gap: Z0 63 ohm vs microstrip 65). Keep the pour back along the run (a keepout or a clearance rule) or design it as coplanar, and confirm with the fab's impedance calculator for this stackup**
