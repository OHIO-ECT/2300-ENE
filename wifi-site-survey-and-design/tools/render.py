"""
Draw the floor plans that ship with the lab.

The figures come out of the same geometry the emulator project is built from,
so the picture in the README and the RF model inside ENE can never disagree:

  images/<part>-floorplan.png   the reference map students read - rooms,
                                dimensions, survey points, wired drops,
                                gear locations, material legend

Colors match ENE's own RF-wall palette (styles.css) so a wall looks the same
on paper as it does on the canvas.
"""

import os

from PIL import Image, ImageDraw, ImageFont

# ENE's wall palette, from styles.css
MATERIAL_COLOR = {
    "concrete": (107, 107, 107),
    "brick": (184, 80, 64),
    "glass": (136, 184, 208),
    "wood": (139, 90, 43),
    "drywall": (212, 192, 160),
}
MATERIAL_WIDTH_FT = {
    "concrete": 0.85, "brick": 0.7, "glass": 0.5, "wood": 0.5, "drywall": 0.45,
}
ZONE_FILL = {
    "pink": (255, 214, 224), "blue": (208, 226, 245), "green": (211, 237, 214),
    "yellow": (250, 240, 200), "purple": (226, 214, 245), "orange": (253, 226, 199),
    "teal": (205, 238, 236), "gray": (226, 226, 226),
}
INK = (40, 48, 56)
MUTED = (120, 132, 144)


def _font(size, bold=False):
    for name in (("seguisb.ttf", "segoeuib.ttf", "arialbd.ttf") if bold
                 else ("segoeui.ttf", "arial.ttf")):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


