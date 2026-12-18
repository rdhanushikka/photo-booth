"""Check the assembled parts and sample removal after releasing each set of screws."""

from itertools import combinations

import manifold3d as mf
import numpy as np
from model import X, Y, Z, models, part_mesh, parts, pose, rearholes, sideholes, slots
from shapely.affinity import rotate
from shapely.geometry import Point, Polygon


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
