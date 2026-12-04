#!/usr/bin/env python3
"""Generate 2-layer-friendly local footprints in SKR_Local.pretty and register fp-lib-table."""
import os
import subprocess
import sys

PROJ_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS_SCRIPTS = r"C:\Users\shrir\.gemini\skills\kicad-pcb-workflow\scripts"
sys.path.insert(0, SKILLS_SCRIPTS)
from kicad_sexpr import LibTable, load, save  # noqa: E402

LOCAL_DIR = os.path.join(PROJ_DIR, "SKR_Local.pretty")
os.makedirs(LOCAL_DIR, exist_ok=True)
ESP_MOD = os.path.join(LOCAL_DIR, "ESP32-S3-WROOM-1_2L.kicad_mod")

# 1) Create 0.3mm thermal-drill footprint using paste_clear.py
subprocess.run([
    sys.executable, os.path.join(SKILLS_SCRIPTS, "paste_clear.py"),
    "RF_Module:ESP32-S3-WROOM-1", ESP_MOD, "--drill", "0.3"
], check=True)

# 2) Trim only off-board protruding antenna F.SilkS lines (y < -6.7) while leaving F.Fab & keepout intact
fp = load(ESP_MOD)
kept = []
removed_silk = 0
for node in fp:
    if hasattr(node, "__getitem__") and str(node[0]) in ("fp_line", "fp_poly"):
        lyr = node.find("layer")
        if lyr and str(lyr[1]) == "F.SilkS":
            if str(node[0]) == "fp_poly":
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
    kept.append(node)
fp[:] = kept
save(fp, ESP_MOD)
print(f"Trimmed {removed_silk} off-board antenna silk lines from {ESP_MOD}")

# 3) Write project fp-lib-table cleanly
tbl_path = os.path.join(PROJ_DIR, "fp-lib-table")
t = LibTable.new("fp")
t.add("SKR_Local", "${KIPRJMOD}/SKR_Local.pretty", descr="Project 2-layer adjusted footprints")
t.save(tbl_path)
print("Saved", tbl_path)
