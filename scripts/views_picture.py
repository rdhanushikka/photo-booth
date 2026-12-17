import os, subprocess
D = os.path.dirname(os.path.abspath(__file__))
W, H = 2400, 1500
S = 3.6
PW, PH = 120, 290
OR, ORD = "#f59f3c", "#7a4a12"
WOOD, WOODD = "#e6cfa5", "#9a7b45"
INK = "#2d2a26"
els = []

def badge(x, y, n, col=OR):
    return f'<circle cx="{x}" cy="{y}" r="17" fill="{col}" stroke="#fff" stroke-width="3"/><text x="{x}" y="{y+7}" font-size="20" text-anchor="middle" fill="#fff">{n}</text>'
def tag(x, y, t, col="#555", anchor="start", size=19):
    return "".join(f'<text x="{x}" y="{y+i*(size+5)}" font-size="{size}" fill="{col}" text-anchor="{anchor}" font-family="Helvetica Neue,Arial,sans-serif">{l}</text>' for i, l in enumerate(t.split("|")))
def lead(x1, y1, x2, y2):
    return f'<path d="M{x1} {y1} L{x2} {y2}" stroke="#7a6a5a" stroke-width="2" stroke-dasharray="2 7" stroke-linecap="round"/>'


# =============== VIEW 0: the front ===============
FX, FY = 110, 190
def XF(v): return FX + v * S
def YF(v): return FY + v * S
els.append(f'<text x="{XF(60)}" y="{FY-60}" font-size="26" text-anchor="middle" fill="{INK}">Front</text>')
els.append(tag(XF(60), FY - 32, "(what guests see)", "#8a7b6b", "middle"))
els.append(f'<path d="M{XF(100)} {YF(0)+4} q60 -60 10 -84 q-50 -20 -70 14" stroke="#e25c5c" stroke-width="8" fill="none" stroke-linecap="round" opacity="0"/>')
els.append(f'<rect x="{XF(0)+8}" y="{YF(0)+10}" width="{PW*S}" height="{PH*S}" rx="{15*S}" fill="#e3d5c3"/>')
els.append(f'<rect x="{XF(0)}" y="{YF(0)}" width="{PW*S}" height="{PH*S}" rx="{15*S}" fill="#fdfdfd" stroke="#c9ced6" stroke-width="3"/>')
els.append(f'<circle cx="{XF(60)}" cy="{YF(28)}" r="{15*S}" fill="#3a3f48" stroke="#22252b" stroke-width="2"/><circle cx="{XF(60)}" cy="{YF(28)}" r="{8*S}" fill="#11131a" stroke="#5a6c96" stroke-width="4"/><circle cx="{XF(57)}" cy="{YF(25)}" r="6" fill="#fff" opacity=".7"/>')
a, b = 4, 11
els.append(f'<path d="M{XF(60-a)} {YF(66-b)} h{2*a*S} v{(b-a)*S} h{(b-a)*S} v{2*a*S} h{-(b-a)*S} v{(b-a)*S} h{-2*a*S} v{-(b-a)*S} h{-(b-a)*S} v{-2*a*S} h{(b-a)*S} z" fill="none" stroke="#b9c0cc" stroke-width="3"/>')
els.append(f'<circle cx="{XF(60)}" cy="{YF(104)}" r="{14.6*S}" fill="#58b4f0" stroke="#1f6fb0" stroke-width="3"/><ellipse cx="{XF(56)}" cy="{YF(98)}" rx="{6*S}" ry="{3.5*S}" fill="#fff" opacity=".35"/><text x="{XF(60)}" y="{YF(104)+22}" font-size="64" text-anchor="middle" fill="#fff">A</text>')
els.append(f'<rect x="{XF(60-36.95)}" y="{YF(160-24.75)}" width="{73.9*S}" height="{49.5*S}" rx="4" fill="#1d2433" stroke="#8d97a6" stroke-width="2"/>')
els.append(f'<circle cx="{XF(60)}" cy="{YF(154)}" r="{12*S}" fill="#ffd866"/><circle cx="{XF(55.5)}" cy="{YF(151)}" r="6" fill="#2d2a26"/><circle cx="{XF(64.5)}" cy="{YF(151)}" r="6" fill="#2d2a26"/><path d="M{XF(53.5)} {YF(157)} q{6.5*S} {6*S} {13*S} 0" stroke="#2d2a26" stroke-width="5" fill="none" stroke-linecap="round"/>')
els.append(f'<text x="{XF(60)}" y="{YF(180)}" font-size="26" text-anchor="middle" fill="#fff">3 ... 2 ... 1</text>')
for dx in (-22, 0, 22):
    els.append(f'<circle cx="{XF(60+dx)}" cy="{YF(196)}" r="{3.5*S}" fill="none" stroke="#b9c0cc" stroke-width="3"/>')
