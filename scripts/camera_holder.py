# Camera holder: a collar that glues to the back of the front panel around the lens hole.
# The webcam pushes in from behind; a zip tie or rubber band through the two side slots holds it.
# Run with a Python that has CadQuery.
import os
import cadquery as cq
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# ---- sizes in mm ----
CAM_W, CAM_H, CAM_D = 70.0, 25.0, 20.0   # MEASURED by ruler (so +/- 1 mm): webcam body, width x height x depth
# First print (pocket 71.5 x 26.5) was too loose. User asked: height 1 mm less; width by judgement (also 0.9 less).
CLEAR_W, CLEAR_H = 0.25, 0.25            # gap per side: user asked for 1 mm off both width and height of the first print
WALL, COLLAR_H = 2.0, 12.0               # design choice: collar wall, and how far it stands off the panel
FL_SIDE, FL_TB, FL_T = 8.0, 6.0, 1.6     # glue flange: width at the sides, at top/bottom, thickness
SLOT_W, SLOT_Z0, SLOT_Z1 = 10.0, 5.0, 9.0  # tie slots through the two short walls
PW, PH = CAM_W + 2 * CLEAR_W, CAM_H + 2 * CLEAR_H          # pocket
OW, OH = PW + 2 * WALL, PH + 2 * WALL                  # collar outside
FW, FH = OW + 2 * FL_SIDE, OH + 2 * FL_TB              # flange outside

flange = cq.Workplane("XY").rect(FW, FH).extrude(FL_T).edges("|Z").fillet(3)
collar = cq.Workplane("XY").rect(OW, OH).extrude(COLLAR_H)
part = flange.union(collar).cut(cq.Workplane("XY", origin=(0, 0, -1)).rect(PW, PH).extrude(COLLAR_H + 2))
# v4: closed loops. v1/v2 had side slits the camera blocked; v3 had open wedge hooks the user judged a rubber band
# would slip off. Now each short wall has a closed loop on its OUTSIDE: two cheeks standing on the rim, with a bar
# bridging between them 3 mm away from the wall. A zip tie or string goes under each bar and over the camera's back.
# A closed loop cannot let go. Prints rim-down with no supports: the bar is a 10 mm bridge between the cheeks.
LOOP_OUT, LOOP_GAP = 6.0, 3.0            # how far the loop stands out of the wall; free gap between wall and bar
BAR_W, CHEEK_T = 10.0, 2.0               # opening width for the tie; cheek thickness
BAR_Z0, BAR_Z1 = 8.0, 11.5               # the bar, measured up from the panel
def bx(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(abs(x1 - x0), y1 - y0, z1 - z0, centered=False).translate((min(x0, x1), y0, z0))
for sx in (1, -1):
    w = sx * (OW / 2 - 0.2)
    for sy in (1, -1):
        y0, y1 = sorted((sy * BAR_W / 2, sy * (BAR_W / 2 + CHEEK_T)))
        part = part.union(bx(w, sx * (OW / 2 + LOOP_OUT), y0, y1, 0, COLLAR_H))
    part = part.union(bx(sx * (OW / 2 + LOOP_GAP), sx * (OW / 2 + LOOP_OUT), -BAR_W / 2 - 0.2, BAR_W / 2 + 0.2, BAR_Z0, BAR_Z1))

s = part.val(); bb = s.BoundingBox()
cq.exporters.export(part, os.path.join(ROOT, "3d-print", "photo-booth-camera-holder-v4-loops.stl"), tolerance=0.01, angularTolerance=0.1)
cam = cq.Workplane("XY").box(CAM_W, CAM_H, CAM_D, centered=(True, True, False))
clash = part.intersect(cam).val().Volume() if part.intersect(cam).vals() else 0.0
print("valid", s.isValid(), "solids", len(part.solids().vals()), "size %.1f x %.1f x %.1f" % (bb.xlen, bb.ylen, bb.zlen), "lowest z %.2f" % bb.zmin, "volume %.0f mm3" % s.Volume())
print("overlap with a %.0f x %.0f x %.0f camera: %.3f mm3" % (CAM_W, CAM_H, CAM_D, clash))
print("pocket %.1f x %.1f (camera + %.2f per side in width, %.2f in height)" % (PW, PH, CLEAR_W, CLEAR_H))
# where it sits on front panel v2 (lens hole centre y=28, panel 120 wide)
print("on the panel: y %.2f .. %.2f (box top wall ends about 4; arrow pad flange starts 52.5); x margin each side %.2f" % (28 - FH / 2, 28 + FH / 2, (120 - FW) / 2))
if os.environ.get("PREVIEW"):
    cq.exporters.export(part, os.environ["PREVIEW"], opt={"width": 700, "height": 450, "projectionDir": (1.0, -1.8, 1.6), "showAxes": False, "showHidden": False})
