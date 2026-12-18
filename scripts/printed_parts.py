# Photo booth printed parts that need no measurement of a bought part.
import os
import cadquery as cq
from nut_fit import TEST_FLATS, nut_cut
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "3d-print")

# ---- parameters (mm) ----
# shelf ledge
L_LEN, L_TALL, L_THK = 60.0, 24.0, 8.0     # design choice
FL_OUT, FL_THK = 18.0, 4.0                 # flange the shelf rests on (design choice)
HOLE_X = (15.0, 45.0); HOLE_Y = 10.0

def ledge():
    body = cq.Workplane("XY").box(L_LEN, L_TALL, L_THK, centered=False)
    flange = cq.Workplane("XY").box(L_LEN, FL_THK, FL_OUT, centered=False).translate((0, L_TALL - FL_THK, 0))
    p = body.union(flange)
    for x in HOLE_X:
        p = p.cut(nut_cut("XY", (x, HOLE_Y, 0), L_THK))
    return p

def nut_test():
    p = cq.Workplane("XY").box(42, 14, 6, centered=False)
    for i, af in enumerate(TEST_FLATS):
        p = p.cut(nut_cut("XY", (8 + 13 * i, 7, 0), 6, flats=af))
    # one cut corner marks the tightest pocket (5.6) end
    p = p.cut(cq.Workplane("XY", origin=(0, 0, -1)).polyline([(0, 0), (4, 0), (0, 4)]).close().extrude(8))
    return p

for name, shape in (("shelf-ledge", ledge()), ("nut-fit-test", nut_test())):
    s = shape.val()
    bb = s.BoundingBox()
    cq.exporters.export(shape, os.path.join(D, f"photo-booth-{name}.stl"), tolerance=0.01, angularTolerance=0.1)
    print(name, "valid", s.isValid(), "solids", len(shape.solids().vals()), "volume mm3 %.0f" % s.Volume(),
          "size %.1f x %.1f x %.1f" % (bb.xlen, bb.ylen, bb.zlen), "lowest z %.2f" % bb.zmin)
