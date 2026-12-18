"""R2 A-button holder. Print the closed back on the bed, keyway toward +Y."""

from pathlib import Path
from shutil import copyfile

# SparkFun BOB-16842, Hardware/Qwiic_Button.brd. Origin is the switch axis.
BOARD = 25.4
PCB_THICKNESS = 1.6
OFFSET = 5.08
HOLES = [(-10.16, OFFSET), (10.16, OFFSET)]
LEADS = [(x, y) for x in (-2.5, 2.5) for y in (-6.25, 6.25)] + [(-6.75, 0), (6.75, 0)]

STACK = 19.0  # Measured from flat PCB underside to top of the released printed cap.
CAP_HEIGHT = 6.5
BACK = 3.2
SEAT = BACK + 2.4
FLANGE = 1.5
GLUE = 0.2
FREE_PLAY = 0.2
PCB_REAR = STACK - CAP_HEIGHT + FLANGE + FREE_PLAY
DEPTH = round(PCB_REAR + SEAT - GLUE, 3)
FILE = "photo-booth-a-button-holder-v3.stl"


def holder():
    import cadquery as cq

    def at(z):
        return cq.Workplane("XY", origin=(0, 0, z))

    tray = at(0).rect(50, 45.6).extrude(DEPTH).edges("|Z").fillet(3)
    tray = tray.cut(at(BACK).rect(37.6, 37.6).extrude(DEPTH))
    # Both plugs and the cap key enter from above. No slots have roofs.
    tray = tray.cut(at(BACK).center(0, -OFFSET).rect(52, 12).extrude(DEPTH))
    tray = tray.cut(at(BACK).center(0, 21).rect(5.2, 6).extrude(DEPTH))

    # Four lands under S1 straddle the J7 test points. The lower pair avoid
    # the address jumpers at the edge of the board.
    lands = [(x, y) for x in (-4.1, 4.1) for y in (-3, 3)]
    lower = [(-4.8, -12.2), (4.8, -12.2)]
    posts = at(BACK).pushPoints(HOLES).circle(3)
    posts = posts.pushPoints(lands).rect(3, 2.2)
    posts = posts.pushPoints(lower).circle(2.6)
    tray = tray.union(posts.extrude(SEAT - BACK))
    tray = tray.cut(at(1).pushPoints(LEADS).circle(2).extrude(BACK))
    tray = tray.cut(at(1).pushPoints([(-4.5, 0), (4.5, 0)]).circle(1.25).extrude(BACK))
    tray = tray.cut(at(-1).pushPoints(HOLES).circle(1.75).extrude(SEAT + 2))
    assert tray.val().isValid() and len(tray.solids().vals()) == 1
    return tray


if __name__ == "__main__":
    import cadquery as cq
    import numpy as np
    import trimesh as tm

    output = Path(__file__).resolve().parents[3] / "3d-print" / FILE
    cq.exporters.export(holder(), str(output), tolerance=0.01, angularTolerance=0.1)
    mesh = tm.load_mesh(output)
    assert mesh.is_volume and mesh.body_count == 1
    down = mesh.face_normals[:, 2] < -1e-6
    assert np.allclose(mesh.triangles[down, :, 2], 0), "Unsupported face above bed"
    copyfile(output, output.parent / "print-now" / "1x-a-button-v3-back-down.stl")
    print(
        output.name, mesh.extents, "mm, bed contact", mesh.area_faces[down].sum(), "mm²"
    )
