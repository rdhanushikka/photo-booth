"""R2 assembly in mm. Z increases from the inside of the front towards the back."""

import xml.etree.ElementTree as xml
from pathlib import Path

import button_holder as button
import numpy as np
import trimesh as t
from shapely.geometry import LineString, Point, Polygon
from shapely.geometry import box as rect
from svgpathtools import parse_path

KIT = Path(__file__).resolve().parents[1]
ROOT = KIT.parents[1]
X, Y, Z = np.eye(3)
models = {}
parts = []
colors = [
    "252e3a",
    "158977",
    "de8051",
    "3b719e",
    "8babc4",
    "434a57",
    "d6dce7",
    "ffc566",
    "49845e",
    "abb3ba",
    "adbbcc",
]


def put(name, m, mat, group="base", shift=(0, 0, 0)):
    assert name not in models
    m.apply_translation(shift)
    models[name] = m
    parts.append((name, mat, group))
    m.visual.face_colors = (*bytes.fromhex(colors[mat]), 255)
    return m


def pose(m, org, a=X, b=Y, c=Z):
    M = np.eye(4)
    M[:3, :3] = np.array([a, b, c]).T
    M[:3, 3] = org
    return m.apply_transform(M)


def plate(p, th=2):
    return t.creation.extrude_polygon(p, th, engine="earcut")


def box(lo, hi):
    return t.creation.box(extents=np.subtract(hi, lo)).apply_translation(
        np.add(lo, hi) / 2
    )


def disk(x, y, r):
    return Point(x, y).buffer(r, quad_segs=12)


def capsule(x, y, w, h):
    return LineString([(x - w / 2 + h / 2, y), (x + w / 2 - h / 2, y)]).buffer(
        h / 2, quad_segs=6
    )


def cyl(org, d, h, r, n=20):
    return t.creation.cylinder(radius=r, segment=[org, org + d * h], sections=n)


def part_mesh(name):
    if name == "shim":
        gap = rect(-2.1, -5, 2.1, 0).union(disk(0, 0, 2.1))
        return plate(rect(-5.5, -4.5, 5.5, 6) - gap, 0.8)
    return t.load_mesh(ROOT / "3d-print" / f"photo-booth-{name}.stl")


def rounded(x, y, w, h, r):
    return (
        rect(x + r, y + r, x + w - r, y + h - r).buffer(r, quad_segs=8)
        if r
        else rect(x, y, x + w, y + h)
    )


def front():
    geo = rounded(0, 0, 165, 310, 15)
    for e in xml.parse(
        ROOT / "laser-cut" / "photo-booth-front-panel-v3-wide-button-holes.svg"
    ).getroot():
        if e.get("stroke") != "#ff0000":
            continue

        def attrs(*keys, node=e):
            return [float(node.get(k, "0")) for k in keys]

        if e.tag.endswith("circle"):
            shape = disk(*attrs("cx", "cy", "r"))
        elif e.tag.endswith("rect"):
            if e.get("x") == "0":
                continue
            shape = rounded(*attrs("x", "y", "width", "height", "rx"))
        elif e.tag.endswith("path"):
            path = parse_path(e.get("d"))
            pts = [s.point(j / 10) for s in path for j in range(10)]
            shape = Polygon([(p.real, p.imag) for p in pts])
        else:
            raise ValueError(e.tag)
        geo = geo - shape
    put("Front", plate(geo), 0, "face", (0, 0, -2))


front()
put("D-pad", pose(part_mesh("arrow-pad-button"), (82.5, 66, 1.5), X, -Y, -Z), 6, "face")
for i in (-1, 0, 1):
    dot = pose(part_mesh("small-round-button"), (82.5 + i * 22, 197, 1.5), X, -Y, -Z)
    put("Dot" + str(i), dot, 6, "face")
