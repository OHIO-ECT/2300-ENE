"""Render the Part 2 office + shop floor-plan figure used by the README."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import render as R
from plan_shop import ROOMS, WALLS, RFOS, RFJS, SURVEY

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGES = os.path.join(REPO, "images")

X0, Y0, X1, Y1 = 0.0, 0.0, 170.0, 96.0
FIG_MARGINS = (7.0, 14.0, 10.0, 26.0)

INFRA = [
    ("R1", 52, 5, (30, 96, 160)),
    ("SW1", 52, 13, (60, 60, 72)),
    ("SRV-FILE", 61, 9, (56, 128, 72)),
    ("AP-LOBBY", 30, 25, (200, 66, 40)),
    ("AP-OFF1", 32, 66, (200, 66, 40)),
]
ENDPOINTS = [
    ("Tablet-Shop", 96, 54, (128, 72, 176)),
    ("TOOL-CNC2", 92, 74, (176, 56, 56)),
    ("HMI-01", 126, 28, (176, 56, 56)),
    ("Scanner-Dock", 94, 90, (128, 72, 176)),
]


def shell(c):
    for name, x0, y0, x1, y1, color in ROOMS:
        c.room(x0, y0, x1, y1, color, label=name)

    for name, fx, fy, note in RFOS:
        c.d.rectangle([c.p(fx - 2.4, fy - 2.4), c.p(fx + 2.4, fy + 2.4)],
                      fill=(158, 158, 166), outline=(88, 88, 94), width=2)
        for i in (-1, 0, 1):
            c.d.line([c.p(fx - 2.4, fy + i * 1.3), c.p(fx + 2.4, fy + i * 1.3)],
                     fill=(112, 112, 120), width=1)
        c.label(fx, fy + 2.9, note, 0.78, R.MUTED, anchor="mt")

    for name, fx, fy, note, power in RFJS:
        rng = 21.3 * (power / 3.0)          # ENE: 266 px at power 3, 12.5 px/ft
        c.d.ellipse([c.p(fx - rng, fy - rng), c.p(fx + rng, fy + rng)],
                    fill=(196, 60, 160, 42), outline=(168, 40, 136))
        c.d.rectangle([c.p(fx - 2.4, fy - 2.4), c.p(fx + 2.4, fy + 2.4)],
                      fill=(168, 40, 136), outline=(110, 20, 90), width=2)
        c.label(fx, fy + 2.9, note, 0.78, (150, 30, 120), anchor="mt")

    for material, pts in WALLS:
        for i in range(len(pts) - 1):
            c.wall(pts[i], pts[i + 1], material)

    c.dim(X0, Y0 - 4.0, X1, Y0 - 4.0, "170′-0″ overall")
    c.dim(X1 + 4.0, Y0, X1 + 4.0, Y1, "96′-0″ deep")
    c.dim(X0, Y1 + 4.0, 66.0, Y1 + 4.0, "66′-0″ office wing")

    for name, fx, fy, color in INFRA + ENDPOINTS:
        c.box_marker(fx, fy, name, color, w_ft=len(name) * 1.2 + 2.0, h_ft=3.4)
    for name, fx, fy, room in SURVEY:
        c.marker(fx, fy, name, (26, 110, 190), r_ft=2.1)


def figure():
    c = R.PlanCanvas(X0, Y0, X1, Y1, ppf=11, margins=FIG_MARGINS)
    shell(c)
    c.label(X0 - 6.0, Y0 - 12.8,
            "Part 2 — office + manufacturing building, 170′ × 96′", 2.0, R.INK, bold=True)
    c.label(X0 - 6.0, Y0 - 9.4,
            "Office wing on the left, shop floor on the right, separated by a "
            "tilt-up concrete demising wall.  One fine ENE grid square = 2 ft.",
            1.15, R.MUTED)
    c.legend(X0 - 6.0, Y1 + 8.0, [
        (R.MATERIAL_COLOR["concrete"], "Concrete / block / racking — 12 dB", "line"),
        (R.MATERIAL_COLOR["brick"], "Steel overhead door — 8 dB", "line"),
        (R.MATERIAL_COLOR["wood"], "Interior door — 4 dB", "line"),
        (R.MATERIAL_COLOR["drywall"], "Drywall partition — 3 dB", "line"),
        (R.MATERIAL_COLOR["glass"], "Window / glass — 2 dB", "line"),
        ((158, 158, 166), "RF obstruction (machine tool)", "dot"),
        ((168, 40, 136), "RF jammer — broadband noise source", "dot"),
        ((26, 110, 190), "S# — signal survey point", "dot"),
        ((200, 66, 40), "Existing access point", "dot"),
        ((128, 72, 176), "Shop endpoint waiting for a network", "dot"),
    ], title="RF materials and map markers", width_ft=62.0, cols=2)
    return c.save(os.path.join(IMAGES, "wifi-part2-floorplan.png"))


if __name__ == "__main__":
    print(figure())
