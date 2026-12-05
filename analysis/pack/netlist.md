# pack netlist digest

Generated from `kicad-cli sch export netlist --format kicadxml`. 116 components, 78 nets.

Sections: 1. Bill by sheet  2. Multi-pin parts (pin -> net)  3. Two-pin parts (net -- net)  4. Power and ground nets  5. Signal nets  6. Single-node nets

## 1. Bill by sheet

### Sheet `/` (116 parts)

| Refs | Value | Footprint | LCSC | MPN |
|---|---|---|---|---|
| BT1 (DNP) | CR2032 | BatteryHolder_MYOUNG_BS-07-A1BJ001_CR2032 |  | BS-07-A1BJ001 |
| C1, C15, C16, C23 | 1u | C_0603_1608Metric | C15849 | CL10A105KB8NNNC |
| C2, C3, C4, C5 ... C24 (14) | 100n | C_0603_1608Metric | C14663 | CC0603KRX7R9BB104 |
| C17, C18, C19 | 10u | C_0603_1608Metric | C96446 | CL10A106MA8NRNC |
| C20, C21, C22 | 22u | C_0805_2012Metric | C45783 | CL21A226MAQNNNE |
| D1 | SS34 | D_SMA | C8678 | SS34 |
| D2, D3, D6, D7 | B5819W | D_SOD-123 | C8598 | B5819W SL |
| D4, D9 | SMBJ6.5CA | D_SMB | C7420377 | SMBJ6.5CA |
| D5, D8 | 1N4148WS | D_SOD-323 | C2128 | 1N4148WS |
| FB1 | 600R@100MHz | L_0603_1608Metric | C1002 | GZ1608D601TF |
| H1, H2, H3, H4 | M3_GND | MountingHole_3.2mm_M3_DIN965_Pad |  |  |
| J1 (DNP) | 5V_IN_EXT | TerminalBlock_Phoenix_PT-1,5-2-3.5-H_1x02_P3.50mm_Horizontal |  | PT-1.5/2-3.5-H |
| J2 (DNP) | BAT_18650 | JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical |  | B2B-XH-A |
| J3 | TYPE-C-31-M-12 | USB_C_Receptacle_HRO_TYPE-C-31-M-12 | C165948 | TYPE-C-31-M-12 |
| J4 (DNP) | PT100_3WIRE | TerminalBlock_Phoenix_PT-1,5-3-3.5-H_1x03_P3.50mm_Horizontal |  | PT-1.5/3-3.5-H |
| J5 (DNP) | OLED_I2C | PinHeader_1x04_P2.54mm_Vertical |  | PinHeader_1x04_2.54mm |
| J6 (DNP) | DOOR_REED | JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical |  | B2B-XH-A |
| J7 (DNP) | BUZZER_85DB | PinHeader_1x02_P2.54mm_Vertical |  | PinHeader_1x02_2.54mm |
| J8 (DNP) | MUTE_EXT | PinHeader_1x02_P2.54mm_Vertical |  | PinHeader_1x02_2.54mm |
| J9 (DNP) | EXP_SPI_RTD2 | PinHeader_1x07_P2.54mm_Vertical |  | PinHeader_1x07_2.54mm |
| J10 (DNP) | EXP_UART1_4G | PinHeader_1x04_P2.54mm_Vertical |  | PinHeader_1x04_2.54mm |
| J11 (DNP) | EXP_1WIRE | PinHeader_1x03_P2.54mm_Vertical |  | PinHeader_1x03_2.54mm |
| J12 (DNP) | EXP_TAMPER | PinHeader_1x02_P2.54mm_Vertical |  | PinHeader_1x02_2.54mm |
| J13 (DNP) | RELAY_HOOTER | PinHeader_1x02_P2.54mm_Vertical |  | PinHeader_1x02_2.54mm |
| LED1 | PWR_GRN | LED_0805_2012Metric | C2297 | KT-0805G |
| LED2 | NET_WHT | LED_0603_1608Metric | C2290 | KT-0603W |
| LED3 | ALARM_RED | LED_0603_1608Metric | C2286 | KT-0603R |
| Q1, Q3 | AO3401A | SOT-23 | C15127 | AO3401A |
| Q2, Q4 | AO3400A | SOT-23 | C20917 | AO3400A |
| R1 | 2.2k | R_0603_1608Metric | C4190 | 0603WAF2201T5E |
| R2, R7, R11, R12 ... R36 (12) | 10k | R_0603_1608Metric | C25804 | 0603WAF1002T5E |
| R3 | 15k | R_0603_1608Metric | C22809 | 0603WAF1502T5E |
| R4, R5, R10, R20, R21 | 100k | R_0603_1608Metric | C25803 | 0603WAF1003T5E |
| R6 | 430 | R_0603_1608Metric | C351645 | PTFR0603B430RP9 |
| R8, R9, R22, R23 | 1k | R_0603_1608Metric | C21190 | 0603WAF1001T5E |
| R24, R25, R26, R27 | 4.7k | R_0603_1608Metric | C23162 | 0603WAF4701T5E |
| R28, R29 | 5.1k | R_0603_1608Metric | C23186 | 0603WAF5101T5E |
| R30, R31, R34, R35 | 100 | R_0603_1608Metric | C22775 | 0603WAF1000T5E |
| R32, R33 | 22 | R_0603_1608Metric | C23345 | 0603WAF220JT5E |
| SW1 | SW_RST | SW_Push_1P1T_XKB_TS-1187A | C318884 | TS-1187A-B-A-B |
| SW2 | SW_BOOT | SW_Push_1P1T_XKB_TS-1187A | C318884 | TS-1187A-B-A-B |
| SW3 | SW_MUTE | SW_Push_1P1T_XKB_TS-1187A | C318884 | TS-1187A-B-A-B |
| TP1 | TP_5V_IN | TestPoint_Pad_D1.5mm |  |  |
| TP2 | TP_VBAT | TestPoint_Pad_D1.5mm |  |  |
| TP3 | TP_3V3 | TestPoint_Pad_D1.5mm |  |  |
| TP4 | TP_GND | TestPoint_Pad_D1.5mm |  |  |
| TP5 | TP_MAINS | TestPoint_Pad_D1.5mm |  |  |
| TP6 | TP_SCK | TestPoint_Pad_D1.5mm |  |  |
| TP7 | TP_SDA | TestPoint_Pad_D1.5mm |  |  |
| TP8 | TP_TX0 | TestPoint_Pad_D1.5mm |  |  |
| TP9 | TP_RX0 | TestPoint_Pad_D1.5mm |  |  |
| U1 | ESP32-S3-WROOM-1-N8R8 | ESP32-S3-WROOM-1_2L | C2913201 | ESP32-S3-WROOM-1-N8R8 |
| U2 | MAX31865ATP+T | TQFN-20-1EP_5x5mm_P0.65mm_EP3.1x3.1mm | C118474 | MAX31865ATP+T |
| U3 | DS3231SN#T&R | SOIC-16W_7.5x10.3mm_P1.27mm | C9866 | DS3231SN#T&R |
| U4 | TLV75733PDBVR | SOT-23-5 | C485517 | TLV75733PDBVR |
| U5 | TP4056-42-ESOP8 | SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.3mm | C16581 | TP4056-42-ESOP8 |
| U6, U7, U9 | SRV05-4 | SOT-23-6 | C7420376 | SRV05-4 |
| U8 | W25Q128JVSIQ | SOIC-8_5.3x5.3mm_P1.27mm | C97521 | W25Q128JVSIQ |

