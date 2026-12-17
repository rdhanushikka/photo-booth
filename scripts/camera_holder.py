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
slot = cq.Workplane("XY", origin=(0, 0, SLOT_Z0)).rect(OW + 2, SLOT_W).extrude(SLOT_Z1 - SLOT_Z0)
part = part.cut(slot)

s = part.val(); bb = s.BoundingBox()
cq.exporters.export(part, os.path.join(ROOT, "3d-print", "photo-booth-camera-holder.stl"), tolerance=0.01, angularTolerance=0.1)
cam = cq.Workplane("XY").box(CAM_W, CAM_H, CAM_D, centered=(True, True, False))
clash = part.intersect(cam).val().Volume() if part.intersect(cam).vals() else 0.0
print("valid", s.isValid(), "solids", len(part.solids().vals()), "size %.1f x %.1f x %.1f" % (bb.xlen, bb.ylen, bb.zlen), "lowest z %.2f" % bb.zmin, "volume %.0f mm3" % s.Volume())
print("overlap with a %.0f x %.0f x %.0f camera: %.3f mm3" % (CAM_W, CAM_H, CAM_D, clash))
print("pocket %.1f x %.1f (camera + %.2f per side in width, %.2f in height)" % (PW, PH, CLEAR_W, CLEAR_H))
# where it sits on front panel v2 (lens hole centre y=28, panel 120 wide)
print("on the panel: y %.2f .. %.2f (box top wall ends about 4; arrow pad flange starts 52.5); x margin each side %.2f" % (28 - FH / 2, 28 + FH / 2, (120 - FW) / 2))
if os.environ.get("PREVIEW"):
    cq.exporters.export(part, os.environ["PREVIEW"], opt={"width": 700, "height": 450, "projectionDir": (1.0, -1.8, 1.6), "showAxes": False, "showHidden": False})
