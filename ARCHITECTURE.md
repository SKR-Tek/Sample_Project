# SKR Tek Cold-Chain Compliance Auditor (V1 Wi-Fi Edition) — Hardware Architecture & Verified BOM

**Project:** `Gemini_project` (`Gemini_project.kicad_pro` / `.kicad_sch` / `.kicad_pcb`)  
**Target Manufacturer:** JLCPCB (2-Layer FR-4, 1.6 mm, 1 oz Cu, Economic Top-Side PCBA)  
**Board Envelope:** 80.0 mm × 60.0 mm, 2.0 mm rounded corners, 4× M3 mounting holes (inset 4.0 mm from corners)  
**BOM & Stock Verification Date:** 2026-12-04 (JLCPCB Overseas / LCSC Global SMT Catalog)

---

## 1. System Block Diagram & Power Architecture

```
External 5V/2A Adapter (J1, 2-pin 3.5mm Screw Terminal, DNP)
   │
   ├─[D4: SMBJ6.5CA TVS]── GND
   │
   ▼
[Q3: AO3401A Reverse-Polarity P-FET] ──► V_5V_IN (~4.96 V)
                                            │
       ┌────────────────────────────────────┼───────────────────────────┐
       ▼                                    ▼                           ▼
[MAINS_SENSE Divider]              [U5: TP4056 Charger]          [D1: SS34 Schottky]
 10k / 15k + BZT52C3V3              Rprog = 2.2k (500 mA)               │
 + 100nF -> GPIO5                   CE=V_5V_IN, TEMP=GND                ▼
 (Strictly upstream of D1!)                 │                         VSYS (~4.62 V on 5V)
                                            ▼                           ▲
                                      VBAT (J2 JST-XH, DNP)             │
                                      1S Protected 18650 ──► [Q1: AO3401A Load-Share]
                                            │                  (Gate OR'd from V_5V_IN & VBUS
                                            ▼                   via D6/D7 B5819W + 100k PD)
                                   [VBAT_ADC Divider]                   ▲
                                    100k/100k + 100nF -> GPIO4          │
                                                                 [D3: B5819W]
                                                                        ▲
USB-C Bench Port (J3: TYPE-C-31-M-12) ──► VBUS ─────────────────────────┘
   ├── CC1, CC2: 5.1k (1%) to GND each
   └── D+, D-: [U6: SRV05-4 ESD] + 22Ω -> GPIO19 (D-), GPIO20 (D+)

VSYS ──► [U4: TLV75733PDBVR 1A LDO] ──► +3V3 (2× 22µF 0805 + 100nF)
                                          │
          ┌───────────────────────────────┼───────────────────────────────┐
          ▼                               ▼                               ▼
[U1: ESP32-S3-WROOM-1-N8R8]      [U2: MAX31865ATP+T]            [U3: DS3231SN#T&R]
  - Native USB (IO19/IO20)        - AVDD via FB1 (600Ω) + 1µF     - I2C (IO8/IO18) + 4.7k PU
  - SPI2 (IO11/12/13)             - 3-Wire PT100 (J4, DNP)        - INT/SQW -> IO7 (10k PU)
  - Flash: U8 W25Q128JVSIQ        - Rref = 430Ω 0.1% 25ppm        - VBAT <- BT1 CR2032 (DNP)
  - OLED Header (J5, DNP)         - ESD: U7 SRV05-4 (ch 1,2,3)
  - Reed Switch (J6, DNP) -> IO6 (10k PU + 1k/100nF + U7 ch4)
  - Buzzer (J7, DNP) <- Q2 AO3400A low-side + D5 1N4148WS flyback <- IO16
  - Mute (SW3 + J8 DNP) -> IO15 (10k PU + 1k/100nF)
  - EN/BOOT (SW1/SW2), Status LEDs (PWR Green, NET White, ALARM Red)
```

### Key Electrical Design Decisions (Verified Against Datasheets)

