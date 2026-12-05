#!/usr/bin/env python3
"""Stage 1 PCB Generator (4-Layer JLCPCB Stackup, Collision-Verified Placement, Labels, Design Rules)."""
import json
import math
import os
import subprocess
import sys

PROJ_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS_DIR = os.path.join(PROJ_DIR, "docs")
ANALYSIS_DIR = os.path.join(PROJ_DIR, "analysis")
PREVIEW_DIR = os.path.join(PROJ_DIR, "live_preview")
SKILLS_SCRIPTS = r"C:\Users\shrir\.gemini\skills\kicad-pcb-workflow\scripts"

sys.path.insert(0, SKILLS_SCRIPTS)
from kicad_sexpr import Board, Sym, load, resolve_libraries  # noqa: E402

NET_XML = os.path.join(ANALYSIS_DIR, "net.xml")
OUT_PCB = os.path.join(PROJ_DIR, "Gemini_project.kicad_pcb")
OUT_PRO = os.path.join(PROJ_DIR, "Gemini_project.kicad_pro")
PLACE_JSON = os.path.join(DOCS_DIR, "placement.json")
LABELS_JSON = os.path.join(DOCS_DIR, "labels.json")

# Board envelope: 80 x 60 mm, origin at (100, 100)
PLACEMENT = {
    # 4x M3 Grounded Mounting Holes (inset 4 mm from corners)
    "H1": [4.0, 4.0, 0],
    "H2": [76.0, 4.0, 0],
    "H3": [4.0, 56.0, 0],
    "H4": [76.0, 56.0, 0],

    # ESP32-S3-WROOM-1-N8R8 MCU Core (antenna overhangs y = -6.0..0.0 past top edge)
    "U1":  [40.0, 6.75, 0],
    "C8":  [28.3, 2.0, 180],

    # Reset (SW1, R7, C1) & Boot (SW2, C7)
    "SW1": [26.2, 7.2, 90],
    "R7":  [26.5, 12.2, 0],
    "C1":  [26.5, 14.4, 0],
    # Analog Quiet Zone (Top-Right): U2 rot=90 puts 1..5 bottom (R6), 6..10 right (R34/R35/C14->U7->J4), 11..15 top (SPI), 16..20 left (AVDD/DVDD/DRDY)
    "J4":  [74.2, 20.5, 90],
    "U7":  [67.2, 16.0, 90],
    "R34": [62.2, 14.5, 0],
    "R35": [62.2, 12.2, 0],
    "C14": [62.2, 17.0, 0],
    "U2":  [57.0, 14.5, 90],
    "R6":  [57.0, 19.4, 0],
    "FB1": [52.2, 10.2, 0],
    "C16": [52.2, 13.0, 0],
    "C10": [52.2, 16.0, 270],
    "C9":  [52.2, 7.6, 0],
    "R13": [57.0, 9.2, 0],
    "SW2": [53.2, 24.6, 0],
    "C7":  [52.6, 19.2, 90],
    "J13": [59.3, 22.4, 90],
    "J7":  [66.2, 22.4, 90],

    # Power Input, Protection, Load-Share & MAINS_SENSE (Top-Left)
    "J1":  [5.6, 15.2, 270],
    "D4":  [11.6, 10.2, 90],
    "Q3":  [16.2, 10.2, 0],
    "D1":  [20.8, 12.2, 90],
    "Q1":  [21.2, 17.6, 0],
    "D6":  [15.8, 16.0, 0],
    "D7":  [15.8, 18.8, 0],
    "R10": [15.8, 21.6, 0],
    "R2":  [26.5, 16.8, 0],
    "R3":  [26.5, 19.2, 0],
    "C2":  [21.6, 21.4, 0],
    "D2":  [25.8, 21.8, 0],

    # TP4056 Charger + 18650 JST-XH + VBAT_ADC (Mid-Left)
    "U5":  [12.8, 28.0, 0],
    "C17": [12.8, 23.4, 0],
    "R1":  [7.8, 23.6, 90],
    "C18": [12.8, 32.6, 0],
    "R16": [18.2, 26.2, 0],
    "R17": [18.2, 28.8, 0],
    "J2":  [4.5, 32.0, 90],
    "R4":  [8.5, 36.8, 0],
    "R5":  [12.0, 36.8, 0],
    "C3":  [15.5, 36.8, 0],

    # 3.3V LDO TLV75733PDBVR & Bulk Capacitors
    "C22": [20.8, 25.4, 90],
    "C19": [23.2, 25.4, 90],
    "C15": [25.6, 25.4, 90],
    "U4":  [23.5, 30.4, 0],
    "C20": [27.5, 29.2, 90],
    "C21": [27.5, 32.8, 90],

    # USB-C Bench Flashing & ESD + Status LEDs (Bottom-Left)
    "J3":  [19.0, 55.6, 0],
    "D9":  [14.4, 46.2, 90],
    "C23": [13.4, 41.6, 0],
    "C24": [22.4, 45.4, 180],
    "D3":  [18.1, 47.0, 90],
    "U6":  [25.8, 48.2, 0],
    "R28": [26.2, 51.8, 0],
    "R29": [26.2, 54.0, 0],
    "R32": [27.0, 43.0, 0],
    "R33": [27.0, 45.2, 0],

    "LED1": [6.8, 40.5, 0],
    "R24":  [10.0, 40.5, 0],
    "LED2": [6.8, 43.8, 0],
    "R22":  [10.0, 43.8, 0],
    "LED3": [6.8, 46.8, 0],
    "R23":  [10.0, 46.8, 0],

    # SPI NOR Flash (U8) & DS3231SN TCXO RTC (U3) + CR2032 Holder (BT1)
    "U8":  [37.2, 24.5, 0],
    "C13": [31.2, 24.0, 90],
    "R14": [30.6, 28.0, 0],
    "R36": [44.0, 27.2, 0],

    "U3":  [38.5, 33.5, 0],
    "C11": [31.0, 32.0, 90],
    "C12": [45.8, 32.0, 90],
    "R15": [45.8, 35.8, 90],
    "R25": [30.9, 35.8, 0],
    "R26": [30.9, 38.2, 0],

    # CR2032 Coin Cell Holder in clean bay (circle center = (67.6, 41.2), r = 11.6)
    "BT1": [54.3, 41.2, 0],

    # Digital ESD (U9), Mute Button (SW3), Debounce & Drivers (Mid-Center)
    "SW3": [21.6, 40.6, 90],
    "R11": [26.8, 38.2, 0],
    "R8":  [26.8, 40.8, 0],
    "C4":  [31.4, 41.2, 0],
    "U9":  [36.5, 42.0, 0],
    "R12": [34.5, 45.2, 0],
    "R9":  [38.4, 45.2, 0],
    "C5":  [41.8, 45.0, 0],
    "R19": [42.2, 40.4, 0],
    "C6":  [42.2, 42.6, 0],
    "R27": [45.8, 40.4, 0],
    "R18": [45.8, 42.6, 0],

    "Q2":  [33.8, 47.8, 0],
    "R30": [30.2, 49.4, 0],
    "R20": [33.8, 51.4, 0],
    "D5":  [37.4, 47.8, 0],

    "Q4":  [41.2, 48.2, 0],
    "R31": [37.4, 51.2, 0],
    "R21": [41.2, 51.5, 0],
    "D8":  [45.0, 48.2, 0],

    # External & Expansion DNP Headers
    "J8":  [59.8, 26.8, 90],
    "J12": [71.5, 26.8, 90],
    "J11": [49.4, 31.4, 0],
    "J6":  [50.6, 50.2, 0],
    "J9":  [29.8, 56.2, 90],
    "J5":  [48.6, 56.2, 90],
    "J10": [60.8, 56.2, 90],

    # Bring-up Test Points (TP1..TP9)
    "TP1": [18.5, 31.4, 0],
    "TP2": [18.5, 34.0, 0],
    "TP3": [24.8, 34.4, 0],
    "TP4": [16.0, 34.0, 0],
    "TP5": [18.6, 22.0, 0],
    "TP6": [47.6, 21.8, 0],
    "TP7": [44.8, 21.8, 0],
    "TP8": [52.2, 2.35, 0],
    "TP9": [55.2, 2.35, 0],
}

