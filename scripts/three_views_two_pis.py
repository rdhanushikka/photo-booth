# Front / back / side picture of the booth with TWO Raspberry Pis (camera Pi + button Pi, talking over Wi-Fi).
# Needs only Python 3 and Google Chrome. Writes pictures/photo-booth-front-back-side-two-pis.png
# Sizes: front-panel layout comes from front_panel_v2.py. DEPTH, the Pi stack heights and where the button Pi sits
# are PLANNING GUESSES: the side panels are not designed yet.
import os, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 2.3
PW, PH = 120, 310
DEPTH = 70            # GUESS: box depth behind the panel
WALL = 4              # GUESS: cardboard thickness
CAM_Y, PAD_Y, A_Y, SCR_Y, DOT_Y, SLOT_Y = 28, 66, 104, 160, 197, 260
o = []
def rect(x, y, w, h, fill, st="#222", rx=0, sw=1.3, extra=""):
    o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{st}" stroke-width="{sw}" {extra}/>')
def text(x, y, t, size=17, fill="#111", anchor="start", weight="normal"):
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">{t}</text>')
def lab(tx, ty, t, x2, y2, side="l", col="#111", lines=None):
    # label text at (tx,ty); leader from the text's near end to (x2,y2)
    lx = tx + 4 if side == "r" else tx - 4
    o.append(f'<line x1="{lx:.1f}" y1="{ty-6:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="1.3"/>')
    text(tx + (8 if side == "r" else -8), ty, t, 17, col, "start" if side == "r" else "end")
    for i, extra in enumerate(lines or []):
        text(tx + (8 if side == "r" else -8), ty + 20 * (i + 1), extra, 17, col, "start" if side == "r" else "end")

Y0 = 150
# ================= FRONT =================
FX = 200
fx = lambda x: FX + x * S
fy = lambda y: Y0 + y * S
text(FX + PW * S / 2, 96, "FRONT", 26, "#111", "middle", "bold"); text(FX + PW * S / 2, 122, "what guests see", 17, "#555", "middle")
rect(fx(0), fy(0), PW * S, PH * S, "#151515", "#000", 15 * S)
o.append(f'<circle cx="{fx(60)}" cy="{fy(CAM_Y)}" r="{10*S}" fill="#2a2f3a" stroke="#555"/><circle cx="{fx(60)}" cy="{fy(CAM_Y)}" r="{4*S}" fill="#5b6f8f"/>')
rect(fx(56), fy(PAD_Y - 11), 8 * S, 22 * S, "#3b3b3b", "#666", 2); rect(fx(49), fy(PAD_Y - 4), 22 * S, 8 * S, "#3b3b3b", "#666", 2)
o.append(f'<circle cx="{fx(60)}" cy="{fy(A_Y)}" r="{15*S}" fill="#5b8def" stroke="#234"/>'); text(fx(60), fy(A_Y) + 9, "A", 26, "#fff", "middle", "bold")
rect(fx(20), fy(SCR_Y - 25.75), 80 * S, 51.5 * S, "#bfe3ff", "#444", 2); text(fx(60), fy(SCR_Y) + 5, "live picture", 14, "#234", "middle")
for dx in (-22, 0, 22):
    o.append(f'<circle cx="{fx(60+dx)}" cy="{fy(DOT_Y)}" r="{3.5*S}" fill="#3b3b3b" stroke="#666"/>')
for r in range(3):
    for c in range(5):
        o.append(f'<circle cx="{fx(50+c*5)}" cy="{fy(208+r*5)}" r="{1*S}" fill="#444"/>')
rect(fx(29), fy(SLOT_Y - 6), 62 * S, 12 * S, "#000", "#555", 2)
rect(fx(31), fy(SLOT_Y - 2), 58 * S, 34 * S, "#fafafa", "#bbb"); text(fx(60), fy(SLOT_Y + 16), "photo strip", 13, "#777", "middle")
lab(FX - 30, fy(CAM_Y) + 5, "camera lens", fx(0), fy(CAM_Y))
lab(FX - 30, fy(PAD_Y) + 5, "arrow pad", fx(0), fy(PAD_Y), lines=["(decoration)"])
lab(FX - 30, fy(A_Y) + 5, "A button", fx(0), fy(A_Y), lines=["starts the photos"])
lab(FX - 30, fy(SCR_Y) + 5, "screen", fx(0), fy(SCR_Y), lines=["(also touch)"])
lab(FX - 30, fy(DOT_Y) + 5, "small buttons", fx(0), fy(DOT_Y), lines=["(decoration)"])
lab(FX - 30, fy(SLOT_Y) + 5, "paper slot", fx(0), fy(SLOT_Y))

