#!/usr/bin/env python3
"""One Image: The Cat Is Innocent.

A flat-shape, deterministic drawing rendered with ONLY the Python
standard library (no PIL / no third-party imports): a small scanline
raster canvas at 2x supersampling, box-downsampled to 1024x1024 and
encoded as PNG via zlib + struct.

A saintly cat sits primly beside an overturned, empty fishbowl. The
single giveaway clue is the huge orange fish tail still sticking out
of the corner of its mouth. No text, no external assets, no randomness.
"""

import math
import os
import struct
import sys
import zlib

SIZE = 1024
SS = 2  # supersampling factor for anti-aliasing
MAX_BYTES = 1024 * 1024

# Palette: warm room, dark cat, one loud orange clue.
WALL = (252, 238, 199)
WALL_SHADE = (245, 222, 168)
FLOOR = (86, 128, 132)
FLOOR_DARK = (70, 108, 112)
RUG = (214, 96, 84)
RUG_INNER = (232, 126, 105)
CAT = (62, 64, 78)
CAT_DARK = (43, 45, 58)
CAT_LIGHT = (92, 95, 112)
CREAM = (255, 248, 232)
PINK = (244, 143, 160)
GOLD = (255, 193, 37)
GOLD_DARK = (232, 155, 20)
GLASS = (168, 220, 235)
GLASS_DARK = (92, 168, 196)
WATER = (86, 180, 225)
WATER_LIGHT = (150, 216, 245)
FISH = (255, 122, 26)
FISH_DARK = (214, 78, 12)
FISH_LIGHT = (255, 176, 92)
BONE = (250, 248, 238)
INK = (35, 36, 48)


