# The big "A" button: a cap that pokes through the 30 mm hole, a cup that glues behind the panel and
# holds the Qwiic button board, and thin shims to tune how the press feels.
# Run with a Python that has CadQuery.   z = distance behind the back face of the front panel.
import os
import cadquery as cq
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# ---- sizes in mm ----
PANEL_T = 2.0            # MEASURED (ruler): acrylic about 2 mm
HOLE_D = 30.0            # the hole in the panel file
BOARD = 25.0             # MEASURED (ruler): Qwiic board is 25 x 25
BOARD_T = 1.6            # datasheet: usual circuit board thickness
BTN_H = 11.0             # GUESS: board top to the top of the Qwiic button's cap. Chosen LOW on purpose (see shims).
BTN_BODY = 12.0          # catalogue: the button's square body
PROUD = 3.0              # design: how far the A cap stands out of the panel
FL_T, FL_R = 1.5, 18.0   # cap flange behind the panel
STEM_R = HOLE_D / 2 - 0.3
CAV_R, CAV_D = 19.0, 4.5 # room in the cup for the flange to move
STOP_Z = FL_T + BTN_H    # where the top of the board rests
POCKET = BOARD + 2.0     # board pocket, 1 mm spare on every side at the user's request
BACK_Z = 24.0            # depth of the cup
R_FRONT, R_BACK = 24.0, 21.0
KEY_W = 4.0              # tab that stops the cap turning, so the A stays upright

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))

# ---- cup, version 2 (modelled panel-side at z=0, and printed that way up: wide rim on the bed) ----
# Changes after the first print: (1) the roof over the cap's room is a 45 degree cone, so it prints rim-down with
# no scaffolding; (2) the board rests on four corner pads only, with RELIEF mm of free space everywhere else for the
# plugs and chips that are on the SAME side as the button (seen in the user's photo); (3) two slots let the cable out.
RELIEF = 4.0             # free depth in front of the board, between the corner pads (Qwiic socket is about 3 tall: datasheet)
PAD = 5.5                # corner pad size, measured in from the pocket corner
CABLE_W = 11.0           # width of each cable slot
THROAT_R = CAV_R - (STOP_Z - CAV_D)   # hole left by the cone at the level of the board
cup = (cq.Workplane("XY").circle(R_FRONT).extrude(8)
       .union(cq.Workplane("XY", origin=(0, 0, 8)).circle(R_FRONT).workplane(offset=R_FRONT - R_BACK).circle(R_BACK).loft())
       .union(cq.Workplane("XY", origin=(0, 0, 8 + R_FRONT - R_BACK)).circle(R_BACK).extrude(BACK_Z - 8 - (R_FRONT - R_BACK))))
cup = cup.cut(cq.Workplane("XY", origin=(0, 0, -0.01)).circle(CAV_R).extrude(CAV_D + 0.01))
cup = cup.cut(cq.Workplane("XY", origin=(0, 0, CAV_D - 0.01)).circle(CAV_R).workplane(offset=STOP_Z - CAV_D + 0.02).circle(THROAT_R).loft())
cup = cup.cut(box(0, CAV_R + 2.2, -KEY_W / 2 - 0.3, KEY_W / 2 + 0.3, -0.01, CAV_D))            # groove for the cap's tab
h = POCKET / 2
pads = None
for sx in (1, -1):
    for sy in (1, -1):
        p = box(min(sx * h, sx * (h - PAD)), max(sx * h, sx * (h - PAD)), min(sy * h, sy * (h - PAD)), max(sy * h, sy * (h - PAD)), STOP_Z - RELIEF, STOP_Z)
        pads = p if pads is None else pads.union(p)
pads = pads.intersect(cup)                                                                     # keep only what the cone leaves solid
cup = cup.cut(box(-h, h, -h, h, STOP_Z - RELIEF, BACK_Z + 0.01)).union(pads)
for sy in (1, -1):                                                                             # cable slots, open to the back
    cup = cup.cut(box(-CABLE_W / 2, CABLE_W / 2, min(sy * (h - 1), sy * (R_FRONT + 1)), max(sy * (h - 1), sy * (R_FRONT + 1)), STOP_Z - RELIEF, BACK_Z + 0.01))
cup = cup.cut(box(-R_BACK - 1, R_BACK + 1, -4, 4, BACK_Z - 4.5, BACK_Z - 1.5))                 # slots for a tie or rubber band
cup_print = cup                                                                                # wide rim on the bed

