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
# v3: the side slits are gone (the camera blocked them, user spotted it). Instead each short wall has a wedge-shaped
# hook on its OUTSIDE. A rubber band stretches from one hook, over the back of the camera, to the other hook.
# The wedge's underside slopes at 45 degrees, so it prints rim-down without supports.
HOOK_OUT, HOOK_W = 5.0, 8.0              # how far the hook sticks out of the wall, and its width
for sx in (1, -1):
    x0 = sx * (OW / 2 - 0.2)
    pts = [(x0, COLLAR_H - HOOK_OUT - 1.5), (x0 + sx * (HOOK_OUT + 0.2), COLLAR_H - 1.5), (x0 + sx * (HOOK_OUT + 0.2), COLLAR_H), (x0, COLLAR_H)]
    hook = cq.Workplane("XZ", origin=(0, HOOK_W / 2, 0)).polyline(pts).close().extrude(HOOK_W)
    part = part.union(hook)

s = part.val(); bb = s.BoundingBox()
cq.exporters.export(part, os.path.join(ROOT, "3d-print", "photo-booth-camera-holder-v3-hooks.stl"), tolerance=0.01, angularTolerance=0.1)
cam = cq.Workplane("XY").box(CAM_W, CAM_H, CAM_D, centered=(True, True, False))
clash = part.intersect(cam).val().Volume() if part.intersect(cam).vals() else 0.0
print("valid", s.isValid(), "solids", len(part.solids().vals()), "size %.1f x %.1f x %.1f" % (bb.xlen, bb.ylen, bb.zlen), "lowest z %.2f" % bb.zmin, "volume %.0f mm3" % s.Volume())
print("overlap with a %.0f x %.0f x %.0f camera: %.3f mm3" % (CAM_W, CAM_H, CAM_D, clash))
print("pocket %.1f x %.1f (camera + %.2f per side in width, %.2f in height)" % (PW, PH, CLEAR_W, CLEAR_H))
# where it sits on front panel v2 (lens hole centre y=28, panel 120 wide)
print("on the panel: y %.2f .. %.2f (box top wall ends about 4; arrow pad flange starts 52.5); x margin each side %.2f" % (28 - FH / 2, 28 + FH / 2, (120 - FW) / 2))
if os.environ.get("PREVIEW"):
    cq.exporters.export(part, os.environ["PREVIEW"], opt={"width": 700, "height": 450, "projectionDir": (1.0, -1.8, 1.6), "showAxes": False, "showHidden": False})
