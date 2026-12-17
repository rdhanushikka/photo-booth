# Front panel, version 2 (2026-12-16), after measuring the real parts.
# Writes two cutting files (buttons cut out / buttons engraved) and one labelled preview.
# Needs Python 3 and Google Chrome (for the preview only).
import os, math, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# ---- sizes in mm; y is measured down from the top edge ----
PW, PH, R = 165.0, 310.0, 15.0        # v3: widened from 120 so the USB plugs on the Pi fit INSIDE the box (user: acrylic not cut yet, USB plug a bit over 20 mm)
CX = PW / 2
CAM_Y, CAM_D = 28.0, 20.0             # lens hole. Camera front MEASURED 70 x 25, so a 20 mm hole is fully backed by it. Lens width NOT measured.
PAD_Y, PAD_A, PAD_B = 66.0, 4.0, 11.0 # arrow pad
BTN_Y, BTN_D = 104.0, 30.0            # "A" button hole (the printed cap will be made to fit)
SCR_Y, SCR_W, SCR_H = 160.0, 80.0, 51.5   # window. Screen MEASURED 85 x 55 overall; lit area not measured, dark margin blends into black acrylic
DOT3_Y, DOT3_R, DOT3_DX = 197.0, 3.5, 22.0
SPK_Y, SPK_PITCH, SPK_R = 208.0, 5.0, 1.0
FLOOR = 4.0                           # GUESS: thickness of the box floor the printer stands on (cardboard not measured)
PRN_H, PRN_SLOT = 85.0, 46.0          # MEASURED: printer on edge is 85 tall, paper slot 46 above the table
SLOT_W, SLOT_H = 62.0, 12.0           # 58 mm paper + 2 each side; 12 tall at the user's request
SLOT_Y = PH - FLOOR - PRN_SLOT
CUT, ENG = "#ff0000", "#0000ff"

def cross_path(cx, cy, a, b, r):
    P = [(-a,-b,1),(a,-b,1),(a,-a,0),(b,-a,1),(b,a,1),(a,a,0),(a,b,1),(-a,b,1),(-a,a,0),(-b,a,1),(-b,-a,1),(-a,-a,0)]
    d = []
    for i, (x, y, rnd) in enumerate(P):
        px, py, _ = P[i-1]; nx, ny, _ = P[(i+1) % len(P)]
        if not rnd:
            d.append(f'{"M" if not d else "L"}{cx+x:.3f} {cy+y:.3f}'); continue
        l1 = math.hypot(x-px, y-py); l2 = math.hypot(nx-x, ny-y)
        d.append(f'{"M" if not d else "L"}{cx+x+(px-x)/l1*r:.3f} {cy+y+(py-y)/l1*r:.3f} A{r} {r} 0 0 1 {cx+x+(nx-x)/l2*r:.3f} {cy+y+(ny-y)/l2*r:.3f}')
    return " ".join(d) + " Z"

def geometry(button_holes, sw):
    bcol = CUT if button_holes else ENG
    g = [f'<circle cx="{CX}" cy="{CAM_Y}" r="{CAM_D/2}" fill="none" stroke="{CUT}" stroke-width="{sw}"/>',
         f'<path d="{cross_path(CX, PAD_Y, PAD_A, PAD_B, 1.0)}" fill="none" stroke="{bcol}" stroke-width="{sw}"/>',
         f'<circle cx="{CX}" cy="{BTN_Y}" r="{BTN_D/2}" fill="none" stroke="{CUT}" stroke-width="{sw}"/>',
         f'<rect x="{CX-SCR_W/2}" y="{SCR_Y-SCR_H/2}" width="{SCR_W}" height="{SCR_H}" rx="1" fill="none" stroke="{CUT}" stroke-width="{sw}"/>']
    for dx in (-DOT3_DX, 0, DOT3_DX):
        g.append(f'<circle cx="{CX+dx}" cy="{DOT3_Y}" r="{DOT3_R}" fill="none" stroke="{bcol}" stroke-width="{sw}"/>')
    for i in range(5):
        for j in range(3):
            g.append(f'<circle cx="{CX+(i-2)*SPK_PITCH}" cy="{SPK_Y+j*SPK_PITCH}" r="{SPK_R}" fill="none" stroke="{ENG}" stroke-width="{sw}"/>')
    g.append(f'<rect x="{CX-SLOT_W/2}" y="{SLOT_Y-SLOT_H/2}" width="{SLOT_W}" height="{SLOT_H}" rx="3" fill="none" stroke="{CUT}" stroke-width="{sw}"/>')
    g.append(f'<rect x="0" y="0" width="{PW}" height="{PH}" rx="{R}" fill="none" stroke="{CUT}" stroke-width="{sw}"/>')
    return "\n".join(g)

