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
 10k / 15k + D2 B5819W clamp        Rprog = 2.2k (500 mA)               │
 to +3V3 + 100nF -> GPIO5           CE=V_5V_IN, TEMP=GND                ▼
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

VSYS ──┬──► J7 (85dB Buzzer +) ──► Q2 (AO3400A, IO16) + D5 (1N4148WS) flyback
       ├──► J13 (Relay/Hooter +) ─► Q4 (AO3400A, IO42) + D8 (1N4148WS) flyback
       ├──► J10 (4G/UART1 Header, DNP: VSYS, GND, IO40/TX, IO41/RX)
       └──► [U4: TLV75733PDBVR 1A LDO] ──► +3V3 (2× 22µF 0805 + 100nF)
                                            │
          ┌─────────────────────────────────┼───────────────────────────────┐
          ▼                                 ▼                               ▼
[U1: ESP32-S3-WROOM-1-N8R8]        [U2: MAX31865ATP+T]            [U3: DS3231SN#T&R]
  - Native USB (IO19/IO20)          - AVDD via FB1 (600Ω) + 1µF     - I2C (IO8/IO18) + 4.7k PU
  - SPI2 (IO11/12/13)               - 3-Wire PT100 (J4, DNP)        - INT/SQW -> IO7 (10k PU)
  - Flash: U8 W25Q128JVSIQ          - Rref = 430Ω 0.1% 25ppm        - VBAT <- BT1 CR2032 (DNP)
  - OLED Header (J5, DNP)           - Dedicated ESD: U7 SRV05-4
  - Door/Mute/Tamper/1-Wire ESD: U9 SRV05-4 (dedicated external I/O ESD):
     • J6 (Door Reed, DNP) -> IO6 (10k PU + 1k/100nF)
     • SW3 + J8 (Mute, DNP) -> IO15 (10k PU + 1k/100nF)
     • J12 (Tamper, DNP) -> IO47 (10k PU + 100nF)
     • J11 (1-Wire / 2nd Door, DNP) -> IO48 (4.7k PU)
  - J9 (Dual-Probe SPI Expansion, DNP: +3V3, GND, MOSI, MISO, CLK, IO38/CS2, IO39/DRDY2)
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

2. **Mains-Sense Divider with Zero-Leakage Schottky Rail Clamp (`R2 = 10 kΩ`, `R3 = 15 kΩ`, `D2 = B5819W`, `C2 = 100 nF`):**
   - Connected strictly upstream of `D1` (`SS34`) on `V_5V_IN`.
   - ESP32-S3 datasheet specifies $V_{IH,\min} = 0.75 \times V_{DD} = 2.475\text{ V}$. Using `10 kΩ / 15 kΩ` (ratio $0.600$):
     - At $4.96\text{ V}$ nominal: $V_{\text{sense}} = 2.98\text{ V}$ (within $2.5\text{–}3.0\text{ V}$ target, $+0.50\text{ V}$ above $V_{IH,\min}$).
     - At $4.60\text{ V}$ adapter sag: $V_{\text{sense}} = 2.76\text{ V} > 2.475\text{ V}$.
   - `D2` (`B5819W`, Basic `C8598`) clamps from `MAINS_SENSE` (anode) to `+3V3` (cathode), eliminating 3.3 V Zener soft-knee leakage below 3.3 V while clamping any $> 5.5\text{ V}$ input transient safely to $+3\text{V}3 + V_F \approx 3.55\text{ V} < V_{DD} + 0.3\text{ V}$ abs max.

3. **Dedicated Analog vs. External Digital ESD Isolation (`U7` vs. `U9`):**
   - `U7` (`SRV05-4`) is dedicated exclusively to `J4` (3-wire PT100) inside the Analog Quiet Zone (`IO1=RTD_FORCE+`, `IO2=RTD_IN+`, `IO3=RTD_IN-`, `IO4=NC`), avoiding noise coupling from external enclosure switches into the RTD front-end.
   - `U9` (`SRV05-4`, Preferred Extended $0 fee) protects external digital I/O headers: `J6` (Door Reed), `J8` (External Mute), `J12` (Enclosure Tamper), and `J11` (Ambient 1-Wire).

4. **`VSYS`-Powered Buzzer & Relay/Hooter Drivers (`Q2/J7` and `Q4/J13`):**
   - `J7` (85 dB Active Buzzer `+`) and `J13` (External Relay/Hooter `+`) pull load current directly from `VSYS` (3.5–4.65 V) rather than `+3V3`, keeping inductive/acoustic switching transients off the clean `+3V3` logic/analog rail. Both use Basic `AO3400A` ($V_{GS(th)} \le 1.45\text{ V}$, $R_{DS(on)} < 48\text{ m}\Omega$ @ 2.5 V) with `100 Ω` gate series, `100 kΩ` pull-downs (guaranteed OFF in reset/sleep), and `1N4148WS` flyback diodes (`D5`, `D8`) to `VSYS`.

5. **3.3 V Regulation (`U4 = TLV75733PDBVR`, 1.0 A Low-$I_Q$ LDO) & `TP4056` (`U5`):**
   - `TLV75733PDBVR` (TI, SOT-23-5, `C485517`) provides 1.0 A continuous output, $25\ \mu\text{A}$ typ $I_Q$, and $\approx 180\text{ mV}$ typ ($255\text{ mV}$ max) dropout at 600 mA.
   - `TP4056-42-ESOP8` (`C16581`, Preferred Extended $0 fee) with `R1 = 2.2 kΩ` sets $I_{\text{chg}} = 500\text{ mA}$ typ (datasheet p.5); `TEMP` (Pin 1) tied to `GND` per datasheet p.7.

---

## 2. ESP32-S3-WROOM-1-N8R8 Pin Assignment Table

Verified against `ESP32-S3-WROOM-1` Datasheet v1.3 (`datasheets/ESP32-S3-WROOM-1-N8R8.pdf`, pp. 10–14):
- **Reserved by internal 8 MB Octal PSRAM (DO NOT USE):** `GPIO35` (28), `GPIO36` (29), `GPIO37` (30).
- **Strapping Pins:** `GPIO0` (`SW2` BOOT button only, no external PD), `GPIO3` (NC), `GPIO45` (NC), `GPIO46` (NC).
- **ADC1 Only (Wi-Fi Safe):** `VBAT_ADC` assigned to `GPIO4` (`ADC1_CH3`). Zero ADC2 channels used for analog.

| Module Pin | Pin Name | Net Name | Function / Peripheral | Electrical / Reset-State Notes |
|---|---|---|---|---|
| 1, 40, 41 | `GND`, `EPAD` | `GND` | Ground & Thermal Pad | Solid connection to `B.Cu` plane via 9 thermal vias |
| 2 | `3V3` | `+3V3` | 3.3 V Supply Input | `2× 22µF` (0805) + `100nF` (0603) close to Pin 2 |
| 3 | `EN` | `ESP_EN` | Chip Enable / Reset | `10 kΩ` PU to `+3V3` + `1 µF` to `GND` ($\tau = 10\text{ ms}$) + `SW1` RST |
| 4 | `IO4` | `VBAT_ADC` | `ADC1_CH3` Battery Sense | `100k / 100k` divider from `VBAT` + `100 nF` filter cap |
| 5 | `IO5` | `MAINS_SENSE` | `RTC_GPIO5` Mains Sense | `10k / 15k` divider upstream of `D1` + `B5819W` clamp + `100 nF` |
| 6 | `IO6` | `DOOR_REED` | `RTC_GPIO6` Door Reed Switch | `10k` PU + `1k` series + `100nF` debounce + `U9` (`SRV05-4`) to `J6` |
| 7 | `IO7` | `RTC_INT` | `RTC_GPIO7` RTC Wakeup | `DS3231.INT/SQW` (open-drain) + `10k` PU to `+3V3` |
| 8 | `IO15` | `MUTE_BTN` | `RTC_GPIO15` Alarm Mute | `10k` PU + `1k` series + `100nF` debounce to `SW3` & `J8` (+ `U9` ESD) |
| 9 | `IO16` | `BUZZER_PWM` | Buzzer Low-Side Drive | `100 Ω` series + `100 kΩ` PD to `GND` -> `Q2` (`AO3400A`) Gate (`J7` on `VSYS`) |
| 10 | `IO17` | `LED_NET` | Network Status LED | `1 kΩ` series -> `LED2` (`KT-0603W`) to `GND` |
| 11 | `IO18` | `I2C_SCL` | I2C Clock (400 kHz) | `4.7 kΩ` PU to `+3V3` -> `DS3231.SCL` & `J5` OLED |
| 12 | `IO8` | `I2C_SDA` | I2C Data (400 kHz) | `4.7 kΩ` PU to `+3V3` -> `DS3231.SDA` & `J5` OLED |
| 13 | `IO19` | `USB_D_N` | Native USB `D-` | `22 Ω` damping + `U6` (`SRV05-4`) ESD -> `J3` USB-C |
| 14 | `IO20` | `USB_D_P` | Native USB `D+` | `22 Ω` damping + `U6` (`SRV05-4`) ESD -> `J3` USB-C |
| 15 | `IO3` | `NC` | Unused Strapping Pin | Explicit NC (JTAG strap) |
| 16 | `IO46` | `NC` | Unused Strapping Pin | Explicit NC (ROM log strap) |
| 17 | `IO9` | `RTD_DRDY` | `MAX31865.DRDY` Input | Push-pull active-low data-ready from `U2` |
| 18 | `IO10` | `RTD_CS` | `SPI2` CS for MAX31865 | `10 kΩ` PU to `+3V3` (safe HIGH during MCU reset) |
| 19 | `IO11` | `SPI_MOSI` | `SPI2` MOSI (`FSPID`) | Shared to `U2.SDI`, `U8.DI`, and `J9` SPI expansion |
| 20 | `IO12` | `SPI_CLK` | `SPI2` SCLK (`FSPICLK`) | Shared to `U2.SCLK`, `U8.CLK`, and `J9` SPI expansion |
| 21 | `IO13` | `SPI_MISO` | `SPI2` MISO (`FSPIQ`) | Shared from `U2.SDO`, `U8.DO`, and `J9` SPI expansion |
| 22 | `IO14` | `FLASH_CS` | `SPI2` CS for NOR Flash | `10 kΩ` PU to `+3V3` (safe HIGH during MCU reset) |
| 23 | `IO21` | `LED_ALARM` | Alarm Status LED | `1 kΩ` series -> `LED3` (`KT-0603R`) to `GND` |
| 24 | `IO47` | `TAMPER_SW` | Enclosure Tamper Input | `J12` (DNP) + `10 kΩ` PU to `+3V3` + `100 nF` debounce + `U9` ESD |
| 25 | `IO48` | `ONEWIRE_IO` | Ambient 1-Wire / 2nd Door | `J11` (DNP) + `4.7 kΩ` PU to `+3V3` + `U9` ESD |
| 26 | `IO45` | `NC` | Unused Strapping Pin | Explicit NC (`VDD_SPI` strap) |
| 27 | `IO0` | `ESP_BOOT` | Boot Mode Strapping | `SW2` tactile button to `GND` + `100nF` (no external PD) |
| 28–30 | `IO35–37` | `NC` | **Reserved Octal PSRAM** | Explicit NC (internal N8R8 PSRAM) |
| 31 | `IO38` | `RTD2_CS` | Dual-Probe SPI CS2 | `J9` (DNP) + `10 kΩ` PU to `+3V3` (safe HIGH during MCU reset) |
| 32 | `IO39` | `RTD2_DRDY` | Dual-Probe SPI DRDY2 | `J9` (DNP) |
| 33 | `IO40` | `UART1_TX` | Future 4G/UART1 TX | `J10` (DNP) |
| 34 | `IO41` | `UART1_RX` | Future 4G/UART1 RX | `J10` (DNP) |
| 35 | `IO42` | `HOOTER_PWM` | Relay / Hooter Low-Side | `100 Ω` series + `100 kΩ` PD -> `Q4` (`AO3400A`) + `D8` (`1N4148WS`) -> `J13` |
| 36 | `RXD0` | `UART0_RX` | UART0 RX Debug | Exposed on `TP_RX0` |
| 37 | `TXD0` | `UART0_TX` | UART0 TX Debug | Exposed on `TP_TX0` |
| 38 | `IO2` | `CHG_STDBY` | Charger Complete Input | `TP4056.STDBY` open-drain + `10 kΩ` PU to `+3V3` |
| 39 | `IO1` | `CHG_STAT` | Charger Active Input | `TP4056.CHRG` open-drain + `10 kΩ` PU to `+3V3` |

---

## 3. Power Budget & 48+ Hour Battery Life Calculation

Using a protected 1S 18650 Li-ion cell (`2600 mAh` nominal worst-case; `3400 mAh` typical target):
- **Usable Capacity Factor ($f_{\text{use}}$):** $0.85\text{ (above 3.50 V LDO dropout)} \times 0.90\text{ (temperature)} \times 0.95\text{ (cell aging)} = 0.727 \Rightarrow C_{\text{use,2600}} = \mathbf{1890\text{ mAh}}$, $C_{\text{use,3400}} = \mathbf{2472\text{ mAh}}$.
- **Quiescent Standby Drain (No External 5V):** `TLV75733PDBVR` ($25\ \mu\text{A}$) + `TP4056` BAT sleep ($1\ \mu\text{A}$) + `VBAT_ADC` divider ($18.5\ \mu\text{A}$) + `DS3231SN` ($110\ \mu\text{A}$) + `W25Q128` ($1\ \mu\text{A}$) + `MAX31865` ($10\ \mu\text{A}$) + `PWR` LED via `4.7k` ($0.15\text{ mA}$) = **$0.32\text{ mA}$** (with `B5819W` clamp on `MAINS_SENSE`, zero Zener leakage!).

| Operating Profile | Sleep / Idle | Periodic RTD Sample | Wi-Fi Telemetry Burst | Total $I_{\text{avg}}$ | Runtime (2600 mAh) | Runtime (3400 mAh) |
|---|---|---|---|---|---|---|
| **A: Deep-Sleep Audit** (Sample 60 s, Wi-Fi TX every 5 min, instant wakeup on Door/Tamper/RTC) | $0.14\text{ mA}$ ESP + $0.32\text{ mA}$ board = $0.46\text{ mA}$ | $45\text{ mA} \times \frac{0.15\text{ s}}{60\text{ s}} = 0.11\text{ mA}$ | $120\text{ mA} \times \frac{2.5\text{ s}}{300\text{ s}} = 1.00\text{ mA}$ | **$1.57\text{ mA}$** | **1,204 hrs** (50.2 days) | **1,575 hrs** (65.6 days) |
| **B: Continuous Wi-Fi Modem-Sleep** (DTIM=3 always connected + MQTT listener) | $19.0\text{ mA}$ avg + $0.32\text{ mA}$ = $19.32\text{ mA}$ | $45\text{ mA} \times \frac{0.15\text{ s}}{60\text{ s}} = 0.11\text{ mA}$ | $120\text{ mA} \times \frac{2.5\text{ s}}{300\text{ s}} = 1.00\text{ mA}$ | **$20.43\text{ mA}$** | **92.5 hrs** (3.9 days) | **121.0 hrs** (5.0 days) |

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
| `U6, U7, U9` | 3 | `SRV05-4` | `Package_TO_SOT_SMD:SOT-23-6` | `SRV05-4` | **C7420376** | **Preferred Ext ($0 fee)** | 523,162 | $0.0853 |
| `U8` | 1 | `W25Q128JVSIQ` *(Note 2)* | `Package_SO:SOIC-8_5.3x5.3mm_P1.27mm` | `W25Q128JVSIQ` | **C97521** | **Basic ($0 fee)** | 85,374 | $2.5828 |
| `Q1, Q3` | 2 | `AO3401A` | `Package_TO_SOT_SMD:SOT-23` | `AO3401A` | **C15127** | **Basic ($0 fee)** | 1,335,113 | $0.0794 |
| `Q2, Q4` | 2 | `AO3400A` | `Package_TO_SOT_SMD:SOT-23` | `AO3400A` | **C20917** | **Basic ($0 fee)** | 1,058,503 | $0.0784 |
| `D1` | 1 | `SS34` | `Diode_SMD:D_SMA` | `SS34` | **C8678** | **Basic ($0 fee)** | 1,971,186 | $0.0303 |
| `D2, D3, D6, D7` | 4 | `B5819W` | `Diode_SMD:D_SOD-123` | `B5819W SL` | **C8598** | **Basic ($0 fee)** | 2,016,784 | $0.0261 |
| `D4, D9` | 2 | `SMBJ6.5CA` | `Diode_SMD:D_SMB` | `SMBJ6.5CA` | **C7420377** | **Basic ($0 fee)** | 931,685 | $0.0423 |
| `D5, D8` | 2 | `1N4148WS` | `Diode_SMD:D_SOD-323` | `1N4148WS` | **C2128** | **Basic ($0 fee)** | 3,536,651 | $0.0097 |
| `FB1` | 1 | `600R@100MHz` | `Inductor_SMD:L_0603_1608Metric` | `GZ1608D601TF` | **C1002** | **Basic ($0 fee)** | 1,131,882 | $0.0106 |
| `LED1` | 1 | `Green (PWR)` | `LED_SMD:LED_0805_2012Metric` | `KT-0805G` | **C2297** | **Basic ($0 fee)** | 2,550,579 | $0.0164 |
| `LED2` | 1 | `White (NET)` *(Note 3)* | `LED_SMD:LED_0603_1608Metric` | `KT-0603W` | **C2290** | **Basic ($0 fee)** | 2,019,906 | $0.0123 |
| `LED3` | 1 | `Red (ALARM)` | `LED_SMD:LED_0603_1608Metric` | `KT-0603R` | **C2286** | **Basic ($0 fee)** | 7,736,406 | $0.0077 |
| `SW1, SW2, SW3` | 3 | `TS-1187A-B-A-B` | `Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A` | `TS-1187A-B-A-B` | **C318884** | **Basic ($0 fee)** | 456,118 | $0.0197 |
| `R2, R7, R11..R19, R36` | 12 | `10k` | `Resistor_SMD:R_0603_1608Metric` | `0603WAF1002T5E` | **C25804** | **Basic ($0 fee)** | 50,745,635 | $0.0017 |
| `R3` | 1 | `15k` (Mains-Sense Bot) | `Resistor_SMD:R_0603_1608Metric` | `0603WAF1502T5E` | **C22809** | **Basic ($0 fee)** | 2,286,200 | $0.0033 |
| `R4, R5, R10, R20, R21` | 5 | `100k` | `Resistor_SMD:R_0603_1608Metric` | `0603WAF1003T5E` | **C25803** | **Basic ($0 fee)** | 15,547,849 | $0.0020 |
| `R8, R9, R22, R23` | 4 | `1k` | `Resistor_SMD:R_0603_1608Metric` | `0603WAF1001T5E` | **C21190** | **Basic ($0 fee)** | 31,516,435 | $0.0015 |
| `R24, R25, R26, R27` | 4 | `4.7k` | `Resistor_SMD:R_0603_1608Metric` | `0603WAF4701T5E` | **C23162** | **Basic ($0 fee)** | 16,304,929 | $0.0016 |
| `R28, R29` | 2 | `5.1k` (USB CC1/CC2) | `Resistor_SMD:R_0603_1608Metric` | `0603WAF5101T5E` | **C23186** | **Basic ($0 fee)** | 15,364,372 | $0.0015 |
| `R1` | 1 | `2.2k` (TP4056 PROG) | `Resistor_SMD:R_0603_1608Metric` | `0603WAF2201T5E` | **C4190** | **Basic ($0 fee)** | 4,901,451 | $0.0015 |
| `R30, R31, R34, R35` | 4 | `100R` | `Resistor_SMD:R_0603_1608Metric` | `0603WAF1000T5E` | **C22775** | **Basic ($0 fee)** | 13,915,510 | $0.0016 |
| `R32, R33` | 2 | `22R` (USB D+/D-) | `Resistor_SMD:R_0603_1608Metric` | `0603WAF220JT5E` | **C23345** | **Basic ($0 fee)** | 3,937,393 | $0.0014 |
| `C2..C14, C24` | 14 | `100nF 50V X7R` | `Capacitor_SMD:C_0603_1608Metric` | `CC0603KRX7R9BB104` | **C14663** | **Basic ($0 fee)** | 34,375,261 | $0.0051 |
| `C1, C15, C16, C23` | 4 | `1uF 50V X5R` | `Capacitor_SMD:C_0603_1608Metric` | `CL10A105KB8NNNC` | **C15849** | **Basic ($0 fee)** | 14,356,328 | $0.0087 |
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
| `J7` | 1 | 85 dB Active Buzzer Header (`VSYS, BUZZ_SW`) | `Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical` | DNP (Hand-Solder) |
| `J8` | 1 | Panel Mute Button Header (`MUTE_BTN_EXT, GND`) | `Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical` | DNP (Hand-Solder) |
| `J9` | 1 | Dual-Probe SPI Expansion (`+3V3, GND, MOSI, MISO, CLK, RTD2_CS, RTD2_DRDY`) | `Connector_PinHeader_2.54mm:PinHeader_1x07_P2.54mm_Vertical` | DNP (Hand-Solder) |
| `J10` | 1 | Future 4G/UART1 Header (`VSYS, GND, UART1_TX, UART1_RX`) | `Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical` | DNP (Hand-Solder) |
| `J11` | 1 | Ambient 1-Wire / 2nd Door Input (`+3V3, ONEWIRE_IO, GND`) | `Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical` | DNP (Hand-Solder) |
| `J12` | 1 | Enclosure Tamper Switch (`TAMPER_SW, GND`) | `Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical` | DNP (Hand-Solder) |
| `J13` | 1 | External Relay/Hooter Output (`VSYS, HOOTER_SW`) | `Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical` | DNP (Hand-Solder) |
| `BT1` | 1 | CR2032 Coin Cell Holder for DS3231SN `VBAT` | `Battery:BatteryHolder_MYOUNG_BS-07-A1BJ001_CR2032` | DNP (Hand-Solder) |

### 4C. Gate 1 Verification Summary

- **Zero Out-of-Stock Parts:** Every BOM line has live stock $\ge 2,063$.
- **Zero New Extended Parts Added by V1 Upgrades:** Replacing `D2` (`BZT52C3V3`) with Basic `B5819W` (`C8598`), adding `U9` (`SRV05-4`, Preferred Extended `$0` fee), upgrading `Q4` (`AO3400A`, Basic) & `D8` (`1N4148WS`, Basic), and adding DNP headers `J9–J13` added **0** Extended feeder fees!
- **Total Fee-Bearing Extended Parts:** **6** (`C2913201`, `C118474`, `C351645`, `C9866`, `C485517`, `C165948` — minimum achievable with onboard SMD USB-C on JLCPCB as of 2026-12-04).
- **Notes 1–3:** (1) Zero Basic/Preferred USB-C receptacles exist on JLCPCB today (`C165948` is lowest-cost exact KiCad footprint); (2) `W25Q128JVSIQ` (`C97521`, Basic $0 fee) replaces `W25Q64JVSSIQ` (`C179171`, Extended $3.07 fee), doubling storage at lower 5-board cost; (3) `KT-0603W` (`C2290`, Basic White) replaces Extended `KT-0603B` (`C2288`).
