# Picture: how the webcam's USB plug reaches the Pi through a hole in the side wall.
import os, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 2060, 1000
INK, WOOD, WOODD = "#2d2a26", "#e6cfa5", "#9a7b45"
def t(x, y, s, size=20, col="#555", anchor="start", bold=False):
    return "".join(f'<text x="{x}" y="{y+i*(size+6)}" font-size="{size}" fill="{col}" text-anchor="{anchor}" font-weight="{"bold" if bold else "normal"}">{l}</text>' for i, l in enumerate(s.split("|")))
def lead(x1, y1, x2, y2):
    return f'<path d="M{x1} {y1} L{x2} {y2}" stroke="#7a6a5a" stroke-width="2" stroke-dasharray="2 7" stroke-linecap="round"/><circle cx="{x2}" cy="{y2}" r="5" fill="#ff6b6b" stroke="#fff" stroke-width="2"/>'
e = []
# ---------- left: front view ----------
S = 2.2; fx, fy = 300, 170
def X(v): return fx + v * S
def Y(v): return fy + v * S
e.append(t(X(60), 120, "From the front", 28, INK, "middle", True))
# cable loop on the left side, at screen height
e.append(f'<path d="M{X(0)} {Y(150)} h-14 c-70 0 -70 60 -8 60 h22" stroke="#22252b" stroke-width="7" fill="none" stroke-linecap="round"/>')
e.append(f'<rect x="{X(0)-52}" y="{Y(150)-9}" width="52" height="18" rx="4" fill="#3a3f48"/>')
e.append(f'<rect x="{X(0)}" y="{Y(0)}" width="{120*S}" height="{310*S}" rx="{15*S}" fill="#1b1c20" stroke="#000" stroke-width="2"/>')
e.append(f'<circle cx="{X(60)}" cy="{Y(28)}" r="{10*S}" fill="#0b0c0f" stroke="#444" stroke-width="2"/><circle cx="{X(60)}" cy="{Y(28)}" r="{4*S}" fill="#2a3350"/>')
e.append(f'<path d="M{X(56)} {Y(55)} h{8*S} v{7*S} h{7*S} v{8*S} h{-7*S} v{7*S} h{-8*S} v{-7*S} h{-7*S} v{-8*S} h{7*S} z" fill="#d9dde3"/>')
e.append(f'<circle cx="{X(60)}" cy="{Y(104)}" r="{14.5*S}" fill="#58b4f0" stroke="#1f6fb0" stroke-width="2"/><text x="{X(60)}" y="{Y(104)+14}" font-size="40" font-weight="bold" fill="#fff" text-anchor="middle">A</text>')
e.append(f'<rect x="{X(20)}" y="{Y(134.25)}" width="{80*S}" height="{51.5*S}" rx="3" fill="#24304a"/><text x="{X(60)}" y="{Y(165)}" font-size="26" fill="#fff" text-anchor="middle">3 . 2 . 1</text>')
for dx in (-22, 0, 22): e.append(f'<circle cx="{X(60+dx)}" cy="{Y(197)}" r="{3.3*S}" fill="#d9dde3"/>')
e.append(f'<rect x="{X(29)}" y="{Y(254)}" width="{62*S}" height="{12*S}" rx="6" fill="#000"/><rect x="{X(31)}" y="{Y(259)}" width="{58*S}" height="{60*S}" fill="#fff" stroke="#bbb"/>')
e.append(lead(120, Y(150) - 60, X(0) - 40, Y(150))); e.append(t(40, Y(150) - 120, "the webcam's USB|plug and a small loop|of cable, about 4 cm", 20, INK))
e.append(t(X(60), Y(310) + 110, "Only this small loop shows, on the left side,|level with the screen.", 20, "#555", "middle"))
# ---------- right: looking down from above ----------
S2 = 5.2; ox, oy = 1080, 330
def X2(v): return ox + v * S2
def Y2(v): return oy + v * S2      # v = depth from the back; front panel at the bottom
e.append(t(X2(60), 120, "Looking down from above, with the top off", 28, INK, "middle", True))
e.append(t(X2(60), 152, "(cut at the height of the screen)", 19, "#8a7b6b", "middle"))
D = 70
e.append(f'<rect x="{X2(4)}" y="{Y2(0)}" width="{112*S2}" height="{4*S2}" fill="{WOOD}" stroke="{WOODD}" stroke-width="2"/>')                      # back
e.append(f'<rect x="{X2(116)}" y="{Y2(0)}" width="{4*S2}" height="{D*S2}" fill="{WOOD}" stroke="{WOODD}" stroke-width="2"/>')                     # right wall
e.append(f'<rect x="{X2(0)}" y="{Y2(0)}" width="{4*S2}" height="{38*S2}" fill="{WOOD}" stroke="{WOODD}" stroke-width="2"/>')                      # left wall, above hole
e.append(f'<rect x="{X2(0)}" y="{Y2(58)}" width="{4*S2}" height="{12*S2}" fill="{WOOD}" stroke="{WOODD}" stroke-width="2"/>')                     # left wall, below hole
e.append(f'<rect x="{X2(-2)}" y="{Y2(D)}" width="{124*S2}" height="{2*S2}" fill="#1b1c20"/>')                                                       # front panel
e.append(f'<rect x="{X2(17.5)}" y="{Y2(D-5)}" width="{85*S2}" height="{5*S2}" fill="#8fd3ff" stroke="#2a78c0" stroke-width="2"/>')                 # screen
e.append(f'<rect x="{X2(24)}" y="{Y2(D-17)}" width="{52*S2}" height="{12*S2}" fill="#3b3f48"/>')                                                    # pin header
e.append(f'<rect x="{X2(17.5)}" y="{Y2(D-19)}" width="{85*S2}" height="{2*S2}" fill="#4caf6a" stroke="#2c7a44" stroke-width="2"/>')                # Pi board
e.append(f'<rect x="{X2(14.5)}" y="{Y2(D-17)}" width="{18*S2}" height="{12*S2}" fill="#c9ced6" stroke="#8d97a6" stroke-width="2"/>')               # USB socket block
# plug through the hole, cable loops back in and runs up to the webcam
e.append(f'<path d="M{X2(-22)} {Y2(D-11)} h-18 c-60 0 -60 -70 0 -70 H{X2(40)} c40 0 60 -30 60 -80" stroke="#22252b" stroke-width="9" fill="none" stroke-linecap="round"/>')
e.append(f'<rect x="{X2(-22)}" y="{Y2(D-14.5)}" width="{26*S2}" height="{7*S2}" rx="6" fill="#3a3f48"/><rect x="{X2(4)}" y="{Y2(D-13.5)}" width="{11*S2}" height="{5*S2}" fill="#b9bec7" stroke="#666"/>')
e.append(f'<path d="M{X2(4)+6} {Y2(D-14)} H{X2(14.5)-6}" stroke="#e25c5c" stroke-width="3" marker-end="url(#a)" marker-start="url(#a)"/>')
e.append(t(X2(9), Y2(D-16), "10 mm", 17, "#e25c5c", "middle", True))
R = X2(120) + 40
e.append(lead(R, Y2(8), X2(100), Y2(D-18))); e.append(t(R + 12, Y2(8) + 6, "Pi (green), with the|screen (blue) on it", 20, INK))
e.append(lead(R, Y2(34), X2(26), Y2(D-11))); e.append(t(R + 12, Y2(34) + 6, "the Pi's USB sockets,|only 10 mm from the wall", 20, INK))
e.append(lead(R, Y2(D) + 40, X2(80), Y2(D + 1))); e.append(t(R + 12, Y2(D) + 46, "front panel", 20, INK))
e.append(lead(X2(-20), Y2(D) + 70, X2(-10), Y2(D-11))); e.append(t(X2(-55), Y2(D) + 104, "USB plug goes through a hole|in the side wall into the Pi", 20, INK))
e.append(lead(X2(-20), Y2(10), X2(2), Y2(48))); e.append(t(X2(-58), Y2(10) - 44, "hole in the cardboard,|about 2 x 2 cm", 20, INK))
e.append(t(X2(60), Y2(22), "cable runs up to the webcam", 18, "#555", "middle"))
svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="Helvetica Neue,Arial,sans-serif">
<defs><marker id="a" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#e25c5c"/></marker></defs>
<rect width="{W}" height="{H}" fill="#fdf3e7"/>
<text x="50" y="62" font-size="38" font-weight="bold" fill="{INK}">The side-wall hole for the webcam's USB plug</text>
{''.join(e)}</svg>"""
hp = os.path.join(ROOT, "pictures", "_tmp.html"); open(hp, "w").write(f"<html><body style='margin:0'>{svg}</body></html>")
out = os.path.join(ROOT, "pictures", "photo-booth-usb-side-hole.png")
subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={W},{H}", f"--screenshot={out}", "file://" + hp], check=True, capture_output=True)
os.remove(hp); print(out)