class Canvas:
    """RGB bytearray canvas; all public coords are in output pixels."""

    def __init__(self, size, ss, bg):
        self.ss = ss
        self.w = size * ss
        self.h = size * ss
        self.px = bytearray(bytes(bg) * (self.w * self.h))

    # -- low level -----------------------------------------------------
    def _span(self, y, x0, x1, color):
        """Fill inclusive span [x0, x1] on internal row y."""
        if y < 0 or y >= self.h:
            return
        if x0 < 0:
            x0 = 0
        if x1 >= self.w:
            x1 = self.w - 1
        if x1 < x0:
            return
        start = (y * self.w + x0) * 3
        self.px[start:start + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)

    def _s(self, v):
        return v * self.ss

    # -- primitives (output coordinates) -------------------------------
    def rect(self, box, fill):
        x0, y0, x1, y1 = (self._s(v) for v in box)
        for y in range(y0, y1 + 1):
            self._span(y, x0, x1, fill)

    def ellipse(self, box, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = (float(self._s(v)) for v in box)
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        rx, ry = (x1 - x0) / 2.0, (y1 - y0) / 2.0
        if rx <= 0 or ry <= 0:
            return
        if fill is not None:
            self._ellipse_fill(cx, cy, rx, ry, fill)
        if outline is not None:
            w = self._s(width)
            irx, iry = max(rx - w, 0.0), max(ry - w, 0.0)
            for y in range(int(math.floor(cy - ry)), int(math.ceil(cy + ry)) + 1):
                t = (y - cy) / ry
                if abs(t) > 1.0:
                    continue
                dx = rx * math.sqrt(1.0 - t * t)
                ox0, ox1 = int(round(cx - dx)), int(round(cx + dx))
                if iry > 0 and abs(y - cy) < iry:
                    it = (y - cy) / iry
                    idx = irx * math.sqrt(max(0.0, 1.0 - it * it))
                    ix0, ix1 = int(round(cx - idx)), int(round(cx + idx))
                    self._span(y, ox0, ix0 - 1, outline)
                    self._span(y, ix1 + 1, ox1, outline)
                else:
                    self._span(y, ox0, ox1, outline)

    def _ellipse_fill(self, cx, cy, rx, ry, fill):
        for y in range(int(math.floor(cy - ry)), int(math.ceil(cy + ry)) + 1):
            t = (y - cy) / ry
            if abs(t) > 1.0:
                continue
            dx = rx * math.sqrt(1.0 - t * t)
            self._span(y, int(round(cx - dx)), int(round(cx + dx)), fill)

    def circle(self, cx, cy, r, fill):
        cxi, cyi, ri = self._s(cx), self._s(cy), float(self._s(r))
        self._ellipse_fill(float(cxi), float(cyi), ri, ri, fill)

    def polygon(self, points, fill=None, outline=None, width=1):
        pts = [(float(self._s(x)), float(self._s(y))) for x, y in points]
        if fill is not None:
            ys = [p[1] for p in pts]
            n = len(pts)
            for y in range(int(math.floor(min(ys))),
                           int(math.ceil(max(ys))) + 1):
                nodes = []
                for i in range(n):
                    x1, y1 = pts[i]
                    x2, y2 = pts[(i + 1) % n]
                    if (y1 <= y < y2) or (y2 <= y < y1):
                        nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
                nodes.sort()
                for i in range(0, len(nodes) - 1, 2):
                    self._span(y, int(round(nodes[i])),
                               int(round(nodes[i + 1])), fill)
        if outline is not None:
            ring = list(points) + [points[0]]
            self.thick_line(ring, outline, width)

    def thick_line(self, points, fill, width):
        """Polyline with round joints/caps (capsule per segment)."""
        r = width / 2.0
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            dx, dy = x2 - x1, y2 - y1
            length = math.hypot(dx, dy)
            if length == 0:
                self.circle(x1, y1, r, fill)
                continue
            nx, ny = -dy / length * r, dx / length * r
            self.polygon([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
                          (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], fill=fill)
            self.circle(x1, y1, r, fill)
            self.circle(x2, y2, r, fill)

    def arc(self, box, start, end, fill, width):
        """Thick elliptical arc; angles in degrees, clockwise from east
        (PIL convention), stamped with round brushes along the path."""
        x0, y0, x1, y1 = box
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        rx, ry = (x1 - x0) / 2.0, (y1 - y0) / 2.0
        sweep = (end - start) % 360
        if sweep == 0:
            sweep = 360
        # Stamp densely (<=5 output px apart) so wide arcs stay smooth
        # instead of scalloping, and short stripe arcs read as bands.
        approx_len = math.radians(sweep) * max(rx, ry)
        steps = max(8, int(approx_len / max(1.0, min(width / 4.0, 5.0))))
        for i in range(steps + 1):
            a = math.radians(start + sweep * i / steps)
            self.circle(cx + rx * math.cos(a), cy + ry * math.sin(a),
                        width / 2.0, fill)

    def rounded_rect(self, box, radius, fill, outline=None, width=1):
        x0, y0, x1, y1 = box
        r = radius
        self.rect([x0 + r, y0, x1 - r, y1], fill)
        self.rect([x0, y0 + r, x1, y1 - r], fill)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, fill)
        if outline is not None:
            inset = width / 2.0
            self.thick_line([(x0 + r, y0 + inset), (x1 - r, y0 + inset)],
                            outline, width)
            self.thick_line([(x0 + r, y1 - inset), (x1 - r, y1 - inset)],
                            outline, width)
            self.thick_line([(x0 + inset, y0 + r), (x0 + inset, y1 - r)],
                            outline, width)
            self.thick_line([(x1 - inset, y0 + r), (x1 - inset, y1 - r)],
                            outline, width)
            for cx, cy, a0 in ((x1 - r, y0 + r, 270), (x1 - r, y1 - r, 0),
                               (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
                self.arc([cx - r + inset, cy - r + inset,
                          cx + r - inset, cy + r - inset],
                         a0, a0 + 90, outline, width)

    def downsample(self):
        """Box-downsample SSxSS blocks to SIZE x SIZE RGB bytes."""
        ss, w, px = self.ss, self.w, self.px
        out = bytearray(SIZE * SIZE * 3)
        area = ss * ss
        half = area // 2
        for oy in range(SIZE):
            rows = [(oy * ss + k) * w * 3 for k in range(ss)]
            obase = oy * SIZE * 3
            for ox in range(SIZE):
                sx = ox * ss * 3
                r = g = b = 0
                for rb in rows:
                    i = rb + sx
                    for k in range(ss):
                        j = i + k * 3
                        r += px[j]
                        g += px[j + 1]
                        b += px[j + 2]
                o = obase + ox * 3
                out[o] = (r + half) // area
                out[o + 1] = (g + half) // area
                out[o + 2] = (b + half) // area
        return bytes(out)


def sparkle(c, cx, cy, r, fill=GOLD):
    c.polygon(
        [(cx, cy - r), (cx + r // 4, cy - r // 4), (cx + r, cy),
         (cx + r // 4, cy + r // 4), (cx, cy + r),
         (cx - r // 4, cy + r // 4), (cx - r, cy),
         (cx - r // 4, cy - r // 4)],
        fill=fill,
    )


def draw_room(c):
    c.rect([0, 0, SIZE, 742], WALL)
    c.rect([0, 742, SIZE, SIZE], FLOOR)
    c.rect([0, 742, SIZE, 762], FLOOR_DARK)
    # Plain wall with a baseboard: nothing competes with the gag.
    c.rect([0, 706, SIZE, 742], WALL_SHADE)
    # Rug under the suspect.
    c.ellipse([330, 790, 980, 986], fill=RUG)
    c.ellipse([386, 820, 924, 956], fill=RUG_INNER)


def draw_bowl_and_puddle(c):
    # Spilled water first: one broad puddle reaching toward the cat.
    c.ellipse([52, 812, 520, 940], fill=WATER)
    c.ellipse([110, 838, 452, 916], fill=WATER_LIGHT)
    c.ellipse([438, 862, 586, 922], fill=WATER)
    for cx, cy, r in ((150, 876, 13), (300, 896, 10), (408, 870, 8)):
        c.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CREAM)

    # Round fishbowl tipped on its side, mouth facing the cat.
    c.ellipse([72, 560, 392, 880], fill=GLASS, outline=GLASS_DARK, width=14)
    c.ellipse([104, 596, 330, 842], fill=WATER_LIGHT)
    # The opening: a tall ellipse on the right edge of the bowl.
    c.ellipse([300, 606, 414, 834], fill=(214, 242, 250),
              outline=GLASS_DARK, width=14)
    c.ellipse([330, 644, 392, 796], fill=WATER)
    # Glass shine.
    c.arc([112, 592, 300, 780], 105, 205, CREAM, 16)
    # A couple of escaped bubbles.
    for cx, cy, r in ((452, 640, 20), (492, 586, 14), (430, 552, 10)):
        c.ellipse([cx - r, cy - r, cx + r, cy + r],
                  outline=GLASS_DARK, width=6)

    # The former resident, now a neat little skeleton on the floor.
    c.thick_line([(150, 946), (300, 946)], BONE, 12)
    c.polygon([(300, 946), (356, 916), (356, 976)], fill=BONE)
    c.polygon([(150, 946), (104, 914), (118, 946), (104, 978)], fill=BONE)
    for x in (196, 232, 268):
        c.arc([x - 18, 912, x + 18, 980], 270, 90, BONE, 9)
    c.ellipse([322, 934, 340, 952], fill=FLOOR_DARK)


def draw_cat_tail(c):
    # Tail curled primly around the base, tip resting by the paws.
    c.arc([452, 690, 920, 962], 18, 168, CAT_DARK, 64)
    c.arc([452, 690, 920, 962], 18, 168, CAT, 44)
    # Stripes as short radial bands across the tail (round-capped arc
    # stamps would read as blobs at this thickness).
    for deg in (56, 88, 120):
        a = math.radians(deg)
        inner = (686 + 214 * math.cos(a), 826 + 116 * math.sin(a))
        outer = (686 + 254 * math.cos(a), 826 + 156 * math.sin(a))
        c.thick_line([inner, outer], CAT_DARK, 16)


def draw_cat(c):
    cx = 656
    draw_cat_tail(c)

    # Sitting body: broad haunches tapering to the chest.
    c.polygon([(cx - 196, 906), (cx - 150, 560), (cx - 84, 470),
               (cx + 84, 470), (cx + 150, 560), (cx + 196, 906)],
              fill=CAT)
    c.ellipse([cx - 210, 742, cx + 210, 922], fill=CAT)
    # Cream chest bib, softly rounded so it reads as fur, not a tie.
    c.ellipse([cx - 92, 486, cx + 92, 700], fill=CREAM)
    c.polygon([(cx - 66, 620), (cx + 66, 620), (cx + 44, 826),
               (cx, 868), (cx - 44, 826)], fill=CREAM)

    # Two straight front legs, paws neatly together: very innocent.
    # A darker outline keeps the legs visible against the body.
    for dx in (-64, 64):
        c.rounded_rect([cx + dx - 42, 640, cx + dx + 42, 900],
                       40, CAT, outline=CAT_DARK, width=8)
        c.ellipse([cx + dx - 56, 862, cx + dx + 56, 922], fill=CREAM)
        for toe in (-20, 0, 20):
            c.thick_line([(cx + dx + toe, 884), (cx + dx + toe, 906)],
                         CAT_LIGHT, 6)

    # Ears.
    c.polygon([(cx - 168, 330), (cx - 196, 128), (cx - 52, 232)], fill=CAT)
    c.polygon([(cx + 168, 330), (cx + 196, 128), (cx + 52, 232)], fill=CAT)
    c.polygon([(cx - 150, 292), (cx - 166, 180), (cx - 84, 240)], fill=PINK)
    c.polygon([(cx + 150, 292), (cx + 166, 180), (cx + 84, 240)], fill=PINK)

    # Head.
    c.ellipse([cx - 196, 196, cx + 196, 560], fill=CAT)
    # Forehead stripes.
    for dx in (-62, 0, 62):
        c.thick_line([(cx + dx, 224), (cx + dx, 282)], CAT_DARK, 18)
    # Cream muzzle.
    c.ellipse([cx - 112, 408, cx + 112, 540], fill=CREAM)

    # Saintly closed eyes: calm downward arcs, raised brows.
    c.arc([cx - 150, 330, cx - 46, 414], 15, 165, CREAM, 17)
    c.arc([cx + 46, 330, cx + 150, 414], 15, 165, CREAM, 17)
    c.arc([cx - 146, 292, cx - 52, 356], 200, 335, CAT_LIGHT, 12)
    c.arc([cx + 52, 292, cx + 146, 356], 205, 340, CAT_LIGHT, 12)

    # Blush, nose, and a small smug mouth.
    c.ellipse([cx - 178, 420, cx - 112, 466], fill=PINK)
    c.ellipse([cx + 112, 420, cx + 178, 466], fill=PINK)
    c.polygon([(cx - 26, 438), (cx + 26, 438), (cx, 468)], fill=PINK)
    c.arc([cx - 58, 452, cx - 2, 506], 15, 140, INK, 11)
    c.arc([cx + 2, 452, cx + 58, 506], 40, 165, INK, 11)

    # Whiskers, all perfectly level. Nothing to see here.
    for dy in (-18, 8, 34):
        c.thick_line([(cx - 104, 462 + dy), (cx - 236, 446 + dy)], CREAM, 8)
        c.thick_line([(cx + 104, 462 + dy), (cx + 236, 446 + dy)], CREAM, 8)


def draw_fish_tail_clue(c):
    """THE clue: one huge forked fish tail poking out of the mouth."""
    # Curved, forked tail fin: two sweeping lobes with a deep notch,
    # bright orange against the dark cat and pale wall.
    c.polygon(
        [(748, 462), (826, 404), (906, 338), (968, 282), (954, 372),
         (928, 446), (910, 486), (928, 526), (954, 600), (968, 690),
         (906, 634), (826, 568), (748, 510)],
        fill=FISH, outline=FISH_DARK, width=10,
    )
    # Fin rays fanning from the mouth toward each lobe.
    for tip in ((938, 332), (916, 428), (916, 544), (938, 640)):
        c.thick_line([(792, 486), tip], FISH_DARK, 10)
    for tip in ((896, 386), (888, 486), (896, 586)):
        c.thick_line([(806, 486), tip], FISH_LIGHT, 8)
    # Tapered stalk narrowing into the corner of the mouth, with two
    # soft scale arcs instead of hard segment lines.
    c.polygon([(688, 474), (764, 456), (764, 516), (688, 500)],
              fill=FISH_LIGHT, outline=FISH_DARK, width=8)
    c.arc([700, 458, 748, 514], 300, 60, FISH_DARK, 7)
    c.arc([728, 452, 776, 520], 300, 60, FISH_DARK, 7)


def draw_halo(c):
    # Polished halo, hovering a little too proudly.
    c.ellipse([540, 66, 776, 150], outline=GOLD_DARK, width=30)
    c.ellipse([540, 66, 776, 150], outline=GOLD, width=18)
    sparkle(c, 512, 96, 30)
    sparkle(c, 812, 76, 24)
    sparkle(c, 784, 178, 18)
    sparkle(c, 528, 196, 16)


def render():
    c = Canvas(SIZE, SS, WALL)
    draw_room(c)
    draw_bowl_and_puddle(c)
    draw_cat(c)
    draw_fish_tail_clue(c)
    draw_halo(c)
    return c.downsample()


def encode_png(rgb):
    """Encode SIZE x SIZE RGB bytes as a PNG (filter 0 rows)."""
    stride = SIZE * 3
    raw = bytearray()
    for y in range(SIZE):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def output_path():
    out_dir = (os.environ.get("MAKEFUN_OUTPUT_DIR") or "").strip()
    if not out_dir:
        out_dir = "/output" if os.path.isdir("/output") else os.getcwd()
    out_dir = os.path.expanduser(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    return os.path.join(out_dir, "entry.png")


def verify_png(data):
    """Gate check without PIL: signature, chunk CRCs, IHDR geometry,
    and a full IDAT inflate of exactly SIZE filtered RGB rows."""
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("bad PNG signature")
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over the 1 MiB gate")
    pos, idat, seen = 8, bytearray(), []
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        tag = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        (crc,) = struct.unpack(">I", data[pos + 8 + length:pos + 12 + length])
        if len(body) != length or zlib.crc32(tag + body) & 0xFFFFFFFF != crc:
            raise ValueError(f"corrupt PNG chunk {tag!r}")
        seen.append(tag)
        if tag == b"IHDR":
            w, h, depth, color = struct.unpack(">IIBB", body[:10])
            if (w, h, depth, color) != (SIZE, SIZE, 8, 2):
                raise ValueError(f"bad IHDR: {w}x{h} depth={depth} type={color}")
        elif tag == b"IDAT":
            idat += body
        pos += 12 + length
    if seen[:1] != [b"IHDR"] or seen[-1:] != [b"IEND"] or b"IDAT" not in seen:
        raise ValueError(f"bad PNG chunk order: {seen}")
    raw = zlib.decompress(bytes(idat))
    if len(raw) != SIZE * (1 + SIZE * 3):
        raise ValueError(f"bad inflated size: {len(raw)}")


def main():
    png = encode_png(render())
    verify_png(png)
    path = output_path()
    with open(path, "wb") as fh:
        fh.write(png)
    os.chmod(path, 0o644)
    with open(path, "rb") as fh:
        verify_png(fh.read())
    print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
