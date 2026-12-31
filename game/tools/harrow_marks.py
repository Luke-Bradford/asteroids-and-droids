"""Draw what is painted on the outside of the *Harrow*: her name, her holds, her frames, and what a tired person needs to know.

python game/tools/harrow_marks.py <folder with SairaStencilOne-Regular.ttf>
The great letters are Saira Stencil One (https://github.com/google/fonts, Open Font License), the small ones the game's own B612 Mono. Writes
assets/textures/harrow/marks.png, which is only how much paint is there, and tools/blender/harrow_marks.json, where each one is on it.
"""
import json
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

GAME = Path(__file__).resolve().parent.parent
BIG, SMALL = Path(sys.argv[1]) / "SairaStencilOne-Regular.ttf", GAME / "assets/fonts/B612Mono-Bold.ttf"
WIDE, HIGH = 4096, 1152
rng = np.random.default_rng(4)
random.seed(4)


def noise(w, h, cell, octaves=4):
    out, amp, total = np.zeros((h, w), np.float32), 1.0, 0.0
    for _ in range(octaves):
        small = rng.random((max(2, int(h / cell) + 2), max(2, int(w / cell) + 2)), np.float32)
        out += amp * np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
        total, amp, cell = total + amp, amp * 0.55, max(2, cell / 2)
    return out / total


def words(lines, font, size, much, spread=3):
    """Sprayed through a stencil, a little of it got under, and then a hundred years of sun and grit."""
    f = ImageFont.truetype(str(font), size)
    boxes = [f.getbbox(t) for t in lines]
    w, pad, step = max(b[2] for b in boxes), size // 6, int(size * 1.02)
    img = Image.new("L", (w + pad * 2, step * len(lines) + pad * 2 + size // 3), 0)
    d = ImageDraw.Draw(img)
    for k, t in enumerate(lines):
        d.text((pad, pad + k * step), t, font=f, fill=255)
    x0, y0, x1, y1 = img.getbbox()
    img = img.crop((x0 - pad, y0 - pad, x1 + pad, y1 + pad))
    img = ImageChops.lighter(img.filter(ImageFilter.GaussianBlur(0.8)), img.filter(ImageFilter.GaussianBlur(spread)).point(lambda v: int(v * 0.35)))
    a = np.asarray(img, np.float32)
    h, w = a.shape
    n = noise(w, h, size * 0.55) * 0.62 + noise(w, h, 9, 2) * 0.38
    keep = np.clip((n - (0.27 + much * 0.24)) * 7 + 0.35, 0, 1)
    keep *= 0.72 + 0.28 * noise(w, h, 40, 2)
    # Plate seams go through it: where they were made good the paint was not.
    if size > 200:
        for x in range(random.randint(40, 200), w, random.randint(330, 420)):
            keep[:, x:x + 4] *= 0.25
        for y in range(random.randint(20, 90), h, random.randint(95, 120)):
            keep[y:y + 3] *= 0.45
    return Image.fromarray(np.clip(a * keep, 0, 255).astype(np.uint8))


def marks():
    yield "name", words(["HARROW"], BIG, 330, 0.30, 5)
    yield "name2", words(["HARROW"], BIG, 120, 0.25)
    yield "four", words(["4"], BIG, 420, 0.38, 5)
    yield "hall4", words(["MILL HALL 4"], BIG, 110, 0.5)
    yield "number", words(["0143"], BIG, 130, 0.5)
    for k in range(1, 9):
        yield f"hold{k}", words([f"HOLD {k}"], BIG, 110, 0.35 + 0.09 * (k * 5 % 7))
    for k in range(1, 7):
        yield f"drum{k}", words([str(k)], BIG, 230, 0.3 + 0.1 * (k * 3 % 5))
    for k in range(1, 4):
        yield f"bin{k}", words([f"STORE {k}"], BIG, 100, 0.55)
    for k in range(1, 11):
        yield f"leaf{k}", words([str(k)], BIG, 110, 0.5)
    for k in [*range(10, 130, 10), 140, 150, 160, 170]:
        yield f"fr{k}", words([f"FR {k}"], SMALL, 60, 0.4, 2)
    yield "clear", words(["KEEP CLEAR", "OF THE THROAT"], SMALL, 60, 0.45, 2)
    yield "lance", words(["LANCE  LOCK OFF BEFORE", "ANYBODY IS ON THE DECK"], SMALL, 44, 0.4, 2)
    yield "garden", words(["GARDEN", "WATER IN HERE ONLY"], SMALL, 60, 0.0, 2)
    yield "fire", words(["LONG FIRE", "NO CUTTING"], SMALL, 64, 0.45, 2)
    yield "berth", words(["TENDER"], SMALL, 64, 0.5, 2)
    # On plate that came from somewhere else, part of what it used to say.
    yield "other", words(["NER MAR"], BIG, 260, 0.75, 5).crop((60, 0, 1010, 210))
    # On the garden's side: the lids, by number, and the other way out.
    for k in (7, 8, 9, 10, 11, 12, 14):
        yield f"g{k}", words([f"G {k}"], SMALL, 72, 0.15 + 0.04 * (k * 3 % 5), 2)
    yield "way_out", words(["ESCAPE", "KEEP CLEAR"], SMALL, 60, 0.3, 2)
    for name, lines in {"dogs": ["HALF A TURN EACH", "CROSSWISE"], "in_cold": ["COLD IN  6 BAR", "SHUTTERS  90 BAR"], "press": ["BLEED BEFORE", "BREAKING JOINT"], "lift": ["CLIP ON HERE"], "heat": ["HOT", "DO NOT STRIP"],
                        "test": ["HELD 1.5 BAR", "TOOK 11 DAYS"], "blank": ["BLANKED", "NOTHING BEHIND"]}.items():
        yield name, words(lines, SMALL, 40, 0.15, 1)


sheet, where, x, y, row = Image.new("L", (WIDE, HIGH), 0), {}, 8, 8, 0
for name, img in sorted(marks(), key=lambda m: -m[1].height):
    if x + img.width + 16 > WIDE:
        x, y, row = 8, y + row + 16, 0
    sheet.paste(img, (x, y))
    where[name] = [x / WIDE, y / HIGH, (x + img.width) / WIDE, (y + img.height) / HIGH, img.width / img.height]
    x, row = x + img.width + 16, max(row, img.height)
assert y + row <= HIGH, "the sheet is full"
out = GAME / "assets/textures/harrow"
out.mkdir(parents=True, exist_ok=True)
sheet.save(out / "marks.png", optimize=True)
(GAME / "tools/blender/harrow_marks.json").write_text(json.dumps(where, indent=0))
print("wrote", out / "marks.png", len(where), "marks, down to", y + row, "of", HIGH)