for i in range(5):
    for j in range(3):
        els.append(f'<circle cx="{XF(50+5*i)}" cy="{YF(208+5*j)}" r="{1*S}" fill="none" stroke="#b9c0cc" stroke-width="2"/>')
els.append(f'<rect x="{XF(29)}" y="{YF(227)}" width="{62*S}" height="{6*S}" rx="{3*S}" fill="#2d2a26"/>')
els.append(f'<rect x="{XF(31)}" y="{YF(230)}" width="{58*S}" height="{42*S}" fill="#fff" stroke="#b9b9b2" stroke-width="2"/>')
for k in range(2):
    els.append(f'<rect x="{XF(35)}" y="{YF(235+18*k)}" width="{50*S}" height="{15*S}" fill="#cfd4dc"/><circle cx="{XF(60)}" cy="{YF(242.5+18*k)}" r="{4*S}" fill="#8d97a6"/>')
els.append(tag(XF(60), YF(PH) + 34, "no screws on the front", "#8a7b6b", "middle"))
# =============== VIEW 1 ===============
OX, OY = 900, 190
def X(v): return OX + v * S
def Y(v): return OY + v * S
def R(x, y, w, h, fill, stroke, rx=0, sw=2, extra=""):
    return f'<rect x="{X(x)}" y="{Y(y)}" width="{w*S}" height="{h*S}" rx="{rx*S}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'
els.append(f'<text x="{X(60)}" y="{OY-60}" font-size="26" text-anchor="middle" fill="{INK}">Back</text>')
els.append(tag(X(60), OY - 32, "(back panel taken off, looking in)", "#8a7b6b", "middle"))
els.append(R(0, 0, PW, PH, "#f4f5f8", "#b9c0cc", 15))                     # front plate, seen from behind
els.append(R(3, 3, 114, 284, "none", WOODD, 2, 3))                        # box walls
els.append(R(3, 3, 114, 284, "none", WOOD, 2, 9, 'opacity=".9"'))
# holes in the plate (seen from behind)
els.append(f'<circle cx="{X(60)}" cy="{Y(28)}" r="{15*S}" fill="#fff" stroke="#b9c0cc" stroke-width="2" stroke-dasharray="6 5"/>')
els.append(f'<circle cx="{X(60)}" cy="{Y(104)}" r="{15*S}" fill="#fff" stroke="#b9c0cc" stroke-width="2" stroke-dasharray="6 5"/>')
def screw(y, reach=17, nutx=12.5):
    out = ""
    for side in (0, 1):
        x0, x1 = (0, reach) if side == 0 else (120 - reach, 120)
        nx = nutx if side == 0 else 120 - nutx - 2.6
        hx = X(0) - 12 if side == 0 else X(120)
        out += f'<rect x="{X(x0)}" y="{Y(y)-4}" width="{(x1-x0)*S}" height="8" fill="#aab2bd" stroke="#2f343b" stroke-width="1.5"/>'
        out += f'<rect x="{hx}" y="{Y(y)-10}" width="12" height="20" rx="4" fill="#6f7782" stroke="#2f343b" stroke-width="1.5"/>'
        out += f'<rect x="{X(nx)}" y="{Y(y)-2.75*S}" width="{2.6*S}" height="{5.5*S}" rx="2" fill="#dfe3e8" stroke="#2f343b" stroke-width="2"/>'
    return out
