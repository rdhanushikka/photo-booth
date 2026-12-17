"""Front panel of the Giant Remote photo booth: laser cutting file (mm) + labelled preview."""
import os, subprocess
D = os.path.dirname(os.path.abspath(__file__))

# ---------------- parameters (mm) ----------------
PW, PH, R = 120.0, 290.0, 15.0     # panel outline. CHOSEN: wide enough for either printer (up to 104 mm wide inside a 3 mm box)
CX = PW / 2
CAM_Y, CAM_D = 28.0, 30.0          # webcam hole. CHOSEN size: a printed ring will narrow it to the real lens later
PAD_Y, PAD_A, PAD_B = 66.0, 4.0, 11.0   # engraved arrow pad (decoration)
BTN_Y, BTN_D = 104.0, 30.0         # button hole. CHOSEN size: the printed "A" cap will be made to fit this hole
SCR_Y, SCR_W, SCR_H = 160.0, 73.9, 49.5  # screen window. TYPICAL picture area of a 3.5 in 480x320 screen (73.44 x 48.96) + 0.5
DOT3_Y, DOT3_R, DOT3_DX = 196.0, 3.5, 22.0   # three engraved circles (decoration)
SLOT_Y, SLOT_W, SLOT_H = 230.0, 62.0, 6.0    # paper slot. KNOWN width: 58 mm paper + 2 mm each side. Position CHOSEN: 60 mm above the bottom
SPK_Y, SPK_PITCH, SPK_R = 208.0, 5.0, 1.0    # engraved speaker dots (decoration)

CUT, ENG = "#ff0000", "#0000ff"
HAIR = 0.1

def geometry(cut, eng, sw_cut, sw_eng):
    g = []
    # inner cuts first, outline last
    g.append(f'<circle cx="{CX}" cy="{CAM_Y}" r="{CAM_D/2}" fill="none" stroke="{cut}" stroke-width="{sw_cut}"/>')
    g.append(f'<circle cx="{CX}" cy="{BTN_Y}" r="{BTN_D/2}" fill="none" stroke="{cut}" stroke-width="{sw_cut}"/>')
    g.append(f'<rect x="{CX-SCR_W/2}" y="{SCR_Y-SCR_H/2}" width="{SCR_W}" height="{SCR_H}" rx="1" fill="none" stroke="{cut}" stroke-width="{sw_cut}"/>')
    g.append(f'<rect x="{CX-SLOT_W/2}" y="{SLOT_Y-SLOT_H/2}" width="{SLOT_W}" height="{SLOT_H}" rx="{SLOT_H/2}" fill="none" stroke="{cut}" stroke-width="{sw_cut}"/>')
    a, b = PAD_A, PAD_B
    g.append(f'<path d="M{CX-a} {PAD_Y-b} h{2*a} v{b-a} h{b-a} v{2*a} h{-(b-a)} v{b-a} h{-2*a} v{-(b-a)} h{-(b-a)} v{-2*a} h{b-a} z" fill="none" stroke="{eng}" stroke-width="{sw_eng}" stroke-linejoin="round"/>')
    for dx in (-DOT3_DX, 0, DOT3_DX):
        g.append(f'<circle cx="{CX+dx}" cy="{DOT3_Y}" r="{DOT3_R}" fill="none" stroke="{eng}" stroke-width="{sw_eng}"/>')
    for i in range(5):
        for j in range(3):
            g.append(f'<circle cx="{CX-2*SPK_PITCH+i*SPK_PITCH}" cy="{SPK_Y+j*SPK_PITCH}" r="{SPK_R}" fill="none" stroke="{eng}" stroke-width="{sw_eng}"/>')
    g.append(f'<rect x="0" y="0" width="{PW}" height="{PH}" rx="{R}" fill="none" stroke="{cut}" stroke-width="{sw_cut}"/>')
    return "\n".join(g)

# ---------------- the cutting file ----------------
cutfile = f"""<?xml version="1.0" encoding="UTF-8"?>
<!-- Photo booth front panel. Units: millimetres. RED lines = cut through. BLUE lines = score / engrave (do not cut through). -->
<svg xmlns="http://www.w3.org/2000/svg" width="{PW+10}mm" height="{PH+10}mm" viewBox="-5 -5 {PW+10} {PH+10}">
{geometry(CUT, ENG, HAIR, HAIR)}
</svg>
"""
out_svg = os.path.join(D, "photo-booth-front-panel.svg")
open(out_svg, "w").write(cutfile)

# ---------------- labelled preview ----------------
S = 4.0; OX, OY = 150, 150; W, H = 1500, 1480
G_, O_, B_ = "#2e9e5b", "#e08a00", "#2b6fd6"
def X(v): return OX + v * S
def Y(v): return OY + v * S
def lab(y, tx, ty, col, title, sub):
    lx = 720
    s = f'<path d="M{tx} {ty} L{lx-14} {y-8}" stroke="{col}" stroke-width="2.5" stroke-dasharray="2 8" stroke-linecap="round" fill="none"/><circle cx="{tx}" cy="{ty}" r="6" fill="{col}"/>'
    s += f'<text x="{lx}" y="{y}" font-size="27" fill="#222">{title}</text>'
    for i, line in enumerate(sub.split("|")):
        s += f'<text x="{lx}" y="{y+31+i*27}" font-size="20.5" fill="{col}" font-family="Helvetica Neue,Arial,sans-serif">{line}</text>'
    return s
