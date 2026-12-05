# Sample_Project
AI-assisted KiCad 10 PCB prototype (Cold-Chain Compliance Auditor V1: ESP32-S3, MAX31865 PT100 AFE, DS3231SN RTC, TP4056 + AO3401A load-sharing). Open for peer design review—please flag schematic bugs, routing flaws, EMC/grounding issues, and JLCPCB DFM violations.


# Cold-Chain Compliance Auditor V1 — PCB Design Review

This repository contains a **KiCad 10** prototype generated using an AI-assisted schematic/layout workflow (`SKR Tek`). It is staged here specifically for **brutal, honest hardware & PCB peer review** before fabrication.

Please open a GitHub Issue or comment with **exact RefDes / net names / coordinates** for anything broken, risky, or poorly routed.

## Quick Specs
- **Tool:** KiCad 10
- **Board Size:** 80 × 60 mm, 1.6 mm FR4 (fits 115 × 90 × 55 mm IP65 enclosure)
- **Target Fab/Assembly:** JLCPCB Economic PCBA (100% single-sided top-layer SMD; THT parts + `ESP32-S3` module marked DNP/hand-solder)
- **Key ICs:**
  - `ESP32-S3-WROOM-1-N8R8` (Wi-Fi/BLE MCU, native USB on GPIO19/20)
  - `MAX31865ATP+T` (3-wire PT100 RTD AFE + `430 Ω 0.1%` `Rref`)
  - `DS3231SN` (I2C RTC with CR2032 backup)
  - `W25Q64` / SPI NOR Flash (offline audit log)
  - `TP4056` + `AO3401A` P-MOSFET + Schottky load-sharing charger (1S 18650)

## What We Specifically Want Evaluated
Please let us know what is **broken**, **marginal**, or **bad practice** in any of these areas:

1. **Schematic & Electrical Errors**
   - `ESP32-S3` strapping pins (`GPIO0`, `GPIO3`, `GPIO45`, `GPIO46`) and Octal PSRAM reserved pins (`GPIO26–GPIO32`).
   - `TP4056` + `AO3401A` load-sharing orientation / back-feeding risks (especially upstream `MAINS_SENSE` divider and USB-C `VBUS` isolation).
   - `MAX31865` 3-wire PT100 strap (`FORCE2` to `FORCE+`), filtering, and ESD leakage.
   - 3.3V regulator dropout/peak current margin for Wi-Fi TX bursts down to `VBAT = 3.5V`.

2. **PCB Layout & Routing Quality**
   - Unrouted / marginal clearance spots and unintentional via-in-pad overlaps (e.g., around `V_5V_IN`).
   - 90° orthogonal trace bends left by the grid router.
   - Ground plane continuity, return-path vias near `SPI_CLK` / `USB D+/D-`, and isolation of the `MAX31865` Analog Quiet Zone.
   - Thermal management for `TP4056` and the 3.3V LDO inside a sealed IP65 box.
   - `ESP32-S3` PCB antenna keepout clearance across all copper layers.

3. **DFM / JLCPCB Economic PCBA**
   - Footprint/pin-1 orientation mistakes or silkscreen clipping.
   - Any component (e.g., USB-C shield legs) that might push the order from Economic ($8) to Standard ($25) PCBA.

## Known Issues Already Spotted
- Multiple 90° trace bends from automated routing (planned to convert to 45° / filleted arcs).
- Some tight pad-to-via clearances currently under review.

## How to Submit Feedback
Open an **Issue** using this quick format:
- **Severity:** Blocker / Warning / Nitpick
- **Location:** Schematic / PCB (`RefDes`, net name, or screenshot)
- **What's broken:** Brief explanation
- **Suggested fix:** How you would change it
