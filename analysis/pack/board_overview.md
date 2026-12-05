# Board overview

- Source: `E:\Grimlock vertion 2.o\kicad\Gemini_project\Gemini_project\Gemini_project.kicad_pcb`
- Outline 80.1 x 60.1 mm, bbox (99.95, 99.95)-(180.05, 160.05). KiCad coordinates: mm, y grows downward.
- Copper layers (top to bottom): F.Cu 35 um at z=0.000 mm, In1.Cu 15 um at z=0.245 mm, In2.Cu 15 um at z=1.326 mm, B.Cu 35 um at z=1.551 mm
- Reference layer per layer (nearest copper, dielectric height): F.Cu -> In1.Cu 0.21 mm; In1.Cu -> F.Cu 0.21 mm, In2.Cu 1.06 mm; In2.Cu -> B.Cu 0.21 mm, In1.Cu 1.06 mm; B.Cu -> In2.Cu 0.21 mm
- 116 footprints (0 on the back), 1940 track segments, 582 vias.
- Check with the fab what the copper really is: a file saying 35 um inside often ships as 0.5 oz (17.5 um).

## Copper per layer

| Layer | Track mm | Zone fills (net: mm^2, % of board, pieces) |
|---|---|---|
| F.Cu | 2086 | GND: 56, 1.2%, 3 |
| In1.Cu | 0 | GND: 4286, 89.3%, 1 |
| In2.Cu | 0 | GND: 2991, 62.4%, 73; +3V3: 704, 14.7%, 1; /VSYS: 373, 7.8%, 1; /V_5V_IN: 245, 5.1%, 1 |
| B.Cu | 1045 | GND: 3683, 76.8%, 15 |

## Vias

0.45/0.2 mm: 250, 0.6/0.3 mm: 332

By net (top 20): GND 328, +3V3 40, /I2C_SDA 12, /RTC_INT 10, /V_5V_IN 9, /VSYS 9, /I2C_SCL 9, /RTD_DRDY 9, /TAMPER_SW 8, /RTD2_CS 8, /HOOTER_PWM 8, /CHG_STDBY 7, /MUTE_BTN_EXT 7, /MUTE_BTN 7, /SPI_MOSI 7, /SPI_MISO 7, /USB_VBUS 6, /DOOR_REED_EXT 6, Net-(D8-A) 6, Net-(U8-~{HOLD}{slash}~{RESET}{slash}IO_{3}) 6

## Track widths (mm of track per width)

- F.Cu: 0.16 mm: 10, 0.18 mm: 2, 0.2 mm: 271, 0.22 mm: 405, 0.25 mm: 939, 0.3 mm: 90, 0.35 mm: 111, 0.4 mm: 52, 0.45 mm: 62, 0.5 mm: 123, 0.6 mm: 12, 0.8 mm: 9
- In1.Cu: 
- In2.Cu: 
- B.Cu: 0.2 mm: 154, 0.22 mm: 222, 0.25 mm: 537, 0.3 mm: 48, 0.35 mm: 21, 0.4 mm: 18, 0.45 mm: 11, 0.5 mm: 34

## Parts with more than 3 pads

| Ref | Value | Footprint | x | y | rot | side |
|---|---|---|---|---|---|---|
| J3 | TYPE-C-31-M-12 | USB_C_Receptacle_HRO_TYPE-C-31-M-12 | 119.00 | 155.60 | 0 | F |
| J5 | OLED_I2C | PinHeader_1x04_P2.54mm_Vertical | 148.60 | 156.20 | 90 | F |
| J9 | EXP_SPI_RTD2 | PinHeader_1x07_P2.54mm_Vertical | 129.80 | 156.20 | 90 | F |
| J10 | EXP_UART1_4G | PinHeader_1x04_P2.54mm_Vertical | 160.80 | 156.20 | 90 | F |
| SW1 | SW_RST | SW_Push_1P1T_XKB_TS-1187A | 126.20 | 107.20 | 90 | F |
| SW2 | SW_BOOT | SW_Push_1P1T_XKB_TS-1187A | 153.20 | 124.60 | 0 | F |
| SW3 | SW_MUTE | SW_Push_1P1T_XKB_TS-1187A | 121.60 | 140.60 | 90 | F |
| U1 | ESP32-S3-WROOM-1-N8R8 | ESP32-S3-WROOM-1_2L | 140.00 | 106.75 | 0 | F |
| U2 | MAX31865ATP+T | TQFN-20-1EP_5x5mm_P0.65mm_EP3.1x3.1mm | 157.00 | 114.50 | 90 | F |
| U3 | DS3231SN#T&R | SOIC-16W_7.5x10.3mm_P1.27mm | 138.50 | 133.50 | 0 | F |
| U4 | TLV75733PDBVR | SOT-23-5 | 123.50 | 130.40 | 0 | F |
| U5 | TP4056-42-ESOP8 | SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.3mm | 112.80 | 128.00 | 0 | F |
| U6 | SRV05-4 | SOT-23-6 | 125.80 | 148.20 | 0 | F |
| U7 | SRV05-4 | SOT-23-6 | 167.20 | 116.00 | 90 | F |
| U8 | W25Q128JVSIQ | SOIC-8_5.3x5.3mm_P1.27mm | 137.20 | 124.50 | 0 | F |
| U9 | SRV05-4 | SOT-23-6 | 136.50 | 142.00 | 0 | F |