L = []
L.append(lab(215, X(CX+CAM_D/2), Y(CAM_Y), B_, f"Webcam hole: {CAM_D:.0f} mm", "SAFE BY DESIGN: cut big on purpose. A small printed ring,|made later to your webcam, narrows it to the lens."))
L.append(lab(375, X(CX+PAD_B), Y(PAD_Y), "#6b7385", "Arrow pad (blue = engraved)", "Decoration, nothing has to fit."))
L.append(lab(490, X(CX+BTN_D/2), Y(BTN_Y), B_, f"Button hole: {BTN_D:.0f} mm", "SAFE BY DESIGN: the printed A cap will be made to fit|this hole, with the Qwiic button behind it."))
L.append(lab(690, X(CX+SCR_W/2), Y(SCR_Y), O_, f"Screen window: {SCR_W} x {SCR_H} mm", "TYPICAL SIZE for a 3.5 inch screen, not measured.|If it is off, expect a thin sliver of border showing, or|1 to 2 mm of picture edge hidden."))
L.append(lab(880, X(CX+DOT3_DX+DOT3_R), Y(DOT3_Y), "#6b7385", "Three small buttons (engraved)", "Decoration."))
L.append(lab(1120, X(CX+SLOT_W/2), Y(SLOT_Y), G_, f"Paper slot: {SLOT_W:.0f} x {SLOT_H:.0f} mm", "KNOWN: paper is 58 mm wide; both printers use it.|Sits 60 mm above the bottom; the printer gets raised|on a shelf to meet it. 42 mm of room is left above it,|below the Pi, for the printer's body."))
L.append(lab(1000, X(CX+2*SPK_PITCH+2), Y(SPK_Y+SPK_PITCH), "#6b7385", "Speaker dots (engraved)", "Decoration."))
L.append(f'<path d="M{X(0)} {Y(PH)+40} H{X(PW)}" stroke="#333" stroke-width="3"/><path d="M{X(0)} {Y(PH)+28} v24 M{X(PW)} {Y(PH)+28} v24" stroke="#333" stroke-width="3"/>')
L.append(f'<text x="{X(CX)}" y="{Y(PH)+76}" font-size="24" text-anchor="middle" fill="#333">{PW:.0f} mm wide</text>')
L.append(f'<path d="M{X(0)-40} {Y(0)} V{Y(PH)}" stroke="#333" stroke-width="3"/><path d="M{X(0)-52} {Y(0)} h24 M{X(0)-52} {Y(PH)} h24" stroke="#333" stroke-width="3"/>')
L.append(f'<text transform="translate({X(0)-56},{Y(PH/2)}) rotate(-90)" font-size="24" text-anchor="middle" fill="#333">{PH:.0f} mm tall</text>')
prev = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="'Arial Rounded MT Bold',Arial,sans-serif">
<rect width="{W}" height="{H}" fill="#fff"/>
<text x="50" y="62" font-size="42" fill="#222">Front panel: cutting file preview</text>
<text x="50" y="100" font-size="22" fill="#555" font-family="Helvetica Neue,Arial,sans-serif">Red lines are cut through. Blue lines are engraved on the surface. Drawn to scale.</text>
<rect x="{X(0)}" y="{Y(0)}" width="{PW*S}" height="{PH*S}" rx="{R*S}" fill="#fbfbfd"/>
<g transform="translate({OX},{OY}) scale({S})">{geometry(CUT, ENG, 0.6, 0.45)}</g>
{''.join(L)}
</svg>"""
hp = os.path.join(D, "frontpanel.html"); open(hp, "w").write(f"<html><body style='margin:0'>{prev}</body></html>")
out_png = os.path.join(D, "photo-booth-front-panel-preview.png")
subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                f"--window-size={W},{H}", f"--screenshot={out_png}", "file://" + hp], check=True, capture_output=True)

# ---------------- checks ----------------
feats = {"webcam": (CAM_Y-CAM_D/2, CAM_Y+CAM_D/2, CAM_D), "arrow pad": (PAD_Y-PAD_B, PAD_Y+PAD_B, 2*PAD_B), "button": (BTN_Y-BTN_D/2, BTN_Y+BTN_D/2, BTN_D),
         "screen": (SCR_Y-SCR_H/2, SCR_Y+SCR_H/2, SCR_W), "3 circles": (DOT3_Y-DOT3_R, DOT3_Y+DOT3_R, 2*(DOT3_DX+DOT3_R)),
         "speaker": (SPK_Y-SPK_R, SPK_Y+2*SPK_PITCH+SPK_R, 4*SPK_PITCH+2*SPK_R), "slot": (SLOT_Y-SLOT_H/2, SLOT_Y+SLOT_H/2, SLOT_W)}
prev_name, prev_bot = "top edge", 0.0
for n, (t, b, w) in feats.items():
    print(f"{n:10s} y {t:6.1f}..{b:6.1f}  gap above {t-prev_bot:5.1f} mm ({prev_name})  side margin {(PW-w)/2:5.1f} mm")
    prev_name, prev_bot = n, b
print(f"bottom margin {PH-prev_bot:.1f} mm")
print("Pi + screen board behind window (85.3 x 55.6):", f"y {SCR_Y-27.8:.1f}..{SCR_Y+27.8:.1f}, side margin {(PW-85.3)/2:.1f} mm")
print("button rim (38 mm) bottom:", BTN_Y+19, " / Qwiic board (25.4) bottom:", BTN_Y+12.7)
print(out_svg); print(out_png)
