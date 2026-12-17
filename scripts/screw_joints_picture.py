import os, subprocess
D = os.path.dirname(os.path.abspath(__file__))
W, H = 1740, 1180
OR, ORD = "#f59f3c", "#7a4a12"
WOOD, WOODD = "#e6cfa5", "#9a7b45"
INK = "#2d2a26"
S = 14.0     # px per mm in the close-ups

def tag(x, y, t, col="#555", anchor="start", size=20, bold=False):
    fam = "" if bold else 'font-family="Helvetica Neue,Arial,sans-serif"'
    return "".join(f'<text x="{x}" y="{y+i*(size+6)}" font-size="{size}" fill="{col}" text-anchor="{anchor}" {fam}>{l}</text>' for i, l in enumerate(t.split("|")))
def lead(x1, y1, x2, y2):
    return f'<path d="M{x1} {y1} L{x2} {y2}" stroke="#7a6a5a" stroke-width="2" stroke-dasharray="2 7" stroke-linecap="round"/><circle cx="{x2}" cy="{y2}" r="5" fill="#ff6b6b" stroke="#fff" stroke-width="2"/>'

def screw(x, y, length, s=S):
    """pan-head M3 screw, head at x (outside), pointing right. x,y in px; length in mm."""
    L = length * s; r = 1.5 * s
    out = f'<path d="M{x} {y-2.8*s} h{-1.2*s} q{-1.2*s} 0 {-1.2*s} {1.4*s} v{2.8*s} q0 {1.4*s} {1.2*s} {1.4*s} h{1.2*s} z" fill="#6f7782" stroke="#2f343b" stroke-width="2"/>'
    out += f'<rect x="{x}" y="{y-r}" width="{L}" height="{2*r}" fill="#aab2bd" stroke="#2f343b" stroke-width="2"/>'
    n = int(length / 0.5)
    for i in range(1, n):
        xx = x + i * 0.5 * s
        out += f'<path d="M{xx} {y-r} l{0.25*s} {2*r}" stroke="#5d6570" stroke-width="1.3"/>'
    return out
def nut(x, y, s=S):
    w, h = 2.4 * s, 5.5 * s
    return (f'<rect x="{x}" y="{y-h/2}" width="{w}" height="{h}" rx="3" fill="#8b949f" stroke="#2f343b" stroke-width="2"/>'
            f'<path d="M{x} {y-h/4} h{w} M{x} {y+h/4} h{w}" stroke="#2f343b" stroke-width="1.5"/>')
def wall(x, y0, y1, s=S):
    return (f'<rect x="{x}" y="{y0}" width="{3*s}" height="{y1-y0}" fill="{WOOD}" stroke="{WOODD}" stroke-width="2"/>'
            + "".join(f'<path d="M{x+2} {yy} l{3*s-4} {-10}" stroke="{WOODD}" stroke-width="1" opacity=".5"/>' for yy in range(int(y0)+24, int(y1), 22)))

els = []
def card(x, n, title, sub, pick=False):
    out = f'<rect x="{x}" y="130" width="540" height="900" rx="26" fill="#fff" stroke="{"#2e9e5b" if pick else "#eadfd2"}" stroke-width="{4 if pick else 2}"/>'
    out += f'<circle cx="{x+48}" cy="182" r="26" fill="{OR}"/><text x="{x+48}" y="192" font-size="28" text-anchor="middle" fill="#fff">{n}</text>'
    out += f'<text x="{x+88}" y="180" font-size="27" fill="{INK}">{title}</text>' + tag(x + 88, 208, sub, "#7a6a5a", size=19)
    out += tag(x + 70, 300, "outside", "#8a7b6b", "middle", 18) + tag(x + 330, 300, "inside the box", "#8a7b6b", "middle", 18)
    return out

# ---------------- A: screw + nut trapped in the bar ----------------
x0 = 50; wx = x0 + 110; cy = 470
els.append(card(x0, "A", "Screw and nut", "The nut sits in a pocket inside the|printed bar, so it can't spin or fall out.", True))
els.append(wall(wx, 320, 640))
els.append(f'<rect x="{wx+3*S}" y="{cy-5*S}" width="{24*S}" height="{10*S}" fill="{OR}" stroke="{ORD}" stroke-width="2"/>')                 # bar end
els.append(f'<rect x="{wx+3*S+6*S}" y="{cy-3.2*S}" width="{2.8*S}" height="{8.2*S}" fill="#fff3e2" stroke="{ORD}" stroke-width="1.5"/>')     # nut pocket, open at the bottom
els.append(screw(wx, cy, 14))
els.append(nut(wx + 3*S + 6.2*S, cy))
els.append(f'<path d="M{wx+27*S} {cy-5*S} l14 12 l-14 12 l14 12 l-14 12 l14 12 l-14 12 l14 12 l-14 12 l14 12 l-14 12 l14 10" stroke="{ORD}" stroke-width="2" fill="none"/>')
els.append(lead(x0 + 60, 690, wx - 1.2*S, cy + 2*S)); els.append(tag(x0 + 30, 720, "screw head, the only|thing seen from outside", INK))
els.append(lead(x0 + 300, 690, wx + 3*S + 7.4*S, cy + 2.6*S)); els.append(tag(x0 + 250, 720, "nut, slid into its|pocket from below", INK))
els.append(lead(x0 + 420, 360, wx + 20*S, cy - 4*S)); els.append(tag(x0 + 350, 340, "printed bar", "#b8690f"))
els.append(tag(x0 + 30, 820, "Strength: very good. Metal on metal,|so it can be undone and redone many times.|Best for: the Pi, button and webcam bars,|which must stay exactly in place.", INK, size=19))