# ================= BACK (seen from behind, back wall taken off) =================
BX = 760
bx = lambda x: BX + (PW - x) * S      # mirrored
by = fy
text(BX + PW * S / 2, 96, "BACK", 26, "#111", "middle", "bold"); text(BX + PW * S / 2, 122, "back wall off, looking in", 17, "#555", "middle")
rect(BX, by(0), PW * S, PH * S, "#2b2b2b", "#000", 15 * S)
def brect(x0, y0, x1, y1, fill, st="#222", rx=0, extra=""):
    rect(bx(x1), by(y0), (x1 - x0) * S, (y1 - y0) * S, fill, st, rx, 1.3, extra)
# camera holder + camera + pegs + band
brect(60 - 52.25, 7.25, 60 + 52.25, 48.75, "#f2a33a", "#7a4b00", 4)
brect(25, 15.5, 95, 40.5, "#555", "#222", 10)
for sx in (-1, 1):
    o.append(f'<circle cx="{bx(60+sx*45.75)}" cy="{by(CAM_Y)}" r="{6.5*S}" fill="#e8612c" stroke="#7a2a00"/>')
o.append(f'<rect x="{bx(60+45.75):.1f}" y="{by(CAM_Y-3):.1f}" width="{91.5*S:.1f}" height="{6*S:.1f}" rx="{3*S}" fill="none" stroke="#2fbf8f" stroke-width="3"/>')
# A cup with button board
o.append(f'<circle cx="{bx(60)}" cy="{by(A_Y)}" r="{24*S}" fill="#3d3d3d" stroke="#111"/>')
brect(47.5, A_Y - 12.5, 72.5, A_Y + 12.5, "#d8342c", "#611")
# camera Pi (behind the screen)
brect(17.5, SCR_Y - 28, 102.5, SCR_Y + 28, "#2e9e5b", "#14532d", 4)
text(bx(60), by(SCR_Y) - 2, "CAMERA Pi", 17, "#fff", "middle", "bold"); text(bx(60), by(SCR_Y) + 18, "screen is on its front", 14, "#e6ffe6", "middle")
# printer
brect(17.5, 221, 102.5, 306, "#1f2937", "#000", 8)
text(bx(60), by(258), "printer", 17, "#fff", "middle", "bold"); text(bx(60), by(258) + 20, "standing on its edge", 14, "#cbd5e1", "middle"); text(bx(60), by(258) + 40, "Bluetooth, no cable", 14, "#cbd5e1", "middle")
# button Pi on the back wall, see-through
brect(32, 50, 88, 135, "#7ee0a6", "#14532d", 4, 'fill-opacity="0.45" stroke-dasharray="7 5"')
text(bx(60), by(64), "BUTTON Pi", 17, "#063", "middle", "bold")
# cables
def path(d, col, w=3, dash=""):
    da = ('stroke-dasharray="%s"' % dash) if dash else ""
    o.append('<path d="%s" fill="none" stroke="%s" stroke-width="%s" %s stroke-linecap="round"/>' % (d, col, w, da))
path(f"M{bx(60)} {by(A_Y-8)} C {bx(60)} {by(84)}, {bx(72)} {by(80)}, {bx(72)} {by(72)}", "#e0a800", 4)                       # Qwiic
path(f"M{bx(40)} {by(40.5)} C {bx(20)} {by(60)}, {bx(8)} {by(120)}, {bx(17.5)} {by(SCR_Y-8)}", "#9ca3af", 4)                     # webcam USB
path(f"M{bx(17.5)} {by(SCR_Y+12)} C {bx(6)} {by(SCR_Y+16)}, {bx(4)} {by(SCR_Y+20)}, {bx(-12)} {by(SCR_Y+22)}", "#111", 4)        # power camera Pi
path(f"M{bx(32)} {by(120)} C {bx(14)} {by(124)}, {bx(6)} {by(128)}, {bx(-12)} {by(132)}", "#111", 4)                              # power button Pi
# wifi
path(f"M{bx(92)} {by(112)} C {bx(112)} {by(120)}, {bx(112)} {by(150)}, {bx(100)} {by(158)}", "#2563eb", 3, "3 6")
RX = BX + PW * S + 34
lab(RX, by(18) + 5, "camera in its holder,", bx(8), by(22), "r", lines=["one rubber band round the pegs"])
lab(RX, by(54) + 5, "BUTTON Pi (see-through here)", bx(32), by(58), "r", "#063", lines=["fixed to the back wall,", "behind the A button"])
lab(RX, by(90) + 5, "webcam USB cable to the camera Pi", bx(11), by(96), "r", "#555")
lab(RX, by(106) + 5, "A button cup + red button board,", bx(36), by(A_Y + 4), "r", lines=["short yellow cable to the button Pi"])
lab(RX, by(132) + 5, "power cable, button Pi", bx(-12), by(132), "r")
lab(RX, by(SCR_Y + 22) + 5, "power cable, camera Pi", bx(-12), by(SCR_Y + 22), "r", lines=["(both leave through a hole", "in the side wall)"])
lab(BX - 30, by(134) + 5, "Wi-Fi between", bx(112), by(134), "l", "#2563eb", lines=["the two Pis", "(no wire)"])