# ---- cap ----
cap = cq.Workplane("XY").circle(FL_R).extrude(FL_T).union(box(0, CAV_R + 1.5, -KEY_W / 2, KEY_W / 2, 0, FL_T))
cap = cap.union(cq.Workplane("XY", origin=(0, 0, FL_T)).circle(STEM_R).extrude(PANEL_T + PROUD).faces(">Z").edges().fillet(1.5))
try:
    cap = cap.cut(cq.Workplane("XY", origin=(0, 0, FL_T + PANEL_T + PROUD - 0.6)).text("A", 17, 1.0, kind="bold", halign="center", valign="center").rotate((0, 0, 0), (0, 0, 1), -90))
    letter = True
except Exception as ex:
    letter = False; print("letter skipped:", ex)

# ---- shim: goes between the stop and the board to move the board back ----
# one C-shaped half; two halves make 1 mm. The open ends leave the plug edges of the board free.
shim = box(-12.6, -8.0, -12.6, 12.6, 0, 1.0).union(box(-12.6, -7.0, 8.0, 12.6, 0, 1.0)).union(box(-12.6, -7.0, -12.6, -8.0, 0, 1.0)).cut(box(-10.6, -7.9, -7.9, 7.9, -1, 2))

out = {"a-button-cap": cap, "a-button-cup": cup_print, "a-button-shim": shim}
for name, shape in out.items():
    s = shape.val(); bb = s.BoundingBox()
    cq.exporters.export(shape, os.path.join(ROOT, "3d-print", f"photo-booth-{name}.stl"), tolerance=0.01, angularTolerance=0.1)
    print(f"{name:14s} valid {s.isValid()} solids {len(shape.solids().vals())} size {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} lowest z {bb.zmin:.2f} volume {s.Volume():.0f}")
    if os.environ.get("PREVIEW"):
        cq.exporters.export(shape, os.path.join(os.environ["PREVIEW"], name + ".svg"), opt={"width": 520, "height": 420, "projectionDir": (1.0, -1.6, 1.4), "showAxes": False, "showHidden": False})

# ---- checks by numbers ----
def vol(a, b):
    r = a.intersect(b)
    return sum(x.Volume() for x in r.solids().vals()) if r.solids().vals() else 0.0
cap_in_cup = cap.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, FL_T))      # flange at z 0..FL_T, stem pointing out through the panel
board = box(-BOARD / 2, BOARD / 2, -BOARD / 2, BOARD / 2, STOP_Z, STOP_Z + BOARD_T).union(box(-BTN_BODY / 2, BTN_BODY / 2, -BTN_BODY / 2, BTN_BODY / 2, FL_T, STOP_Z))
for sy in (1, -1):   # Qwiic socket on the button side at the board edge, plus the plug and wires sticking 6 mm past the edge (datasheet + guess)
    board = board.union(box(-3.2, 3.2, min(sy * 8.0, sy * 18.5), max(sy * 8.0, sy * 18.5), STOP_Z - 3.2, STOP_Z))
print("cap (at rest) vs cup overlap: %.3f mm3" % vol(cap_in_cup, cup))
print("cap (pushed in 2.5) vs cup overlap: %.3f mm3" % vol(cap_in_cup.translate((0, 0, 2.5)), cup))
print("board + button vs cup overlap: %.3f mm3" % vol(board, cup))
for dx, dy in ((1, 1), (-1, -1), (1, -1)):   # board pushed 1 mm off-centre in the pocket
    print("board shifted (%d,%d) vs cup overlap: %.3f mm3" % (dx, dy, vol(board.translate((dx, dy, 0)), cup)))
corner = box(8.5, 12.5, 8.5, 12.5, STOP_Z - 0.5, STOP_Z)
print("solid under one board corner (4 x 4 x 0.5 = 8.0 if fully supported): %.2f mm3" % vol(corner, cup))
print("stem %.1f in hole %.1f; flange %.1f in cavity %.1f; board pocket %.1f for a %.1f board; round throat %.1f across at the board" % (2 * STEM_R, HOLE_D, 2 * FL_R, 2 * CAV_R, POCKET, BOARD, 2 * THROAT_R))
print("cup on the panel: y %.1f .. %.1f (arrow pad flange ends 79.5, screen board starts 132.5)" % (104 - R_FRONT, 104 + R_FRONT))
print("board top stops %.1f behind the panel; room behind the board in the pocket: %.1f; letter: %s" % (STOP_Z, BACK_Z - STOP_Z - BOARD_T, letter))
