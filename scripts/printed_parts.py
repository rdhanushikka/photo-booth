# Photo booth printed parts that need no measurement of a bought part.
import math, os, subprocess
import cadquery as cq
D = os.path.dirname(os.path.abspath(__file__))

# ---- parameters (mm) ----
M3_HOLE   = 3.4    # datasheet: M3 screw is 3.0, +0.4 so it slides through
NUT_AF    = 5.8    # GUESS until the test piece is tried: M3 nut is 5.5 across flats (datasheet) + 0.3
NUT_DEEP  = 3.0    # datasheet: M3 nut is 2.4 thick, pocket a little deeper
# shelf ledge
L_LEN, L_TALL, L_THK = 60.0, 24.0, 8.0     # design choice
FL_OUT, FL_THK = 18.0, 4.0                 # flange the shelf rests on (design choice)
HOLE_X = (15.0, 45.0); HOLE_Y = 10.0

def hexpocket(wp, af, deep):
    return wp.polygon(6, af / math.cos(math.radians(30))).cutBlind(-deep)

def ledge():
    body = cq.Workplane("XY").box(L_LEN, L_TALL, L_THK, centered=False)
    flange = cq.Workplane("XY").box(L_LEN, FL_THK, FL_OUT, centered=False).translate((0, L_TALL - FL_THK, 0))
    p = body.union(flange)
    pts = [(x, HOLE_Y) for x in HOLE_X]
    p = p.faces("<Z").workplane(origin=(0, 0, 0)).pushPoints([(x, -y) for x, y in pts]).hole(M3_HOLE)
    p = hexpocket(cq.Workplane("XY", origin=(0, 0, L_THK)).add(p).pushPoints(pts), NUT_AF, NUT_DEEP) if False else p
    for x, y in pts:
        cutter = cq.Workplane("XY", origin=(x, y, L_THK - NUT_DEEP)).polygon(6, NUT_AF / math.cos(math.radians(30))).extrude(NUT_DEEP + 0.01)
        p = p.cut(cutter)
    return p

def nut_test():
    afs = (5.6, 5.8, 6.0)
    p = cq.Workplane("XY").box(42, 14, 6, centered=False)
    for i, af in enumerate(afs):
        x = 8 + 13 * i
        p = p.cut(cq.Workplane("XY", origin=(x, 7, -1)).circle(M3_HOLE / 2).extrude(8))
        p = p.cut(cq.Workplane("XY", origin=(x, 7, 6 - NUT_DEEP)).polygon(6, af / math.cos(math.radians(30))).extrude(NUT_DEEP + 0.01))
    # one cut corner marks the tightest pocket (5.6) end
    p = p.cut(cq.Workplane("XY", origin=(0, 0, -1)).polyline([(0, 0), (4, 0), (0, 4)]).close().extrude(8))
    return p

for name, shape in (("shelf-ledge", ledge()), ("nut-fit-test", nut_test())):
    s = shape.val()
    bb = s.BoundingBox()
    cq.exporters.export(shape, os.path.join(D, f"photo-booth-{name}.stl"), tolerance=0.01, angularTolerance=0.1)
    cq.exporters.export(shape, os.path.join(D, f"{name}.svg"), opt={"width": 700, "height": 500, "projectionDir": (1.2, -1.6, 1.4), "showAxes": False, "showHidden": False})
    print(name, "valid", s.isValid(), "solids", len(shape.solids().vals()), "volume mm3 %.0f" % s.Volume(),
          "size %.1f x %.1f x %.1f" % (bb.xlen, bb.ylen, bb.zlen), "lowest z %.2f" % bb.zmin)