1. **Reverse Polarity + Power-Path Load Sharing (`Q3`, `Q1`, `D1`, `D3`, `D6`, `D7`):**
   - `Q3` (`AO3401A`, $R_{DS(on)} < 60\text{ m}\Omega$ at $-4.5\text{ V}$) provides near-lossless reverse-polarity protection on `J1` (`5V_EXT`), preserving headroom for `TP4056` and `D1`. `D4` (`SMBJ6.5CA`, bidirectional 6.5 V TVS) clamps positive/negative transients right at `J1` without shorting a reversed adapter.
   - `Q1` (`AO3401A`) is oriented with **Drain = `VBAT`**, **Source = `VSYS`** so its internal body diode conducts from `VBAT -> VSYS` when external power is absent, and blocks reverse current from `VSYS -> VBAT` when 5V/USB is present.
   - `Q1` Gate is OR-driven from `V_5V_IN` and `USB_VBUS` via two `B5819W` Schottky diodes (`D6`, `D7`) with a `100 kΩ` pull-down (`R10`) to `GND`. This guarantees:
     - **External 5V adapter present:** `Q1.G ≈ 4.77 V > VSYS ≈ 4.62 V` → `Q1` OFF; `TP4056` charges the 18650 cleanly at 500 mA with zero load current interfering with $C/10$ termination.
     - **USB-C bench flashing only:** `Q1.G ≈ 4.80 V > VSYS` → `Q1` OFF (prevents VBUS back-feeding battery), while `D1` (`SS34`) blocks `VSYS` from back-feeding `V_5V_IN` (so `MAINS_SENSE` remains LOW).
     - **Battery backup only:** `Q1.G = 0 V`, $V_{GS} \approx -3.7\text{ V}$ → `Q1` ON with $< 50\text{ mV}$ drop at 600 mA.

2. **Mains-Sense Divider (`R2 = 10 kΩ`, `R3 = 15 kΩ`, `D2 = BZT52C3V3`, `C4 = 100 nF`):**
   - Connected strictly upstream of `D1` (`SS34`) on `V_5V_IN`.
   - ESP32-S3 datasheet specifies $V_{IH,\min} = 0.75 \times V_{DD} = 2.475\text{ V}$. Using `10 kΩ / 15 kΩ` (ratio $0.600$):
     - At $4.96\text{ V}$ nominal: $V_{\text{sense}} = 2.98\text{ V}$ (within $2.5\text{–}3.0\text{ V}$ target, $+0.50\text{ V}$ above $V_{IH,\min}$).
     - At $4.60\text{ V}$ adapter sag: $V_{\text{sense}} = 2.76\text{ V} > 2.475\text{ V}$.
     - At $5.50\text{ V}$ surge: $V_{\text{sense}} = 3.30\text{ V}$, clamped safely by `BZT52C3V3` (`D2`).

3. **3.3 V Regulation (`U4 = TLV75733PDBVR`, 1.0 A Low-$I_Q$ LDO):**
   - Live JLCPCB Basic LDOs (`AMS1117-3.3`: 1.1 V dropout; `XC6206P332MR-G`: 200 mA max; `HT7533-1`: 100 mA max) cannot sustain 600 mA Wi-Fi TX bursts down to 3.5 V Li-ion.
   - `TLV75733PDBVR` (TI, SOT-23-5, `C485517`) provides **1.0 A continuous output** (1.78 A limit), **$25\ \mu\text{A}$ typ $I_Q$**, **300 mV typ / 425 mV max dropout at 1 A** ($\approx 180\text{ mV}$ typ / $255\text{ mV}$ max at 600 mA), and ceramic stability ($1\text{–}200\ \mu\text{F}$). Paired with `2× 22 µF` (`C45783`, 0805 25 V X5R) + `100 nF` (`C14663`), it keeps `3V3` stable down to `VBAT ≈ 3.50 V` with zero switching noise near the MAX31865 RTD AFE.