LABELS = {
    "J1": {"pads": {"1": "+5V", "2": "GND"}, "dx": 5.2, "dy": 0.0, "size": 1.0, "sides": "F"},
    "J2": {"text": "BAT1S", "dx": 1.2, "dy": 6.2, "size": 1.0, "sides": "F"},
    "J3": {"text": "USB-C", "dx": -8.5, "dy": -3.2, "size": 1.0, "sides": "F"},
    "J4": {"text": "PT100", "dx": -7.5, "dy": -8.8, "size": 1.0, "sides": "F"},
    "J5": {"text": "OLED", "dx": 3.8, "dy": 2.3, "size": 1.0, "sides": "F"},
    "J6": {"text": "DOOR", "dx": -3.8, "dy": -4.0, "size": 1.0, "sides": "F"},
    "J7": {"text": "BUZZ", "dx": 1.2, "dy": -2.5, "size": 1.0, "sides": "F"},
    "J8": {"text": "MUTEJ", "dx": 6.6, "dy": 0.0, "size": 1.0, "sides": "F"},
    "J9": {"text": "SPI2", "dx": 7.6, "dy": -2.4, "size": 1.0, "sides": "F"},
    "J10": {"text": "UART1", "dx": 3.8, "dy": -2.4, "size": 1.0, "sides": "F"},
    "J11": {"text": "1W", "dx": 0.0, "dy": -3.2, "size": 1.0, "sides": "F"},
    "J12": {"text": "TMPR", "dx": 1.27, "dy": -2.9, "size": 1.0, "sides": "F"},
    "J13": {"text": "HOOT", "dx": 3.2, "dy": -2.4, "size": 1.0, "sides": "F"},
    "SW1": {"text": "RST", "dx": -4.8, "dy": 0.0, "size": 1.0, "sides": "F"},
    "SW2": {"text": "BOOT", "dx": 0.0, "dy": 3.8, "size": 1.0, "sides": "F"},
    "SW3": {"text": "MUTE", "dx": 0.0, "dy": -4.5, "size": 1.0, "sides": "F"},
    "LED1": {"text": "PWR", "dx": -3.5, "dy": 0.0, "size": 1.0, "sides": "F"},
    "LED2": {"text": "NET", "dx": -3.5, "dy": 0.0, "size": 1.0, "sides": "F"},
    "LED3": {"text": "ALM", "dx": -3.5, "dy": 0.0, "size": 1.0, "sides": "F"},
    "_texts": [
        {"text": "SKR Tek V1.0", "at": [17.0, 4.0], "size": 1.0, "sides": "F"},
        {"text": "CR2032+", "at": [75.0, 50.8], "size": 1.0, "sides": "B"},
    ],
}


