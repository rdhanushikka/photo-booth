"""Check the assembled parts and sample removal after releasing each set of screws."""

from itertools import combinations

import button_holder as button
import manifold3d as mf
import numpy as np
from model import (
    X,
    Y,
    Z,
    box,
    models,
    part_mesh,
    parts,
    pose,
    rearholes,
    sideholes,
    slots,
)
from shapely.affinity import rotate
from shapely.geometry import Point, Polygon
from shapely.geometry import box as rectangle
from shapely.ops import unary_union


def opening(mesh, center, normal):
    """Innermost contour around a screw, expressed relative to its panel axis."""
    section = mesh.section(normal, center)
    keep = normal == 0
    contours = [Polygon((ring - center)[:, keep]) for ring in section.discrete]
    return min((c for c in contours if c.contains(Point(0, 0))), key=lambda c: c.area)


def check_seats():
    coupon = part_mesh("nut-fit-test")
    bore = opening(coupon, [8, 7, 1], Z)
    seat = opening(coupon, [8, 7, 5], Z)
    profiles = [seat, rotate(seat, 90, origin=(0, 0))]
    assert np.allclose(bore.bounds, [-1.7, -1.7, 1.7, 1.7], atol=0.001)
    assert abs(seat.bounds[3] - 2.8) < 0.001

    def check_joint(mount, start, direction, thickness):
        # Sample both sides of the 3 mm shoulder, plus the insertion face.
        for depth, expected in [(3.01, [bore]), (2.99, profiles), (0.01, profiles)]:
            center = start + (thickness - depth) * direction
            cut = opening(models[mount], center, direction)
            assert (
                min(cut.boundary.hausdorff_distance(ref.boundary) for ref in expected)
                < 0.002
            ), mount

    for side, x, axis in (("Left", 4.5, X), ("Right", 160.5, -X)):
        for z, y in sideholes():
            if z == 9.2:
                name = f"{side} front {y}"
            else:
                end = "Top" if y < 155 else "Floor"
                name = f"{end} clip {(x, z)}"
            check_joint(name, [x, y, z], axis, 7)
        for z, y in slots():
            name = "Bridge" if y < 220 else "Bar"
            check_joint(name, [x, y, z] + 0.8 * axis, axis, 6)

    for x, y in rearholes:
        if y == 221:
            name = "Left mid" if x < 82.5 else "Right mid"
        else:
            end = "Top" if y < 155 else "Floor"
            name = f"{end} rear {x}"
        check_joint(name, [x, y, 80], -Z, 7)
    print("28 pocket and bore axes match the cut-corner test and the panel centres")


check_seats()


def solid(m):
    a = mf.Manifold(
        mf.Mesh(
            np.array(m.vertices, dtype="float32"), np.array(m.faces, dtype="uint32")
        )
    )
    assert a.status() == mf.Error.NoError
    return a


for name, direction, x in [("Left", 1, 4.5), ("Right", -1, 160.5)]:
    for i, (z, y) in enumerate(slots()):
        key = f"{name} shim {i + 1}"
        models[key] = pose(part_mesh("shim"), (x, y, z), Y, Z, direction * X)
        parts.append((key, 3, "side screws"))
pairs = 0
solids = {k: solid(m) for k, m in models.items()}


def check(i, j, shift=(0, 0, 0)):
    global pairs
    a, b = models[i].bounds + shift, models[j].bounds
    if np.any(np.minimum(a[1], b[1]) - np.maximum(a[0], b[0]) < 1e-5):
        return
    pairs += 1
    s = solids[i].translate(shift) ^ solids[j]
    assert s.volume() <= 0.0001, (i, j, shift, s.volume())


for i, j in combinations(models, 2):
    check(i, j)
print(pairs, "nominal candidates")


def check_button_seat():
    # Cross-section just below the PCB, in SparkFun's board coordinates.
    tray = part_mesh("a-button-holder-v3")
    rings = tray.section(Z, [0, 0, button.SEAT - 0.01]).discrete
    seat = Polygon()
    for ring in rings:
        seat ^= Polygon(ring[:, :2] + [12.7, 17.78])
    seat &= rectangle(0, 0, 25.4, 25.4)
    assert len(seat.geoms) == 8

    tests = [
        Point(x, y).buffer(0.611) for x in (11.43, 13.97) for y in (15.24, 17.78, 20.32)
    ]
    jumpers = [
        rectangle(3.08, y - 0.64, 4.54, y + 0.64) for y in (1.27, 3.175, 5.08, 6.985)
    ]
    header = [Point(x, 1.27).buffer(0.94) for x in (7.62, 10.16, 12.7, 15.24, 17.78)]
    gap = seat.distance(unary_union(tests + jumpers + header))
    assert gap >= 0.7, gap
    print(
        f"Button supports clear programming pads, address jumpers and header by {gap:.2f} mm or more"
    )


check_button_seat()

# The measured stack includes the printed cap but excludes the free play.
gap = models["Switch stem"].bounds[0, 2] - models["A"].bounds[1, 2]
stack = models["Switch PCB"].bounds[1, 2] - models["A"].bounds[0, 2] - gap
assert np.allclose([gap, stack], [button.FREE_PLAY, button.STACK])
for travel in np.arange(0, 1.01, 0.1):
    for dx, dy in [(0, 0), (0.2, 0), (-0.2, 0), (0, 0.2), (0, -0.2)]:
        for fixed in ("Front", "D-pad", "A holder", "Switch body", "Switch PCB"):
            check("A", fixed, (dx, dy, travel))
lo, hi = models["Switch PCB"].bounds
cy = (lo[1] + hi[1]) / 2
for x0, x1 in [(52, lo[0]), (hi[0], 113)]:
    plug = solid(box([x0, cy - 5, lo[2] - 4], [x1, cy + 5, lo[2]]))
    assert (plug ^ solids["A holder"]).volume() < 0.0001
print("A cap clears fixed parts, both Qwiic exits clear a 10 × 4 mm plug")

groups = {n: g for n, c, g in parts}
for off in [1, 2, 5, 8, 10, 14, 18, 22, 28, 35, 45, 53, 62, 75, 90]:
    for i in models:
        if groups[i] not in ("lid", "bridge", "bar", "printer"):
            continue
        for j in models:
            if groups[i] == groups[j] or "screws" in groups[j]:
                continue
            if groups[j] == "lid":
                continue
            if groups[i] == "printer" and groups[j] == "bar":
                continue
            if "bolt" in j:
                continue
            check(i, j, (0, 0, off))
print(pairs, "overall")