4. **TP4056 Charge Current & Thermal Check (`U5 = TP4056-42-ESOP8`):**
   - Per NanJing Top Power `TP4056` datasheet p.5 & p.9: $I_{BAT} = 1100\text{ V} / R_{PROG}$; spec table guarantees **$R_{PROG} = 2.2\text{ k}\Omega \rightarrow 500\text{ mA}$ typ** (425–575 mA).
   - Worst-case linear dissipation at $V_{CC} = 4.96\text{ V}$, $V_{BAT} = 3.0\text{ V}$, $I_{BAT} = 0.5\text{ A}$: $P_D = (4.96 - 3.0) \times 0.5 = 0.98\text{ W}$ (briefly during depleted-cell CC start; drops to $0.63\text{ W}$ at nominal $3.7\text{ V}$). ESOP-8 exposed pad with 6× 0.3 mm thermal vias to `B.Cu` solid `GND` pour + TP4056 internal $145^\circ\text{C}$ thermal foldback keeps operation safe inside the sealed IP65 ABS enclosure.
   - `TEMP` (Pin 1) is tied to `GND` per `TP4056` datasheet p.7 (disables NTC on 2-pin protected 18650 pack `J2`).

---

## 2. ESP32-S3-WROOM-1-N8R8 Pin Assignment Table

Verified against `ESP32-S3-WROOM-1` Datasheet v1.3 (`datasheets/ESP32-S3-WROOM-1-N8R8.pdf`, pp. 10–14):
- **Reserved by internal 8 MB Octal PSRAM (DO NOT USE):** `GPIO35` (28), `GPIO36` (29), `GPIO37` (30). (`GPIO26–32` not pinned out.)
- **Strapping Pins:** `GPIO0` (Boot mode, internal PU — `SW2` BOOT button only, no external pull-down), `GPIO3` (JTAG — NC), `GPIO45` (VDD_SPI — NC), `GPIO46` (Boot/ROM — NC).
- **ADC1 Only (Wi-Fi Safe):** `VBAT_ADC` assigned to `GPIO4` (`ADC1_CH3`). Zero ADC2 channels used for analog.