## 2. Multi-pin parts (pin -> net)

### J3  TYPE-C-31-M-12  (USB_C_Receptacle_HRO_TYPE-C-31-M-12, C165948, /)
```
   A1 GND_A1             passive        GND
   A4 VBUS_A4            passive        /USB_VBUS
   A5 CC1_A5             bidirectional  Net-(J3-CC1)
   A6 D+_A6              bidirectional  Net-(U6-IO2)
   A7 D-_A7              bidirectional  Net-(U6-IO1)
   A8 SBU1_A8            bidirectional+ unconnected-(J3-SBU1-PadA8)
   A9 VBUS_A9            passive        /USB_VBUS
  A12 GND_A12            passive        GND
   B1 GND_B1             passive        GND
   B4 VBUS_B4            passive        /USB_VBUS
   B5 CC2_B5             bidirectional  Net-(J3-CC2)
   B6 D+_B6              bidirectional  Net-(U6-IO2)
   B7 D-_B7              bidirectional  Net-(U6-IO1)
   B8 SBU2_B8            bidirectional+ unconnected-(J3-SBU2-PadB8)
   B9 VBUS_B9            passive        /USB_VBUS
  B12 GND_B12            passive        GND
   SH SHIELD_SH          passive        GND
```
### J4  PT100_3WIRE  (TerminalBlock_Phoenix_PT-1,5-3-3.5-H_1x03_P3.50mm_Horizontal, , /)
```
    1 Pin_1_1            passive        /RTD_FORCE_P
    2 Pin_2_2            passive        /RTD_IN_P
    3 Pin_3_3            passive        /RTD_IN_N
```
### J5  OLED_I2C  (PinHeader_1x04_P2.54mm_Vertical, , /)
```
    1 Pin_1_1            passive        GND
    2 Pin_2_2            passive        +3V3
    3 Pin_3_3            passive        /I2C_SCL
    4 Pin_4_4            passive        /I2C_SDA
```
### J9  EXP_SPI_RTD2  (PinHeader_1x07_P2.54mm_Vertical, , /)
```
    1 Pin_1_1            passive        +3V3
    2 Pin_2_2            passive        GND
    3 Pin_3_3            passive        /SPI_MOSI
    4 Pin_4_4            passive        /SPI_MISO
    5 Pin_5_5            passive        /SPI_CLK
    6 Pin_6_6            passive        /RTD2_CS
    7 Pin_7_7            passive        /RTD2_DRDY
```
### J10  EXP_UART1_4G  (PinHeader_1x04_P2.54mm_Vertical, , /)
```
    1 Pin_1_1            passive        /VSYS
    2 Pin_2_2            passive        GND
    3 Pin_3_3            passive        /UART1_TX
    4 Pin_4_4            passive        /UART1_RX
```
### J11  EXP_1WIRE  (PinHeader_1x03_P2.54mm_Vertical, , /)
```
    1 Pin_1_1            passive        +3V3
    2 Pin_2_2            passive        /ONEWIRE_IO
    3 Pin_3_3            passive        GND
```
### Q1  AO3401A  (SOT-23, C15127, /)
```
    1 G_1                input          Net-(D6-K)
    2 S_2                passive        /VSYS
    3 D_3                passive        /VBAT
```
### Q2  AO3400A  (SOT-23, C20917, /)
```
    1 G_1                input          Net-(Q2-G)
    2 S_2                passive        GND
    3 D_3                passive        Net-(D5-A)
```
### Q3  AO3401A  (SOT-23, C15127, /)
```
    1 G_1                input          GND
    2 S_2                passive        /V_5V_IN
    3 D_3                passive        Net-(D4-A1)
```
### Q4  AO3400A  (SOT-23, C20917, /)
```
    1 G_1                input          Net-(Q4-G)
    2 S_2                passive        GND
    3 D_3                passive        Net-(D8-A)
```
### U1  ESP32-S3-WROOM-1-N8R8  (ESP32-S3-WROOM-1_2L, C2913201, /)
```
    1 GND_1              power_in       GND
    2 3V3_2              power_in       +3V3
    3 EN_3               input          /ESP_EN
    4 IO4_4              bidirectional  /VBAT_ADC
    5 IO5_5              bidirectional  /MAINS_SENSE
    6 IO6_6              bidirectional  /DOOR_REED
    7 IO7_7              bidirectional  /RTC_INT
    8 IO15_8             bidirectional  /MUTE_BTN
    9 IO16_9             bidirectional  /BUZZER_PWM
   10 IO17_10            bidirectional  /LED_NET
   11 IO18_11            bidirectional  /I2C_SCL
   12 IO8_12             bidirectional  /I2C_SDA
   13 USB_D-_13          bidirectional  /USB_D_N
   14 USB_D+_14          bidirectional  /USB_D_P
   15 IO3_15             bidirectional+ unconnected-(U1-IO3-Pad15)
   16 IO46_16            bidirectional+ unconnected-(U1-IO46-Pad16)
   17 IO9_17             bidirectional  /RTD_DRDY
   18 IO10_18            bidirectional  /RTD_CS
   19 IO11_19            bidirectional  /SPI_MOSI
   20 IO12_20            bidirectional  /SPI_CLK
   21 IO13_21            bidirectional  /SPI_MISO
   22 IO14_22            bidirectional  /FLASH_CS
   23 IO21_23            bidirectional  /LED_ALARM
   24 IO47_24            bidirectional  /TAMPER_SW
   25 IO48_25            bidirectional  /ONEWIRE_IO
   26 IO45_26            bidirectional+ unconnected-(U1-IO45-Pad26)
   27 IO0_27             bidirectional  /ESP_BOOT
   28 IO35_28            bidirectional+ unconnected-(U1-IO35-Pad28)
   29 IO36_29            bidirectional+ unconnected-(U1-IO36-Pad29)
   30 IO37_30            bidirectional+ unconnected-(U1-IO37-Pad30)
   31 IO38_31            bidirectional  /RTD2_CS
   32 IO39_32            bidirectional  /RTD2_DRDY
   33 IO40_33            bidirectional  /UART1_TX
   34 IO41_34            bidirectional  /UART1_RX
   35 IO42_35            bidirectional  /HOOTER_PWM
   36 RXD0_36            bidirectional  /UART0_RX
   37 TXD0_37            bidirectional  /UART0_TX
   38 IO2_38             bidirectional  /CHG_STDBY
   39 IO1_39             bidirectional  /CHG_STAT
   40 GND_40             passive        GND
   41 GND_41             passive        GND
```
### U2  MAX31865ATP+T  (TQFN-20-1EP_5x5mm_P0.65mm_EP3.1x3.1mm, C118474, /)
```
    1 BIAS_1             power_out      Net-(U2-BIAS)
    2 REFIN+_2           input          Net-(U2-BIAS)
    3 REFIN-_3           input          Net-(U2-ISENSOR)
    4 ISENSOR_4          passive        Net-(U2-ISENSOR)
    5 FORCE+_5           passive        /RTD_FORCE_P
    6 FORCE2_6           input          /RTD_FORCE_P
    7 RTDIN+_7           input          Net-(U2-RTDIN+)
    8 RTDIN-_8           input          Net-(U2-RTDIN-)
    9 FORCE-_9           power_out      /RTD_IN_N
   10 GND_10             power_in       GND
   11 SDI_11             input          /SPI_MOSI
   12 SCLK_12            input          /SPI_CLK
   13 ~{CS}_13           input          /RTD_CS
   14 SDO_14             tri_state      /SPI_MISO
   15 DGND_15            power_in       GND
   16 GND_16             passive        GND
   17 NC_17              no_connect     unconnected-(U2-NC-Pad17)
   18 ~{DRDY}_18         output         /RTD_DRDY
   19 DVDD_19            power_in       +3V3
   20 VDD_20             power_in       /RTD_AVDD
   21 GND_21             passive        GND
```
### U3  DS3231SN#T&R  (SOIC-16W_7.5x10.3mm_P1.27mm, C9866, /)
```
    1 32KHZ_1            open_collector unconnected-(U3-32KHZ-Pad1)
    2 VCC_2              power_in       +3V3
    3 ~{INT}/SQW_3       open_collector /RTC_INT
    4 ~{RST}_4           bidirectional+ unconnected-(U3-~{RST}-Pad4)
    5 GND_5              passive        GND
    6 GND_6              passive        GND
    7 GND_7              passive        GND
    8 GND_8              passive        GND
    9 GND_9              passive        GND
   10 GND_10             passive        GND
   11 GND_11             passive        GND
   12 GND_12             passive        GND
   13 GND_13             power_in       GND
   14 VBAT_14            power_in       /CR2032_VBAT
   15 SDA_15             bidirectional  /I2C_SDA
   16 SCL_16             input          /I2C_SCL
```
### U4  TLV75733PDBVR  (SOT-23-5, C485517, /)
```
    1 IN_1               power_in       /VSYS
    2 GND_2              power_in       GND
    3 EN_3               input          /VSYS
    4 NC_4               no_connect     unconnected-(U4-NC-Pad4)
    5 OUT_5              power_out      +3V3
```
### U5  TP4056-42-ESOP8  (SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.3mm, C16581, /)
```
    1 TEMP_1             input          GND
    2 PROG_2             passive        Net-(U5-PROG)
    3 GND_3              power_in       GND
    4 V_{CC}_4           power_in       /V_5V_IN
    5 BAT_5              power_out      /VBAT
    6 ~{STDBY}_6         open_collector /CHG_STDBY
    7 ~{CHRG}_7          open_collector /CHG_STAT
    8 CE_8               input          /V_5V_IN
    9 EPAD_9             passive        GND
```
### U6  SRV05-4  (SOT-23-6, C7420376, /)
```
    1 IO1_1              passive        Net-(U6-IO1)
    2 VN_2               passive        GND
    3 IO2_3              passive        Net-(U6-IO2)
    4 IO3_4              passive+no_con unconnected-(U6-IO3-Pad4)
    5 VP_5               passive        /USB_VBUS
    6 IO4_6              passive+no_con unconnected-(U6-IO4-Pad6)
```
### U7  SRV05-4  (SOT-23-6, C7420376, /)
```
    1 IO1_1              passive        /RTD_FORCE_P
    2 VN_2               passive        GND
    3 IO2_3              passive        /RTD_IN_P
    4 IO3_4              passive        /RTD_IN_N
    5 VP_5               passive        +3V3
    6 IO4_6              passive+no_con unconnected-(U7-IO4-Pad6)
```
### U8  W25Q128JVSIQ  (SOIC-8_5.3x5.3mm_P1.27mm, C97521, /)
```
    1 ~{CS}_1            input          /FLASH_CS
    2 DO/IO_{1}_2        bidirectional  /SPI_MISO
    3 ~{WP}/IO_{2}_3     bidirectional  Net-(U8-~{HOLD}/~{RESET}/IO_{3})
    4 GND_4              power_in       GND
    5 DI/IO_{0}_5        bidirectional  /SPI_MOSI
    6 CLK_6              input          /SPI_CLK
    7 ~{HOLD}/~{RESET}/I bidirectional  Net-(U8-~{HOLD}/~{RESET}/IO_{3})
    8 VCC_8              power_in       +3V3
```
### U9  SRV05-4  (SOT-23-6, C7420376, /)
```
    1 IO1_1              passive        /DOOR_REED_EXT
    2 VN_2               passive        GND
    3 IO2_3              passive        /MUTE_BTN_EXT
    4 IO3_4              passive        /TAMPER_SW
    5 VP_5               passive        +3V3
    6 IO4_6              passive        /ONEWIRE_IO
```

