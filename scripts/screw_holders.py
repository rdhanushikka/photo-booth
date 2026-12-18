"""Print the R2 wall brackets and bars with inward-facing hex nut pockets."""

import os
import shutil
import cadquery as cq
from nut_fit import nut_cut

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSIDE = 156.0
SLACK = 0.8
HX = INSIDE / 2 - SLACK
PLATE = 3.0
# Keep a full nut on an M3 x 10 screw through the wall, washer and any bar shim.
BLK_X, BLK_Y, BLK_Z = 6.0, 12.0, 12.0
BRACKET_X = 7.0
AXIS_Z = 7.0             # screw height above the plate's back face
STACK = 24.0             # MEASURED (user, ruler): screen + camera Pi together, front glass to back of the Pi board
def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))

foot = box(0, 15, -12.5, 12.5, 0, 3)
boss = box(0, BRACKET_X, -12.5, 12.5, 3, 15)
bracket = foot.union(boss).cut(nut_cut("YZ", (0, 0, 9), BRACKET_X))


def block(sx, yc):
    x0, x1 = sorted((sx * (HX - BLK_X), sx * HX))
    body = box(x0, x1, yc - BLK_Y / 2, yc + BLK_Y / 2, 0, BLK_Z)
    return body, nut_cut("YZ", (sx * HX, yc, AXIS_Z), BLK_X, direction=-sx)


def with_blocks(part, ys):
    cuts = None
    for sx in (1, -1):
        for yc in ys:
            b, c = block(sx, yc)
            part = part.union(b); cuts = c if cuts is None else cuts.union(c)
    return part.cut(cuts)

# ---------------- main Pi bridge ----------------
BW, BH = 85.0, 56.0                                   # datasheet: Pi board
HOLES = [(-39.0, -24.5), (19.0, -24.5), (-39.0, 24.5), (19.0, 24.5)]   # datasheet: holes, measured from the board's centre
POST_H, POST_R, PIN_R, PIN_H = 3.0, 3.2, 1.1, 1.6
BR_HALF_Y = 44.0
bridge = box(-HX, HX, -BR_HALF_Y, BR_HALF_Y, 0, PLATE).edges("|Z").fillet(3)
bridge = bridge.cut(box(-8, 8, -16, 16, -1, PLATE + 1))                       # window: saves plastic, lets air to the Pi
for sx in (1, -1):
    x0, x1 = sorted((sx * 50, sx * 62))
    bridge = bridge.cut(box(x0, x1, -26, 26, -1, PLATE + 1))                  # windows for cables
for x, y in HOLES:
    bridge = bridge.union(cq.Workplane("XY", origin=(x, y, PLATE)).circle(POST_R).extrude(POST_H))
    bridge = bridge.union(cq.Workplane("XY", origin=(x, y, PLATE + POST_H)).circle(PIN_R).extrude(PIN_H))
bridge = with_blocks(bridge, (-37.0, 37.0))
pi = box(-BW / 2, BW / 2, -BH / 2, BH / 2, PLATE + POST_H, PLATE + POST_H + 1.6)
for x, y in HOLES:
    pi = pi.cut(cq.Workplane("XY", origin=(x, y, 0)).circle(1.35).extrude(20))
plugs = box(BW / 2, BW / 2 + 30, -27, 27, PLATE + POST_H + 1.6, PLATE + POST_H + 18).union(box(-BW / 2 - 30, -BW / 2, -27, 27, PLATE + POST_H + 1.6, PLATE + POST_H + 18))

# ---------------- printer bar ----------------
PRN, PRN_D, P_CLEAR = 85.0, 34.0, 0.4                 # MEASURED 85 x 85 x 34; gap per side
CHEEK_T, CHEEK_H, BAR_HALF_Y = 2.5, 15.0, 18.0
bar = box(-HX, HX, -BAR_HALF_Y, BAR_HALF_Y, 0, PLATE).edges("|Z").fillet(3)
for sx in (1, -1):
    x0, x1 = sorted((sx * (PRN / 2 + P_CLEAR), sx * (PRN / 2 + P_CLEAR + CHEEK_T)))
    bar = bar.union(box(x0, x1, -BAR_HALF_Y, BAR_HALF_Y, 0, PLATE + CHEEK_H))
bar = with_blocks(bar, (-10.0, 10.0))
printer = box(-PRN / 2, PRN / 2, -42.5, 42.5, PLATE, PLATE + PRN_D)

def vol(a, b):
    r = a.intersect(b)
    return sum(s.Volume() for s in r.solids().vals()) if r.solids().vals() else 0.0
for name, shape, copy_name in (
    ("main-pi-bridge", bridge, "1x-main-pi-holder-supports-off.stl"),
    ("printer-bar", bar, "1x-printer-holder-supports-off.stl"),
    ("bracket", bracket, None),
):
    assert shape.val().isValid() and len(shape.solids().vals()) == 1
    output = os.path.join(ROOT, "3d-print", f"photo-booth-{name}.stl")
    cq.exporters.export(shape, output, tolerance=0.01, angularTolerance=0.1)
    if copy_name:
        shutil.copyfile(output, os.path.join(ROOT, "3d-print", "print-now", copy_name))
    print(name, "valid solid, volume mm3", round(shape.val().Volume(), 2))
print("Pi board vs bridge overlap %.3f mm3; USB plug zone (30 mm each side) vs bridge overlap %.3f mm3" % (vol(pi, bridge), vol(plugs, bridge)))
print("printer vs bar overlap %.3f mm3; cheeks %.1f apart for an %.0f printer" % (vol(printer, bar), PRN + 2 * P_CLEAR, PRN))
print("each part is %.1f long for a %.0f inside width" % (2 * HX, INSIDE))
print("bridge: Pi's back face rests %.1f above the plate's back; with a %.0f stack the screw line is %.1f behind the panel's back face" % (PLATE + POST_H, STACK, STACK + PLATE + POST_H - AXIS_Z))
print("bar: screw line is %.1f behind the panel's back face (printer %.0f deep)" % (PRN_D + PLATE - AXIS_Z, PRN_D))
pv = os.environ.get("PREVIEW")
if pv:
    o = {"width": 760, "height": 520, "showAxes": False, "showHidden": False}
    cq.exporters.export(bridge, os.path.join(pv, "bridge.svg"), opt=dict(o, projectionDir=(0.8, -1.6, 1.5)))
    cq.exporters.export(bridge.union(pi), os.path.join(pv, "bridge-with.svg"), opt=dict(o, projectionDir=(0.8, -1.6, 1.5)))
    cq.exporters.export(bar, os.path.join(pv, "bar.svg"), opt=dict(o, projectionDir=(0.8, -1.6, 1.5)))
    cq.exporters.export(bar.union(printer), os.path.join(pv, "bar-with.svg"), opt=dict(o, projectionDir=(0.8, -1.6, 1.5)))