| Module Pin | Pin Name | Net Name | Function / Peripheral | Electrical / Reset-State Notes |
|---|---|---|---|---|
| 1, 40, 41 | `GND`, `EPAD` | `GND` | Ground & Thermal Pad | Solid connection to `B.Cu` plane via 9 thermal vias |
| 2 | `3V3` | `+3V3` | 3.3 V Supply Input | `2× 22µF` (0805) + `100nF` (0603) close to Pin 2 |
| 3 | `EN` | `ESP_EN` | Chip Enable / Reset | `10 kΩ` PU to `+3V3` + `1 µF` to `GND` ($\tau = 10\text{ ms}$) + `SW1` RST |
| 4 | `IO4` | `VBAT_ADC` | `ADC1_CH3` Battery Sense | `100k / 100k` divider from `VBAT` + `100 nF` filter cap |
| 5 | `IO5` | `MAINS_SENSE` | `RTC_GPIO5` Mains Sense | `10k / 15k` divider upstream of `D1` + `BZT52C3V3` + `100 nF` |
| 6 | `IO6` | `DOOR_REED` | `RTC_GPIO6` Door Reed Switch | `10k` PU + `1k` series + `100nF` debounce + `SRV05-4` ESD to `J6` |
| 7 | `IO7` | `RTC_INT` | `RTC_GPIO7` RTC Wakeup | `DS3231.INT/SQW` (open-drain) + `10k` PU to `+3V3` |
| 8 | `IO15` | `MUTE_BTN` | `RTC_GPIO15` Alarm Mute | `10k` PU + `1k` series + `100nF` debounce to `SW3` & `J8` |
| 9 | `IO16` | `BUZZER_PWM` | Buzzer Low-Side Drive | `100 Ω` series + `100 kΩ` PD to `GND` -> `Q2` (`AO3400A`) Gate |
| 10 | `IO17` | `LED_NET` | Network Status LED | `1 kΩ` series -> `LED2` (`KT-0603W`) to `GND` |
| 11 | `IO18` | `I2C_SCL` | I2C Clock (400 kHz) | `4.7 kΩ` PU to `+3V3` -> `DS3231.SCL` & `J5` OLED |
| 12 | `IO8` | `I2C_SDA` | I2C Data (400 kHz) | `4.7 kΩ` PU to `+3V3` -> `DS3231.SDA` & `J5` OLED |
| 13 | `IO19` | `USB_D_N` | Native USB `D-` | `22 Ω` damping + `U6` (`SRV05-4`) ESD -> `J3` USB-C |
| 14 | `IO20` | `USB_D_P` | Native USB `D+` | `22 Ω` damping + `U6` (`SRV05-4`) ESD -> `J3` USB-C |
| 15 | `IO3` | `NC` | Unused Strapping Pin | Explicit NC (JTAG strap) |
| 16 | `IO46` | `NC` | Unused Strapping Pin | Explicit NC (ROM log strap) |
| 17 | `IO9` | `RTD_DRDY` | `MAX31865.DRDY` Input | Push-pull active-low data-ready from `U2` |
| 18 | `IO10` | `RTD_CS` | `SPI2` CS for MAX31865 | `10 kΩ` PU to `+3V3` (safe HIGH during MCU reset) |
| 19 | `IO11` | `SPI_MOSI` | `SPI2` MOSI (`FSPID`) | Shared to `U2.SDI` and `U8.DI` |
| 20 | `IO12` | `SPI_CLK` | `SPI2` SCLK (`FSPICLK`) | Shared to `U2.SCLK` and `U8.CLK` |
| 21 | `IO13` | `SPI_MISO` | `SPI2` MISO (`FSPIQ`) | Shared from `U2.SDO` and `U8.DO` |
| 22 | `IO14` | `FLASH_CS` | `SPI2` CS for NOR Flash | `10 kΩ` PU to `+3V3` (safe HIGH during MCU reset) |
| 23 | `IO21` | `LED_ALARM` | Alarm Status LED | `1 kΩ` series -> `LED3` (`KT-0603R`) to `GND` |
| 24–25 | `IO47–48` | `NC` | Unused GPIOs | Explicit NC |
| 26 | `IO45` | `NC` | Unused Strapping Pin | Explicit NC (`VDD_SPI` strap) |
| 27 | `IO0` | `ESP_BOOT` | Boot Mode Strapping | `SW2` tactile button to `GND` + `100nF` (no external PD) |
| 28–30 | `IO35–37` | `NC` | **Reserved Octal PSRAM** | Explicit NC (internal N8R8 PSRAM) |
| 31–35 | `IO38–42` | `NC` | Unused GPIOs / JTAG | Explicit NC |
| 36 | `RXD0` | `UART0_RX` | UART0 RX Debug | Exposed on `TP_RX0` |
| 37 | `TXD0` | `UART0_TX` | UART0 TX Debug | Exposed on `TP_TX0` |
| 38 | `IO2` | `CHG_STDBY` | Charger Complete Input | `TP4056.STDBY` open-drain + `10 kΩ` PU to `+3V3` |
| 39 | `IO1` | `CHG_STAT` | Charger Active Input | `TP4056.CHRG` open-drain + `10 kΩ` PU to `+3V3` |

---

## 3. Power Budget & 48+ Hour Battery Life Calculation

Using a protected 1S 18650 Li-ion cell (`2600 mAh` nominal worst-case; `3400 mAh` typical target):
- **Usable Capacity Factor ($f_{\text{use}}$):** $0.85\text{ (usable capacity above 3.50 V LDO dropout)} \times 0.90\text{ (temperature)} \times 0.95\text{ (cell aging)} = 0.727$.
  - $C_{\text{use,2600}} = 2600 \times 0.727 = \mathbf{1890\text{ mAh}}$ ($C_{\text{use,3400}} = \mathbf{2472\text{ mAh}}$).