## 3. Two-pin parts (pin1 net -- pin2 net)

```
BT1    CR2032           BatteryHolder_MYOUNG_BS-07-A 1:/CR2032_VBAT -- 2:GND
C1     1u               C_0603_1608Metric            1:/ESP_EN -- 2:GND
C2     100n             C_0603_1608Metric            1:/MAINS_SENSE -- 2:GND
C3     100n             C_0603_1608Metric            1:/VBAT_ADC -- 2:GND
C4     100n             C_0603_1608Metric            1:/DOOR_REED -- 2:GND
C5     100n             C_0603_1608Metric            1:/MUTE_BTN -- 2:GND
C6     100n             C_0603_1608Metric            1:/TAMPER_SW -- 2:GND
C7     100n             C_0603_1608Metric            1:/ESP_BOOT -- 2:GND
C8     100n             C_0603_1608Metric            1:+3V3 -- 2:GND
C9     100n             C_0603_1608Metric            1:+3V3 -- 2:GND
C10    100n             C_0603_1608Metric            1:/RTD_AVDD -- 2:GND
C11    100n             C_0603_1608Metric            1:+3V3 -- 2:GND
C12    100n             C_0603_1608Metric            1:/CR2032_VBAT -- 2:GND
C13    100n             C_0603_1608Metric            1:+3V3 -- 2:GND
C14    100n             C_0603_1608Metric            1:Net-(U2-RTDIN+) -- 2:Net-(U2-RTDIN-)
C15    1u               C_0603_1608Metric            1:/VSYS -- 2:GND
C16    1u               C_0603_1608Metric            1:/RTD_AVDD -- 2:GND
C17    10u              C_0603_1608Metric            1:/V_5V_IN -- 2:GND
C18    10u              C_0603_1608Metric            1:/VBAT -- 2:GND
C19    10u              C_0603_1608Metric            1:/VSYS -- 2:GND
C20    22u              C_0805_2012Metric            1:+3V3 -- 2:GND
C21    22u              C_0805_2012Metric            1:+3V3 -- 2:GND
C22    22u              C_0805_2012Metric            1:/VSYS -- 2:GND
C23    1u               C_0603_1608Metric            1:/USB_VBUS -- 2:GND
C24    100n             C_0603_1608Metric            1:/USB_VBUS -- 2:GND
D1     SS34             D_SMA                        1:/VSYS -- 2:/V_5V_IN
D2     B5819W           D_SOD-123                    1:+3V3 -- 2:/MAINS_SENSE
D3     B5819W           D_SOD-123                    1:/VSYS -- 2:/USB_VBUS
D4     SMBJ6.5CA        D_SMB                        1:Net-(D4-A1) -- 2:GND
D5     1N4148WS         D_SOD-323                    1:/VSYS -- 2:Net-(D5-A)
D6     B5819W           D_SOD-123                    1:Net-(D6-K) -- 2:/V_5V_IN
D7     B5819W           D_SOD-123                    1:Net-(D6-K) -- 2:/USB_VBUS
D8     1N4148WS         D_SOD-323                    1:/VSYS -- 2:Net-(D8-A)
D9     SMBJ6.5CA        D_SMB                        1:/USB_VBUS -- 2:GND
FB1    600R@100MHz      L_0603_1608Metric            1:/RTD_AVDD -- 2:+3V3
H1     M3_GND           MountingHole_3.2mm_M3_DIN965 1:GND
H2     M3_GND           MountingHole_3.2mm_M3_DIN965 1:GND
H3     M3_GND           MountingHole_3.2mm_M3_DIN965 1:GND
H4     M3_GND           MountingHole_3.2mm_M3_DIN965 1:GND
J1     5V_IN_EXT        TerminalBlock_Phoenix_PT-1,5 1:Net-(D4-A1) -- 2:GND
J2     BAT_18650        JST_XH_B2B-XH-A_1x02_P2.50mm 1:/VBAT -- 2:GND
J6     DOOR_REED        JST_XH_B2B-XH-A_1x02_P2.50mm 1:/DOOR_REED_EXT -- 2:GND
J7     BUZZER_85DB      PinHeader_1x02_P2.54mm_Verti 1:/VSYS -- 2:Net-(D5-A)
J8     MUTE_EXT         PinHeader_1x02_P2.54mm_Verti 1:/MUTE_BTN_EXT -- 2:GND
J12    EXP_TAMPER       PinHeader_1x02_P2.54mm_Verti 1:/TAMPER_SW -- 2:GND
J13    RELAY_HOOTER     PinHeader_1x02_P2.54mm_Verti 1:/VSYS -- 2:Net-(D8-A)
LED1   PWR_GRN          LED_0805_2012Metric          1:GND -- 2:Net-(LED1-A)
LED2   NET_WHT          LED_0603_1608Metric          1:GND -- 2:Net-(LED2-A)
LED3   ALARM_RED        LED_0603_1608Metric          1:GND -- 2:Net-(LED3-A)
R1     2.2k             R_0603_1608Metric            1:Net-(U5-PROG) -- 2:GND
R2     10k              R_0603_1608Metric            1:/V_5V_IN -- 2:/MAINS_SENSE
R3     15k              R_0603_1608Metric            1:/MAINS_SENSE -- 2:GND
R4     100k             R_0603_1608Metric            1:/VBAT -- 2:/VBAT_ADC
R5     100k             R_0603_1608Metric            1:/VBAT_ADC -- 2:GND
R6     430              R_0603_1608Metric            1:Net-(U2-BIAS) -- 2:Net-(U2-ISENSOR)
R7     10k              R_0603_1608Metric            1:+3V3 -- 2:/ESP_EN
R8     1k               R_0603_1608Metric            1:/DOOR_REED_EXT -- 2:/DOOR_REED
R9     1k               R_0603_1608Metric            1:/MUTE_BTN_EXT -- 2:/MUTE_BTN
R10    100k             R_0603_1608Metric            1:Net-(D6-K) -- 2:GND
R11    10k              R_0603_1608Metric            1:+3V3 -- 2:/DOOR_REED_EXT
R12    10k              R_0603_1608Metric            1:+3V3 -- 2:/MUTE_BTN_EXT
R13    10k              R_0603_1608Metric            1:+3V3 -- 2:/RTD_CS
R14    10k              R_0603_1608Metric            1:+3V3 -- 2:/FLASH_CS
R15    10k              R_0603_1608Metric            1:+3V3 -- 2:/RTC_INT
R16    10k              R_0603_1608Metric            1:+3V3 -- 2:/CHG_STAT
R17    10k              R_0603_1608Metric            1:+3V3 -- 2:/CHG_STDBY
R18    10k              R_0603_1608Metric            1:+3V3 -- 2:/RTD2_CS
R19    10k              R_0603_1608Metric            1:+3V3 -- 2:/TAMPER_SW
R20    100k             R_0603_1608Metric            1:Net-(Q2-G) -- 2:GND
R21    100k             R_0603_1608Metric            1:Net-(Q4-G) -- 2:GND
R22    1k               R_0603_1608Metric            1:/LED_NET -- 2:Net-(LED2-A)
R23    1k               R_0603_1608Metric            1:/LED_ALARM -- 2:Net-(LED3-A)
R24    4.7k             R_0603_1608Metric            1:+3V3 -- 2:Net-(LED1-A)
R25    4.7k             R_0603_1608Metric            1:+3V3 -- 2:/I2C_SDA
R26    4.7k             R_0603_1608Metric            1:+3V3 -- 2:/I2C_SCL
R27    4.7k             R_0603_1608Metric            1:+3V3 -- 2:/ONEWIRE_IO
R28    5.1k             R_0603_1608Metric            1:Net-(J3-CC1) -- 2:GND
R29    5.1k             R_0603_1608Metric            1:Net-(J3-CC2) -- 2:GND
R30    100              R_0603_1608Metric            1:/BUZZER_PWM -- 2:Net-(Q2-G)
R31    100              R_0603_1608Metric            1:/HOOTER_PWM -- 2:Net-(Q4-G)
R32    22               R_0603_1608Metric            1:Net-(U6-IO1) -- 2:/USB_D_N
R33    22               R_0603_1608Metric            1:Net-(U6-IO2) -- 2:/USB_D_P
R34    100              R_0603_1608Metric            1:Net-(U2-RTDIN+) -- 2:/RTD_IN_P
R35    100              R_0603_1608Metric            1:Net-(U2-RTDIN-) -- 2:/RTD_IN_N
R36    10k              R_0603_1608Metric            1:+3V3 -- 2:Net-(U8-~{HOLD}/~{RESET}/IO_{3})
SW1    SW_RST           SW_Push_1P1T_XKB_TS-1187A    1:/ESP_EN -- 2:GND
SW2    SW_BOOT          SW_Push_1P1T_XKB_TS-1187A    1:/ESP_BOOT -- 2:GND
SW3    SW_MUTE          SW_Push_1P1T_XKB_TS-1187A    1:/MUTE_BTN_EXT -- 2:GND
TP1    TP_5V_IN         TestPoint_Pad_D1.5mm         1:/V_5V_IN
TP2    TP_VBAT          TestPoint_Pad_D1.5mm         1:/VBAT
TP3    TP_3V3           TestPoint_Pad_D1.5mm         1:+3V3
TP4    TP_GND           TestPoint_Pad_D1.5mm         1:GND
TP5    TP_MAINS         TestPoint_Pad_D1.5mm         1:/MAINS_SENSE
TP6    TP_SCK           TestPoint_Pad_D1.5mm         1:/SPI_CLK
TP7    TP_SDA           TestPoint_Pad_D1.5mm         1:/I2C_SDA
TP8    TP_TX0           TestPoint_Pad_D1.5mm         1:/UART0_TX
TP9    TP_RX0           TestPoint_Pad_D1.5mm         1:/UART0_RX
```

