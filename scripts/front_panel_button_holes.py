# Makes a second front panel file where the arrow pad and the three small buttons are
# CUT OUT (red) so printed placeholder buttons can sit in the holes. Also models those buttons.
# Run with a Python that has CadQuery:  python scripts/front_panel_button_holes.py
import os, re, math, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CX, PAD_Y, A, B = 60.0, 66.0, 4.0, 11.0      # arrow pad hole: arms 8 wide, 22 across (same as the engraved one)
R_CORNER = 1.0                                # rounded arm ends so thin acrylic does not crack there
DOT_R = 3.5                                   # three round holes, 7 mm across
PANEL_T = 2.0                                 # MEASURED by user with a ruler: acrylic about 2 mm
CLEAR = 0.25                                  # gap per side between a button and its hole (typical for FDM)
PROUD = 1.5                                   # how far a button stands out of the face (design choice)
FL_T, FL_W = 1.2, 2.5                         # flange behind the panel: thickness, and how far it overlaps

def cross_pts(a, b):
    return [(-a,-b,1),(a,-b,1),(a,-a,0),(b,-a,1),(b,a,1),(a,a,0),(a,b,1),(-a,b,1),(-a,a,0),(-b,a,1),(-b,-a,1),(-a,-a,0)]

def cross_path(cx, cy, a, b, r):
    P = cross_pts(a, b); n = len(P); d = []
    for i, (x, y, rnd) in enumerate(P):
        px, py, _ = P[i-1]; nx, ny, _ = P[(i+1) % n]
        if not rnd:
            d.append(f'{"M" if not d else "L"}{cx+x:.3f} {cy+y:.3f}'); continue
        l1 = math.hypot(x-px, y-py); l2 = math.hypot(nx-x, ny-y)
        ax, ay = x + (px-x)/l1*r, y + (py-y)/l1*r
        bx, by = x + (nx-x)/l2*r, y + (ny-y)/l2*r
        d.append(f'{"M" if not d else "L"}{cx+ax:.3f} {cy+ay:.3f} A{r} {r} 0 0 1 {cx+bx:.3f} {cy+by:.3f}')
    return " ".join(d) + " Z"

# ---- cutting file ----
src = open(os.path.join(ROOT, "laser-cut", "photo-booth-front-panel.svg")).read()
new_path = f'<path d="{cross_path(CX, PAD_Y, A, B, R_CORNER)}" fill="none" stroke="#ff0000" stroke-width="0.1"/>'
out, n1 = re.subn(r'<path [^>]*/>', new_path, src)
out, n2 = re.subn(r'(<circle [^>]*r="3\.5"[^>]*stroke=")#0000ff(")', r'\1#ff0000\2', out)
assert n1 == 1 and n2 == 3, (n1, n2)
dst = os.path.join(ROOT, "laser-cut", "photo-booth-front-panel-button-holes.svg")
open(dst, "w").write(out)
prev = out.replace('stroke-width="0.1"', 'stroke-width="0.7"')
prev = re.sub(r'width="[\d.]+mm" height="[\d.]+mm"', 'width="520" height="1200"', prev, count=1)
hp = os.path.join(ROOT, "pictures", "_tmp.html")
open(hp, "w").write(f"<html><body style='margin:0;background:#fff;font-family:Arial'><h2 style='margin:16px'>Front panel with button holes: red = cut, blue = engrave</h2>{prev}</body></html>")
png = os.path.join(ROOT, "pictures", "photo-booth-front-panel-button-holes-preview.png")
subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                "--window-size=560,1280", f"--screenshot={png}", "file://" + hp], check=True, capture_output=True)
os.remove(hp)
print("cut file:", dst)

# ---- printed placeholder buttons ----
import cadquery as cq
def cross_solid(a, b, h, z0, r=0):
    s = cq.Workplane("XY", origin=(0, 0, z0)).polyline([(x, y) for x, y, _ in cross_pts(a, b)]).close().extrude(h)
    if r:
        s = s.edges("|Z").edges(cq.selectors.BoxSelector((-b-1, -b-1, z0-1), (b+1, b+1, z0+h+1))).fillet(r) if False else s
    return s
stem_h = PANEL_T + PROUD
pad = cross_solid(A + FL_W, B + FL_W, FL_T, 0).union(cross_solid(A - CLEAR, B - CLEAR, stem_h, FL_T))
# round the 8 arm-end corners of the stem so they clear the rounded hole corners
ends = [(x, y) for x, y, rnd in cross_pts(A - CLEAR, B - CLEAR) if rnd]
for x, y in ends:
    sx, sy = (1 if x > 0 else -1), (1 if y > 0 else -1)
    c = cq.Workplane("XY", origin=(x - sx*0.6, y - sy*0.6, FL_T)).rect(1.2, 1.2).extrude(stem_h + 1)
    keep = cq.Workplane("XY", origin=(x - sx*1.2, y - sy*1.2, FL_T)).circle(1.2).extrude(stem_h + 1)
    pad = pad.cut(c.cut(keep))
pad = pad.faces(">Z").edges().chamfer(0.4)
dot = (cq.Workplane("XY").circle(DOT_R + FL_W).extrude(FL_T)
       .faces(">Z").workplane().circle(DOT_R - CLEAR).extrude(stem_h).faces(">Z").edges().fillet(0.6))
for name, shape in (("arrow-pad-button", pad), ("small-round-button", dot)):
    s = shape.val(); bb = s.BoundingBox()
    cq.exporters.export(shape, os.path.join(ROOT, "3d-print", f"photo-booth-{name}.stl"), tolerance=0.01, angularTolerance=0.1)
    print(name, "valid", s.isValid(), "solids", len(shape.solids().vals()), "size %.2f x %.2f x %.2f" % (bb.xlen, bb.ylen, bb.zlen), "lowest z %.2f" % bb.zmin, "vol %.0f" % s.Volume())
# fit check: stem must lie inside the hole with the clearance, flange must be bigger than the hole
print("pad stem across %.2f vs hole %.2f; arm %.2f vs %.2f; flange across %.2f" % (2*(B-CLEAR), 2*B, 2*(A-CLEAR), 2*A, 2*(B+FL_W)))
print("dot stem %.2f vs hole %.2f; flange %.2f" % (2*(DOT_R-CLEAR), 2*DOT_R, 2*(DOT_R+FL_W)))
print("pad flange spans y %.2f..%.2f (webcam hole ends 43, A hole starts 89)" % (PAD_Y-B-FL_W, PAD_Y+B+FL_W))
print("dot flange gap between neighbours %.2f mm; to screen window %.2f; to speaker dots %.2f" % (22 - 2*(DOT_R+FL_W), (196-DOT_R-FL_W) - 184.75, 207 - (196+DOT_R+FL_W)))