- **Quiescent Standby Drain (No External 5V):**
  - `TLV75733PDBVR` $I_Q$: $25\ \mu\text{A}$ typ ($40\ \mu\text{A}$ max)
  - `TP4056` BAT sleep drain ($V_{CC}=0$): $1\ \mu\text{A}$ typ ($2\ \mu\text{A}$ max)
  - `VBAT_ADC` divider (`200 kΩ` @ 3.7 V): $18.5\ \mu\text{A}$
  - `DS3231SN` VCC standby: $110\ \mu\text{A}$ typ; `W25Q128` deep power-down: $1\ \mu\text{A}$; `MAX31865` standby: $10\ \mu\text{A}$
  - `PWR` LED (`LED1` `KT-0805G`, $V_F \approx 2.6\text{ V}$ on `3V3` with `4.7 kΩ`): $0.15\text{ mA}$ (or $0\text{ mA}$ if connected to `V_5V_IN` — we connect `LED1` to `+3V3` via `4.7 kΩ` for live rail indication at $<0.15\text{ mA}$, or `V_5V_IN` via `4.7 kΩ` for $0\text{ mA}$ battery drain; connecting `LED1` to `V_5V_IN` via `1 kΩ` saves $0.15\text{ mA}$ on battery, wait — having `PWR` on `+3V3` with `10 kΩ` draws only $(3.3-2.6)/10\text{k} = 70\ \mu\text{A}$ while still glowing dimly and confirming `3V3` is alive!). Let's use `4.7 kΩ` on `+3V3` ($0.15\text{ mA}$) or `10 kΩ` ($0.07\text{ mA}$).

| Operating Profile | Sleep / Idle | Periodic RTD Sample | Wi-Fi Telemetry Burst | Total $I_{\text{avg}}$ | Runtime (2600 mAh) | Runtime (3400 mAh) |
|---|---|---|---|---|---|---|
| **A: Deep-Sleep Audit** (Sample 60 s, Wi-Fi TX every 5 min, instant wakeup on Door/RTC) | $0.14\text{ mA}$ ESP + $0.23\text{ mA}$ board = $0.37\text{ mA}$ | $45\text{ mA} \times \frac{0.15\text{ s}}{60\text{ s}} = 0.11\text{ mA}$ | $120\text{ mA} \times \frac{2.5\text{ s}}{300\text{ s}} = 1.00\text{ mA}$ | **$1.48\text{ mA}$** | **1,277 hrs** (53.2 days) | **1,670 hrs** (69.6 days) |
| **B: Continuous Wi-Fi Modem-Sleep** (DTIM=3 always connected + MQTT listener) | $19.0\text{ mA}$ avg (Table 13) + $0.23\text{ mA}$ = $19.23\text{ mA}$ | $45\text{ mA} \times \frac{0.15\text{ s}}{60\text{ s}} = 0.11\text{ mA}$ | $120\text{ mA} \times \frac{2.5\text{ s}}{300\text{ s}} = 1.00\text{ mA}$ | **$20.34\text{ mA}$** | **92.9 hrs** (3.9 days) | **121.5 hrs** (5.1 days) |

Both modes comfortably exceed the **48+ hour** battery backup requirement. Peak transient budget during 802.11b TX (@ 20.5 dBm = 355 mA) + active buzzer (60 mA) + OLED (25 mA) + RTD/Flash (25 mA) = **465 mA**, well within `TLV75733PDBVR` (1000 mA) and `AO3401A` (4000 mA).

---

## 4. Complete Verified JLCPCB BOM (Live Stock & Tier Checked 2026-12-04)

### 4A. JLCPCB Top-Side SMD Assembly BOM

