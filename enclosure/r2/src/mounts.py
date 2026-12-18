"""Export the mounting plate and verify it with two independent 3MF readers."""

from itertools import combinations
from zipfile import ZipFile

import lib3mf as lib
import numpy as np
import trimesh as tm
from model import KIT, part_mesh

job = KIT / "R2-mounts.3mf"
wrapper = lib.get_wrapper()
plate = wrapper.CreateModel()
placed = {}


def add(label, source, x, y, turn=False):
    part = part_mesh(source)
    if turn:
        part.apply_transform(tm.transformations.rotation_matrix(np.pi / 2, [0, 0, 1]))
    assert part.is_volume and part.body_count == 1
    part.apply_translation(-part.bounds[0])
    obj = plate.AddMeshObject()
    obj.SetName(label)
    obj.SetGeometry(
        [lib.Position(tuple(v)) for v in part.vertices],
        [lib.Triangle(tuple(f)) for f in part.faces],
    )
    assert obj.IsValid() and obj.IsManifoldAndOriented(), label
    plate.AddBuildItem(obj, wrapper.GetTranslationTransform(x, y, 0))
    placed[label] = part.apply_translation([x, y, 0])


add("Main Pi bridge", "main-pi-bridge", 10, 158)
add("Printer bar", "printer-bar", 10, 116)
add("Button Pi tray - support peg heads", "button-pi-tray", 26, 21)
add("Camera holder - support peg heads", "camera-holder-v7-flat-pegs", 125, 68.5)
add("Shutter switch cup - wide rim down", "a-button-cup", 125, 14)
for i in range(16):
    add(f"Bracket {i + 1:02}", "bracket", 171 + (i % 4) * 20, 128 + (i // 4) * 30)
for i in range(4):
    add(f"Bracket {i + 17:02}", "bracket", 179 + (i % 2) * 31, 16 + (i // 2) * 21, True)
for i in range(8):
    add(
        f"Bar shim {i + 1} - nominal 0.8 mm",
        "shim",
        9 if i < 4 else 236,
        (40 if i < 4 else 61) + (i % 4) * 16.5,
    )
plate.QueryWriter("3mf").WriteToFile(str(job))
with ZipFile(job) as z:
    assert z.testzip() is None
    print(z.namelist())
fresh = wrapper.CreateModel()
reader = fresh.QueryReader("3mf")
reader.SetStrictModeActive(True)
reader.ReadFromFile(str(job))
assert reader.GetWarningCount() == 0
it = fresh.GetBuildItems()
count = 0
while it.MoveNext():
    assert it.GetCurrent().GetObjectResource().IsValid()
    count += 1
scene = tm.load_scene(job)
assert len(scene.geometry) == count == len(placed) == 33
assert set(scene.geometry) == set(placed)
bounds = {}
for n in scene.graph.nodes_geometry:
    tf, key = scene.graph[n]
    part = scene.geometry[key].copy().apply_transform(tf)
    assert part.body_count == 1 and part.is_volume
    assert np.allclose(part.bounds, placed[key].bounds, atol=0.0001)
    assert abs(part.volume - placed[key].volume) < 0.12
    a, b = part.bounds
    assert abs(a[2]) < 0.0001 and 0 < b[2] <= 24.001
    assert a[0] >= 9 and a[1] >= 12 and b[0] <= 247 and b[1] <= 247
    assert a[0] >= 25 or a[1] >= 35
    bounds[key] = part.bounds[:, :2]


def gap(p, q):
    return np.linalg.norm(
        np.maximum(0, np.maximum(p[0], q[0]) - np.minimum(p[1], q[1]))
    )


spacing = min(gap(p, q) for p, q in combinations(bounds.values(), 2))
assert spacing > 4.99
print(
    "Reopened with lib3mf in strict mode and trimesh",
    count,
    "closed parts",
    scene.bounds,
    "min box spacing",
    spacing,
    "mm, bytes",
    job.stat().st_size,
)
