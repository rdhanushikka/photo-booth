"""Build the R2 laser layouts from the assembly's millimetre coordinates."""

from xml.etree import ElementTree as ET

import model as m
import numpy as np
from shapely.affinity import affine_transform, translate
from shapely.geometry import Polygon, box
from svgpathtools import svg2paths

dest = m.KIT / "laser"
dest.mkdir(exist_ok=True)


def circle(x, y, diameter):
    return {"tag": "circle", "cx": x, "cy": y, "r": diameter / 2}


def rounded(x, y, w, h, r=0):
    if r == 0:
        return path(f"M {x} {y} h {w} v {h} h {-w} Z")
    return {"tag": "rect", "x": x, "y": y, "width": w, "height": h, "rx": r, "ry": r}


def path(d):
    return {"tag": "path", "d": d}


def slot(x, y, w, h):
    r = h / 2
    a, b = x - w / 2 + r, x + w / 2 - r
    return path(
        f"M {a:g} {y - r:g} H {b:g} A {r:g} {r:g} 0 0 1 {b:g} {y + r:g} "
        f"H {a:g} A {r:g} {r:g} 0 0 1 {a:g} {y - r:g} Z"
    )


def side(x, top, direction):
    # Reflect in depth so the cable recesses face one another in the cut file.
    def p(z, y):
        return x + direction * z, top + y - 2

    def xy(z, y):
        return "{:g} {:g}".format(*p(z, y))

    holes = [circle(*p(z, y), 4.2) for z, y in m.sideholes()]
    holes += [slot(*p(z, y), 8, 4.2) for z, y in m.slots()]
    holes += [slot(*p(51, y), 24, 3) for y in (34, 41, 48, 55, 224, 231, 238, 245)]
    sweep = int(direction == -1)
    d = f"M {xy(0, 8.5)} L {xy(6.5, 2)} L {xy(80, 2)}"
    for start, finish in [(139, 165), (248, 260)]:
        d += f" L {xy(80, start)} L {xy(68, start)} A 4 4 0 0 {sweep} {xy(64, start + 4)}"
        d += f" L {xy(64, finish - 4)} A 4 4 0 0 {sweep} {xy(68, finish)} L {xy(80, finish)}"
    d += f" L {xy(80, 308)} L {xy(6.5, 308)} L {xy(0, 301.5)} Z"
    return holes, path(d), affine_transform(m.wall, [direction, 0, 0, 1, x, top - 2])


def cap(x, top):
    pts = [(x + z, top + u - 5) for u, z in m.end.exterior.coords[:-1]]
    d = "M " + " L ".join("{:g} {:g}".format(*q) for q in pts) + " Z"
    return [], path(d), Polygon(pts)


def rear_panel(x, top):
    def p(u, y):
        return u - 2.5 + x, y - 2 + top

    holes = [circle(*p(u, y), 4.2) for u, y in m.rearholes]
    holes += [circle(*p(u, y), 4) for u in (42, 123) for y in (52, 128)]
    holes += [
        slot(*p(82.5, y), 57, 3)
        for y in (21.5, 28.5, 35.5, 155.5, 162.5, 169.5, 176.5, 183.5)
    ]
    return (
        holes,
        rounded(x, top, 160, 306, 9),
        translate(m.back, xoff=x - 2.5, yoff=top - 2),
    )


def strip(x, y, w, h):
    return [], rounded(x, y, w, h), box(x, y, x + w, y + h)


def wall_guide(y):
    guide = box(0, y, 184, y + 30)
    for x in (11.8, 170):
        guide -= box(x, y + 16, x + 2.2, y + 30)
    points = " L ".join(f"{x:g} {v:g}" for x, v in guide.exterior.coords[:-1])
    return [], path(f"M {points} Z"), guide


def save(name, w, h, panels):
    file = dest / name
    doc = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=f"{w}mm",
        height=f"{h}mm",
        viewBox=f"0 0 {w} {h}",
    )
    cuts = [item for interior, _, _ in panels for item in interior] + [
        outer for _, outer, _ in panels
    ]
    for item in cuts:
        props = {
            k: f"{v:g}" if isinstance(v, (float, int)) else v
            for k, v in item.items()
            if k != "tag"
        }
        ET.SubElement(
            doc,
            item["tag"],
            props,
            fill="none",
            stroke="#ff0000",
            **{"stroke-width": "0.1"},
        )
    ET.indent(doc)
    file.write_text(ET.tostring(doc, encoding="unicode") + "\n")
    verify(file, w, h, panels, len(cuts))


def verify(file, w, h, panels, count):
    # Re-read manufactured contours, including every arc, independent of SVG element order.
    paths, _ = svg2paths(str(file))
    assert len(paths) == count
    bounds = np.array([curve.bbox() for curve in paths])
    assert np.allclose(bounds[:, [0, 2]].min(axis=0), [0, 0], atol=1e-6)
    assert np.all(bounds[:, [1, 3]].max(axis=0) <= [w, h])
    polys = []
    for line in paths:
        assert line.isclosed() and line.iscontinuous()
        points = []
        for seg in line:
            for t in np.linspace(
                0, 1, 1 if seg.__class__.__name__ == "Line" else 100, endpoint=False
            ):
                v = seg.point(t)
                points.append((v.real, v.imag))
        poly = Polygon(points)
        assert poly.is_valid
        assert all(poly.boundary.distance(other.boundary) > 1.9 for other in polys)
        polys.append(poly)
    outlines = [
        p for p in polys if not any(q.contains(p) and q is not p for q in polys)
    ]
    assert len(outlines) == len(panels)
    for holes, _, expected in panels:
        outer = min(outlines, key=lambda p: p.centroid.distance(expected.centroid))
        inner = [q for q in polys if q is not outer and outer.contains(q)]
        assert len(inner) == len(holes) == len(expected.interiors)
        shape = Polygon(outer.exterior, [q.exterior for q in inner])
        assert shape.is_valid
        error = shape.boundary.hausdorff_distance(expected.boundary)
        assert error < 0.05, (file, shape.bounds, error)
        outlines.remove(outer)
        print(
            file.name,
            "mm",
            shape.bounds,
            "inner paths",
            len(inner),
            "max deviation from CAD contour mm",
            round(error, 4),
        )


if __name__ == "__main__":
    walls = [side(0, 0, 1), side(164, 0, -1), cap(168, 0), cap(168, 159)]
    save("R2-four-panels.svg", 256, 322, walls)
    save("R2-all-five.svg", 420, 322, walls + [rear_panel(252, 0)])
    save("R2-back.svg", 168, 314, [rear_panel(0, 0)])
    save(
        "R2-card-wall-guides.svg",
        192,
        110,
        [wall_guide(0), wall_guide(34), strip(0, 68, 156, 15), strip(0, 87, 156, 15)],
    )
    save(
        "R2-card-only-jig.svg",
        207,
        314,
        [rear_panel(0, 0), strip(164, 0, 15, 156), strip(183, 0, 15, 156)],
    )
    save(
        "R2-scrap-joint.svg",
        72,
        48,
        [
            strip(0, 0, 30, 40),
            (
                [circle(43.2, 20, 4.2)],
                rounded(34, 0, 30, 40),
                box(34, 0, 64, 40) - m.disk(43.2, 20, 2.1),
            ),
        ],
    )