# ---------------- B: ledge screwed to the wall, shelf rests on it ----------------
x0 = 600; wx = x0 + 110
els.append(card(x0, "B", "Support on the wall", "A small printed ledge is bolted to each|side wall. The shelf rests on the ledges."))
els.append(wall(wx, 320, 640))
lx = wx + 3*S
els.append(f'<path d="M{lx} {cy-9*S} h{4*S} v{6*S} h{9*S} v{4*S} h{-9*S} v{8*S} h{-4*S} z" fill="{OR}" stroke="{ORD}" stroke-width="2"/>')      # ledge (L with a lip)
els.append(f'<rect x="{lx+13*S-2*S}" y="{cy-3*S-2.2*S}" width="{2*S}" height="{2.2*S}" fill="{OR}" stroke="{ORD}" stroke-width="2"/>')        # lip
els.append(f'<rect x="{lx+4*S+0.5*S}" y="{cy-3*S-3*S}" width="{22*S}" height="{3*S}" fill="{WOOD}" stroke="{WOODD}" stroke-width="2"/>')     # shelf
els.append(f'<rect x="{lx+4*S+0.5*S+6*S}" y="{cy-3*S-3*S}" width="{2.4*S}" height="{3*S}" fill="#fff" stroke="{WOODD}" stroke-width="2"/>')  # notch over the lip
for yy in (cy - 6.3*S, cy + 5.6*S):
    els.append(screw(wx, yy, 9.5)); els.append(nut(lx + 4*S, yy))
els.append(lead(x0 + 440, 560, lx + 18*S, cy - 4.4*S)); els.append(tag(x0 + 380, 580, "laser-cut shelf,|lifts straight out", INK))
els.append(lead(x0 + 60, 690, wx - 1.2*S, cy + 7.4*S)); els.append(tag(x0 + 30, 720, "two screws per ledge,|so it can't twist", INK))
els.append(lead(x0 + 300, 690, lx + 5*S, cy + 7.6*S)); els.append(tag(x0 + 250, 720, "nuts on the inside", INK))
els.append(lead(x0 + 300, 350, lx + 11.6*S, cy - 5*S)); els.append(tag(x0 + 210, 335, "small lip stops the shelf sliding off", "#b8690f", size=18))
els.append(tag(x0 + 30, 820, "Strength: very good, and the shelf comes|out without tools.|Best for: the printer shelf, so you can lift|the printer out to change the paper roll.", INK, size=19))

# ---------------- C: screw straight into plastic ----------------
x0 = 1150; wx = x0 + 110
els.append(card(x0, "C", "Screw into the plastic", "What I drew before. The screw cuts its|own thread in the printed bar. No nut."))
els.append(wall(wx, 320, 640))
els.append(f'<rect x="{wx+3*S}" y="{cy-5*S}" width="{24*S}" height="{10*S}" fill="{OR}" stroke="{ORD}" stroke-width="2"/>')
els.append(screw(wx, cy, 13))
els.append(f'<path d="M{wx+27*S} {cy-5*S} l14 12 l-14 12 l14 12 l-14 12 l14 12 l-14 12 l14 12 l-14 12 l14 12 l-14 12 l14 10" stroke="{ORD}" stroke-width="2" fill="none"/>')
els.append(lead(x0 + 330, 690, wx + 10*S, cy + 1.5*S)); els.append(tag(x0 + 250, 720, "thread bites into|the plastic only", INK))
els.append(tag(x0 + 30, 820, "Strength: fine once, weak after that. The|plastic thread wears out if you undo it a|few times.|Best for: nothing here, now that A exists.", INK, size=19))

shop = (f'<rect x="50" y="1060" width="{W-100}" height="86" rx="43" fill="#fff"/>'
        + tag(90, 1096, "Shopping list for A + B:", INK, size=22, bold=True)
        + tag(380, 1096, "M3 screws, 12 mm long: about 16.   M3 nuts: about 16.   (M3 = 3 mm thick. Ask the maker lab; this is their most common size.)", INK, size=21)
        + tag(380, 1126, "Each side wall then shows 6 to 8 small screw heads, and the front shows none.", "#7a6a5a", size=19))

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="'Arial Rounded MT Bold',Arial,sans-serif">
<rect width="{W}" height="{H}" fill="#fdf3e7"/>
<text x="50" y="62" font-size="42" fill="{INK}">How a bar or shelf is fixed to a side wall</text>
<text x="50" y="98" font-size="22" fill="#7a6a5a" font-family="Helvetica Neue,Arial,sans-serif">Close-up, cut through one end. The side wall is the tan strip; screws go in from the outside (left).</text>
{''.join(els)}
{shop}
</svg>"""
hp = os.path.join(D, "joints.html"); open(hp, "w").write(f"<html><body style='margin:0'>{svg}</body></html>")
out = os.path.join(D, "photo-booth-screw-joints.png")
subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                f"--window-size={W},{H}", f"--screenshot={out}", "file://" + hp], check=True, capture_output=True)
print(out)
