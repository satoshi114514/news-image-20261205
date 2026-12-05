#!/usr/bin/env python3
"""Draw the 5 December 2026 world-news picture in a blocky, Minecraft-like style.

Layout (1024 x 1024):
  - a full-bleed blocky seascape of the Strait of Hormuz in the middle,
  - four corner panels for the other four stories,
  - a wooden sign at the bottom for the main story, with hearts and a hotbar.
All text is English. The picture is drawn with plain rectangles, so it stays
crisp and chunky at any size.
"""

import random
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REGULAR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(size, bold=True):
    return ImageFont.truetype(BOLD if bold else REGULAR, size)


def shadow_text(draw, xy, text, size, fill, shade=(20, 20, 20)):
    """White Minecraft-style lettering with a dark offset shadow."""
    x, y = xy
    f = font(size)
    draw.text((x + 3, y + 3), text, font=f, fill=shade)
    draw.text((x, y), text, font=f, fill=fill)


def wrap(draw, text, size, max_width):
    """Split a headline into lines that fit max_width pixels."""
    f = font(size)
    words, lines, current = text.split(), [], ""
    for word in words:
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=f) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def block(draw, x, y, w, h, color):
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=color)


def noisy_bands(draw, rng, x0, y0, x1, y1, shades, cell=64):
    """Fill a region with chunky bands of slightly varied colour."""
    for y in range(y0, y1, cell):
        for x in range(x0, x1, cell):
            c = rng.choice(shades)
            block(draw, x, y, min(cell, x1 - x), min(cell, y1 - y), c)


def cloud(draw, x, y, scale=1):
    """A flat-topped blocky cloud made of white rectangles."""
    white, pale = (245, 245, 245), (225, 232, 238)
    block(draw, x, y + 18 * scale, 150 * scale, 30 * scale, white)
    block(draw, x + 30 * scale, y, 90 * scale, 24 * scale, white)
    block(draw, x + 120 * scale, y + 10 * scale, 60 * scale, 20 * scale, pale)
    block(draw, x + 10 * scale, y + 44 * scale, 130 * scale, 8 * scale, pale)


def drone(draw, cx, cy):
    """A small quad-rotor drone: dark body, four rotor bars, blinking light."""
    block(draw, cx - 14, cy - 8, 28, 16, (40, 40, 44))
    block(draw, cx - 26, cy - 14, 52, 5, (90, 90, 96))
    block(draw, cx - 26, cy + 10, 52, 5, (90, 90, 96))
    block(draw, cx - 3, cy - 3, 6, 6, (255, 60, 60))
    block(draw, cx - 30, cy - 16, 10, 3, (180, 180, 180))
    block(draw, cx + 20, cy - 16, 10, 3, (180, 180, 180))


def burst(draw, cx, cy, rng):
    """A square explosion: yellow core, orange middle, red edge, grey smoke."""
    for dx, dy, size, color in [
        (-46, -40, 34, (120, 120, 120)), (30, -52, 30, (140, 140, 140)),
        (-58, -10, 46, (220, 60, 20)), (28, -28, 52, (245, 110, 20)),
        (-30, 6, 58, (255, 170, 30)), (-8, -34, 44, (255, 215, 60)),
        (6, 18, 30, (255, 235, 120)), (-40, -48, 22, (255, 120, 40)),
    ]:
        block(draw, cx + dx, cy + dy, size, size, color)
    for _ in range(6):
        block(draw, cx + rng.randint(-70, 60), cy + rng.randint(-70, 50),
              rng.randint(8, 16), rng.randint(8, 16), (255, 200, 60))