# --- webcam + cradle (2) + ring (4)
els.append(f'<circle cx="{X(60)}" cy="{Y(28)}" r="{17.5*S}" fill="none" stroke="{OR}" stroke-width="6"/>')              # ring edge peeking round the hole
els.append(R(6, 43, 108, 6, OR, ORD))                                    # bar across the box
els.append(R(26, 30, 3, 13, OR, ORD)); els.append(R(91, 30, 3, 13, OR, ORD))   # tray sides
els.append(screw(46))
els.append(R(30, 13, 60, 30, "#3a3f48", "#1d2026", 6))                    # webcam body
els.append(f'<path d="M{X(40)} {Y(47)} V{Y(11)} M{X(80)} {Y(47)} V{Y(11)}" stroke="#e25c5c" stroke-width="7"/>')         # straps
els.append(f'<path d="M{X(60)} {Y(43)} C{X(60)} {Y(62)} {X(104)} {Y(52)} {X(106)} {Y(90)} S{X(100)} {Y(150)} {X(104)} {Y(160)}" stroke="#22252b" stroke-width="5" fill="none"/>')   # webcam cable to Pi USB
# --- Qwiic button + holder (5), cap rim (3)
els.append(f'<circle cx="{X(60)}" cy="{Y(104)}" r="{19*S}" fill="#bfe6ff" stroke="#1f6fb0" stroke-width="2"/>')          # cap rim
els.append(R(6, 120, 108, 6, OR, ORD))                                   # bar across the box
els.append(screw(123))
els.append(R(40, 84, 40, 40, "none", OR, 3, 7))                           # holder frame
els.append(R(47.3, 91.3, 25.4, 25.4, "#d64545", "#8c2222", 1))            # qwiic board
els.append(R(54, 119, 12, 5, "#222", "#000"))                             # qwiic connector
els.append(f'<path d="M{X(60)} {Y(124)} C{X(60)} {Y(132)} {X(20)} {Y(126)} {X(18)} {Y(150)}" stroke="#f2c230" stroke-width="4" fill="none"/>')   # qwiic cable
# --- Pi + bracket (1)
els.append(R(17.5, 132, 85, 56, "#4caf6a", "#2c7a44", 3))                 # Pi board
els.append(R(88, 136, 18, 14, "#c9ced6", "#8d97a6", 1)); els.append(R(88, 154, 18, 14, "#c9ced6", "#8d97a6", 1)); els.append(R(88, 171, 18, 13, "#c9ced6", "#8d97a6", 1))   # USB / ethernet
els.append(R(15, 129.5, 90, 61, "none", OR, 2, 9))                        # bracket tabletop frame
els.append(R(6, 157, 108, 6, OR, ORD))                                   # bar across the box
els.append(screw(160))
for hx, hy in ((21, 135.5), (79, 135.5), (21, 184.5), (79, 184.5)):
    els.append(f'<circle cx="{X(hx)}" cy="{Y(hy)}" r="7" fill="#333"/>')
