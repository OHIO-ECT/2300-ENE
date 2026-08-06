"""Render the Part 1 home floor-plan figure used by the README."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import render as R
from plan_home import ROOMS, WALLS, RFOS, SURVEY, DROPS

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGES = os.path.join(REPO, "images")

X0, Y0, X1, Y1 = 0.0, 0.0, 76.0, 40.0
FIG_MARGINS = (6.0, 12.0, 12.0, 22.0)      # left, top, right, bottom

GEAR = [
    ("HomeGW", 5.0, 12.0, (30, 96, 160)),
    ("SW1", 5.0, 22.0, (60, 60, 72)),
    ("GW-AP", 19.5, 16.5, (200, 66, 40)),
    ("PC-Office", 55.0, 7.5, (56, 128, 72)),
]


def shell(c):
    for name, x0, y0, x1, y1, color in ROOMS:
        c.room(x0, y0, x1, y1, color, label=name)

    for name, fx, fy, note in RFOS:
        c.d.rectangle([c.p(fx - 2.1, fy - 2.1), c.p(fx + 2.1, fy + 2.1)],
                      fill=(158, 158, 166), outline=(88, 88, 94), width=2)
        for i in (-1, 0, 1):
            c.d.line([c.p(fx - 2.1, fy + i * 1.2), c.p(fx + 2.1, fy + i * 1.2)],
                     fill=(112, 112, 120), width=1)
        c.label(fx, fy + 2.5, note, 0.75, R.MUTED, anchor="mt")

    for material, pts in WALLS:
        for i in range(len(pts) - 1):
            c.wall(pts[i], pts[i + 1], material)

    c.dim(X0, Y0 - 3.4, X1, Y0 - 3.4, "76′-0″ overall")
    c.dim(X1 + 4.0, Y0, X1 + 4.0, Y1, "40′-0″ deep")
    c.dim(X0, Y1 + 3.4, 24.0, Y1 + 3.4, "24′-0″ garage")

    for name, fx, fy, color in GEAR:
        c.box_marker(fx, fy, name, color, w_ft=len(name) * 0.95 + 1.2, h_ft=2.8)
    for name, fx, fy, room in SURVEY:
        c.marker(fx, fy, name, (26, 110, 190))
    for name, fx, fy, room in DROPS:
        c.marker(fx, fy, name, (196, 132, 20), r_ft=1.5)


def figure():
    c = R.PlanCanvas(X0, Y0, X1, Y1, ppf=16, margins=FIG_MARGINS)
    shell(c)
    c.label(X0 - 5.2, Y0 - 11.0, "Part 1 — single-story home, 76′ × 40′",
            1.7, R.INK, bold=True)
    c.label(X0 - 5.2, Y0 - 8.2,
            "Front of the house is at the top.  One fine ENE grid square = 2 ft.",
            1.05, R.MUTED)
    c.legend(X0 - 5.0, Y1 + 6.0, [
        (R.MATERIAL_COLOR["concrete"], "Concrete / cinder block — 12 dB", "line"),
        (R.MATERIAL_COLOR["brick"], "Brick veneer, steel door — 8 dB", "line"),
        (R.MATERIAL_COLOR["wood"], "Interior door — 4 dB", "line"),
        (R.MATERIAL_COLOR["drywall"], "Drywall partition — 3 dB", "line"),
        (R.MATERIAL_COLOR["glass"], "Window / glass — 2 dB", "line"),
        ((158, 158, 166), "RF obstruction (household metal)", "dot"),
        ((26, 110, 190), "P# — signal survey point", "dot"),
        ((196, 132, 20), "D# — spare wired data drop", "dot"),
        ((200, 66, 40), "GW-AP — ISP gateway radio (fixed)", "dot"),
    ], title="RF materials and map markers", width_ft=29.0, cols=3)
    return c.save(os.path.join(IMAGES, "wifi-part1-floorplan.png"))


if __name__ == "__main__":
    print(figure())