def run(cmd):
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True)


def check_placement_fast(pcb_path):
    """Verify courtyards, hardware circles, and CR2032 holder envelope."""
    b = Board.load(pcb_path)
    ox, oy = 100.0, 100.0
    bt_x, bt_y = ox + PLACEMENT["BT1"][0] + 12.4, oy + PLACEMENT["BT1"][1]
    boxes = {}
    for fp in b.footprints():
        ref = fp.ref
        if ref == "U1":
            boxes[ref] = (ox + 30.25, oy + 0.0, ox + 49.75, oy + 20.20)
            continue
        if ref == "BT1":
            boxes[ref] = (bt_x - 11.6, bt_y - 11.6, bt_x + 11.6, bt_y + 11.6)
            continue
        xs, ys = [], []
        ang = math.radians(PLACEMENT[ref][2] if ref in PLACEMENT else 0.0)
        ca, sa = math.cos(ang), math.sin(ang)
        def tr(lx, ly):
            return fp.at[0] + lx * ca + ly * sa, fp.at[1] - lx * sa + ly * ca
        for node in fp.node:
            if not hasattr(node, "__getitem__"):
                continue
            tag = str(node[0])
            if tag in ("fp_line", "fp_rect"):
                lyr = node.find("layer")
                if lyr and str(lyr[1]) in ("F.CrtYd", "F.Fab"):
                    for k in ("start", "end"):
                        v = node.find(k)
                        if v:
                            wx, wy = tr(float(v[1]), float(v[2]))
                            xs.append(wx); ys.append(wy)
            elif tag == "fp_circle":
                lyr = node.find("layer")
                if lyr and str(lyr[1]) in ("F.CrtYd", "F.Fab"):
                    c = node.find("center"); e = node.find("end")
                    if c and e:
                        cx, cy = tr(float(c[1]), float(c[2]))
                        r = math.hypot(float(e[1]) - float(c[1]), float(e[2]) - float(c[2]))
                        xs.extend([cx - r, cx + r]); ys.extend([cy - r, cy + r])
            elif tag == "pad":
                at = node.find("at"); sz = node.find("size")
                if at and sz:
                    for dx in (-float(sz[1]) / 2, float(sz[1]) / 2):
                        for dy in (-float(sz[2]) / 2, float(sz[2]) / 2):
                            wx, wy = tr(float(at[1]) + dx, float(at[2]) + dy)
                            xs.append(wx); ys.append(wy)
        if xs:
            boxes[ref] = (min(xs), min(ys), max(xs), max(ys))

    refs = sorted(boxes.keys())
    colls = []
    for i in range(len(refs)):
        a = refs[i]
        ax0, ay0, ax1, ay1 = boxes[a]
        for j in range(i + 1, len(refs)):
            bref = refs[j]
            bx0, by0, bx1, by1 = boxes[bref]
            if ax0 < bx1 and ax1 > bx0 and ay0 < by1 and ay1 > by0:
                if "BT1" in (a, bref):
                    other = bref if a == "BT1" else a
                    ox0, oy0, ox1, oy1 = boxes[other]
                    cx = min(max(bt_x, ox0), ox1)
                    cy = min(max(bt_y, oy0), oy1)
                    dist = math.hypot(cx - bt_x, cy - bt_y)
                    if dist >= 11.8:
                        continue
                colls.append((a, bref, min(ax1 - bx0, bx1 - ax0), min(ay1 - by0, by1 - ay0)))
    print(f"Geometric check: {len(colls)} box overlaps")
    for a, br, oxv, oyv in colls:
        print(f"  OVERLAP {a} <-> {br}: dx={oxv:.2f} dy={oyv:.2f}")
    return len(colls)


