#!/usr/bin/env python3
"""Generate Gemini_project.kicad_sch for SKR Tek Cold-Chain Compliance Auditor V1.0."""
import os
import sys

sys.path.insert(0, r"C:\Users\shrir\.gemini\skills\kicad-pcb-workflow\scripts")
from schgen import Sch, kicad_symbol_dir, snap

PROJ_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_SCH = os.path.join(PROJ_DIR, "Gemini_project.kicad_sch")

# LCSC Datasheet URL helper
def ds_url(lcsc):
    return f"https://www.lcsc.com/datasheet/{lcsc}.pdf"

def mk_fields(mpn, mfr, desc="", ds="", note=""):
    f = {"MPN": mpn, "Manufacturer": mfr}
    if desc:
        f["Description"] = desc
    if ds:
        f["Datasheet"] = ds
    if note:
        f["BOM Comments"] = note
    return f

def main():
    sdir = kicad_symbol_dir()
    s = Sch(
        "Gemini_project",
        paper="A2",
        title="SKR Tek Cold-Chain Compliance Auditor V1.0 (Wi-Fi Edition)",
        rev="1.0",
        date="2026-12-04",
    )
    for lib in (
        "Device",
        "power",
        "RF_Module",
        "Sensor_Temperature",
        "Timer_RTC",
        "Battery_Management",
        "Memory_Flash",
        "Regulator_Linear",
        "Power_Protection",
        "Connector",
        "Connector_Generic",
        "Transistor_FET",
        "Switch",
        "Mechanical",
    ):
        s.lib(lib, os.path.join(sdir, f"{lib}.kicad_sym"))

    # Helper wrappers for standardized 0603/0805 Basic passives
    FP_R0603 = "Resistor_SMD:R_0603_1608Metric"
    FP_C0603 = "Capacitor_SMD:C_0603_1608Metric"
    FP_C0805 = "Capacitor_SMD:C_0805_2012Metric"

    RES_BASIC = {
        "10k": ("C25804", "0603WAF1002T5E", "UNI-ROYAL", "10k 1% 100mW 0603"),
        "15k": ("C22809", "0603WAF1502T5E", "UNI-ROYAL", "15k 1% 100mW 0603"),
        "100k": ("C25803", "0603WAF1003T5E", "UNI-ROYAL", "100k 1% 100mW 0603"),
        "1k": ("C21190", "0603WAF1001T5E", "UNI-ROYAL", "1k 1% 100mW 0603"),
        "4.7k": ("C23162", "0603WAF4701T5E", "UNI-ROYAL", "4.7k 1% 100mW 0603"),
        "5.1k": ("C23186", "0603WAF5101T5E", "UNI-ROYAL", "5.1k 1% 100mW 0603"),
        "2.2k": ("C4190", "0603WAF2201T5E", "UNI-ROYAL", "2.2k 1% 100mW 0603"),
        "100": ("C22775", "0603WAF1000T5E", "UNI-ROYAL", "100R 1% 100mW 0603"),
        "22": ("C23345", "0603WAF220JT5E", "UNI-ROYAL", "22R 1% 100mW 0603"),
    }
    CAP_BASIC = {
        "100n": (FP_C0603, "C14663", "CC0603KRX7R9BB104", "YAGEO", "100nF 50V X7R 10% 0603"),
        "1u": (FP_C0603, "C15849", "CL10A105KB8NNNC", "Samsung", "1uF 50V X5R 10% 0603"),
        "10u": (FP_C0603, "C96446", "CL10A106MA8NRNC", "Samsung", "10uF 25V X5R 20% 0603"),
        "22u": (FP_C0805, "C45783", "CL21A226MAQNNNE", "Samsung", "22uF 25V X5R 20% 0805"),
    }

    def add_r(ref, val, x, y, rot=0):
        lcsc, mpn, mfr, desc = RES_BASIC[val]
        return s.add("Device:R", ref, val, x, y, rot=rot, footprint=FP_R0603, lcsc=lcsc,
                     fields=mk_fields(mpn, mfr, desc, ds_url(lcsc)))

    def add_c(ref, val, x, y, rot=0):
        fp, lcsc, mpn, mfr, desc = CAP_BASIC[val]
        return s.add("Device:C", ref, val, x, y, rot=rot, footprint=fp, lcsc=lcsc,
                     fields=mk_fields(mpn, mfr, desc, ds_url(lcsc)))

    def add_gnd(x, y):
        return s.power("GND", x, y)

    flg_counter = [0]
    def add_pwr_flag(x, y):
        flg_counter[0] += 1
        return s.add("power:PWR_FLAG", f"#FLG{flg_counter[0]:02d}", "PWR_FLAG", x, y,
                     in_bom=False, in_pos_files=False)

    # =========================================================================
    # BLOCK 1: 5V INPUT PROTECTION, MAINS_SENSE, TP4056 CHARGER, LOAD-SHARE, 3V3 LDO
    # Origin area: x = 25..220, y = 25..195
    # =========================================================================
    s.text("1. POWER INPUT, MAINS SENSE, 18650 CHARGER & 3.3V LDO", 25.4, 20.32, size=2.54, bold=True)

    # J1: External 5V/2A Screw Terminal (DNP) — route left and around body (no body cross)
    j1 = s.add("Connector_Generic:Conn_01x02", "J1", "5V_IN_EXT", 33.02, 50.8,
               footprint="TerminalBlock_Phoenix:TerminalBlock_Phoenix_PT-1,5-2-3.5-H_1x02_P3.50mm_Horizontal",
               dnp=True, fields=mk_fields("PT-1.5/2-3.5-H", "Phoenix", "2-pin 3.5mm 5V Input (DNP Hand-Solder)", "https://www.phoenixcontact.com", "DNP - Hand-Solder THT"))
    # D4: SMBJ6.5CA TVS at J1 (rot=270 -> pin 1 top, pin 2 bot)
    d4 = s.add("Device:D_TVS", "D4", "SMBJ6.5CA", 48.26, 58.42, rot=270,
               footprint="Diode_SMD:D_SMB", lcsc="C7420377",
               fields=mk_fields("SMBJ6.5CA", "MDD", "6.5V 600W Bidir TVS SMB", ds_url("C7420377")))
    # Q3: AO3401A Reverse-Polarity P-FET (rot=90 -> D=(-5.08,-2.54), S=(+5.08,-2.54), G=(0,+5.08))
    q3 = s.add("Transistor_FET:AO3401A", "Q3", "AO3401A", 66.04, 48.26, rot=90,
               footprint="Package_TO_SOT_SMD:SOT-23", lcsc="C15127",
               fields=mk_fields("AO3401A", "Alpha & Omega", "30V 4A P-MOSFET Reverse-Polarity", ds_url("C15127")))
    s.wire(j1.p(1), (22.86, j1.p(1)[1]), (22.86, 40.64), (48.26, 40.64), (48.26, 45.72), q3.p("D"))
    s.wire((48.26, 45.72), d4.p(1))
    s.tap((48.26, 45.72))
    s.wire(j1.p(2), (22.86, j1.p(2)[1]), (22.86, 68.58), (48.26, 68.58))
    s.wire(d4.p(2), (48.26, 68.58))
    add_gnd(48.26, 68.58)
    add_pwr_flag(53.34, 68.58)
    s.wire((53.34, 68.58), (48.26, 68.58))
    s.tap((48.26, 68.58))
    s.wire(q3.p("G"), (q3.p("G")[0], 60.96))
    add_gnd(q3.p("G")[0], 60.96)

    # V_5V_IN rail from Q3.S
    s.wire(q3.p("S"), (86.36, q3.p("S")[1]))
    s.label("V_5V_IN", 86.36, q3.p("S")[1])
    add_pwr_flag(81.28, q3.p("S")[1] - 5.08)
    s.wire((81.28, q3.p("S")[1] - 5.08), (81.28, q3.p("S")[1]))
    s.tap((81.28, q3.p("S")[1]))

    # D1: SS34 Schottky (V_5V_IN -> VSYS)
    # D_Schottky at rot=180: A is LEFT (-3.81), K is RIGHT (+3.81)
    d1 = s.add("Device:D_Schottky", "D1", "SS34", 99.06, 45.72, rot=180,
               footprint="Diode_SMD:D_SMA", lcsc="C8678",
               fields=mk_fields("SS34", "MDD", "40V 3A Schottky SMA", ds_url("C8678")))
    s.wire((86.36, q3.p("S")[1]), d1.p("A"))
    s.wire(d1.p("K"), (127.0, d1.p("K")[1]))
    s.label("VSYS", 127.0, d1.p("K")[1])
    add_pwr_flag(119.38, d1.p("K")[1] - 5.08)
    s.wire((119.38, d1.p("K")[1] - 5.08), (119.38, d1.p("K")[1]))
    s.tap((119.38, d1.p("K")[1]))

    # MAINS_SENSE divider (strictly upstream of D1!) + D2 B5819W clamp to +3V3 + C2 100nF
    r2 = add_r("R2", "10k", 33.02, 91.44, rot=0)
    r3 = add_r("R3", "15k", 33.02, 106.68, rot=0)
    c2 = add_c("C2", "100n", 45.72, 106.68, rot=0)
    # D2 B5819W: A (pin 2) to MAINS_SENSE, K (pin 1) to +3V3 -> rot=270 puts A bottom, K top!
    d2 = s.add("Device:D_Schottky", "D2", "B5819W", 58.42, 91.44, rot=270,
               footprint="Diode_SMD:D_SOD-123", lcsc="C8598",
               fields=mk_fields("B5819W SL", "SLKOR", "40V 1A Schottky Clamp SOD-123", ds_url("C8598")))
    s.wire((33.02, 83.82), r2.p(1))
    s.label("V_5V_IN", 33.02, 83.82)
    s.wire(r2.p(2), r3.p(1))
    s.wire(r3.p(2), (33.02, 114.3))
    add_gnd(33.02, 114.3)
    s.wire((33.02, 99.06), (68.58, 99.06))
    s.tap((33.02, 99.06))
    s.wire(c2.p(1), (45.72, 99.06))
    s.tap((45.72, 99.06))
    s.wire(c2.p(2), (45.72, 114.3))
    add_gnd(45.72, 114.3)
    s.wire(d2.p("A"), (58.42, 99.06))
    s.tap((58.42, 99.06))
    s.power("+3V3", d2.p("K")[0], d2.p("K")[1])
    s.label("MAINS_SENSE", 68.58, 99.06)

    # Q1: AO3401A Load-Sharing P-FET + D6/D7 B5819W Gate OR + R10 100k PD
    q1 = s.add("Transistor_FET:AO3401A", "Q1", "AO3401A", 114.3, 68.58, rot=270,
               footprint="Package_TO_SOT_SMD:SOT-23", lcsc="C15127",
               fields=mk_fields("AO3401A", "Alpha & Omega", "30V 4A P-MOSFET Load-Sharing", ds_url("C15127")))
    # Check Q1 pin coords at rot=270: D is RIGHT (+5.08), S is LEFT (-5.08), G is TOP (-5.08 up)!
    # Let's verify: S goes to VSYS, D goes to VBAT!
    s.wire(q1.p("S"), (114.3 + 5.08, 45.72) if False else (q1.p("S")[0], 45.72))
    s.tap((q1.p("S")[0], 45.72))
    s.wire(q1.p("D"), (134.62, q1.p("D")[1]))
    s.label("VBAT", 134.62, q1.p("D")[1])

    # Gate OR: D6 (V_5V_IN -> Q1_GATE), D7 (USB_VBUS -> Q1_GATE), R10 (100k to GND)
    d6 = s.add("Device:D_Schottky", "D6", "B5819W", 91.44, 86.36, rot=180,
               footprint="Diode_SMD:D_SOD-123", lcsc="C8598",
               fields=mk_fields("B5819W SL", "SLKOR", "40V 1A Schottky SOD-123", ds_url("C8598")))
    d7 = s.add("Device:D_Schottky", "D7", "B5819W", 91.44, 96.52, rot=180,
               footprint="Diode_SMD:D_SOD-123", lcsc="C8598",
               fields=mk_fields("B5819W SL", "SLKOR", "40V 1A Schottky SOD-123", ds_url("C8598")))
    r10 = add_r("R10", "100k", 104.14, 106.68, rot=0)
    s.wire((81.28, 86.36), d6.p("A"))
    s.label("V_5V_IN", 81.28, 86.36)
    s.wire((81.28, 96.52), d7.p("A"))
    s.label("USB_VBUS", 81.28, 96.52)
    s.wire(d6.p("K"), (104.14, 86.36), (104.14, 96.52))
    s.wire(d7.p("K"), (104.14, 96.52))
    s.wire((104.14, 96.52), r10.p(1))
    s.wire(r10.p(2), (104.14, 114.3))
    add_gnd(104.14, 114.3)
    s.wire((104.14, 86.36), (104.14, 58.42), (q1.p("G")[0], 58.42), q1.p("G"))
    s.tap((104.14, 86.36))

    # U5: TP4056-42-ESOP8 Li-Ion Charger
    u5 = s.add("Battery_Management:TP4056-42-ESOP8", "U5", "TP4056-42-ESOP8", 162.56, 68.58,
               footprint="Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.3mm", lcsc="C16581",
               fields=mk_fields("TP4056-42-ESOP8", "TPOWER", "1A Linear Li-Ion Charger ESOP-8", ds_url("C16581")))
    c17 = add_c("C17", "10u", 147.32, 48.26, rot=0)
    s.wire((147.32, 43.18), (162.56, 43.18), u5.p(4))  # V_{CC}
    s.label("V_5V_IN", 147.32, 43.18)
    s.wire(c17.p(1), (147.32, 43.18))
    s.tap((147.32, 43.18))
    s.wire(c17.p(2), (147.32, 55.88))
    add_gnd(147.32, 55.88)
    # CE (pin 8) -> V_5V_IN
    s.wire(u5.p(8), (147.32, u5.p(8)[1]))
    s.label("V_5V_IN", 147.32, u5.p(8)[1])
    # CHRG (pin 7), STDBY (pin 6)
    s.wire(u5.p(7), (142.24, u5.p(7)[1]))
    s.label("CHG_STAT", 142.24, u5.p(7)[1])
    s.wire(u5.p(6), (142.24, u5.p(6)[1]))
    s.label("CHG_STDBY", 142.24, u5.p(6)[1])
    # GND (pin 3) & EPAD (pin 9) -> GND
    s.wire(u5.p(3), (162.56, 86.36))
    s.wire(u5.p(9), (u5.p(9)[0], 86.36), (162.56, 86.36))
    add_gnd(162.56, 86.36)
    # TEMP (pin 1) -> GND
    s.wire(u5.p(1), (177.8, u5.p(1)[1]), (177.8, 86.36))
    add_gnd(177.8, 86.36)
    # PROG (pin 2) -> R1 2.2k -> GND
    r1 = add_r("R1", "2.2k", 185.42, 76.2, rot=0)
    s.wire(u5.p(2), (185.42, u5.p(2)[1]), r1.p(1))
    s.wire(r1.p(2), (185.42, 86.36))
    add_gnd(185.42, 86.36)
    # BAT (pin 5) -> VBAT + C18 10uF + J2 JST-XH (DNP)
    c18 = add_c("C18", "10u", 190.5, 53.34, rot=0)
    j2 = s.add("Connector_Generic:Conn_01x02", "J2", "BAT_18650", 205.74, 53.34,
               footprint="Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical",
               dnp=True, fields=mk_fields("B2B-XH-A", "JST", "2-pin JST-XH Protected 18650 (DNP Hand-Solder)", "https://www.jst-mfg.com", "DNP - Hand-Solder THT"))
    s.wire(u5.p(5), (180.34, u5.p(5)[1]), (180.34, 45.72), (195.58, 45.72), (195.58, j2.p(1)[1]), j2.p(1))
    s.label("VBAT", 182.88, 45.72)
    s.wire(c18.p(1), (190.5, 45.72))
    s.tap((190.5, 45.72))
    s.wire(c18.p(2), (190.5, 60.96))
    add_gnd(190.5, 60.96)
    s.wire(j2.p(2), (j2.p(2)[0], 60.96))
    add_gnd(j2.p(2)[0], 60.96)

    # VBAT_ADC divider (R4=100k, R5=100k, C3=100n)
    r4 = add_r("R4", "100k", 147.32, 106.68, rot=0)
    r5 = add_r("R5", "100k", 147.32, 121.92, rot=0)
    c3 = add_c("C3", "100n", 157.48, 121.92, rot=0)
    s.wire((147.32, 99.06), r4.p(1))
    s.label("VBAT", 147.32, 99.06)
    s.wire(r4.p(2), r5.p(1))
    s.wire(r5.p(2), (147.32, 129.54))
    add_gnd(147.32, 129.54)
    s.wire((147.32, 114.3), (167.64, 114.3))
    s.tap((147.32, 114.3))
    s.wire(c3.p(1), (157.48, 114.3))
    s.tap((157.48, 114.3))
    s.wire(c3.p(2), (157.48, 129.54))
    add_gnd(157.48, 129.54)
    s.label("VBAT_ADC", 167.64, 114.3)

    # U4: TLV75733PDBVR 1A 3.3V LDO + VSYS bulk (C15, C19, C22) + +3V3 bulk (C20, C21)
    u4 = s.add("Regulator_Linear:TLV75733PDBV", "U4", "TLV75733PDBVR", 121.92, 149.86,
               footprint="Package_TO_SOT_SMD:SOT-23-5", lcsc="C485517",
               fields=mk_fields("TLV75733PDBVR", "Texas Instruments", "1A 3.3V Low-Iq LDO SOT-23-5", ds_url("C485517")))
    c22 = add_c("C22", "22u", 86.36, 152.4, rot=0)
    c19 = add_c("C19", "10u", 96.52, 152.4, rot=0)
    c15 = add_c("C15", "1u", 106.68, 152.4, rot=0)
    s.wire((81.28, 142.24), (109.22, 142.24), (109.22, u4.p(1)[1]), u4.p(1))
    s.label("VSYS", 81.28, 142.24)
    # EN (pin 3) tied to IN
    s.wire(u4.p(3), (109.22, u4.p(3)[1]), (109.22, u4.p(1)[1]))
    s.tap((109.22, u4.p(1)[1]))
    for cx, cp in ((86.36, c22), (96.52, c19), (106.68, c15)):
        s.wire(cp.p(1), (cx, 142.24))
        s.tap((cx, 142.24))
        s.wire(cp.p(2), (cx, 162.56))
        add_gnd(cx, 162.56)
    s.wire(u4.p(2), (u4.p(2)[0], 162.56))
    add_gnd(u4.p(2)[0], 162.56)
    s.nc(u4.p(4))
    c20 = add_c("C20", "22u", 142.24, 152.4, rot=0)
    c21 = add_c("C21", "22u", 152.4, 152.4, rot=0)
    s.wire(u4.p(5), (137.16, u4.p(5)[1]), (137.16, 142.24), (160.02, 142.24))
    s.power("+3V3", 160.02, 142.24)
    for cx, cp in ((142.24, c20), (152.4, c21)):
        s.wire(cp.p(1), (cx, 142.24))
        s.tap((cx, 142.24))
        s.wire(cp.p(2), (cx, 162.56))
        add_gnd(cx, 162.56)

    # =========================================================================
    # BLOCK 2: USB-C FLASHING, ESD, EN/BOOT BUTTONS, STATUS LEDs, TEST POINTS, HOLES
    # Origin area: x = 25..220, y = 185..390
    # =========================================================================
    s.text("2. USB-C BENCH FLASHING, RESET/BOOT, STATUS LEDs & TEST POINTS", 25.4, 180.34, size=2.54, bold=True)

    j3 = s.add("Connector:USB_C_Receptacle_USB2.0_16P", "J3", "TYPE-C-31-M-12", 45.72, 226.06,
               footprint="Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12", lcsc="C165948",
               fields=mk_fields("TYPE-C-31-M-12", "HRO", "16-Pin USB 2.0 Type-C Receptacle", ds_url("C165948")))
    # VBUS -> USB_VBUS + D3 B5819W -> VSYS
    d3 = s.add("Device:D_Schottky", "D3", "B5819W", 81.28, 198.12, rot=180,
               footprint="Diode_SMD:D_SOD-123", lcsc="C8598",
               fields=mk_fields("B5819W SL", "SLKOR", "40V 1A Schottky USB Isolation", ds_url("C8598")))
    s.wire(j3.p("A4"), (68.58, j3.p("A4")[1]), (68.58, 198.12), d3.p("A"))
    s.label("USB_VBUS", 73.66, 198.12)
    s.wire(d3.p("K"), (91.44, 198.12))
    s.label("VSYS", 91.44, 198.12)

    # USB_VBUS Protection & Decoupling: D9 SMBJ6.5CA + C23 1uF + C24 100nF (all Basic $0 fee)
    d9 = s.add("Device:D_TVS", "D9", "SMBJ6.5CA", 114.3, 198.12, rot=270,
               footprint="Diode_SMD:D_SMB", lcsc="C7420377",
               fields=mk_fields("SMBJ6.5CA", "MDD", "6.5V 600W Bidir TVS USB VBUS SMB", ds_url("C7420377")))
    c23 = add_c("C23", "1u", 124.46, 198.12, rot=0)
    c24 = add_c("C24", "100n", 134.62, 198.12, rot=0)
    s.wire((104.14, 190.5), (134.62, 190.5))
    s.label("USB_VBUS", 104.14, 190.5)
    add_pwr_flag(104.14, 185.42)
    s.wire((104.14, 185.42), (104.14, 190.5))
    s.wire(d9.p(1), (114.3, 190.5))
    s.tap((114.3, 190.5))
    s.wire(c23.p(1), (124.46, 190.5))
    s.tap((124.46, 190.5))
    s.wire(c24.p(1), (134.62, 190.5))
    for gx, gp in ((114.3, d9.p(2)), (124.46, c23.p(2)), (134.62, c24.p(2))):
        s.wire(gp, (gx, 208.28))
        add_gnd(gx, 208.28)

    # CC1 (A5) & CC2 (B5) -> R28, R29 5.1k to GND
    r28 = add_r("R28", "5.1k", 76.2, 215.9, rot=90)
    r29 = add_r("R29", "5.1k", 76.2, 220.98, rot=90)
    s.wire(j3.p("A5"), r28.p(1))
    s.wire(j3.p("B5"), (68.58, j3.p("B5")[1]), (68.58, 220.98), r29.p(1))
    s.wire(r28.p(2), (83.82, 215.9), (83.82, 226.06))
    s.wire(r29.p(2), (83.82, 220.98))
    s.tap((83.82, 220.98))
    add_gnd(83.82, 226.06)

    # SBU1/SBU2 NC
    s.nc(j3.p("A8"))
    s.nc(j3.p("B8"))
    # GND & SHIELD -> GND
    s.wire(j3.p("A1"), (45.72, 254.0))
    s.wire(j3.p("SH"), (j3.p("SH")[0], 254.0), (45.72, 254.0))
    add_gnd(45.72, 254.0)

    # USB D+ (A6+B6) & D- (A7+B7) -> U6 SRV05-4 -> R32/R33 22R -> USB_D_N / USB_D_P
    u6 = s.add("Power_Protection:SRV05-4", "U6", "SRV05-4", 104.14, 251.46,
               footprint="Package_TO_SOT_SMD:SOT-23-6", lcsc="C7420376",
               fields=mk_fields("SRV05-4", "Hongjiacheng", "5V 1pF 4-ch ESD SOT-23-6L", ds_url("C7420376")))
    r32 = add_r("R32", "22", 129.54, 223.52, rot=90)
    r33 = add_r("R33", "22", 129.54, 231.14, rot=90)
    # D- from J3.A7+B7 to U6.IO1 (pin 1) and R32.1
    s.wire(j3.p("A7"), (88.9, j3.p("A7")[1]), (88.9, u6.p(1)[1]), u6.p(1))
    s.wire(j3.p("B7"), (63.5, j3.p("B7")[1]), (63.5, j3.p("A7")[1]))
    s.tap((63.5, j3.p("A7")[1]))
    s.wire((88.9, 223.52), r32.p(1))
    s.tap((88.9, 223.52))
    s.wire(r32.p(2), (139.7, 223.52))
    s.label("USB_D_N", 139.7, 223.52)
    # D+ from J3.A6+B6 to U6.IO2 (pin 3) and R33.1
    s.wire(j3.p("B6"), (86.36, j3.p("B6")[1]), (86.36, u6.p(3)[1]), u6.p(3))
    s.wire(j3.p("A6"), (63.5, j3.p("A6")[1]), (63.5, j3.p("B6")[1]))
    s.tap((63.5, j3.p("B6")[1]))
    s.wire((86.36, 231.14), r33.p(1))
    s.tap((86.36, 231.14))
    s.wire(r33.p(2), (139.7, 231.14))
    s.label("USB_D_P", 139.7, 231.14)
    # U6 VP (pin 5) -> USB_VBUS, VN (pin 2) -> GND, IO3/IO4 (4,6) -> NC
    s.label("USB_VBUS", u6.p(5)[0], u6.p(5)[1])
    s.wire(u6.p(2), (104.14, 269.24))
    add_gnd(104.14, 269.24)
    s.nc(u6.p(4))
    s.nc(u6.p(6))

    # EN/RST RC + SW1, BOOT + SW2 + C7
    r7 = add_r("R7", "10k", 33.02, 281.94, rot=0)
    c1 = add_c("C1", "1u", 33.02, 297.18, rot=0)
    sw1 = s.add("Switch:SW_Push", "SW1", "SW_RST", 48.26, 297.18, rot=270,
                footprint="Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A", lcsc="C318884",
                fields=mk_fields("TS-1187A-B-A-B", "XKB", "SMD Tactile Switch 5.1x5.1mm", ds_url("C318884")))
    s.power("+3V3", r7.p(1)[0], r7.p(1)[1])
    s.wire(r7.p(2), c1.p(1))
    s.wire((33.02, 289.56), (55.88, 289.56))
    s.tap((33.02, 289.56))
    s.wire(sw1.p(1), (48.26, 289.56))
    s.tap((48.26, 289.56))
    s.wire(c1.p(2), (33.02, 307.34))
    add_gnd(33.02, 307.34)
    s.wire(sw1.p(2), (48.26, 307.34))
    add_gnd(48.26, 307.34)
    s.label("ESP_EN", 55.88, 289.56)

    c7 = add_c("C7", "100n", 76.2, 297.18, rot=0)
    sw2 = s.add("Switch:SW_Push", "SW2", "SW_BOOT", 88.9, 297.18, rot=270,
                footprint="Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A", lcsc="C318884",
                fields=mk_fields("TS-1187A-B-A-B", "XKB", "SMD Tactile Switch 5.1x5.1mm", ds_url("C318884")))
    s.wire(c7.p(1), (76.2, 289.56), (96.52, 289.56))
    s.wire(sw2.p(1), (88.9, 289.56))
    s.tap((88.9, 289.56))
    s.wire(c7.p(2), (76.2, 307.34))
    add_gnd(76.2, 307.34)
    s.wire(sw2.p(2), (88.9, 307.34))
    add_gnd(88.9, 307.34)
    s.label("ESP_BOOT", 96.52, 289.56)

    # Status LEDs: LED1 PWR Green (0805), LED2 NET White (0603), LED3 ALARM Red (0603)
    r24 = add_r("R24", "4.7k", 129.54, 276.86, rot=90)
    led1 = s.add("Device:LED", "LED1", "PWR_GRN", 142.24, 276.86, rot=180,
                 footprint="LED_SMD:LED_0805_2012Metric", lcsc="C2297",
                 fields=mk_fields("KT-0805G", "KENTO", "Green 0805 LED", ds_url("C2297")))
    s.power("+3V3", r24.p(1)[0] - 2.54, r24.p(1)[1])
    s.wire((r24.p(1)[0] - 2.54, r24.p(1)[1]), r24.p(1))
    s.wire(r24.p(2), led1.p("A"))
    s.wire(led1.p("K"), (152.4, 276.86), (152.4, 281.94))
    add_gnd(152.4, 281.94)

    r22 = add_r("R22", "1k", 129.54, 292.1, rot=90)
    led2 = s.add("Device:LED", "LED2", "NET_WHT", 142.24, 292.1, rot=180,
                 footprint="LED_SMD:LED_0603_1608Metric", lcsc="C2290",
                 fields=mk_fields("KT-0603W", "KENTO", "White 0603 LED", ds_url("C2290")))
    s.label("LED_NET", r22.p(1)[0] - 2.54, r22.p(1)[1])
    s.wire((r22.p(1)[0] - 2.54, r22.p(1)[1]), r22.p(1))
    s.wire(r22.p(2), led2.p("A"))
    s.wire(led2.p("K"), (152.4, 292.1), (152.4, 297.18))
    add_gnd(152.4, 297.18)

    r23 = add_r("R23", "1k", 129.54, 307.34, rot=90)
    led3 = s.add("Device:LED", "LED3", "ALARM_RED", 142.24, 307.34, rot=180,
                 footprint="LED_SMD:LED_0603_1608Metric", lcsc="C2286",
                 fields=mk_fields("KT-0603R", "KENTO", "Red 0603 LED", ds_url("C2286")))
    s.label("LED_ALARM", r23.p(1)[0] - 2.54, r23.p(1)[1])
    s.wire((r23.p(1)[0] - 2.54, r23.p(1)[1]), r23.p(1))
    s.wire(r23.p(2), led3.p("A"))
    s.wire(led3.p("K"), (152.4, 307.34), (152.4, 312.42))
    add_gnd(152.4, 312.42)

    # Test Points (TP1..TP9) & Mounting Holes (H1..H4)
    tp_specs = [
        ("TP1", "TP_5V_IN", "V_5V_IN"),
        ("TP2", "TP_VBAT", "VBAT"),
        ("TP3", "TP_3V3", "+3V3"),
        ("TP4", "TP_GND", "GND"),
        ("TP5", "TP_MAINS", "MAINS_SENSE"),
        ("TP6", "TP_SCK", "SPI_CLK"),
        ("TP7", "TP_SDA", "I2C_SDA"),
        ("TP8", "TP_TX0", "UART0_TX"),
        ("TP9", "TP_RX0", "UART0_RX"),
    ]
    for idx, (ref, val, net) in enumerate(tp_specs):
        tx = 35.56 + (idx % 5) * 20.32
        ty = 335.28 + (idx // 5) * 17.78
        tp = s.add("Connector:TestPoint", ref, val, tx, ty,
                   footprint="TestPoint:TestPoint_Pad_D1.5mm", in_bom=False, in_pos_files=False,
                   fields={"Description": f"Bring-up Test Point ({net})"})
        if net in ("GND", "+3V3"):
            s.power(net, tp.p(1)[0], tp.p(1)[1])
        else:
            s.wire(tp.p(1), (tp.p(1)[0], tp.p(1)[1] + 7.62))
            s.label(net, tp.p(1)[0], tp.p(1)[1] + 7.62)

    for idx in range(4):
        hx = 147.32 + idx * 15.24
        hy = 342.9
        mh = s.add("Mechanical:MountingHole_Pad", f"H{idx+1}", "M3_GND", hx, hy,
                   footprint="MountingHole:MountingHole_3.2mm_M3_DIN965_Pad", in_bom=False, in_pos_files=False,
                   fields={"Description": "M3 Grounded Mounting Hole"})
        add_gnd(mh.p(1)[0], mh.p(1)[1] + 5.08)
        s.wire(mh.p(1), (mh.p(1)[0], mh.p(1)[1] + 5.08))

    # =========================================================================
    # BLOCK 3: U1 ESP32-S3-WROOM-1-N8R8 MCU CORE
    # Origin area: x = 230..390, y = 40..280
    # =========================================================================
    s.text("3. ESP32-S3-WROOM-1-N8R8 MCU & STRAPPING", 241.3, 45.72, size=2.54, bold=True)
    u1 = s.add("RF_Module:ESP32-S3-WROOM-1", "U1", "ESP32-S3-WROOM-1-N8R8", 304.8, 139.7,
               footprint="SKR_Local:ESP32-S3-WROOM-1_2L", lcsc="C2913201",
               fields=mk_fields("ESP32-S3-WROOM-1-N8R8", "Espressif", "Wi-Fi/BLE5 Module 8MB Flash 8MB Octal PSRAM", ds_url("C2913201")))

    # Power & Decoupling C8 on U1
    s.power("+3V3", u1.p(2)[0], u1.p(2)[1] - 5.08)
    s.wire(u1.p(2), (u1.p(2)[0], u1.p(2)[1] - 5.08))
    c8 = add_c("C8", "100n", 322.58, 106.68, rot=0)
    s.power("+3V3", c8.p(1)[0], c8.p(1)[1])
    add_gnd(c8.p(2)[0], c8.p(2)[1])
    s.wire(u1.p(1), (u1.p(1)[0], u1.p(1)[1] + 5.08))
    add_gnd(u1.p(1)[0], u1.p(1)[1] + 5.08)

    # Left side GPIO labels (x = u1.x - 15.24)
    left_nets = {
        3: "ESP_EN",
        27: "ESP_BOOT",
        39: "CHG_STAT",
        38: "CHG_STDBY",
        4: "VBAT_ADC",
        5: "MAINS_SENSE",
        6: "DOOR_REED",
        7: "RTC_INT",
        12: "I2C_SDA",
        17: "RTD_DRDY",
        18: "RTD_CS",
        19: "SPI_MOSI",
        20: "SPI_CLK",
        21: "SPI_MISO",
        22: "FLASH_CS",
        8: "MUTE_BTN",
        9: "BUZZER_PWM",
    }
    for pnum, net in left_nets.items():
        px, py = u1.p(pnum)
        s.wire((px, py), (px - 10.16, py))
        s.label(net, px - 10.16, py)

    # Right side GPIO labels (x = u1.x + 15.24)
    right_nets = {
        37: "UART0_TX",
        36: "UART0_RX",
        10: "LED_NET",
        11: "I2C_SCL",
        13: "USB_D_N",
        14: "USB_D_P",
        23: "LED_ALARM",
        31: "RTD2_CS",
        32: "RTD2_DRDY",
        33: "UART1_TX",
        34: "UART1_RX",
        35: "HOOTER_PWM",
        24: "TAMPER_SW",
        25: "ONEWIRE_IO",
    }
    for pnum, net in right_nets.items():
        px, py = u1.p(pnum)
        s.wire((px, py), (px + 10.16, py))
        s.label(net, px + 10.16, py)

    # Explicit NC pins on U1 (Strapping + Internal Octal PSRAM IO35/36/37)
    for nc_pin in (15, 16, 26, 28, 29, 30):
        s.nc(u1.p(nc_pin))

    # =========================================================================
    # BLOCK 4: ANALOG QUIET ZONE — MAX31865ATP+T, Rref 430R, AVDD FILTER, U7 ESD, J4 PT100
    # Origin area: x = 395..575, y = 25..185
    # =========================================================================
    s.text("4. ANALOG QUIET ZONE: MAX31865 3-WIRE PT100 RTD AFE", 398.78, 20.32, size=2.54, bold=True)

    u2 = s.add("Sensor_Temperature:MAX31865xTP", "U2", "MAX31865ATP+T", 459.74, 83.82,
               footprint="Package_DFN_QFN:TQFN-20-1EP_5x5mm_P0.65mm_EP3.1x3.1mm", lcsc="C118474",
               fields=mk_fields("MAX31865ATP+T", "Analog Devices", "RTD-to-Digital Converter TQFN-20", ds_url("C118474")))

    # Digital supply DVDD (pin 19) + C9 100nF
    c9 = add_c("C9", "100n", 439.42, 50.8, rot=0)
    s.wire(u2.p(19), (u2.p(19)[0], 43.18), (439.42, 43.18))
    s.power("+3V3", 439.42, 43.18)
    s.wire(c9.p(1), (439.42, 43.18))
    s.tap((439.42, 43.18))
    s.wire(c9.p(2), (439.42, 58.42))
    add_gnd(439.42, 58.42)

    # Analog supply VDD (pin 20) via FB1 (600R@100MHz) + C16 (1uF) + C10 (100nF)
    fb1 = s.add("Device:FerriteBead", "FB1", "600R@100MHz", 472.44, 30.48, rot=90,
                footprint="Inductor_SMD:L_0603_1608Metric", lcsc="C1002",
                fields=mk_fields("GZ1608D601TF", "FH", "600R@100MHz 200mA Ferrite Bead 0603", ds_url("C1002")))
    c16 = add_c("C16", "1u", 472.44, 53.34, rot=0)
    c10 = add_c("C10", "100n", 482.6, 53.34, rot=0)
    s.power("+3V3", 482.6, 30.48)
    s.wire((482.6, 30.48), fb1.p(2))
    s.wire(fb1.p(1), (u2.p(20)[0], 30.48), u2.p(20))
    add_pwr_flag(u2.p(20)[0] - 5.08, 38.1)
    s.wire((u2.p(20)[0] - 5.08, 38.1), (u2.p(20)[0], 38.1))
    s.tap((u2.p(20)[0], 38.1))
    s.label("RTD_AVDD", u2.p(20)[0] - 2.54, 38.1)
    s.wire(c16.p(1), (472.44, 43.18), (u2.p(20)[0], 43.18))
    s.tap((u2.p(20)[0], 43.18))
    s.wire(c10.p(1), (482.6, 43.18), (472.44, 43.18))
    s.tap((472.44, 43.18))
    s.wire(c16.p(2), (472.44, 60.96), (482.6, 60.96))
    s.wire(c10.p(2), (482.6, 60.96))
    add_gnd(472.44, 60.96)

    # U2 Grounds (15=DGND, 10/16/21=GND)
    s.wire(u2.p(15), (u2.p(15)[0], 106.68), (u2.p(10)[0], 106.68))
    s.wire(u2.p(10), (u2.p(10)[0], 106.68))
    add_gnd(u2.p(10)[0], 106.68)
    s.nc(u2.p(17))

    # U2 SPI & Control + R13 10k PU on RTD_CS
    r13 = add_r("R13", "10k", 434.34, 66.04, rot=0)
    s.power("+3V3", r13.p(1)[0], r13.p(1)[1])
    for pnum, net in ((18, "RTD_DRDY"), (11, "SPI_MOSI"), (12, "SPI_CLK"), (13, "RTD_CS"), (14, "SPI_MISO")):
        px, py = u2.p(pnum)
        s.wire((px, py), (424.18, py))
        s.label(net, 424.18, py)
    s.wire(r13.p(2), (434.34, u2.p(13)[1]))
    s.tap((434.34, u2.p(13)[1]))

    # Rref = 430R 0.1% 25ppm (R6) across REFIN+ (2) and REFIN- (3); BIAS (1)->REFIN+ (2); ISENSOR (4)->REFIN- (3)
    r6 = s.add("Device:R", "R6", "430", 495.3, 73.66, rot=0,
               footprint=FP_R0603, lcsc="C351645",
               fields=mk_fields("PTFR0603B430RP9", "Vishay", "430R 0.1% 25ppm Thin Film 0603", ds_url("C351645")))
    s.wire(u2.p(1), (485.14, u2.p(1)[1]), (485.14, u2.p(2)[1]))
    s.tap((485.14, u2.p(2)[1]))
    s.wire(u2.p(2), (495.3, u2.p(2)[1]), r6.p(1))
    s.wire(u2.p(4), (485.14, u2.p(4)[1]), (485.14, u2.p(3)[1]))
    s.tap((485.14, u2.p(3)[1]))
    s.wire(u2.p(3), (495.3, u2.p(3)[1]), r6.p(2))

    # 3-Wire PT100 Wiring per MAX31865 Datasheet p.24:
    # FORCE+ (5) tied to FORCE2 (6) -> RTD_FORCE+
    # RTDIN+ (7) <- R34 (100R) <- RTD_IN+
    # RTDIN- (8) <- R35 (100R) <- RTD_IN-; FORCE- (9) -> RTD_IN-
    # C14 (100nF) across U2.RTDIN+ (7) and U2.RTDIN- (8)
    r34 = add_r("R34", "100", 502.92, 88.9, rot=90)
    r35 = add_r("R35", "100", 502.92, 93.98, rot=90)
    c14 = add_c("C14", "100n", 490.22, 91.44, rot=0)
    s.wire(u2.p(5), (528.32, u2.p(5)[1]))
    s.wire(u2.p(6), (485.14, u2.p(6)[1]), (485.14, u2.p(5)[1]))
    s.tap((485.14, u2.p(5)[1]))
    s.wire(u2.p(7), (490.22, u2.p(7)[1]), r34.p(1))
    s.wire(u2.p(8), (490.22, u2.p(8)[1]), r35.p(1))
    s.wire(c14.p(1), (490.22, u2.p(7)[1]))
    s.tap((490.22, u2.p(7)[1]))
    s.wire(c14.p(2), (490.22, u2.p(8)[1]))
    s.tap((490.22, u2.p(8)[1]))
    s.wire(r34.p(2), (528.32, 88.9))
    s.wire(r35.p(2), (528.32, 93.98))
    s.wire(u2.p(9), (515.62, u2.p(9)[1]), (515.62, 93.98))
    s.tap((515.62, 93.98))

    # Dedicated U7 (SRV05-4) for J4 PT100 + J4 3-pin 3.5mm Screw Terminal (DNP)
    u7 = s.add("Power_Protection:SRV05-4", "U7", "SRV05-4", 533.4, 127.0,
               footprint="Package_TO_SOT_SMD:SOT-23-6", lcsc="C7420376",
               fields=mk_fields("SRV05-4", "Hongjiacheng", "5V 1pF Dedicated PT100 ESD SOT-23-6L", ds_url("C7420376")))
    j4 = s.add("Connector_Generic:Conn_01x03", "J4", "PT100_3WIRE", 558.8, 88.9,
               footprint="TerminalBlock_Phoenix:TerminalBlock_Phoenix_PT-1,5-3-3.5-H_1x03_P3.50mm_Horizontal",
               dnp=True, fields=mk_fields("PT-1.5/3-3.5-H", "Phoenix", "3-pin 3.5mm 3-Wire PT100 Terminal (DNP Hand-Solder)", "https://www.phoenixcontact.com", "DNP - Hand-Solder THT"))
    s.wire((528.32, u2.p(5)[1]), (546.1, u2.p(5)[1]), (546.1, j4.p(1)[1]), j4.p(1))
    s.wire((528.32, 88.9), j4.p(2))
    s.wire((528.32, 93.98), (546.1, 93.98), (546.1, j4.p(3)[1]), j4.p(3))
    s.label("RTD_FORCE_P", 528.32, u2.p(5)[1])
    s.label("RTD_IN_P", 528.32, 88.9)
    s.label("RTD_IN_N", 528.32, 93.98)

    # Wire U7 ESD channels cleanly via labels (isolated from digital ESD U9)
    s.wire(u7.p(1), (u7.p(1)[0] - 12.7, u7.p(1)[1]))
    s.label("RTD_FORCE_P", u7.p(1)[0] - 12.7, u7.p(1)[1])
    s.wire(u7.p(3), (u7.p(3)[0] - 12.7, u7.p(3)[1]))
    s.label("RTD_IN_P", u7.p(3)[0] - 12.7, u7.p(3)[1])
    s.wire(u7.p(4), (u7.p(4)[0] + 10.16, u7.p(4)[1]))
    s.label("RTD_IN_N", u7.p(4)[0] + 10.16, u7.p(4)[1])
    s.nc(u7.p(6))
    s.power("+3V3", u7.p(5)[0], u7.p(5)[1])
    s.wire(u7.p(2), (u7.p(2)[0], u7.p(2)[1] + 5.08))
    add_gnd(u7.p(2)[0], u7.p(2)[1] + 5.08)

    # =========================================================================
    # BLOCK 5: DS3231SN RTC + CR2032, W25Q128 FLASH, I2C PULL-UPS & OLED HEADER
    # Origin area: x = 395..575, y = 165..285
    # =========================================================================
    s.text("5. DS3231SN TCXO RTC, W25Q128 SPI FLASH & I2C OLED", 398.78, 165.1, size=2.54, bold=True)

    u3 = s.add("Timer_RTC:DS3231M", "U3", "DS3231SN#T&R", 459.74, 200.66,
               footprint="Package_SO:SOIC-16W_7.5x10.3mm_P1.27mm", lcsc="C9866",
               fields=mk_fields("DS3231SN#T&R", "Analog Devices", "±2ppm TCXO I2C RTC SOIC-16", ds_url("C9866")))
    c11 = add_c("C11", "100n", 441.96, 182.88, rot=0)
    s.wire(u3.p(2), (u3.p(2)[0], 175.26), (441.96, 175.26))
    s.power("+3V3", 441.96, 175.26)
    s.wire(c11.p(1), (441.96, 175.26))
    s.tap((441.96, 175.26))
    s.wire(c11.p(2), (441.96, 190.5))
    add_gnd(441.96, 190.5)

    # VBAT CR2032 BT1 (DNP) + C12 100nF
    c12 = add_c("C12", "100n", 477.52, 182.88, rot=0)
    bt1 = s.add("Device:Battery_Cell", "BT1", "CR2032", 495.3, 182.88,
                footprint="Battery:BatteryHolder_MYOUNG_BS-07-A1BJ001_CR2032", dnp=True,
                fields=mk_fields("BS-07-A1BJ001", "MYOUNG", "CR2032 Coin Cell Holder (DNP Hand-Solder)", "https://www.lcsc.com/datasheet/C2979167.pdf", "DNP - Hand-Solder THT"))
    s.wire(u3.p(14), (u3.p(14)[0], 175.26), (495.3, 175.26), bt1.p(1))
    add_pwr_flag(485.14, 170.18)
    s.wire((485.14, 170.18), (485.14, 175.26))
    s.tap((485.14, 175.26))
    s.label("CR2032_VBAT", 488.95, 175.26)
    s.wire(c12.p(1), (477.52, 175.26))
    s.tap((477.52, 175.26))
    s.wire(c12.p(2), (477.52, 190.5), (495.3, 190.5))
    s.wire(bt1.p(2), (495.3, 190.5))
    add_gnd(495.3, 190.5)

    # DS3231 pins 5-13 -> GND (mandated by datasheet p.9)
    s.wire(u3.p(13), (u3.p(13)[0], 215.9))
    add_gnd(u3.p(13)[0], 215.9)
    s.nc(u3.p(1))   # 32kHz unused
    s.nc(u3.p(4))   # RST unused (internal PU)

    # INT/SQW -> RTC_INT + R15 10k PU (placed ABOVE y=203.2)
    r15 = add_r("R15", "10k", 482.6, 195.58, rot=0)
    s.power("+3V3", r15.p(1)[0], r15.p(1)[1])
    s.wire(u3.p(3), (482.6, u3.p(3)[1]), (492.76, u3.p(3)[1]))
    s.wire(r15.p(2), (482.6, u3.p(3)[1]))
    s.tap((482.6, u3.p(3)[1]))
    s.label("RTC_INT", 492.76, u3.p(3)[1])

    # I2C bus pull-ups (R25=4.7k SDA, R26=4.7k SCL) & J5 OLED Header (DNP)
    r25 = add_r("R25", "4.7k", 434.34, 185.42, rot=0)
    r26 = add_r("R26", "4.7k", 424.18, 185.42, rot=0)
    s.power("+3V3", r25.p(1)[0], r25.p(1)[1])
    s.power("+3V3", r26.p(1)[0], r26.p(1)[1])
    s.wire(u3.p(15), (419.1, u3.p(15)[1]))
    s.wire(u3.p(16), (419.1, u3.p(16)[1]))
    s.wire(r25.p(2), (434.34, u3.p(15)[1]))
    s.tap((434.34, u3.p(15)[1]))
    s.wire(r26.p(2), (424.18, u3.p(16)[1]))
    s.tap((424.18, u3.p(16)[1]))
    s.label("I2C_SDA", 419.1, u3.p(15)[1])
    s.label("I2C_SCL", 419.1, u3.p(16)[1])

    j5 = s.add("Connector_Generic:Conn_01x04", "J5", "OLED_I2C", 548.64, 200.66,
               footprint="Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical",
               dnp=True, fields=mk_fields("PinHeader_1x04_2.54mm", "Generic", "0.96in I2C OLED Header (DNP Hand-Solder)", "https://www.lcsc.com", "DNP - Hand-Solder THT"))
    add_gnd(j5.p(1)[0] - 5.08, j5.p(1)[1])
    s.wire(j5.p(1), (j5.p(1)[0] - 5.08, j5.p(1)[1]))
    s.power("+3V3", j5.p(2)[0] - 5.08, j5.p(2)[1])
    s.wire(j5.p(2), (j5.p(2)[0] - 5.08, j5.p(2)[1]))
    s.wire(j5.p(3), (j5.p(3)[0] - 12.7, j5.p(3)[1]))
    s.label("I2C_SCL", j5.p(3)[0] - 12.7, j5.p(3)[1])
    s.wire(j5.p(4), (j5.p(4)[0] - 12.7, j5.p(4)[1]))
    s.label("I2C_SDA", j5.p(4)[0] - 12.7, j5.p(4)[1])

    # U8: W25Q128JVSIQ (Basic) + C13 100nF + R14 10k PU on FLASH_CS
    u8 = s.add("Memory_Flash:W25Q128JVS", "U8", "W25Q128JVSIQ", 459.74, 256.54,
               footprint="Package_SO:SOIC-8_5.3x5.3mm_P1.27mm", lcsc="C97521",
               fields=mk_fields("W25Q128JVSIQ", "Winbond", "128Mbit (16MB) SPI NOR Flash SOIC-8-208mil", ds_url("C97521")))
    c13 = add_c("C13", "100n", 441.96, 238.76, rot=0)
    s.wire(u8.p(8), (u8.p(8)[0], 231.14), (441.96, 231.14))
    s.power("+3V3", 441.96, 231.14)
    s.wire(c13.p(1), (441.96, 231.14))
    s.tap((441.96, 231.14))
    s.wire(c13.p(2), (441.96, 246.38))
    add_gnd(441.96, 246.38)
    s.wire(u8.p(4), (u8.p(4)[0], 274.32))
    add_gnd(u8.p(4)[0], 274.32)

    r14 = add_r("R14", "10k", 434.34, 238.76, rot=0)
    s.power("+3V3", r14.p(1)[0], r14.p(1)[1])
    s.wire(u8.p(1), (421.64, u8.p(1)[1]))
    s.wire(r14.p(2), (434.34, u8.p(1)[1]))
    s.tap((434.34, u8.p(1)[1]))
    s.label("FLASH_CS", 421.64, u8.p(1)[1])

    for pnum, net in ((6, "SPI_CLK"), (5, "SPI_MOSI"), (2, "SPI_MISO")):
        px, py = u8.p(pnum)
        s.wire((px, py), (421.64, py))
        s.label(net, 421.64, py)
    # WP (3) and HOLD (7) pulled up to +3V3 via R36 (10k) to prevent bidirectional-vs-power_out conflict
    r36 = add_r("R36", "10k", 434.34, 269.24, rot=90)
    s.wire(u8.p(3), (444.5, u8.p(3)[1]), (444.5, u8.p(7)[1]), u8.p(7))
    s.wire((444.5, u8.p(7)[1]), (444.5, 269.24), r36.p(2))
    s.tap((444.5, u8.p(7)[1]))
    s.wire(r36.p(1), (426.72, 269.24))
    s.power("+3V3", 426.72, 269.24)

    # Charger status pull-ups (R16, R17 10k to +3V3)
    r16 = add_r("R16", "10k", 505.46, 248.92, rot=0)
    r17 = add_r("R17", "10k", 525.78, 248.92, rot=0)
    s.power("+3V3", r16.p(1)[0], r16.p(1)[1])
    s.power("+3V3", r17.p(1)[0], r17.p(1)[1])
    s.wire(r16.p(2), (505.46, 256.54))
    s.label("CHG_STAT", 505.46, 256.54)
    s.wire(r17.p(2), (525.78, 256.54))
    s.label("CHG_STDBY", 525.78, 256.54)

    # =========================================================================
    # BLOCK 6: EXTERNAL I/O ESD (U9), DOOR/MUTE/TAMPER/1-WIRE, BUZZER/HOOTER, EXPANSION
    # Origin area: x = 230..575, y = 285..405
    # =========================================================================
    s.text("6. EXTERNAL DIGITAL I/O ESD (U9), BUZZER/RELAY DRIVERS & EXPANSION HEADERS", 236.22, 287.02, size=2.54, bold=True)

    # U9: Dedicated SRV05-4 for J6 (Door), J8 (Mute), J12 (Tamper), J11 (1-Wire)
    u9 = s.add("Power_Protection:SRV05-4", "U9", "SRV05-4", 254.0, 320.04,
               footprint="Package_TO_SOT_SMD:SOT-23-6", lcsc="C7420376",
               fields=mk_fields("SRV05-4", "Hongjiacheng", "5V 1pF Dedicated Digital I/O ESD SOT-23-6L", ds_url("C7420376")))
    s.power("+3V3", u9.p(5)[0], u9.p(5)[1])
    s.wire(u9.p(2), (u9.p(2)[0], u9.p(2)[1] + 5.08))
    add_gnd(u9.p(2)[0], u9.p(2)[1] + 5.08)
    for pnum, net in ((1, "DOOR_REED_EXT"), (3, "MUTE_BTN_EXT"), (4, "TAMPER_SW"), (6, "ONEWIRE_IO")):
        px, py = u9.p(pnum)
        dx = -15.24 if pnum in (1, 3) else 10.16
        s.wire((px, py), (px + dx, py))
        s.label(net, px + dx, py)

    # J6 Door Reed (DNP) + R11 (10k PU) + R8 (1k) + C4 (100nF) -> DOOR_REED
    j6 = s.add("Connector_Generic:Conn_01x02", "J6", "DOOR_REED", 289.56, 309.88,
               footprint="Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical",
               dnp=True, fields=mk_fields("B2B-XH-A", "JST", "2-pin JST-XH Magnetic Reed Switch (DNP Hand-Solder)", "https://www.jst-mfg.com", "DNP - Hand-Solder THT"))
    s.wire(j6.p(1), (j6.p(1)[0] - 5.08, j6.p(1)[1]))
    s.label("DOOR_REED_EXT", j6.p(1)[0] - 5.08, j6.p(1)[1])
    s.wire(j6.p(2), (j6.p(2)[0] - 5.08, j6.p(2)[1]))
    add_gnd(j6.p(2)[0] - 5.08, j6.p(2)[1])

    r11 = add_r("R11", "10k", 304.8, 302.26, rot=0)
    r8 = add_r("R8", "1k", 314.96, 312.42, rot=90)
    c4 = add_c("C4", "100n", 325.12, 320.04, rot=0)
    s.wire((299.72, 312.42), r8.p(1))
    s.label("DOOR_REED_EXT", 299.72, 312.42)
    s.wire(r11.p(1), (304.8, 294.64))
    s.power("+3V3", 304.8, 294.64)
    s.wire(r11.p(2), (304.8, 312.42))
    s.tap((304.8, 312.42))
    s.wire(r8.p(2), (332.74, 312.42))
    s.wire(c4.p(1), (325.12, 312.42))
    s.tap((325.12, 312.42))
    s.wire(c4.p(2), (325.12, 327.66))
    add_gnd(325.12, 327.66)
    s.label("DOOR_REED", 332.74, 312.42)

    # SW3 + J8 Mute Button + R12 (10k PU) + R9 (1k) + C5 (100nF) -> MUTE_BTN
    j8 = s.add("Connector_Generic:Conn_01x02", "J8", "MUTE_EXT", 289.56, 345.44,
               footprint="Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
               dnp=True, fields=mk_fields("PinHeader_1x02_2.54mm", "Generic", "2-pin Panel Mute Button Header (DNP Hand-Solder)", "https://www.lcsc.com", "DNP - Hand-Solder THT"))
    s.wire(j8.p(1), (j8.p(1)[0] - 5.08, j8.p(1)[1]))
    s.label("MUTE_BTN_EXT", j8.p(1)[0] - 5.08, j8.p(1)[1])
    s.wire(j8.p(2), (j8.p(2)[0] - 5.08, j8.p(2)[1]))
    add_gnd(j8.p(2)[0] - 5.08, j8.p(2)[1])

    sw3 = s.add("Switch:SW_Push", "SW3", "SW_MUTE", 304.8, 360.68, rot=270,
                footprint="Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A", lcsc="C318884",
                fields=mk_fields("TS-1187A-B-A-B", "XKB", "SMD Mute Tactile Switch 5.1x5.1mm", ds_url("C318884")))
    r12 = add_r("R12", "10k", 314.96, 337.82, rot=0)
    r9 = add_r("R9", "1k", 325.12, 347.98, rot=90)
    c5 = add_c("C5", "100n", 335.28, 355.6, rot=0)
    s.wire((299.72, 347.98), r9.p(1))
    s.label("MUTE_BTN_EXT", 299.72, 347.98)
    s.wire(sw3.p(1), (304.8, 347.98))
    s.tap((304.8, 347.98))
    s.wire(sw3.p(2), (304.8, 368.3))
    add_gnd(304.8, 368.3)
    s.power("+3V3", r12.p(1)[0], r12.p(1)[1])
    s.wire(r12.p(2), (314.96, 347.98))
    s.tap((314.96, 347.98))
    s.wire(r9.p(2), (342.9, 347.98))
    s.wire(c5.p(1), (335.28, 347.98))
    s.tap((335.28, 347.98))
    s.wire(c5.p(2), (335.28, 363.22))
    add_gnd(335.28, 363.22)
    s.label("MUTE_BTN", 342.9, 347.98)

    # Buzzer Driver: Q2 AO3400A, R30 100R, R20 100k, D5 1N4148WS flyback, J7 (VSYS!)
    r30 = add_r("R30", "100", 368.3, 314.96, rot=90)
    r20 = add_r("R20", "100k", 378.46, 325.12, rot=0)
    q2 = s.add("Transistor_FET:AO3400A", "Q2", "AO3400A", 391.16, 314.96,
               footprint="Package_TO_SOT_SMD:SOT-23", lcsc="C20917",
               fields=mk_fields("AO3400A", "Alpha & Omega", "30V 5.7A N-MOSFET Buzzer Driver", ds_url("C20917")))
    d5 = s.add("Device:D", "D5", "1N4148WS", 403.86, 299.72, rot=270,
               footprint="Diode_SMD:D_SOD-323", lcsc="C2128",
               fields=mk_fields("1N4148WS", "MDD", "100V 150mA Flyback Diode SOD-323", ds_url("C2128")))
    j7 = s.add("Connector_Generic:Conn_01x02", "J7", "BUZZER_85DB", 419.1, 299.72,
               footprint="Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
               dnp=True, fields=mk_fields("PinHeader_1x02_2.54mm", "Generic", "2-pin Active Buzzer Header VSYS (DNP Hand-Solder)", "https://www.lcsc.com", "DNP - Hand-Solder THT"))
    s.label("BUZZER_PWM", r30.p(1)[0] - 2.54, r30.p(1)[1])
    s.wire((r30.p(1)[0] - 2.54, r30.p(1)[1]), r30.p(1))
    s.wire(r30.p(2), (378.46, 314.96), q2.p("G"))
    s.wire(r20.p(1), (378.46, 314.96))
    s.tap((378.46, 314.96))
    s.wire(r20.p(2), (378.46, 332.74))
    add_gnd(378.46, 332.74)
    s.wire(q2.p("S"), (q2.p("S")[0], 332.74))
    add_gnd(q2.p("S")[0], 332.74)
    s.wire(q2.p("D"), (q2.p("D")[0], 304.8), (408.94, 304.8), (408.94, j7.p(2)[1]), j7.p(2))
    s.wire(d5.p("A"), (403.86, 304.8))
    s.tap((403.86, 304.8))
    s.wire(d5.p("K"), (403.86, 292.1), (408.94, 292.1), (408.94, j7.p(1)[1]), j7.p(1))
    s.label("VSYS", 408.94, 292.1)

    # Extra Relay/Hooter Driver on IO42: Q4 AO3400A, R31 100R, R21 100k, D8 1N4148WS flyback, J13 (VSYS!)
    r31 = add_r("R31", "100", 368.3, 360.68, rot=90)
    r21 = add_r("R21", "100k", 378.46, 370.84, rot=0)
    q4 = s.add("Transistor_FET:AO3400A", "Q4", "AO3400A", 391.16, 360.68,
               footprint="Package_TO_SOT_SMD:SOT-23", lcsc="C20917",
               fields=mk_fields("AO3400A", "Alpha & Omega", "30V 5.7A N-MOSFET Hooter/Relay Driver", ds_url("C20917")))
    d8 = s.add("Device:D", "D8", "1N4148WS", 403.86, 345.44, rot=270,
               footprint="Diode_SMD:D_SOD-323", lcsc="C2128",
               fields=mk_fields("1N4148WS", "MDD", "100V 150mA Flyback Diode SOD-323", ds_url("C2128")))
    j13 = s.add("Connector_Generic:Conn_01x02", "J13", "RELAY_HOOTER", 419.1, 345.44,
                footprint="Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
                dnp=True, fields=mk_fields("PinHeader_1x02_2.54mm", "Generic", "2-pin Relay/Hooter Output VSYS (DNP Hand-Solder)", "https://www.lcsc.com", "DNP - Hand-Solder THT"))
    s.label("HOOTER_PWM", r31.p(1)[0] - 2.54, r31.p(1)[1])
    s.wire((r31.p(1)[0] - 2.54, r31.p(1)[1]), r31.p(1))
    s.wire(r31.p(2), (378.46, 360.68), q4.p("G"))
    s.wire(r21.p(1), (378.46, 360.68))
    s.tap((378.46, 360.68))
    s.wire(r21.p(2), (378.46, 378.46))
    add_gnd(378.46, 378.46)
    s.wire(q4.p("S"), (q4.p("S")[0], 378.46))
    add_gnd(q4.p("S")[0], 378.46)
    s.wire(q4.p("D"), (q4.p("D")[0], 350.52), (408.94, 350.52), (408.94, j13.p(2)[1]), j13.p(2))
    s.wire(d8.p("A"), (403.86, 350.52))
    s.tap((403.86, 350.52))
    s.wire(d8.p("K"), (403.86, 337.82), (408.94, 337.82), (408.94, j13.p(1)[1]), j13.p(1))
    s.label("VSYS", 408.94, 337.82)

    # J9: 7-pin Dual-Probe SPI Expansion (+3V3, GND, MOSI, MISO, CLK, IO38/RTD2_CS, IO39/RTD2_DRDY) + R18 10k PU
    j9 = s.add("Connector_Generic:Conn_01x07", "J9", "EXP_SPI_RTD2", 469.9, 322.58,
               footprint="Connector_PinHeader_2.54mm:PinHeader_1x07_P2.54mm_Vertical",
               dnp=True, fields=mk_fields("PinHeader_1x07_2.54mm", "Generic", "7-pin Dual-Probe SPI Expansion (DNP Hand-Solder)", "https://www.lcsc.com", "DNP - Hand-Solder THT"))
    s.power("+3V3", j9.p(1)[0] - 5.08, j9.p(1)[1])
    s.wire(j9.p(1), (j9.p(1)[0] - 5.08, j9.p(1)[1]))
    add_gnd(j9.p(2)[0] - 5.08, j9.p(2)[1])
    s.wire(j9.p(2), (j9.p(2)[0] - 5.08, j9.p(2)[1]))
    for pnum, net in ((3, "SPI_MOSI"), (4, "SPI_MISO"), (5, "SPI_CLK"), (6, "RTD2_CS"), (7, "RTD2_DRDY")):
        px, py = j9.p(pnum)
        s.wire((px, py), (px - 15.24, py))
        s.label(net, px - 15.24, py)
    r18 = add_r("R18", "10k", 469.9, 353.06, rot=0)
    s.power("+3V3", r18.p(1)[0], r18.p(1)[1])
    s.label("RTD2_CS", r18.p(2)[0], r18.p(2)[1])

    # J10: 4-pin Future 4G/UART1 Header (VSYS, GND, IO40/UART1_TX, IO41/UART1_RX)
    j10 = s.add("Connector_Generic:Conn_01x04", "J10", "EXP_UART1_4G", 548.64, 287.02,
                footprint="Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical",
                dnp=True, fields=mk_fields("PinHeader_1x04_2.54mm", "Generic", "4-pin 4G/UART1 Expansion Header (DNP Hand-Solder)", "https://www.lcsc.com", "DNP - Hand-Solder THT"))
    s.wire(j10.p(1), (j10.p(1)[0] - 12.7, j10.p(1)[1]))
    s.label("VSYS", j10.p(1)[0] - 12.7, j10.p(1)[1])
    add_gnd(j10.p(2)[0] - 5.08, j10.p(2)[1])
    s.wire(j10.p(2), (j10.p(2)[0] - 5.08, j10.p(2)[1]))
    s.wire(j10.p(3), (j10.p(3)[0] - 12.7, j10.p(3)[1]))
    s.label("UART1_TX", j10.p(3)[0] - 12.7, j10.p(3)[1])
    s.wire(j10.p(4), (j10.p(4)[0] - 12.7, j10.p(4)[1]))
    s.label("UART1_RX", j10.p(4)[0] - 12.7, j10.p(4)[1])

    # J11: 3-pin Ambient 1-Wire / 2nd Door Input (+3V3, IO48/ONEWIRE_IO, GND) + R27 4.7k PU
    j11 = s.add("Connector_Generic:Conn_01x03", "J11", "EXP_1WIRE", 548.64, 330.2,
                footprint="Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
                dnp=True, fields=mk_fields("PinHeader_1x03_2.54mm", "Generic", "3-pin 1-Wire / 2nd Door Header (DNP Hand-Solder)", "https://www.lcsc.com", "DNP - Hand-Solder THT"))
    r27 = add_r("R27", "4.7k", 533.4, 322.58, rot=0)
    s.power("+3V3", r27.p(1)[0], r27.p(1)[1])
    s.power("+3V3", j11.p(1)[0] - 5.08, j11.p(1)[1])
    s.wire(j11.p(1), (j11.p(1)[0] - 5.08, j11.p(1)[1]))
    s.wire(j11.p(2), (j11.p(2)[0] - 12.7, j11.p(2)[1]))
    s.wire(r27.p(2), (533.4, j11.p(2)[1]))
    s.tap((533.4, j11.p(2)[1]))
    s.label("ONEWIRE_IO", j11.p(2)[0] - 12.7, j11.p(2)[1])
    add_gnd(j11.p(3)[0] - 5.08, j11.p(3)[1])
    s.wire(j11.p(3), (j11.p(3)[0] - 5.08, j11.p(3)[1]))

    # J12: 2-pin Enclosure Tamper Switch (IO47/TAMPER_SW, GND) + R19 10k PU + C6 100nF
    j12 = s.add("Connector_Generic:Conn_01x02", "J12", "EXP_TAMPER", 548.64, 370.84,
                footprint="Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
                dnp=True, fields=mk_fields("PinHeader_1x02_2.54mm", "Generic", "2-pin Enclosure Tamper Switch Header (DNP Hand-Solder)", "https://www.lcsc.com", "DNP - Hand-Solder THT"))
    r19 = add_r("R19", "10k", 525.78, 360.68, rot=0)
    c6 = add_c("C6", "100n", 535.94, 375.92, rot=0)
    s.power("+3V3", r19.p(1)[0], r19.p(1)[1])
    s.wire(j12.p(1), (520.7, j12.p(1)[1]))
    s.wire(r19.p(2), (525.78, j12.p(1)[1]))
    s.tap((525.78, j12.p(1)[1]))
    s.wire(c6.p(1), (535.94, j12.p(1)[1]))
    s.tap((535.94, j12.p(1)[1]))
    s.wire(c6.p(2), (535.94, 383.54))
    add_gnd(535.94, 383.54)
    s.label("TAMPER_SW", 520.7, j12.p(1)[1])
    add_gnd(j12.p(2)[0] - 5.08, j12.p(2)[1])
    s.wire(j12.p(2), (j12.p(2)[0] - 5.08, j12.p(2)[1]))

    # Check geometry collisions BEFORE writing
    cols = s.collisions()
    if cols:
        print("GEOMETRY COLLISIONS DETECTED:")
        for c in cols:
            print("  -", c)
        sys.exit(1)

    s.write(OUT_SCH)
    print(f"Wrote {OUT_SCH} successfully ({len(s.parts)} symbol instances, {len(s.wires)} wires, 0 collisions).")


if __name__ == "__main__":
    main()
