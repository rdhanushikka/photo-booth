"""Arrange the 20 R2 mounting brackets on one STL plate in millimetres."""

from pathlib import Path

import numpy as np
import trimesh as tm

kit = Path(__file__).resolve().parents[1]
bracket = tm.load_mesh(kit.parents[1] / "3d-print" / "photo-booth-bracket.stl")
assert bracket.is_volume and bracket.body_count == 1
bracket.apply_translation(-bracket.bounds[0])

pitch = bracket.extents[:2] + 6
parts = [
    bracket.copy().apply_translation([col * pitch[0], row * pitch[1], 0])
    for row in range(4)
    for col in range(5)
]
job = kit / "R2-brackets-20.stl"
tm.util.concatenate(parts).export(job)

plate = tm.load_mesh(job)
bodies = plate.split(only_watertight=False)
assert len(bodies) == 20
assert all(body.is_volume and np.isclose(body.volume, bracket.volume) for body in bodies)
assert np.allclose(plate.bounds, [[0, 0, 0], [99, 118, 15]])
print(job.name, len(bodies), "closed brackets, size in mm", plate.extents)