# ================= SIDE (cut through, front panel on the left) =================
SX = 1500
sx_ = lambda d: SX + d * S
sy = fy
text(SX + DEPTH * S / 2, 96, "SIDE", 26, "#111", "middle", "bold"); text(SX + DEPTH * S / 2, 122, "sliced through", 17, "#555", "middle")
def srect(d0, y0, d1, y1, fill, st="#222", rx=0, extra=""):
    rect(sx_(d0), sy(y0), (d1 - d0) * S, (y1 - y0) * S, fill, st, rx, 1.3, extra)
# cardboard box: top, bottom, back
srect(0, 0, DEPTH, WALL, "#c9a56b", "#7a5a2a"); srect(0, PH - WALL, DEPTH, PH, "#c9a56b", "#7a5a2a"); srect(DEPTH - WALL, 0, DEPTH, PH, "#c9a56b", "#7a5a2a")
# front panel with openings
for a, b in ((0, CAM_Y - 10), (CAM_Y + 10, A_Y - 15), (A_Y + 15, SCR_Y - 25.75), (SCR_Y + 25.75, SLOT_Y - 6), (SLOT_Y + 6, PH)):
    srect(-2, a, 0, b, "#151515", "#000")
# camera + holder
srect(0, 13.25, 12, 15.25, "#f2a33a", "#7a4b00"); srect(0, 40.75, 12, 42.75, "#f2a33a", "#7a4b00"); srect(0, 15.5, 20, 40.5, "#555", "#222", 3)
# A cap + cup + board
srect(-5, A_Y - 14.7, 0, A_Y + 14.7, "#5b8def", "#234"); srect(0, A_Y - 18, 1.5, A_Y + 18, "#5b8def", "#234")
for a, b in ((A_Y - 24, A_Y - 19), (A_Y + 19, A_Y + 24)):
    srect(0, a, 24, b, "#3d3d3d", "#111")