for holes, name in ((True, "photo-booth-front-panel-v3-wide-button-holes.svg"), (False, "photo-booth-front-panel-v3-wide.svg")):
    open(os.path.join(ROOT, "laser-cut", name), "w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{PW+10}mm" height="{PH+10}mm" viewBox="-5 -5 {PW+10} {PH+10}">\n{geometry(holes, 0.1)}\n</svg>\n')

# ---- labelled preview ----
S, OX, OY, W, H = 4.0, 150, 150, 1680, 1560
def lab(ty, y, col, title, sub):
    subs = "".join(f'<text x="900" y="{ty+28+i*26}" font-size="19" fill="{col}">{l}</text>' for i, l in enumerate(sub.split("|")))
    return (f'<path d="M{OX+CX*S+70} {OY+y*S} L885 {ty-8}" stroke="{col}" stroke-width="2" stroke-dasharray="3 6"/>'
            f'<text x="900" y="{ty}" font-size="25" font-weight="bold" fill="#222">{title}</text>{subs}')
G, O, B = "#2e9e5b", "#e08a00", "#2a6fdb"
L = [lab(190, CAM_Y, G, f"Lens hole: {CAM_D:g} mm", "MEASURED camera front is 70 x 25 mm, so it covers this|hole fully. No printed ring needed."),
     lab(380, PAD_Y, "#6b7385", "Arrow pad: 22 mm cross", "Cut out in the button-holes file, engraved in the other."),
     lab(520, BTN_Y, B, f"A button hole: {BTN_D:g} mm", "The printed A cap will be made to fit this hole."),
     lab(720, SCR_Y, G, f"Screen window: {SCR_W:g} x {SCR_H:g} mm", "MEASURED screen is 85 x 55 mm. The window hides about|2 mm of its edge all round."),
     lab(920, DOT3_Y, "#6b7385", "Three small buttons: 7 mm", "Cut out or engraved, as for the arrow pad."),
     lab(1030, SPK_Y+5, "#6b7385", "Speaker dots (engraved)", "Decoration."),
     lab(1160, SLOT_Y, G, f"Paper slot: {SLOT_W:g} x {SLOT_H:g} mm", f"MEASURED: printer on edge is 85 tall with its slot 46 up.|Slot centre is {PH-SLOT_Y:g} mm above the bottom edge.|" + f"GUESS: a {FLOOR:g} mm box floor under the printer."),
     f'<rect x="{OX+(CX-42.5)*S}" y="{OY+(PH-FLOOR-PRN_H)*S}" width="{85*S}" height="{PRN_H*S}" fill="none" stroke="#999" stroke-width="2" stroke-dasharray="8 6"/>'
     f'<text x="{OX+CX*S}" y="{OY+(PH-FLOOR-PRN_H)*S+26}" font-size="18" fill="#777" text-anchor="middle">printer behind (dashed)</text>',
     f'<rect x="{OX+(CX-42.5)*S}" y="{OY+(SCR_Y-27.5)*S}" width="{85*S}" height="{55*S}" fill="none" stroke="#999" stroke-width="2" stroke-dasharray="8 6"/>',
     f'<rect x="{OX+(CX-35)*S}" y="{OY+(CAM_Y-12.5)*S}" width="{70*S}" height="{25*S}" fill="none" stroke="#999" stroke-width="2" stroke-dasharray="8 6"/>']
prev = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="Helvetica Neue,Arial,sans-serif">
<rect width="{W}" height="{H}" fill="#fff"/>
<text x="50" y="62" font-size="40" font-weight="bold" fill="#222">Front panel, version 3 (wide): {PW:g} x {PH:g} mm</text>
<text x="50" y="98" font-size="21" fill="#555">Red = cut through. Blue = engrave. Dashed grey = the real parts sitting behind the panel. Shown: the button-holes file.</text>
<g transform="translate({OX},{OY}) scale({S})">{geometry(True, 0.6)}</g>
{''.join(L)}
<text x="{OX+CX*S}" y="{OY+PH*S+40}" font-size="22" fill="#222" text-anchor="middle">{PW:g} mm wide, {PH:g} mm tall</text>
</svg>"""
hp = os.path.join(ROOT, "pictures", "_tmp.html"); open(hp, "w").write(f"<html><body style='margin:0'>{prev}</body></html>")
png = os.path.join(ROOT, "pictures", "photo-booth-front-panel-v3-wide-preview.png")
subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                f"--window-size={W},{H}", f"--screenshot={png}", "file://" + hp], check=True, capture_output=True)
os.remove(hp)

# ---- spacing check ----
rows = [("lens hole", CAM_Y-CAM_D/2, CAM_Y+CAM_D/2), ("camera body behind", CAM_Y-12.5, CAM_Y+12.5), ("arrow pad + flange", PAD_Y-13.5, PAD_Y+13.5),
        ("A hole", BTN_Y-15, BTN_Y+15), ("screen window", SCR_Y-SCR_H/2, SCR_Y+SCR_H/2), ("screen board behind", SCR_Y-27.5, SCR_Y+27.5),
        ("small buttons + flange", DOT3_Y-6, DOT3_Y+6), ("speaker dots", SPK_Y-1, SPK_Y+11), ("printer behind", PH-FLOOR-PRN_H, PH-FLOOR), ("paper slot", SLOT_Y-SLOT_H/2, SLOT_Y+SLOT_H/2)]
for n, a, b in rows: print(f"{n:24s} y {a:6.2f} .. {b:6.2f}")
print("window overlap on screen: %.2f sides, %.2f top/bottom" % ((85-SCR_W)/2, (55-SCR_H)/2))
print("lens hole overlap by camera body: %.2f top/bottom" % ((25-CAM_D)/2))
print("gap screen board -> printer top: %.2f" % (PH-FLOOR-PRN_H-(SCR_Y+27.5)))
print("slot bottom margin %.2f, slot side margin %.2f" % (PH-SLOT_Y-SLOT_H/2, (PW-SLOT_W)/2))