put(
    "A",
    pose(part_mesh("a-button-cap"), (82.5, 104, button.FLANGE), -Y, -X, -Z),
    7,
    "face",
)
holder_z = button.DEPTH + button.GLUE
put(
    "A holder",
    pose(part_mesh("a-button-holder-v3"), (82.5, 104, holder_z), X, -Y, -Z),
    1,
    "face",
)
put(
    "Camera cradle", part_mesh("camera-holder-v7-flat-pegs"), 1, "face", (82.5, 28, 0.2)
)
put("Camera", box([47.5, 15.5, 0.1], [117.5, 40.5, 20.1]), 5, "face")
put("Lens", cyl([82.5, 28, 0.1], -Z, 2.1, 7), 3, "face")
put("Screen", box((40, 132.5, 0), (125, 187.5, 6)), 5, "electronics")
put(
    "Glass",
    plate(rounded(42.6, 134.35, 79.8, 51.3, 1), 0.1).apply_translation([0, 0, -0.1]),
    4,
    "electronics",
)
put("Printer", box((40, 221, 0), (125, 306, 34)), 5, "printer")
put("Paper", box((53.5, 259, -10), (111.5, 260, 0)), 6, "printer")
put(
    "Bridge", pose(part_mesh("main-pi-bridge"), (82.5, 160, 30), X, -Y, -Z), 3, "bridge"
)
put("Bar", pose(part_mesh("printer-bar"), (82.5, 261.5, 37), X, -Y, -Z), 3, "bar")
put("Tray", pose(part_mesh("button-pi-tray"), (40, 118, 80), X, -Y, -Z), 3, "lid")
for name, org, group in [
    ("Camera Pi", (40, 132, 22.4), "electronics"),
    ("Button Pi", (40, 62, 73.4), "lid"),
]:
    pcb = rounded(0, 0, 85, 56, 3)
    for x in [3.5, 61.5]:
        for y in [3.5, 52.5]:
            pcb -= disk(x, y, 1.35)
    put(name, plate(pcb, 1.6), 8, group, org)
    for i, y in enumerate((1, 19, 37)):
        put(name + " port " + str(i), box([65, y, -14], [85, y + 16, 0]), 9, group, org)
    put(name + " GPIO", box([6, 3, -11], [57, 8, 0]), 5, group, org)
put("Cooler envelope", box([42, 72, 58], [103, 115, 73.4]), 9, "lid")
put("Servo board envelope", box([43, 63, 48], [102, 90, 58]), 2, "lid")
switch_z = button.PCB_REAR - button.PCB_THICKNESS
tip_z = button.FLANGE + button.FREE_PLAY
board_y = 104 + button.OFFSET
half = button.BOARD / 2
board = rect(82.5 - half, board_y - half, 82.5 + half, board_y + half)
for i, (dx, dy) in enumerate(button.HOLES):
    x, y = 82.5 + dx, 104 - dy
    board -= disk(x, y, 1.651)
    put(f"Switch screw {i}", cyl([x, y, switch_z], Z, 10, 1.5), 9, "face")
    put(f"Switch head {i}", cyl([x, y, switch_z], -Z, 2.5, 2.8), 9, "face")
    nut = disk(x, y, 3.2) - disk(x, y, 1.55)
    put(f"Switch nut {i}", plate(nut, 2.4), 7, "face", (0, 0, holder_z))
put("Switch PCB", plate(board, button.PCB_THICKNESS), 2, "face", (0, 0, switch_z))
put("Switch body", box([76.5, 98, switch_z - 4], [88.5, 110, switch_z]), 6, "face")
put("Switch stem", cyl([82.5, 104, tip_z], Z, switch_z - 4 - tip_z, 3.5), 8, "face")
for i, (dx, dy) in enumerate(button.LEADS):
    pin = cyl([82.5 + dx, 104 - dy, button.PCB_REAR], Z, 4.1 if dy == 0 else 2.2, 0.8)
    put(f"Switch pin {i}", pin, 9, "face")
for i, x in enumerate((69.8, 90.2)):
    socket = box([x, board_y - 3.5, switch_z - 3.2], [x + 5, board_y + 3.5, switch_z])
    put(f"Qwiic socket {i}", socket, 5, "face")


