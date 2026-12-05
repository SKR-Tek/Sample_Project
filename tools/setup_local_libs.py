#!/usr/bin/env python3
"""Generate 4-layer-friendly local footprints in SKR_Local.pretty and register fp-lib-table."""
import os
import subprocess
import sys

PROJ_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS_SCRIPTS = r"C:\Users\shrir\.gemini\skills\kicad-pcb-workflow\scripts"
sys.path.insert(0, SKILLS_SCRIPTS)
from kicad_sexpr import LibTable, Node, Sym, load, save  # noqa: E402

LOCAL_DIR = os.path.join(PROJ_DIR, "SKR_Local.pretty")
os.makedirs(LOCAL_DIR, exist_ok=True)
ESP_MOD = os.path.join(LOCAL_DIR, "ESP32-S3-WROOM-1_2L.kicad_mod")

# 1) Base footprint from KiCad RF_Module:ESP32-S3-WROOM-1 via paste_clear.py
subprocess.run([
    sys.executable, os.path.join(SKILLS_SCRIPTS, "paste_clear.py"),
    "RF_Module:ESP32-S3-WROOM-1", ESP_MOD, "--drill", "0.3"
], check=True)

# 2) Customize for 4L + DNP bottom hand-soldering of center thermal pad:
#    - Trim off-board protruding antenna F.SilkS lines (y < -6.75)
#    - Replace pad 41's 12 small 0.3 mm thermal vias with a single 2.8 mm plated hand-solder hole
#      (3.5 mm pad on *.Cu + F.Mask + B.Mask, thermal relief zone_connect 2 for easy bottom soldering)
#    - Place 4 edge F.Paste windows inside pad 41 that clear the 2.8 mm drill (>= 0.15 mm margin)
fp = load(ESP_MOD)
kept = []
removed_silk = 0
removed_vias = 0
removed_paste = 0
for node in fp:
    if hasattr(node, "__getitem__"):
        tag = str(node[0])
        if tag in ("fp_line", "fp_poly"):
            lyr = node.find("layer")
            if lyr and str(lyr[1]) == "F.SilkS":
                if tag == "fp_poly":
                    pts = node.find("pts")
                    ys = [float(xy[2]) for xy in pts[1:]] if pts else [0.0]
                    if min(ys) < -6.75:
                        removed_silk += 1
                        continue
                else:
                    st, en = node.find("start"), node.find("end")
                    if st and en and (float(st[2]) < -6.75 or float(en[2]) < -6.75):
                        removed_silk += 1
                        continue
        elif tag == "pad":
            pnum = str(node[1])
            ptype = str(node[2])
            lyrs = node.find("layers")
            lnames = [str(v) for v in lyrs[1:]] if lyrs else []
            if pnum == "41" and ptype == "thru_hole":
                removed_vias += 1
                continue
            if pnum == "" and lnames == ["F.Paste"]:
                removed_paste += 1
                continue
    kept.append(node)

# Update Description property
for node in kept:
    if hasattr(node, "__getitem__") and str(node[0]) == "property" and str(node[1]) == "Description":
        node[2] = (
            "2.4 GHz Wi-Fi/BLE module (4L DNP hand-solder thermal pad: 2.8mm PTH hole at EP center, "
            "paste clear of drill)"
        )

# Add 2.8 mm plated hand-solder hole at center of pad 41 (-1.5, 2.46)
hand_hole = Node(
    "pad", "41", Sym("thru_hole"), Sym("circle"),
    Node("at", -1.5, 2.46),
    Node("size", 3.5, 3.5),
    Node("drill", 2.8),
    Node("property", Sym("pad_prop_heatsink")),
    Node("layers", "*.Cu", "F.Mask", "B.Mask"),
    Node("remove_unused_layers", False),
    Node("zone_connect", 2),
)
kept.append(hand_hole)

# Add 4 small edge F.Paste windows inside 3.9x3.9 mm pad 41 ([-3.45..0.45] x [0.51..4.41])
# clearing the 2.8 mm drill (r=1.40 around (-1.5, 2.46)) by >= 0.15 mm
for px, py, pw, ph in (
    (-3.225, 2.46, 0.35, 1.20),
    (0.225, 2.46, 0.35, 1.20),
    (-1.5, 0.735, 1.20, 0.35),
    (-1.5, 4.185, 1.20, 0.35),
):
    kept.append(Node(
        "pad", "", Sym("smd"), Sym("rect"),
        Node("at", px, py),
        Node("size", pw, ph),
        Node("layers", "F.Paste"),
    ))

fp[:] = kept
save(fp, ESP_MOD)
print(f"Updated {ESP_MOD}: trimmed {removed_silk} silk, replaced {removed_vias} small vias + {removed_paste} paste pads with 2.8mm PTH hole")

# 3) Write project fp-lib-table cleanly
tbl_path = os.path.join(PROJ_DIR, "fp-lib-table")
t = LibTable.new("fp")
t.add("SKR_Local", "${KIPRJMOD}/SKR_Local.pretty", descr="Project 4-layer adjusted footprints")
t.save(tbl_path)
print("Saved", tbl_path)