els.append(f'<path d="M{X(30)} {Y(190)} C{X(30)} {Y(200)} {X(8)} {Y(196)} {X(8)} {Y(215)} V{Y(279)}" stroke="#22252b" stroke-width="6" fill="none"/>')   # Pi power
# --- printer + shelf
els.append(R(22, 212, 76, 38, "#2b2d33", "#111", 5))                   # printer
els.append(tag(X(60), Y(233), "printer", "#fff", "middle", 22))
els.append(R(6, 250, 108, 3.5, WOOD, WOODD))                               # shelf
els.append(R(6, 253.5, 14, 4, OR, ORD)); els.append(R(100, 253.5, 14, 4, OR, ORD)); els.append(R(6, 253.5, 5, 21, OR, ORD)); els.append(R(109, 253.5, 5, 21, OR, ORD)); els.append(screw(261, 15, 11)); els.append(screw(269.5, 15, 11))
els.append(f'<path d="M{X(99)} {Y(228)} C{X(110)} {Y(228)} {X(110)} {Y(200)} {X(106)} {Y(178)}" stroke="#22252b" stroke-width="5" fill="none"/>')   # printer USB to Pi
els.append(f'<circle cx="{X(4.5)}" cy="{Y(281)}" r="9" fill="#fff" stroke="{WOODD}" stroke-width="2"/>')                  # cable hole
# labels, left & right
els.append(badge(X(-14), Y(28), 2)); els.append(lead(X(-10), Y(28), X(26), Y(40))); els.append(tag(X(-20), Y(36), "webcam|cradle", "#555", "end"))
els.append(badge(X(134), Y(14), 4)); els.append(lead(X(130), Y(14), X(72), Y(13))); els.append(tag(X(141), Y(8), "webcam ring|(in the hole, mostly|hidden from here)"))
els.append(badge(X(134), Y(86), 5)); els.append(lead(X(130), Y(86), X(80), Y(90))); els.append(tag(X(141), Y(80), "button holder,|with the red Qwiic|button board in it"))
els.append(badge(X(-14), Y(104), 3, "#3f9fe6")); els.append(lead(X(-10), Y(104), X(42), Y(104))); els.append(tag(X(-20), Y(112), "rim of the|A cap", "#555", "end"))
els.append(badge(X(-14), Y(160), 1)); els.append(lead(X(-10), Y(160), X(15), Y(160))); els.append(tag(X(-20), Y(168), "Pi bracket|(orange), with|the green Pi on it", "#555", "end"))
els.append(tag(X(141), Y(160), "USB sockets:|webcam plugs in here|(printer too, if USB)"))
els.append(lead(X(138), Y(158), X(106), Y(160)))
els.append(tag(X(141), Y(226), "shelf lifts off two|ledges, each bolted|with 2 screws + nuts")); els.append(lead(X(138), Y(226), X(99), Y(240)))
els.append(tag(X(141), Y(118), "screw through the|side wall into a nut|(pale grey) held|inside the bar", "#333")); els.append(lead(X(138), Y(120), X(122), Y(123)))
els.append(tag(X(-20), Y(274), "power cable|out through|the side", "#555", "end")); els.append(lead(X(-14), Y(279), X(3), Y(281)))

# =============== VIEW 2: cut through the side ===============
SX, SY = 1760, 190
DP = 105            # box depth, mm (guess)
def X2(v): return SX + v * S
def Y2(v): return SY + v * S
def R2(x, y, w, h, fill, stroke, rx=0, sw=2):
    return f'<rect x="{X2(x)}" y="{Y2(y)}" width="{w*S}" height="{h*S}" rx="{rx*S}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
els.append(f'<text x="{X2(DP/2)}" y="{SY-60}" font-size="26" text-anchor="middle" fill="{INK}">Side</text>')
els.append(tag(X2(DP/2), SY - 32, "(cut through; front of the booth on the left)", "#8a7b6b", "middle"))
els.append(R2(3, 3, DP - 3, 3, WOOD, WOODD)); els.append(R2(3, PH - 6, DP - 3, 3, WOOD, WOODD)); els.append(R2(DP - 3, 3, 3, PH - 6, WOOD, WOODD))   # top, bottom, back
# front plate with holes: webcam 13-43, button 89-119, screen 135.25-184.75, slot 227-233
cur = 0
for a, b in ((13, 43), (89, 119), (135.25, 184.75), (227, 233)):
    els.append(R2(0, cur, 3, a - cur, "#f4f5f8", "#8d97a6")); cur = b
