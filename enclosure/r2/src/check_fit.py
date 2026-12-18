"""Check the assembled parts and sample removal after releasing each set of screws."""

from itertools import combinations

import manifold3d as mf
import numpy as np
from model import X, Y, Z, models, part_mesh, parts, pose, slots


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