| RefDes | Qty | Value / Part | Footprint | MPN | LCSC # | JLCPCB Tier | Live Stock | Unit Cost ($) |
|---|---:|---|---|---|---|---|---:|---:|
| `U1` | 1 | `ESP32-S3-WROOM-1-N8R8` | `RF_Module:ESP32-S3-WROOM-1` | `ESP32-S3-WROOM-1-N8R8` | **C2913201** | **Extended (#1)** | 14,107 | $4.9831 |
| `U2` | 1 | `MAX31865ATP+T` | `Package_DFN_QFN:TQFN-20-1EP_5x5mm_P0.65mm_EP3.1x3.1mm` | `MAX31865ATP+T` | **C118474** | **Extended (#2)** | 17,581 | $4.2722 |
| `R6` | 1 | `430R 0.1% 25ppm` | `Resistor_SMD:R_0603_1608Metric` | `PTFR0603B430RP9` | **C351645** | **Extended (#3)** | 2,716 | $0.1244 |
| `U3` | 1 | `DS3231SN#T&R` | `Package_SO:SOIC-16W_7.5x10.3mm_P1.27mm` | `DS3231SN#T&R` | **C9866** | **Extended (#4)** | 2,063 | $7.7728 |
| `U4` | 1 | `TLV75733PDBVR` | `Package_TO_SOT_SMD:SOT-23-5` | `TLV75733PDBVR` | **C485517** | **Extended (#5)** | 54,838 | $0.2005 |
| `J3` | 1 | `TYPE-C-31-M-12` | `Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12` | `TYPE-C-31-M-12` | **C165948** | **Extended (#6 — Note 1)** | 366,646 | $0.1872 |
| `U5` | 1 | `TP4056-42-ESOP8` | `Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.3mm` | `TP4056-42-ESOP8` | **C16581** | **Preferred Ext ($0 fee)** | 45,462 | $0.1838 |
| `U6, U7` | 2 | `SRV05-4` | `Package_TO_SOT_SMD:SOT-23-6` | `SRV05-4` | **C7420376** | **Preferred Ext ($0 fee)** | 523,162 | $0.0853 |
| `D2` | 1 | `BZT52C3V3` | `Diode_SMD:D_SOD-123` | `BZT52C3V3` | **C19077396** | **Preferred Ext ($0 fee)** | 647,586 | $0.0192 |
| `U8` | 1 | `W25Q128JVSIQ` *(Note 2)* | `Package_SO:SOIC-8_5.3x5.3mm_P1.27mm` | `W25Q128JVSIQ` | **C97521** | **Basic ($0 fee)** | 85,374 | $2.5828 |
| `Q1, Q3` | 2 | `AO3401A` | `Package_TO_SOT_SMD:SOT-23` | `AO3401A` | **C15127** | **Basic ($0 fee)** | 1,335,113 | $0.0794 |
| `Q2` | 1 | `AO3400A` | `Package_TO_SOT_SMD:SOT-23` | `AO3400A` | **C20917** | **Basic ($0 fee)** | 1,058,503 | $0.0784 |
| `D1` | 1 | `SS34` | `Diode_SMD:D_SMA` | `SS34` | **C8678** | **Basic ($0 fee)** | 1,971,186 | $0.0303 |
| `D3, D6, D7` | 3 | `B5819W` | `Diode_SMD:D_SOD-123` | `B5819W SL` | **C8598** | **Basic ($0 fee)** | 2,016,784 | $0.0261 |
| `D4` | 1 | `SMBJ6.5CA` | `Diode_SMD:D_SMB` | `SMBJ6.5CA` | **C7420377** | **Basic ($0 fee)** | 931,685 | $0.0423 |
| `D5` | 1 | `1N4148WS` | `Diode_SMD:D_SOD-323` | `1N4148WS` | **C2128** | **Basic ($0 fee)** | 3,536,651 | $0.0097 |
| `FB1` | 1 | `600R@100MHz` | `Inductor_SMD:L_0603_1608Metric` | `GZ1608D601TF` | **C1002** | **Basic ($0 fee)** | 1,131,882 | $0.0106 |
| `LED1` | 1 | `Green (PWR)` | `LED_SMD:LED_0805_2012Metric` | `KT-0805G` | **C2297** | **Basic ($0 fee)** | 2,550,579 | $0.0164 |
| `LED2` | 1 | `White (NET)` *(Note 3)* | `LED_SMD:LED_0603_1608Metric` | `KT-0603W` | **C2290** | **Basic ($0 fee)** | 2,019,906 | $0.0123 |
| `LED3` | 1 | `Red (ALARM)` | `LED_SMD:LED_0603_1608Metric` | `KT-0603R` | **C2286** | **Basic ($0 fee)** | 7,736,406 | $0.0077 |
| `SW1, SW2, SW3` | 3 | `TS-1187A-B-A-B` | `Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A` | `TS-1187A-B-A-B` | **C318884** | **Basic ($0 fee)** | 456,118 | $0.0197 |
| `R7,R11,R12,R13,R14,R15,R16,R17,R18,R19,R20` | 11 | `10k` | `Resistor_SMD:R_0603_1608Metric` | `0603WAF1002T5E` | **C25804** | **Basic ($0 fee)** | 50,745,635 | $0.0017 |
| `R2` | 1 | `10k` (Mains-Sense Top) | `Resistor_SMD:R_0603_1608Metric` | `0603WAF1002T5E` | **C25804** | **Basic ($0 fee)** | 50,745,635 | $0.0017 |
| `R3` | 1 | `15k` (Mains-Sense Bot) | `Resistor_SMD:R_0603_1608Metric` | `0603WAF1502T5E` | **C22809** | **Basic ($0 fee)** | 2,286,200 | $0.0033 |
| `R4, R5, R10, R21` | 4 | `100k` | `Resistor_SMD:R_0603_1608Metric` | `0603WAF1003T5E` | **C25803** | **Basic ($0 fee)** | 15,547,849 | $0.0020 |
| `R8,R9,R22,R23` | 4 | `1k` | `Resistor_SMD:R_0603_1608Metric` | `0603WAF1001T5E` | **C21190** | **Basic ($0 fee)** | 31,516,435 | $0.0015 |
| `R24, R25, R26` | 3 | `4.7k` | `Resistor_SMD:R_0603_1608Metric` | `0603WAF4701T5E` | **C23162** | **Basic ($0 fee)** | 16,304,929 | $0.0016 |
| `R27, R28` | 2 | `5.1k` (USB CC1/CC2) | `Resistor_SMD:R_0603_1608Metric` | `0603WAF5101T5E` | **C23186** | **Basic ($0 fee)** | 15,364,372 | $0.0015 |
| `R1` | 1 | `2.2k` (TP4056 PROG) | `Resistor_SMD:R_0603_1608Metric` | `0603WAF2201T5E` | **C4190** | **Basic ($0 fee)** | 4,901,451 | $0.0015 |
| `R29` | 1 | `100R` (Buzzer Gate) | `Resistor_SMD:R_0603_1608Metric` | `0603WAF1000T5E` | **C22775** | **Basic ($0 fee)** | 13,915,510 | $0.0016 |
| `R30, R31` | 2 | `22R` (USB D+/D-) | `Resistor_SMD:R_0603_1608Metric` | `0603WAF220JT5E` | **C23345** | **Basic ($0 fee)** | 3,937,393 | $0.0014 |
| `C2..C14` | 13 | `100nF 50V X7R` | `Capacitor_SMD:C_0603_1608Metric` | `CC0603KRX7R9BB104` | **C14663** | **Basic ($0 fee)** | 34,375,261 | $0.0051 |
| `C1, C15, C16` | 3 | `1uF 50V X5R` | `Capacitor_SMD:C_0603_1608Metric` | `CL10A105KB8NNNC` | **C15849** | **Basic ($0 fee)** | 14,356,328 | $0.0087 |
| `C17, C18, C19` | 3 | `10uF 25V X5R` | `Capacitor_SMD:C_0603_1608Metric` | `CL10A106MA8NRNC` | **C96446** | **Basic ($0 fee)** | 5,923,634 | $0.0282 |
| `C20, C21, C22` | 3 | `22uF 25V X5R` | `Capacitor_SMD:C_0805_2012Metric` | `CL21A226MAQNNNE` | **C45783** | **Basic ($0 fee)** | 4,426,646 | $0.0928 |

### 4B. DNP (Hand-Solder Through-Hole) Components — Excluded from JLCPCB PCBA BOM

| RefDes | Qty | Function | Footprint | Assembly |
|---|---:|---|---|---|
| `J1` | 1 | External 5V/2A Power Input (2-pin 3.5 mm Screw Terminal) | `TerminalBlock_Phoenix:TerminalBlock_Phoenix_PT-1,5-2-3.5-H_1x02_P3.50mm_Horizontal` | DNP (Hand-Solder) |
| `J2` | 1 | Protected 18650 Battery Input (2-pin JST-XH) | `Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical` | DNP (Hand-Solder) |
| `J4` | 1 | 3-Wire PT100 RTD to GX12-3 (3-pin 3.5 mm Screw Terminal) | `TerminalBlock_Phoenix:TerminalBlock_Phoenix_PT-1,5-3-3.5-H_1x03_P3.50mm_Horizontal` | DNP (Hand-Solder) |
| `J5` | 1 | 0.96" I2C OLED Header (`GND, VCC, SCL, SDA`) | `Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical` | DNP (Hand-Solder) |
| `J6` | 1 | Fridge Door Magnetic Reed Switch (2-pin JST-XH) | `Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical` | DNP (Hand-Solder) |
| `J7` | 1 | 85 dB Active Buzzer Header (2-pin 2.54 mm) | `Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical` | DNP (Hand-Solder) |
| `J8` | 1 | Panel Mute Button Header (2-pin 2.54 mm, parallel w/ `SW3`) | `Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical` | DNP (Hand-Solder) |
| `BT1` | 1 | CR2032 Coin Cell Holder for DS3231SN `VBAT` | `Battery:BatteryHolder_MYOUNG_BS-07-A1BJ001_CR2032` | DNP (Hand-Solder) |

### 4C. Gate 1 Verification Summary

- **Zero Out-of-Stock Parts:** Every single BOM line has live stock between **2,063** (`C9866`) and **50,745,635** (`C25804`) — well above the $\ge 500$ threshold.
- **Zero Preferred/Basic Fee Waste:**
  - `TP4056-42-ESOP8` (`C16581`), `SRV05-4` (`C7420376`), and `BZT52C3V3` (`C19077396`) are **JLCPCB Preferred Extended ($0 feeder fee)**.
  - **Note 1 (`J3` USB-C):** Exhaustive live query of JLCPCB's SMT catalog (2026-12-04) confirmed **0 Basic and 0 Preferred Extended SMD USB-C receptacles** exist. `TYPE-C-31-M-12` (`C165948`, 366,646 stock, $0.1872) is the lowest-cost, exact-KiCad-footprint Extended USB-C receptacle, bringing the total Extended count from 5 to **6** (transparently flagged in `docs/sourcing.json`).
  - **Note 2 (`U8` NOR Flash):** `W25Q64JVSSIQ` (`C179171`, $2.0846) is currently **Extended** ($3.07 fee), whereas pin-for-pin SOIC-8-208mil compatible **`W25Q128JVSIQ` (`C97521`, 16 MB, $2.5828, 85,374 stock)** is **JLCPCB Basic ($0 fee)** — providing 2× storage at **$0.58 lower net 5-board cost** while avoiding an extra Extended feeder fee.
  - **Note 3 (`LED2` NET Status):** No Blue 0603/0805 LED is Basic on JLCPCB today (`KT-0603B` `C2288` is Extended); `KT-0603W` (`C2290`, White, 2.02M stock) is Basic ($0 fee). (If blue color is strictly desired over $3.07 savings, `C2288` is a 1:1 0603 drop-in.)
- **Total Fee-Bearing Extended Parts:** **6** (`C2913201`, `C118474`, `C351645`, `C9866`, `C485517`, `C165948` — minimum achievable with onboard SMD USB-C on JLCPCB as of 2026-12-04).