def cargo_ship(draw, x, y, scale, hull, containers):
    """A blocky container ship: hull, stacked coloured boxes, bridge, funnel."""
    s = scale
    block(draw, x, y, 230 * s, 34 * s, hull)
    block(draw, x + 8 * s, y + 34 * s, 214 * s, 12 * s, (30, 30, 34))
    for i, color in enumerate(containers):
        cx = x + (12 + i * 44) * s
        block(draw, cx, y - 44 * s, 40 * s, 40 * s, color)
        block(draw, cx + 4 * s, y - 40 * s, 32 * s, 4 * s, (255, 255, 255, 90))
    block(draw, x + 186 * s, y - 78 * s, 34 * s, 74 * s, (235, 235, 230))
    block(draw, x + 192 * s, y - 70 * s, 22 * s, 10 * s, (70, 130, 200))
    block(draw, x + 192 * s, y - 52 * s, 22 * s, 10 * s, (70, 130, 200))
    block(draw, x + 30 * s, y - 66 * s, 18 * s, 62 * s, (200, 60, 40))


def cliff(draw, side, rng):
    """Stepped rocky headland on the left or right edge of the strait."""
    tones = [(122, 102, 78), (139, 118, 90), (105, 88, 66), (150, 128, 98)]
    if side == "left":
        steps = [(0, 560, 150, 320), (0, 480, 110, 400), (0, 400, 70, 480)]
    else:
        steps = [(884, 560, 140, 320), (924, 480, 100, 400), (964, 400, 60, 480)]
    for x, y, w, h in steps:
        block(draw, x, y, w, h, rng.choice(tones))
    for _ in range(14):
        x = rng.randint(0, 130) if side == "left" else rng.randint(890, 1010)
        y = rng.randint(420, 820)
        block(draw, x, y, rng.randint(14, 30), rng.randint(10, 22),
              rng.choice(tones))


def corner_panel(draw, x, y, w, h, accent, headline, sub):
    """A dark Minecraft-style panel with a coloured top bar and wrapped text."""
    block(draw, x, y, w, h, (12, 12, 14))
    block(draw, x + 3, y + 3, w - 6, h - 6, (38, 38, 44))
    block(draw, x + 3, y + 3, w - 6, 8, accent)
    lines = wrap(draw, headline, 25, w - 28)
    ty = y + 20
    for line in lines[:2]:
        shadow_text(draw, (x + 14, ty), line, 25, (255, 255, 255))
        ty += 31
    sub_lines = wrap(draw, sub, 17, w - 28)
    ty += 6
    for line in sub_lines[:2]:
        shadow_text(draw, (x + 14, ty), line, 17, (200, 205, 210),
                    shade=(10, 10, 10))
        ty += 21


