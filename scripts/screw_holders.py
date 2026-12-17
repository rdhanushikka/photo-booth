# Holders that SCREW to the side walls (M3 screw from outside the wall, nut dropped into a slot in the print):
#   main-pi-bridge : sits behind the camera Pi, pins in the Pi's four holes, presses the screen against the front panel
#   printer-bar    : sits behind the printer, two cheeks stop it sliding sideways
# Both span the inside of the box, which is FIXED at 155 mm (front panel 165, up to 5 mm of wall each side).
# How far back they sit is set by where the screw holes are cut in the cardboard walls (done last).
# Run with a Python that has CadQuery. PREVIEW=<folder> also writes line drawings there.
import os
import cadquery as cq
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSIDE = 155.0           # design decision 2026-12-16: inside width of the box
SLACK = 0.3              # gap to each wall
HX = INSIDE / 2 - SLACK  # half length of both parts
M3_HOLE = 3.4            # datasheet M3 + 0.4
NUT_AF = 6.2             # slot width. Nut is 5.5 across flats, 6.35 across corners: 6.2 lets it push in by hand and still stops it spinning.
NUT_T = 3.2              # slot thickness. Nut is 2.4 thick.
FUNNEL = 1.5             # the top of the slot is widened this deep so the nut is easy to start
PLATE = 3.0              # design
BLK_X, BLK_Y, BLK_Z = 8.0, 12.0, 12.0   # screw block; 2.5 mm skin against the wall, then the nut slot
AXIS_Z = 7.0             # screw height above the plate's back face
STACK = 24.0             # MEASURED (user, ruler): screen + camera Pi together, front glass to back of the Pi board
def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((min(x0, x1) if x0 > x1 else x0, y0, z0))
def block(sx, yc):
    x0, x1 = sorted((sx * (HX - BLK_X), sx * HX))
    b = box(x0, x1, yc - BLK_Y / 2, yc + BLK_Y / 2, 0, BLK_Z)
    hole = cq.Workplane("YZ", origin=(x0 - 1, yc, AXIS_Z)).circle(M3_HOLE / 2).extrude(BLK_X + 2)
    s0, s1 = sorted((sx * (HX - 2.5 - NUT_T), sx * (HX - 2.5)))
    slot = box(s0, s1, yc - NUT_AF / 2, yc + NUT_AF / 2, AXIS_Z - 3.4, BLK_Z + 1)
    slot = slot.union(box(s0 - 0.5, s1 + 0.5, yc - NUT_AF / 2 - 0.7, yc + NUT_AF / 2 + 0.7, BLK_Z - FUNNEL, BLK_Z + 1))
    return b, hole.union(slot)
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
for name, shape in (("main-pi-bridge", bridge), ("printer-bar", bar)):
    s = shape.val(); bb = s.BoundingBox()
    cq.exporters.export(shape, os.path.join(ROOT, "3d-print", f"photo-booth-{name}.stl"), tolerance=0.01, angularTolerance=0.1)
    print(f"{name:15s} valid {s.isValid()} solids {len(shape.solids().vals())} size {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} lowest z {bb.zmin:.2f}")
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