## 4. Power and ground nets

```
+3V3  [34 nodes]  C x6, D x1, FB x1, J x3, R x15, TP x1, U x7
    IC pins: U1.2(3V3_2), U2.19(DVDD_19), U3.2(VCC_2), U4.5(OUT_5), U7.5(VP_5), U8.8(VCC_8), U9.5(VP_5)
/CR2032_VBAT  [3]  BT1.1(+_1), C12.1, U3.14(VBAT_14)
/RTD_AVDD  [4]  C10.1, C16.1, FB1.1, U2.20(VDD_20)
/RTD_IN_N  [4]  J4.3(Pin_3_3), R35.2, U2.9(FORCE-_9), U7.4(IO3_4)
/USB_VBUS  [10]  C23.1, C24.1, D3.2(A_2), D7.2(A_2), D9.1(A1_1), J3.A4(VBUS_A4), J3.A9(VBUS_A9), J3.B4(VBUS_B4), J3.B9(VBUS_B9), U6.5(VP_5)
/VBAT  [6]  C18.1, J2.1(Pin_1_1), Q1.3(D_3), R4.1, TP2.1(1_1), U5.5(BAT_5)
/VBAT_ADC  [4]  C3.1, R4.2, R5.1, U1.4(IO4_4)
/VSYS  [13]  C15.1, C19.1, C22.1, D1.1(K_1), D3.1(K_1), D5.1(K_1), D8.1(K_1), J7.1(Pin_1_1), J10.1(Pin_1_1), J13.1(Pin_1_1), Q1.2(S_2), U4.1(IN_1), U4.3(EN_3)
/V_5V_IN  [8]  C17.1, D1.2(A_2), D6.2(A_2), Q3.2(S_2), R2.1, TP1.1(1_1), U5.4(V_{CC}_4), U5.8(CE_8)
GND  [86 nodes]  BT x1, C x23, D x2, H x4, J x14, LED x3, Q x3, R x8, SW x3, TP x1, U x24
    IC pins: BT1.2(-_2), H1.1(1_1), H2.1(1_1), H3.1(1_1), H4.1(1_1), LED1.1(K_1), LED2.1(K_1), LED3.1(K_1), Q2.2(S_2), Q3.1(G_1), Q4.2(S_2), SW1.2(2_2), SW2.2(2_2), SW3.2(2_2), U1.1(GND_1), U1.40(GND_40), U1.41(GND_41), U2.10(GND_10), U2.15(DGND_15), U2.16(GND_16), U2.21(GND_21), U3.10(GND_10), U3.11(GND_11), U3.12(GND_12), U3.13(GND_13), U3.5(GND_5), U3.6(GND_6), U3.7(GND_7), U3.8(GND_8), U3.9(GND_9), U4.2(GND_2), U5.1(TEMP_1), U5.3(GND_3), U5.9(EPAD_9), U6.2(VN_2), U7.2(VN_2), U8.4(GND_4), U9.2(VN_2)
Net-(U2-BIAS)  [3]  R6.1, U2.1(BIAS_1), U2.2(REFIN+_2)
```

