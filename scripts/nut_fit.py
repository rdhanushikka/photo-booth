"""Concentric M3 clearance and nut seat shared with the printed fit coupon."""

import math

import cadquery as cq

M3_HOLE = 3.4
NUT_DEPTH = 3.0
TEST_FLATS = (5.6, 5.8, 6.0)
NUT_AF = TEST_FLATS[0]  # The cut-corner pocket held the test nut best.


def nut_cut(plane, origin, thickness, *, direction=1, flats=NUT_AF):
    """Start on the screw side. The hex opens on the opposite face."""
    axis = cq.Workplane(plane, origin=origin)
    hole = (
        axis.workplane(offset=-direction)
        .circle(M3_HOLE / 2)
        .extrude(direction * (thickness + 2))
    )
    seat = (
        axis.workplane(offset=direction * (thickness - NUT_DEPTH))
        .polygon(6, flats / math.cos(math.pi / 6))
        .extrude(direction * (NUT_DEPTH + 1))
    )
    return hole.union(seat)