def heart(draw, x, y, size, color):
    """A pixel heart built from squares on a small grid."""
    grid = [
        ".XX.XX.",
        "XXXXXXX",
        "XXXXXXX",
        ".XXXXX.",
        "..XXX..",
        "...X...",
    ]
    unit = max(2, size // 7)
    for row, line in enumerate(grid):
        for col, ch in enumerate(line):
            if ch == "X":
                block(draw, x + col * unit, y + row * unit, unit, unit, color)


def hotbar(draw, x, y):
    """Nine inventory slots holding tiny blocky items."""
    items = [
        (200, 60, 40), (70, 130, 200), (245, 170, 30), (90, 160, 90),
        (235, 235, 230), (150, 90, 200), (120, 120, 120), (255, 90, 90),
        (60, 200, 160),
    ]
    for i, color in enumerate(items):
        sx = x + i * 40
        block(draw, sx, y, 38, 38, (60, 60, 64))
        block(draw, sx + 2, y + 2, 34, 34, (28, 28, 30))
        block(draw, sx + 10, y + 10, 18, 18, color)
        block(draw, sx + 13, y + 13, 12, 5, (255, 255, 255))
    block(draw, x, y - 3, 38, 3, (255, 255, 255))


def main():
    rng = random.Random(20261205)
    img = Image.new("RGB", (W, H), (135, 190, 230))
    d = ImageDraw.Draw(img)

    # --- sky and sea, painted in chunky bands ---
    noisy_bands(d, rng, 0, 0, W, 640,
                [(126, 184, 228), (135, 192, 232), (118, 178, 224), (142, 198, 236)])
    noisy_bands(d, rng, 0, 640, W, 880,
                [(38, 110, 180), (44, 122, 192), (32, 100, 170), (52, 132, 200)])
    block(d, 0, 636, W, 8, (210, 225, 235))

    # --- clouds, sun, cliffs ---
    cloud(d, 330, 150, 1)
    cloud(d, 60, 330, 1)
    cloud(d, 760, 420, 1)
    block(d, 560, 140, 56, 56, (255, 214, 64))
    block(d, 552, 132, 72, 8, (255, 226, 110))
    block(d, 552, 188, 72, 8, (255, 226, 110))
    block(d, 552, 148, 8, 40, (255, 226, 110))
    block(d, 608, 148, 8, 40, (255, 226, 110))
    cliff(d, "left", rng)
    cliff(d, "right", rng)

    # --- the strait: two cargo ships, drones, one explosion ---
    cargo_ship(d, 350, 700, 1, (52, 58, 66),
               [(200, 60, 40), (70, 130, 200), (245, 170, 30), (90, 160, 90)])
    cargo_ship(d, 600, 660, 1, (70, 70, 78),
               [(150, 90, 200), (245, 170, 30), (60, 200, 160)])
    burst(d, 585, 655, rng)
    drone(d, 300, 300)
    drone(d, 650, 300)
    drone(d, 470, 180)
    # white wave caps on the water
    for _ in range(26):
        block(d, rng.randint(180, 850), rng.randint(660, 860),
              rng.randint(18, 42), 6, (190, 220, 240))

    # --- title plaque naming the day ---
    block(d, 330, 24, 364, 76, (12, 12, 14))
    block(d, 333, 27, 358, 70, (38, 38, 44))
    block(d, 333, 27, 358, 6, (255, 214, 64))
    shadow_text(d, (352, 34), "WORLD NEWS", 30, (255, 255, 255))
    shadow_text(d, (348, 66), "5 DECEMBER 2026", 22, (255, 214, 64))

    # --- four corner panels ---
    corner_panel(d, 24, 116, 300, 148, (70, 130, 200),
                 "SENATE GRILLS NVIDIA'S HUANG",
                 "Chips smuggled to China")
    corner_panel(d, 700, 116, 300, 148, (245, 170, 30),
                 "WARREN BUFFETT DIES AT 96",
                 "The Oracle of Omaha")
    corner_panel(d, 24, 700, 300, 148, (220, 60, 40),
                 "KYIV OPERA HIT IN DAYLIGHT RAID",
                 "Dancers flee the strike")
    corner_panel(d, 700, 700, 300, 148, (90, 160, 90),
                 "COURT DOUBTS AR-15 BANS",
                 "Justices lean to gun rights")

    # --- bottom HUD: dirt strip, wooden sign, hearts, hotbar ---
    noisy_bands(d, rng, 0, 880, W, H,
                [(96, 74, 52), (106, 82, 58), (88, 68, 48)])
    block(d, 0, 880, W, 6, (60, 46, 32))
    # wooden sign
    block(d, 162, 884, 700, 74, (60, 40, 22))
    block(d, 166, 888, 692, 66, (146, 104, 58))
    for yy in (906, 924, 942):
        block(d, 166, yy, 692, 3, (120, 84, 46))
    block(d, 168, 890, 6, 62, (120, 84, 46))
    block(d, 850, 890, 6, 62, (120, 84, 46))
    shadow_text(d, (196, 894), "IRAN HITS SHIPS & U.S. DRONES", 30, (255, 244, 214))
    shadow_text(d, (238, 928), "AS HORMUZ FIGHTING ESCALATES", 24, (255, 244, 214))
    # hearts, bottom left
    for i in range(10):
        heart(d, 24 + i * 34, 972, 30, (220, 30, 30))
    # hotbar, bottom right
    hotbar(d, 560, 966)

    img.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT}: {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main()