els.append(R2(0, cur, 3, PH - cur, "#f4f5f8", "#8d97a6"))
def bar_end(x, y, w=7, h=7):
    import math
    cx, cy = X2(x+w/2), Y2(y+h/2)
    hexp = " ".join(f"{cx+11*math.cos(math.radians(60*k)):.1f},{cy+11*math.sin(math.radians(60*k)):.1f}" for k in range(6))
    return R2(x, y, w, h, OR, ORD) + f'<polygon points="{hexp}" fill="#dfe3e8" stroke="#2f343b" stroke-width="2"/><circle cx="{cx}" cy="{cy}" r="5" fill="#6f7782" stroke="#2f343b" stroke-width="1.5"/>'
# webcam: ring (4), webcam, cradle (2)
els.append(R2(0, 13, 5, 4, OR, ORD)); els.append(R2(0, 39, 5, 4, OR, ORD))
els.append(R2(5, 13, 26, 30, "#3a3f48", "#1d2026", 4))
els.append(f'<circle cx="{X2(4)}" cy="{Y2(28)}" r="{6*S}" fill="#11131a" stroke="#5a6c96" stroke-width="3"/>')
els.append(R2(5, 43, 30, 3, OR, ORD)); els.append(R2(32, 36, 3, 7, OR, ORD)); els.append(bar_end(14, 46))
els.append(f'<path d="M{X2(31)} {Y2(28)} c50 0 60 60 60 110" stroke="#22252b" stroke-width="5" fill="none"/>')
# button: cap (3), qwiic, holder (5)
els.append(f'<path d="M{X2(3)} {Y2(90)} H{X2(0)} C{X2(-13)} {Y2(92)} {X2(-13)} {Y2(116)} {X2(0)} {Y2(118)} H{X2(3)} z" fill="#bfe6ff" stroke="#1f6fb0" stroke-width="2"/>')
els.append(R2(3, 85, 3, 38, "#6fbfee", "#1f6fb0", 1))
els.append(R2(6, 99, 6, 10, "#f25757", "#a52f2f", 1)); els.append(R2(12, 97, 4, 14, "#3b3f48", "#222"))
els.append(R2(16, 91.3, 1.8, 25.4, "#d64545", "#8c2222"))
els.append(R2(17.8, 88, 3, 34, OR, ORD)); els.append(bar_end(17.8, 119.5))
# screen + Pi + bracket (1)
els.append(R2(3, 132.2, 4, 55.6, "#8fd3ff", "#2a78c0"))
els.append(R2(7, 134, 13, 10, "#3b3f48", "#222"))
els.append(R2(20, 132, 1.6, 56, "#4caf6a", "#2c7a44"))
els.append(R2(21.6, 166, 16, 16, "#c9ced6", "#8d97a6", 1))
els.append(R2(24, 131, 3, 58, OR, ORD)); els.append(bar_end(27, 156.5))
# printer + shelf + paper
els.append(R2(4, 250, DP - 8, 3.5, WOOD, WOODD)); els.append(R2(10, 253.5, 84, 20, OR, ORD)); els.append(bar_end(18, 257)); els.append(bar_end(79, 257)); els.append(bar_end(18, 265)); els.append(bar_end(79, 265))
els.append(R2(5, 212, 76, 38, "#2b2d33", "#111", 5))
els.append(tag(X2(45), Y2(233), "printer", "#fff", "middle", 22))
els.append(f'<path d="M{X2(6)} {Y2(230)} C{X2(4)} {Y2(230)} {X2(2)} {Y2(230)} {X2(-6)} {Y2(230)} C{X2(-22)} {Y2(230)} {X2(-24)} {Y2(262)} {X2(-27)} {Y2(286)}" stroke="#fff" stroke-width="7" fill="none"/>')
els.append(f'<path d="M{X2(6)} {Y2(230)} C{X2(4)} {Y2(230)} {X2(2)} {Y2(230)} {X2(-6)} {Y2(230)} C{X2(-22)} {Y2(230)} {X2(-24)} {Y2(262)} {X2(-27)} {Y2(286)}" stroke="#9a9a94" stroke-width="2" fill="none" stroke-dasharray="1 0"/>')
# labels
rx = X2(DP) + 26
els.append(badge(rx, Y2(14), 4)); els.append(lead(rx - 16, Y2(14), X2(5), Y2(15))); els.append(tag(rx + 26, Y2(16), "webcam ring"))
els.append(badge(rx, Y2(48), 2)); els.append(lead(rx - 16, Y2(48), X2(35), Y2(45))); els.append(tag(rx + 26, Y2(50), "webcam cradle"))
els.append(badge(rx, Y2(84), 5)); els.append(lead(rx - 16, Y2(84), X2(21), Y2(92))); els.append(tag(rx + 26, Y2(86), "button holder"))
els.append(badge(X2(-40), Y2(104), 3, "#3f9fe6")); els.append(lead(X2(-34), Y2(104), X2(-12), Y2(104))); els.append(tag(X2(-40), Y2(124), "A cap", "#555", "middle"))
els.append(badge(rx, Y2(130), 1)); els.append(lead(rx - 16, Y2(130), X2(27), Y2(140))); els.append(tag(rx + 26, Y2(132), "Pi bracket"))
els.append(tag(rx + 10, Y2(160), "screen (blue), then|the Pi (green)")); els.append(lead(rx + 4, Y2(158), X2(21), Y2(160)))
els.append(tag(rx + 10, Y2(228), "printer on|its shelf")); els.append(lead(rx + 4, Y2(226), X2(84), Y2(226)))
els.append(tag(X2(-36), Y2(250), "photo|strip", "#555", "end"));
els.append(tag(X2(DP/2), Y2(PH) + 34, "depth about 10 cm (guess)", "#8a7b6b", "middle"))
els.append(tag(rx + 10, Y2(262), "each six-sided shape|is a nut with its|screw end in it", "#333")); els.append(lead(rx + 4, Y2(262), X2(87), Y2(262)))

