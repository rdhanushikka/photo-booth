# Two holders: a guide that keeps the printer standing behind the paper slot, and a tray for the button Pi.
# Run with a Python that has CadQuery. PREVIEW=<folder> also writes line drawings there.
import os
import cadquery as cq
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))

# ================= printer guide =================
# Glues to the back of the front panel. A three-sided fence (left, right, top); the printer stands on the box floor
# inside it with its paper face against the panel. Open at the bottom so it does not depend on the floor.
PRN = 85.0               # MEASURED (ruler): printer is 85 x 85 x 34
PRN_D = 34.0             # MEASURED
P_CLEAR = 0.4            # gap per side (the camera holder was too loose at 0.75 and is now 0.25)
P_WALL, P_H = 2.5, 15.0  # design: fence thickness and height
P_FL, P_T = 12.0, 1.6    # design: glue rim width and thickness
hw = PRN / 2 + P_CLEAR
guide = box(-hw - P_WALL - P_FL, hw + P_WALL + P_FL, 0, PRN + P_CLEAR + P_WALL + 10, 0, P_T)      # rim, y=0 is the printer's bottom
guide = guide.cut(box(-hw, hw, -1, PRN + P_CLEAR, -1, P_T + 1))                                   # open where the printer face and slot are
for sx in (1, -1):
    x0, x1 = sorted((sx * hw, sx * (hw + P_WALL)))
    guide = guide.union(box(x0, x1, 0, PRN + P_CLEAR + P_WALL, 0, P_H))
guide = guide.union(box(-hw - P_WALL, hw + P_WALL, PRN + P_CLEAR, PRN + P_CLEAR + P_WALL, 0, P_H))
printer = box(-PRN / 2, PRN / 2, 0, PRN, 0, PRN_D)

# ================= button Pi tray =================
# A flat plate with four posts under the Pi's mounting holes and a short pin on each post. Two flat-headed pegs take one
# rubber band over the top of the Pi and its add-on board. Sticks or screws to a wall of the box.
BW, BH = 85.0, 56.0                                  # datasheet: Raspberry Pi board (same on Pi 3, 4 and 5)
HOLES = [(3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)]   # datasheet: mounting holes, 2.7 mm
T_PL, POST_H, POST_R = 2.0, 3.0, 3.2                 # design: plate thickness, post height (clears solder points), post radius
PIN_R, PIN_H = 1.1, 1.6                              # pin 2.2 mm in a 2.7 mm hole; short, so it can be snipped off if a screw is in the way
PEG_X = 55.0                                         # datasheet: clear of the USB-C and HDMI plugs (they end about 47 mm from the corner)
PEG_OUT, STEM_R, HEAD_R, STEM_TOP, HEAD_TOP = 9.0, 2.5, 6.5, 7.0, 9.5
tray = box(-4, BW + 4, -PEG_OUT - HEAD_R - 1, BH + PEG_OUT + HEAD_R + 1, 0, T_PL).edges("|Z").fillet(4)
for x, y in HOLES:
    tray = tray.union(cq.Workplane("XY", origin=(x, y, T_PL)).circle(POST_R).extrude(POST_H))
    tray = tray.union(cq.Workplane("XY", origin=(x, y, T_PL + POST_H)).circle(PIN_R).extrude(PIN_H))
for y in (-PEG_OUT, BH + PEG_OUT):
    tray = tray.union(cq.Workplane("XY", origin=(PEG_X, y, T_PL)).circle(STEM_R).extrude(STEM_TOP - T_PL))
    tray = tray.union(cq.Workplane("XY", origin=(PEG_X, y, STEM_TOP)).circle(HEAD_R).extrude(HEAD_TOP - STEM_TOP))
for x, y in ((2, -PEG_OUT - 1), (BW - 2, -PEG_OUT - 1), (2, BH + PEG_OUT + 1), (BW - 2, BH + PEG_OUT + 1)):
    tray = tray.cut(cq.Workplane("XY", origin=(x, y, -1)).circle(1.7).extrude(T_PL + 2))            # optional M3 screw holes
pi = box(0, BW, 0, BH, T_PL + POST_H, T_PL + POST_H + 1.6)
for x, y in HOLES:
    pi = pi.cut(cq.Workplane("XY", origin=(x, y, 0)).circle(1.35).extrude(20))

def vol(a, b):
    r = a.intersect(b)
    return sum(s.Volume() for s in r.solids().vals()) if r.solids().vals() else 0.0
for name, shape in (("printer-guide", guide), ("button-pi-tray", tray)):
    s = shape.val(); bb = s.BoundingBox()
    cq.exporters.export(shape, os.path.join(ROOT, "3d-print", f"photo-booth-{name}.stl"), tolerance=0.01, angularTolerance=0.1)
    print(f"{name:15s} valid {s.isValid()} solids {len(shape.solids().vals())} size {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} lowest z {bb.zmin:.2f}")
print("printer vs guide overlap: %.3f mm3; opening %.1f wide for an %.0f printer" % (vol(printer, guide), 2 * hw, PRN))
print("Pi board vs tray overlap: %.3f mm3" % vol(pi, tray))
print("guide on the 165 panel: needs %.1f of the %.0f inside width; top of rim is %.1f above the printer's bottom" % (2 * (hw + P_WALL + P_FL), 165 - 8, PRN + P_CLEAR + P_WALL + 10))
pv = os.environ.get("PREVIEW")
if pv:
    o = {"width": 640, "height": 520, "showAxes": False, "showHidden": False}
    cq.exporters.export(guide, os.path.join(pv, "guide.svg"), opt=dict(o, projectionDir=(1.0, -1.5, 1.4)))
    cq.exporters.export(guide.union(printer.translate((0, 0, 0.01))), os.path.join(pv, "guide-with.svg"), opt=dict(o, projectionDir=(1.0, -1.5, 1.4)))
    cq.exporters.export(tray, os.path.join(pv, "tray.svg"), opt=dict(o, projectionDir=(1.0, -1.5, 1.4)))
    cq.exporters.export(tray.union(pi), os.path.join(pv, "tray-with.svg"), opt=dict(o, projectionDir=(1.0, -1.5, 1.4)))