## 5. Signal nets

```
/BUZZER_PWM  [2]  R30.1, U1.9(IO16_9)
/CHG_STAT  [3]  R16.2, U1.39(IO1_39), U5.7(~{CHRG}_7)
/CHG_STDBY  [3]  R17.2, U1.38(IO2_38), U5.6(~{STDBY}_6)
/DOOR_REED  [3]  C4.1, R8.2, U1.6(IO6_6)
/DOOR_REED_EXT  [4]  J6.1(Pin_1_1), R8.1, R11.2, U9.1(IO1_1)
/ESP_BOOT  [3]  C7.1, SW2.1(1_1), U1.27(IO0_27)
/ESP_EN  [4]  C1.1, R7.2, SW1.1(1_1), U1.3(EN_3)
/FLASH_CS  [3]  R14.2, U1.22(IO14_22), U8.1(~{CS}_1)
/HOOTER_PWM  [2]  R31.1, U1.35(IO42_35)
/I2C_SCL  [4]  J5.3(Pin_3_3), R26.2, U1.11(IO18_11), U3.16(SCL_16)
/I2C_SDA  [5]  J5.4(Pin_4_4), R25.2, TP7.1(1_1), U1.12(IO8_12), U3.15(SDA_15)
/LED_ALARM  [2]  R23.1, U1.23(IO21_23)
/LED_NET  [2]  R22.1, U1.10(IO17_10)
/MAINS_SENSE  [6]  C2.1, D2.2(A_2), R2.2, R3.1, TP5.1(1_1), U1.5(IO5_5)
/MUTE_BTN  [3]  C5.1, R9.2, U1.8(IO15_8)
/MUTE_BTN_EXT  [5]  J8.1(Pin_1_1), R9.1, R12.2, SW3.1(1_1), U9.3(IO2_3)
/ONEWIRE_IO  [4]  J11.2(Pin_2_2), R27.2, U1.25(IO48_25), U9.6(IO4_6)
/RTC_INT  [3]  R15.2, U1.7(IO7_7), U3.3(~{INT}/SQW_3)
/RTD2_CS  [3]  J9.6(Pin_6_6), R18.2, U1.31(IO38_31)
/RTD2_DRDY  [2]  J9.7(Pin_7_7), U1.32(IO39_32)
/RTD_CS  [3]  R13.2, U1.18(IO10_18), U2.13(~{CS}_13)
/RTD_DRDY  [2]  U1.17(IO9_17), U2.18(~{DRDY}_18)
/RTD_FORCE_P  [4]  J4.1(Pin_1_1), U2.5(FORCE+_5), U2.6(FORCE2_6), U7.1(IO1_1)
/RTD_IN_P  [3]  J4.2(Pin_2_2), R34.2, U7.3(IO2_3)
/SPI_CLK  [5]  J9.5(Pin_5_5), TP6.1(1_1), U1.20(IO12_20), U2.12(SCLK_12), U8.6(CLK_6)
/SPI_MISO  [4]  J9.4(Pin_4_4), U1.21(IO13_21), U2.14(SDO_14), U8.2(DO/IO_{1}_2)
/SPI_MOSI  [4]  J9.3(Pin_3_3), U1.19(IO11_19), U2.11(SDI_11), U8.5(DI/IO_{0}_5)
/TAMPER_SW  [5]  C6.1, J12.1(Pin_1_1), R19.2, U1.24(IO47_24), U9.4(IO3_4)
/UART0_RX  [2]  TP9.1(1_1), U1.36(RXD0_36)
/UART0_TX  [2]  TP8.1(1_1), U1.37(TXD0_37)
/UART1_RX  [2]  J10.4(Pin_4_4), U1.34(IO41_34)
/UART1_TX  [2]  J10.3(Pin_3_3), U1.33(IO40_33)
/USB_D_N  [2]  R32.2, U1.13(USB_D-_13)
/USB_D_P  [2]  R33.2, U1.14(USB_D+_14)
Net-(D4-A1)  [3]  D4.1(A1_1), J1.1(Pin_1_1), Q3.3(D_3)
Net-(D5-A)  [3]  D5.2(A_2), J7.2(Pin_2_2), Q2.3(D_3)
Net-(D6-K)  [4]  D6.1(K_1), D7.1(K_1), Q1.1(G_1), R10.1
Net-(D8-A)  [3]  D8.2(A_2), J13.2(Pin_2_2), Q4.3(D_3)
Net-(J3-CC1)  [2]  J3.A5(CC1_A5), R28.1
Net-(J3-CC2)  [2]  J3.B5(CC2_B5), R29.1
Net-(LED1-A)  [2]  LED1.2(A_2), R24.2
Net-(LED2-A)  [2]  LED2.2(A_2), R22.2
Net-(LED3-A)  [2]  LED3.2(A_2), R23.2
Net-(Q2-G)  [3]  Q2.1(G_1), R20.1, R30.2
Net-(Q4-G)  [3]  Q4.1(G_1), R21.1, R31.2
Net-(U2-ISENSOR)  [3]  R6.2, U2.3(REFIN-_3), U2.4(ISENSOR_4)
Net-(U2-RTDIN+)  [3]  C14.1, R34.1, U2.7(RTDIN+_7)
Net-(U2-RTDIN-)  [3]  C14.2, R35.1, U2.8(RTDIN-_8)
Net-(U5-PROG)  [2]  R1.1, U5.2(PROG_2)
Net-(U6-IO1)  [4]  J3.A7(D-_A7), J3.B7(D-_B7), R32.1, U6.1(IO1_1)
Net-(U6-IO2)  [4]  J3.A6(D+_A6), J3.B6(D+_B6), R33.1, U6.3(IO2_3)
Net-(U8-~{HOLD}/~{RESET}/IO_{3})  [3]  R36.2, U8.3(~{WP}/IO_{2}_3), U8.7(~{HOLD}/~{RESET}/IO_{3}_7)
```