legend = (f'<rect x="60" y="{H-108}" width="{W-120}" height="72" rx="36" fill="#fff"/>'
          f'<rect x="100" y="{H-84}" width="34" height="22" rx="4" fill="{OR}"/>' + tag(146, H - 66, "3D printed", INK, size=22)
          + f'<rect x="300" y="{H-84}" width="34" height="22" rx="4" fill="#bfe6ff" stroke="#1f6fb0"/>' + tag(346, H - 66, "3D printed (the A cap)", INK, size=22)
          + f'<rect x="640" y="{H-84}" width="34" height="22" rx="4" fill="{WOOD}" stroke="{WOODD}"/>' + tag(686, H - 66, "laser cut", INK, size=22)
          + f'<rect x="840" y="{H-84}" width="34" height="22" rx="4" fill="#4caf6a"/>' + tag(886, H - 66, "parts you bought", INK, size=22)
          + f'<circle cx="1140" cy="{H-73}" r="10" fill="#333"/>' + tag(1160, H - 66, "screw through a side wall", INK, size=22)
          + f'<rect x="1470" y="{H-86}" width="16" height="26" rx="2" fill="#dfe3e8" stroke="#2f343b" stroke-width="2"/>' + tag(1500, H - 66, "nut, held in a pocket in the printed part", INK, size=22))

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="'Arial Rounded MT Bold',Arial,sans-serif">
<rect width="{W}" height="{H}" fill="#fdf3e7"/>
<text x="50" y="62" font-size="42" fill="{INK}">Photo booth: front, back and side (screws with nuts)</text>
<text x="50" y="96" font-size="22" fill="#d64545" font-family="Helvetica Neue,Arial,sans-serif">The panel and the Pi are to scale. The webcam, printer and printed parts are stand-in shapes until measured. Printer shown: the square pocket one.</text>
{''.join(els)}
{legend}
</svg>"""
hp = os.path.join(D, "inside.html"); open(hp, "w").write(f"<html><body style='margin:0'>{svg}</body></html>")
out = os.path.join(D, "photo-booth-front-back-side-nuts.png")
subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                f"--window-size={W},{H}", f"--screenshot={out}", "file://" + hp], check=True, capture_output=True)
print(out)