def sideholes():
    return [(9.2, y) for y in (35, 102, 275.5)] + [
        (z, y) for z in (21, 49.5) for y in (13.2, 296.8)
    ]


def slots():
    return [(23, 123), (23, 197), (30, 251.5), (30, 271.5)]


wall = Polygon([(0, 8.5), (6.5, 2), (80, 2), (80, 308), (6.5, 308), (0, 301.5)])
for z, y in sideholes():
    wall -= disk(z, y, 2.1)
for z, y in slots():
    wall -= capsule(z, y, 8, 4.2)
for y in (34, 41, 48, 55, 224, 231, 238, 245):
    wall -= capsule(51, y, 24, 3)
for y, h in [(139, 26), (248, 12)]:
    wall -= rounded(64, y, 30, h, 4)
end = Polygon([(9, 0), (156, 0), (160, 5), (160, 80), (5, 80), (5, 5)])
back = rounded(2.5, 2, 160, 306, 9)
rearholes = [(x, y) for x in (25, 140) for y in (13.2, 296.8)] + [
    (x, 221) for x in (13.7, 151.3)
]
for x, y in rearholes:
    back -= disk(x, y, 2.1)
for x in (42, 123):
    for y in (52, 128):
        back -= disk(x, y, 2)
for y in [21.5, 28.5, 35.5, 155.5, 162.5, 169.5, 176.5, 183.5]:
    back -= capsule(82.5, y, 57, 3)
put("Rear", plate(back), 0, "lid", (0, 0, 80))


def bracket(name, org, a, b, c, group):
    put(name, pose(part_mesh("bracket"), org, a, b, c), 1, group)


def bolt(name, p, d, group):
    shank = cyl(p, d, 10, 1.5, 12)
    head = cyl(p, -d, 2, 2.8, 16)
    washer = cyl(p, d, 0.5, 4, 24)
    put(name, t.util.concatenate([shank, head, washer]), 7, group)


for side, sg, x in [("Left", 1, 4.5), ("Right", -1, 160.5)]:
    a = X * sg
    put(side, pose(plate(wall), (x, 0, 0), Z, Y, -a), 0, side)
    for y in (35, 102, 275.5):
        bracket(side + " front " + str(y), (x, y, 0.2), a, Y, Z, "face")
    bracket(side + " mid", (x + 0.2 * sg, 221, 80), -Z, Y, a, side)
    for z, y in sideholes() + slots():
        bolt(
            side + " bolt " + str(z) + " " + str(y),
            (x - 2.5 * sg, y, z),
            a,
            side + " screws",
        )
for name, y, sg in [("Top", 4, 1), ("Floor", 306, -1)]:
    a = Y * sg
    put(name, pose(plate(end), (0, y, 0), X, Z, -a), 0, name)
    for x, u in [(4.5, X), (160.5, -X)]:
        for z in [21, 49.5]:
            bracket(name + " clip " + str((x, z)), (x, y + 0.2 * sg, z), u, Z, a, name)
    for x in [25, 140]:
        bracket(name + " rear " + str(x), (x, y + 0.2 * sg, 80), -Z, X, a, name)
for x, y in rearholes:
    bolt("Rear bolt " + str((x, y)), (x, y, 82.5), -Z, "rear screws")
for x in (42, 123):
    for y in (52, 128):
        bolt("Tray bolt " + str((x, y)), (x, y, 82.5), -Z, "lid")


if __name__ == "__main__":
    scene = t.Scene()
    for name, mesh in models.items():
        obj = mesh.copy().apply_translation([-82.5, -155, -40])
        obj.apply_transform(np.diag([0.001, -0.001, -0.001, 1]))
        scene.add_geometry(obj, node_name=name, geom_name=name)
    output = KIT / "cad" / "Booth-R2.glb"
    scene.export(output)
    assert len(t.load_scene(output).geometry) == len(models)
    print(output.name, len(models), "parts")