## 6. Single-node / unconnected nets

```
unconnected-(J3-SBU1-PadA8)  [1]  J3.A8(SBU1_A8)
unconnected-(J3-SBU2-PadB8)  [1]  J3.B8(SBU2_B8)
unconnected-(U1-IO3-Pad15)  [1]  U1.15(IO3_15)
unconnected-(U1-IO35-Pad28)  [1]  U1.28(IO35_28)
unconnected-(U1-IO36-Pad29)  [1]  U1.29(IO36_29)
unconnected-(U1-IO37-Pad30)  [1]  U1.30(IO37_30)
unconnected-(U1-IO45-Pad26)  [1]  U1.26(IO45_26)
unconnected-(U1-IO46-Pad16)  [1]  U1.16(IO46_16)
unconnected-(U2-NC-Pad17)  [1]  U2.17(NC_17)
unconnected-(U3-32KHZ-Pad1)  [1]  U3.1(32KHZ_1)
unconnected-(U3-~{RST}-Pad4)  [1]  U3.4(~{RST}_4)
unconnected-(U4-NC-Pad4)  [1]  U4.4(NC_4)
unconnected-(U6-IO3-Pad4)  [1]  U6.4(IO3_4)
unconnected-(U6-IO4-Pad6)  [1]  U6.6(IO4_6)
unconnected-(U7-IO4-Pad6)  [1]  U7.6(IO4_6)
```

## 7. Pin audits (confirm each against the datasheet)

### Power/ground pins on an unconnected or single-node net

- none

### Enable / select / reset pins tied to a rail

- U4.3 EN (no bar in the symbol - check the datasheet polarity) tied to /VSYS
- U5.8 CE (no bar in the symbol - check the datasheet polarity) tied to /V_5V_IN

### Data direction (DI/DO, TX/RX, MOSI/MISO, numbered data lines)

- none flagged - still trace every serial/memory/UART line driver to receiver against both datasheets

### Control lines between ICs with no pull (reset-state decision needed)

- none flagged (names are a prompt: also check unnamed strobes and selects)

### BOM parts with no datasheet link

- 0 of 90: none

### LED series resistor power

- none found (set "rail_voltages" in review_config.json for rails whose name has no voltage)