class PlanCanvas:
    """Feet -> image pixels, with a margin band for dimension strings."""

    def __init__(self, x0, y0, x1, y1, ppf=14, margins=(6, 6, 6, 6)):
        """margins = (left, top, right, bottom) in feet."""
        ml, mt, mr, mb = margins
        self.ppf = ppf
        self.margins = margins
        self.x0, self.y0 = x0 - ml, y0 - mt
        w = int((x1 - x0 + ml + mr) * ppf)
        h = int((y1 - y0 + mt + mb) * ppf)
        self.img = Image.new("RGB", (w, h), (255, 255, 255))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def p(self, fx, fy):
        return ((fx - self.x0) * self.ppf, (fy - self.y0) * self.ppf)

    def s(self, feet):
        return feet * self.ppf

    # -- primitives ---------------------------------------------------------
    def room(self, x0, y0, x1, y1, color, label=None, sqft=True):
        """Fill the room and set its name in the top-left corner, the way ENE
        puts a zone label, so centered survey markers never collide with it."""
        fill = ZONE_FILL.get(color, ZONE_FILL["gray"])
        self.d.rectangle([self.p(x0, y0), self.p(x1, y1)], fill=fill)
        if not label:
            return
        f = _font(max(10, int(self.ppf * 0.8)), bold=True)
        fs = _font(max(9, int(self.ppf * 0.66)))
        x, y = self.p(x0 + 0.9, y0 + 0.7)
        self.d.text((x, y), label, font=f, fill=INK)
        if sqft:
            self.d.text((x, y + f.size + 1),
                        "%d′ × %d′" % (round(x1 - x0), round(y1 - y0)),
                        font=fs, fill=MUTED)

    def wall(self, a, b, material):
        col = MATERIAL_COLOR.get(material, (80, 80, 80))
        wid = max(2, int(self.s(MATERIAL_WIDTH_FT.get(material, 0.5))))
        pa, pb = self.p(*a), self.p(*b)
        if material == "glass":
            self._dashed(pa, pb, col, wid, dash=self.s(0.6))
        else:
            self.d.line([pa, pb], fill=col, width=wid)

    def _dashed(self, pa, pb, col, wid, dash):
        import math
        dx, dy = pb[0] - pa[0], pb[1] - pa[1]
        n = math.hypot(dx, dy)
        if n == 0:
            return
        ux, uy = dx / n, dy / n
        t = 0.0
        while t < n:
            t2 = min(n, t + dash)
            self.d.line([(pa[0] + ux * t, pa[1] + uy * t),
                         (pa[0] + ux * t2, pa[1] + uy * t2)], fill=col, width=wid)
            t += dash * 2

    def marker(self, fx, fy, text, fill, r_ft=1.7, text_color=(255, 255, 255)):
        cx, cy = self.p(fx, fy)
        r = self.s(r_ft)
        self.d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill,
                       outline=(255, 255, 255), width=max(1, int(self.ppf * 0.12)))
        f = _font(max(9, int(self.ppf * 0.75)), bold=True)
        w = self.d.textlength(text, font=f)
        self.d.text((cx - w / 2, cy - f.size / 2 - 1), text, font=f, fill=text_color)

    def box_marker(self, fx, fy, text, fill, w_ft=3.4, h_ft=2.4):
        cx, cy = self.p(fx, fy)
        w, h = self.s(w_ft), self.s(h_ft)
        self.d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2],
                                 radius=self.s(0.4), fill=fill,
                                 outline=(255, 255, 255), width=max(1, int(self.ppf * 0.1)))
        f = _font(max(9, int(self.ppf * 0.7)), bold=True)
        tw = self.d.textlength(text, font=f)
        self.d.text((cx - tw / 2, cy - f.size / 2 - 1), text, font=f, fill=(255, 255, 255))

    def label(self, fx, fy, text, size_ft=0.95, color=INK, bold=False, anchor="lt"):
        f = _font(max(9, int(self.s(size_ft))), bold=bold)
        x, y = self.p(fx, fy)
        if anchor[0] == "m":
            x -= self.d.textlength(text, font=f) / 2
        elif anchor[0] == "r":
            x -= self.d.textlength(text, font=f)
        if anchor[1] == "m":
            y -= f.size / 2
        elif anchor[1] == "b":
            y -= f.size
        self.d.text((x, y), text, font=f, fill=color)

    def dim(self, fx0, fy0, fx1, fy1, text, off_ft=0.0):
        """A dimension string with tick ends (horizontal or vertical)."""
        a, b = self.p(fx0, fy0), self.p(fx1, fy1)
        self.d.line([a, b], fill=MUTED, width=max(1, int(self.ppf * 0.08)))
        t = self.s(0.7)
        if abs(fy1 - fy0) < 0.01:
            for pt in (a, b):
                self.d.line([(pt[0], pt[1] - t), (pt[0], pt[1] + t)], fill=MUTED, width=1)
            self.label((fx0 + fx1) / 2.0, fy0 - 1.4, text, 0.95, MUTED, anchor="mt")
        else:
            for pt in (a, b):
                self.d.line([(pt[0] - t, pt[1]), (pt[0] + t, pt[1])], fill=MUTED, width=1)
            self.label(fx0 + 0.6, (fy0 + fy1) / 2.0, text, 0.95, MUTED, anchor="lm")

    def legend(self, fx, fy, entries, title=None, width_ft=17.0, cols=1):
        line_h = 1.9
        per_col = -(-len(entries) // cols)
        n = per_col + (1 if title else 0)
        x, y = self.p(fx, fy)
        w, h = self.s(width_ft * cols), self.s(line_h * n + 1.4)
        self.d.rounded_rectangle([x, y, x + w, y + h], radius=self.s(0.5),
                                 fill=(255, 255, 255, 235), outline=(200, 208, 215))
        top = fy + 1.0
        if title:
            self.label(fx + 0.8, top, title, 1.05, INK, bold=True)
            top += line_h
        for i, (color, text, kind) in enumerate(entries):
            col, row = divmod(i, per_col)
            lx = fx + col * width_ft
            cy = top + row * line_h
            px, py = self.p(lx + 0.8, cy + 0.55)
            if kind == "line":
                self.d.line([(px, py), (px + self.s(2.6), py)], fill=color,
                            width=max(2, int(self.s(0.45))))
            else:
                r = self.s(0.7)
                self.d.ellipse([px, py - r, px + 2 * r, py + r], fill=color)
            self.label(lx + 4.2, cy, text, 0.95, INK)

    def save(self, path, scale=1.0):
        img = self.img
        if scale != 1.0:
            img = img.resize((int(img.width * scale), int(img.height * scale)),
                             Image.LANCZOS)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if path.lower().endswith((".jpg", ".jpeg")):
            img.save(path, quality=88)
        else:
            img.save(path)
        return path
