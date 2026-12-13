#!/usr/bin/env python3
"""One Image: The Cat Is Innocent.

A flat-shape, deterministic PIL drawing. A saintly cat sits primly beside
an overturned, empty fishbowl. The single giveaway clue is the huge orange
fish tail still sticking out of the corner of its mouth.
No text, no external assets, no randomness.
"""

import os

from PIL import Image, ImageDraw

SIZE = 1024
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


def ellipse(draw, box, **kwargs):
    draw.ellipse(box, **kwargs)


def thick_line(draw, points, fill, width):
    """Polyline with round joints/caps, readable at thumbnail size."""
    draw.line(points, fill=fill, width=width, joint="curve")
    r = width // 2
    for x, y in (points[0], points[-1]):
        draw.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def sparkle(draw, cx, cy, r, fill=GOLD):
    draw.polygon(
        [(cx, cy - r), (cx + r // 4, cy - r // 4), (cx + r, cy),
         (cx + r // 4, cy + r // 4), (cx, cy + r),
         (cx - r // 4, cy + r // 4), (cx - r, cy),
         (cx - r // 4, cy - r // 4)],
        fill=fill,
    )


def draw_room(draw):
    draw.rectangle([0, 0, SIZE, 742], fill=WALL)
    draw.rectangle([0, 742, SIZE, SIZE], fill=FLOOR)
    draw.rectangle([0, 742, SIZE, 762], fill=FLOOR_DARK)
    # Plain wall with a baseboard: nothing competes with the gag.
    draw.rectangle([0, 706, SIZE, 742], fill=WALL_SHADE)
    # Rug under the suspect.
    ellipse(draw, [330, 790, 980, 986], fill=RUG)
    ellipse(draw, [386, 820, 924, 956], fill=RUG_INNER)


def draw_bowl_and_puddle(draw):
    # Spilled water first: one broad puddle reaching toward the cat.
    ellipse(draw, [52, 812, 520, 940], fill=WATER)
    ellipse(draw, [110, 838, 452, 916], fill=WATER_LIGHT)
    ellipse(draw, [438, 862, 586, 922], fill=WATER)
    for cx, cy, r in ((150, 876, 13), (300, 896, 10), (408, 870, 8)):
        ellipse(draw, [cx - r, cy - r, cx + r, cy + r], fill=CREAM)

    # Round fishbowl tipped on its side, mouth facing the cat.
    ellipse(draw, [72, 560, 392, 880], fill=GLASS, outline=GLASS_DARK, width=14)
    ellipse(draw, [104, 596, 330, 842], fill=WATER_LIGHT)
    # The opening: a tall ellipse on the right edge of the bowl.
    ellipse(draw, [300, 606, 414, 834], fill=(214, 242, 250),
            outline=GLASS_DARK, width=14)
    ellipse(draw, [330, 644, 392, 796], fill=WATER)
    # Glass shine.
    draw.arc([112, 592, 300, 780], start=105, end=205, fill=CREAM, width=16)
    # A couple of escaped bubbles.
    for cx, cy, r in ((452, 640, 20), (492, 586, 14), (430, 552, 10)):
        ellipse(draw, [cx - r, cy - r, cx + r, cy + r],
                outline=GLASS_DARK, width=6)

    # The former resident, now a neat little skeleton on the floor.
    thick_line(draw, [(150, 946), (300, 946)], BONE, 12)
    draw.polygon([(300, 946), (356, 916), (356, 976)], fill=BONE)
    draw.polygon([(150, 946), (104, 914), (118, 946), (104, 978)], fill=BONE)
    for x in (196, 232, 268):
        draw.arc([x - 18, 912, x + 18, 980], start=270, end=90,
                 fill=BONE, width=9)
    ellipse(draw, [322, 934, 340, 952], fill=FLOOR_DARK)


def draw_cat_tail(draw):
    # Tail curled primly around the base, tip resting by the paws.
    draw.arc([452, 690, 920, 962], start=18, end=168, fill=CAT_DARK, width=64)
    draw.arc([452, 690, 920, 962], start=18, end=168, fill=CAT, width=44)
    for start in (52, 84, 116):
        draw.arc([452, 690, 920, 962], start=start, end=start + 10,
                 fill=CAT_DARK, width=46)


def draw_cat(draw):
    cx = 656
    draw_cat_tail(draw)

    # Sitting body: broad haunches tapering to the chest.
    draw.polygon([(cx - 196, 906), (cx - 150, 560), (cx - 84, 470),
                  (cx + 84, 470), (cx + 150, 560), (cx + 196, 906)],
                 fill=CAT)
    ellipse(draw, [cx - 210, 742, cx + 210, 922], fill=CAT)
    # Cream chest bib, softly rounded so it reads as fur, not a tie.
    ellipse(draw, [cx - 92, 486, cx + 92, 700], fill=CREAM)
    draw.polygon([(cx - 66, 620), (cx + 66, 620), (cx + 44, 826),
                  (cx, 868), (cx - 44, 826)], fill=CREAM)

    # Two straight front legs, paws neatly together: very innocent.
    # A darker outline keeps the legs visible against the body.
    for dx in (-64, 64):
        draw.rounded_rectangle([cx + dx - 42, 640, cx + dx + 42, 900],
                               radius=40, fill=CAT, outline=CAT_DARK, width=8)
        ellipse(draw, [cx + dx - 56, 862, cx + dx + 56, 922], fill=CREAM)
        for toe in (-20, 0, 20):
            thick_line(draw, [(cx + dx + toe, 884), (cx + dx + toe, 906)],
                       CAT_LIGHT, 6)

    # Ears.
    draw.polygon([(cx - 168, 330), (cx - 196, 128), (cx - 52, 232)], fill=CAT)
    draw.polygon([(cx + 168, 330), (cx + 196, 128), (cx + 52, 232)], fill=CAT)
    draw.polygon([(cx - 150, 292), (cx - 166, 180), (cx - 84, 240)], fill=PINK)
    draw.polygon([(cx + 150, 292), (cx + 166, 180), (cx + 84, 240)], fill=PINK)

    # Head.
    ellipse(draw, [cx - 196, 196, cx + 196, 560], fill=CAT)
    # Forehead stripes.
    for dx in (-62, 0, 62):
        thick_line(draw, [(cx + dx, 224), (cx + dx, 282)], CAT_DARK, 18)
    # Cream muzzle.
    ellipse(draw, [cx - 112, 408, cx + 112, 540], fill=CREAM)

    # Saintly closed eyes: calm downward arcs, raised brows.
    draw.arc([cx - 150, 330, cx - 46, 414], start=15, end=165,
             fill=CREAM, width=17)
    draw.arc([cx + 46, 330, cx + 150, 414], start=15, end=165,
             fill=CREAM, width=17)
    draw.arc([cx - 146, 292, cx - 52, 356], start=200, end=335,
             fill=CAT_LIGHT, width=12)
    draw.arc([cx + 52, 292, cx + 146, 356], start=205, end=340,
             fill=CAT_LIGHT, width=12)

    # Blush, nose, and a small smug mouth.
    ellipse(draw, [cx - 178, 420, cx - 112, 466], fill=PINK)
    ellipse(draw, [cx + 112, 420, cx + 178, 466], fill=PINK)
    draw.polygon([(cx - 26, 438), (cx + 26, 438), (cx, 468)], fill=PINK)
    draw.arc([cx - 58, 452, cx - 2, 506], start=15, end=140, fill=INK, width=11)
    draw.arc([cx + 2, 452, cx + 58, 506], start=40, end=165, fill=INK, width=11)

    # Whiskers, all perfectly level. Nothing to see here.
    for dy in (-18, 8, 34):
        thick_line(draw, [(cx - 104, 462 + dy), (cx - 236, 446 + dy)],
                   CREAM, 8)
        thick_line(draw, [(cx + 104, 462 + dy), (cx + 236, 446 + dy)],
                   CREAM, 8)


def draw_fish_tail_clue(draw):
    """THE clue: one huge forked fish tail poking out of the mouth."""
    # Curved, forked tail fin: two sweeping lobes with a deep notch,
    # bright orange against the dark cat and pale wall.
    draw.polygon(
        [(748, 462), (826, 404), (906, 338), (968, 282), (954, 372),
         (928, 446), (910, 486), (928, 526), (954, 600), (968, 690),
         (906, 634), (826, 568), (748, 510)],
        fill=FISH, outline=FISH_DARK, width=10,
    )
    # Fin rays fanning from the mouth toward each lobe.
    for tip in ((938, 332), (916, 428), (916, 544), (938, 640)):
        thick_line(draw, [(792, 486), tip], FISH_DARK, 10)
    for tip in ((896, 386), (888, 486), (896, 586)):
        thick_line(draw, [(806, 486), tip], FISH_LIGHT, 8)
    # Tapered stalk narrowing into the corner of the mouth, with two
    # soft scale arcs instead of hard segment lines.
    draw.polygon([(688, 474), (764, 456), (764, 516), (688, 500)],
                 fill=FISH_LIGHT, outline=FISH_DARK, width=8)
    draw.arc([700, 458, 748, 514], start=300, end=60, fill=FISH_DARK, width=7)
    draw.arc([728, 452, 776, 520], start=300, end=60, fill=FISH_DARK, width=7)


def draw_halo(draw):
    # Polished halo, hovering a little too proudly.
    draw.ellipse([540, 66, 776, 150], outline=GOLD_DARK, width=30)
    draw.ellipse([540, 66, 776, 150], outline=GOLD, width=18)
    sparkle(draw, 512, 96, 30)
    sparkle(draw, 812, 76, 24)
    sparkle(draw, 784, 178, 18)
    sparkle(draw, 528, 196, 16)


def render():
    img = Image.new("RGB", (SIZE, SIZE), WALL)
    draw = ImageDraw.Draw(img)
    draw_room(draw)
    draw_bowl_and_puddle(draw)
    draw_cat(draw)
    draw_fish_tail_clue(draw)
    draw_halo(draw)
    return img


def output_path():
    out_dir = (os.environ.get("MAKEFUN_OUTPUT_DIR") or "").strip()
    if not out_dir:
        out_dir = "/output" if os.path.isdir("/output") else os.getcwd()
    out_dir = os.path.expanduser(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    return os.path.join(out_dir, "entry.png")


def main():
    img = render()
    if img.size != (SIZE, SIZE):
        raise ValueError(f"expected {SIZE}x{SIZE}, got {img.size}")
    path = output_path()
    img.save(path, format="PNG", optimize=True)
    # Gate check: whole PNG, exactly 1024x1024, at most 1 MiB.
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError(f"entry.png is {size} bytes, over the 1 MiB gate")
    with Image.open(path) as check:
        check.verify()
    with Image.open(path) as check:
        if check.format != "PNG" or check.size != (SIZE, SIZE):
            raise ValueError(
                f"bad output: format={check.format} size={check.size}")
    print(path)


if __name__ == "__main__":
    main()