srect(1.5, A_Y - 6, 12.5, A_Y + 6, "#f4f4f4", "#666"); srect(12.5, A_Y - 12.5, 14.1, A_Y + 12.5, "#d8342c", "#611")
# screen + camera Pi stack (heights are guesses)
srect(0, SCR_Y - 27.5, 7, SCR_Y + 27.5, "#8fb9e6", "#234"); srect(7, SCR_Y - 20, 19, SCR_Y - 12, "#222", "#000"); srect(19, SCR_Y - 28, 21, SCR_Y + 28, "#2e9e5b", "#14532d"); srect(21, SCR_Y - 22, 36, SCR_Y + 22, "#9aa3ad", "#555", 2, 'fill-opacity="0.7"')
# printer + paper
srect(0, 221, 34, 306, "#1f2937", "#000", 6)
o.append(f'<path d="M{sx_(4)} {sy(SLOT_Y)} L{sx_(-14)} {sy(SLOT_Y)} Q {sx_(-24)} {sy(SLOT_Y)} {sx_(-24)} {sy(SLOT_Y+14)} L{sx_(-24)} {sy(SLOT_Y+34)}" fill="none" stroke="#fff" stroke-width="5"/><path d="M{sx_(4)} {sy(SLOT_Y)} L{sx_(-14)} {sy(SLOT_Y)} Q {sx_(-24)} {sy(SLOT_Y)} {sx_(-24)} {sy(SLOT_Y+14)} L{sx_(-24)} {sy(SLOT_Y+34)}" fill="none" stroke="#999" stroke-width="1"/>')
# button Pi on the back wall: board, then its add-on board towards the front
srect(DEPTH - WALL - 8, 50, DEPTH - WALL - 6, 135, "#2e9e5b", "#14532d"); srect(DEPTH - WALL - 20, 52, DEPTH - WALL - 18, 133, "#7c3aed", "#3b1a7a"); srect(DEPTH - WALL - 18, 56, DEPTH - WALL - 8, 64, "#222", "#000")
path(f"M{sx_(14.1)} {sy(A_Y-10)} C {sx_(30)} {sy(A_Y-22)}, {sx_(40)} {sy(76)}, {sx_(DEPTH-WALL-20)} {sy(72)}", "#e0a800", 4)
path(f"M{sx_(DEPTH-WALL-22)} {sy(128)} C {sx_(34)} {sy(136)}, {sx_(46)} {sy(140)}, {sx_(36)} {sy(SCR_Y-18)}", "#2563eb", 3, "3 6")
RS = SX + DEPTH * S + 30
lab(RS, sy(8) + 5, "cardboard box", sx_(DEPTH - 2), sy(12), "r", "#7a5a2a", lines=["(top, back, bottom)"])
lab(RS, sy(34) + 5, "camera, 20 mm deep", sx_(20), sy(30), "r")
lab(RS, sy(66) + 5, "BUTTON Pi on the back wall,", sx_(DEPTH - WALL - 7), sy(70), "r", "#063", lines=["with its purple add-on board", "(the yellow cable plugs in there)"])
lab(RS, sy(112) + 5, "A button, cup and", sx_(24), sy(A_Y + 4), "r", lines=["red button board"])
lab(RS, sy(146) + 5, "Wi-Fi (no wire)", sx_(42), sy(140), "r", "#2563eb")
lab(RS, sy(170) + 5, "screen, then the", sx_(36), sy(SCR_Y + 6), "r", lines=["CAMERA Pi behind it"])
lab(RS, sy(262) + 5, "printer on its edge,", sx_(34), sy(262), "r", lines=["34 mm deep"])
lab(SX - 60, sy(SLOT_Y + 30) + 5, "photo strip", sx_(-24), sy(SLOT_Y + 28), "l", lines=["comes out"])
lab(SX - 60, sy(A_Y) + 5, "A cap", sx_(-5), sy(A_Y), "l")
lab(SX - 60, sy(60) + 5, "black front", sx_(-2), sy(60), "l", lines=["panel"])
# depth dimension
o.append(f'<line x1="{sx_(0)}" y1="{sy(PH)+26}" x2="{sx_(DEPTH)}" y2="{sy(PH)+26}" stroke="#555" stroke-width="1.3"/><line x1="{sx_(0)}" y1="{sy(PH)+20}" x2="{sx_(0)}" y2="{sy(PH)+32}" stroke="#555"/><line x1="{sx_(DEPTH)}" y1="{sy(PH)+20}" x2="{sx_(DEPTH)}" y2="{sy(PH)+32}" stroke="#555"/>')
text(sx_(DEPTH / 2), sy(PH) + 48, f"about {DEPTH} mm deep (not final)", 15, "#555", "middle")
o.append(f'<line x1="{fx(0)}" y1="{fy(PH)+26}" x2="{fx(PW)}" y2="{fy(PH)+26}" stroke="#555" stroke-width="1.3"/>'); text(fx(60), fy(PH) + 48, "120 mm wide, 310 mm tall", 15, "#555", "middle")

W, H = 2080, 960
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="Arial">
<rect width="{W}" height="{H}" fill="#fdf3e7"/>
<text x="{W/2}" y="46" text-anchor="middle" font-size="30" font-weight="bold">Photo booth with two Raspberry Pis</text>
{"".join(o)}
<text x="{W/2}" y="{H-18}" text-anchor="middle" font-size="16" fill="#555">Plan picture. The front panel is to size. The box depth, the Pi thicknesses and where the button Pi sits are not final: the side panels are not designed yet.</text>
</svg>'''
tmp = os.environ.get("TMPOUT", ROOT)
open(os.path.join(tmp, "views.svg"), "w").write(svg)
out = os.path.join(ROOT, "pictures", "photo-booth-front-back-side-two-pis.png")
subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={W},{H}", f"--screenshot={out}", "file://" + os.path.join(tmp, "views.svg")], stderr=subprocess.DEVNULL)
print("wrote", out)