def main():
    os.makedirs(DOCS_DIR, exist_ok=True)
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    with open(PLACE_JSON, "w") as f:
        json.dump(PLACEMENT, f, indent=2)
    with open(LABELS_JSON, "w") as f:
        json.dump(LABELS, f, indent=2)

    run([
        sys.executable, os.path.join(SKILLS_SCRIPTS, "new_board.py"),
        NET_XML, OUT_PCB,
        "--layers", "4",
        "--outline", "80x60",
        "--origin", "100,100",
        "--corner-r", "2",
        "--placement", PLACE_JSON,
        "--labels", LABELS_JSON,
        "--refs", "fab",
        "--project-dir", PROJ_DIR,
        "--previous", "none",
    ])

    run([
        sys.executable, os.path.join(SKILLS_SCRIPTS, "board_setup.py"),
        OUT_PRO,
        "--stackup", "JLC04161H-7628",
        "--rules", "jlc",
        "--class", "Power:track=0.6,clearance=0.15,via=0.8,drill=0.4",
        "--class", "RTD_Analog:track=0.25,clearance=0.15,via=0.6,drill=0.3",
        "--class", "USB_Diff:track=0.25,clearance=0.15,via=0.6,drill=0.3",
        "--assign", "Power=/V_5V_IN,/VSYS,/VBAT,/USB_VBUS,Net-(D4-A1),Net-(D5-A),Net-(D8-A)",
        "--assign", "RTD_Analog=/RTD_FORCE_P,/RTD_IN_P,/RTD_IN_N,Net-(U2-RTDIN+),Net-(U2-RTDIN-),/RTD_AVDD,Net-(U2-BIAS),Net-(U2-ISENSOR)",
        "--assign", "USB_Diff=/USB_D_N,/USB_D_P,Net-(U6-IO1),Net-(U6-IO2)",
    ])

    # Mark U1 (ESP32-S3-WROOM-1-N8R8) as DNP on PCB for JLCPCB PCBA BOM (sourced locally in India)
    # without modifying the verified Phase 2 schematic.
    b = Board.load(OUT_PCB)
    u1_fp = b.footprint("U1")
    attr = u1_fp.node.find("attr")
    if attr is None:
        from kicad_sexpr import Node
        attr = Node("attr", Sym("smd"), Sym("dnp"))
        u1_fp.node.append(attr)
    elif "dnp" not in [str(x) for x in attr[1:]]:
        attr.append(Sym("dnp"))
    b.save(OUT_PCB)
    print("Marked U1 as DNP on PCB:", u1_fp.node.find("attr"))

    check_placement_fast(OUT_PCB)


if __name__ == "__main__":
    main()
