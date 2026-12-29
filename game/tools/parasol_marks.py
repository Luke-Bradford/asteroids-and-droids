"""Draw what is painted on the outside of the *Parasol*: her name, which ward is which, which boat, and what whoever brings somebody has to know.

python game/tools/parasol_marks.py <folder with SairaStencilOne-Regular.ttf>
The great letters are Saira Stencil One (https://github.com/google/fonts, Open Font License), the small ones the game's own B612 Mono. Writes
assets/textures/parasol_hull/marks.png, which is only how much paint is there, and tools/blender/parasol_marks.json, where each one is on it.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

GAME = Path(__file__).resolve().parent.parent
BIG, SMALL = Path(sys.argv[1]) / "SairaStencilOne-Regular.ttf", GAME / "assets/fonts/B612Mono-Bold.ttf"
WIDE, HIGH = 2048, 1024
rng = np.random.default_rng(9)


def noise(w, h, cell, octaves=4):
    out, amp, total = np.zeros((h, w), np.float32), 1.0, 0.0
    for _ in range(octaves):
        small = rng.random((max(2, int(h / cell) + 2), max(2, int(w / cell) + 2)), np.float32)
        out += amp * np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
        total, amp, cell = total + amp, amp * 0.55, max(2, cell / 2)
    return out / total


def words(lines, font, size, much):
    """Sprayed through a stencil. Nothing has rubbed at it out here: what is gone has let go in flakes, and that is little."""
    f = ImageFont.truetype(str(font), size)
    pad, step = size // 6, int(size * 1.16)
    img = Image.new("L", (max(f.getbbox(t)[2] for t in lines) + pad * 2, step * len(lines) + pad * 2 + size // 3), 0)
    d = ImageDraw.Draw(img)
    for k, t in enumerate(lines):
        d.text((pad, pad + k * step), t, font=f, fill=255)
    x0, y0, x1, y1 = img.getbbox()
    a = np.asarray(img.crop((x0 - pad, y0 - pad, x1 + pad, y1 + pad)).filter(ImageFilter.GaussianBlur(0.8)), np.float32)
    h, w = a.shape
    # It goes first at its edges, where the stencil left it thin; and there in small sharp pieces.
    deep = np.asarray(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(size * 0.03 + 1)), np.float32) / 255
    n = noise(w, h, max(6, size * 0.05), 3) * 0.7 + noise(w, h, size * 0.6, 2) * 0.3
    keep = np.clip((n - (0.20 + much * 0.30) - 0.12 * np.clip(1 - deep, 0, 0.6)) * 22 + 0.5, 0, 1) * (0.93 + 0.07 * noise(w, h, 40, 2))
    return Image.fromarray(np.clip(a * keep, 0, 255).astype(np.uint8))


def marks():
    yield "name", words(["PARASOL"], BIG, 300, 0.12)
    for k in range(1, 6):
        yield f"ward{k}", words([str(k)], BIG, 260, 0.25)
        yield f"long{k}", words([f"LONG WARD {k}", "SOFTLY"], SMALL, 40, 0.2)
    for k in range(1, 13):
        yield f"boat{k}", words([str(k)], BIG, 110, 0.25)
    yield "board", words(["LEAVE THEM ON THE BOARD.", "WE WILL COME OUT TO YOU."], SMALL, 46, 0.12)
    yield "line", words(["BY THE LINE"], SMALL, 46, 0.12)
    yield "bottle", words(["AIR"], BIG, 120, 0.3)


sheet, where, x, y, row = Image.new("L", (WIDE, HIGH), 0), {}, 8, 8, 0
for name, img in sorted(marks(), key=lambda m: -m[1].height):
    if x + img.width + 16 > WIDE:
        x, y, row = 8, y + row + 16, 0
    sheet.paste(img, (x, y))
    where[name] = [x / WIDE, y / HIGH, (x + img.width) / WIDE, (y + img.height) / HIGH, img.width / img.height]
    x, row = x + img.width + 16, max(row, img.height)
assert y + row <= HIGH, "the sheet is full"
out = GAME / "assets/textures/parasol_hull"
out.mkdir(parents=True, exist_ok=True)
sheet.save(out / "marks.png", optimize=True)
(GAME / "tools/blender/parasol_marks.json").write_text(json.dumps(where, indent=0))
print("wrote", out / "marks.png", len(where), "marks, down to", y + row, "of", HIGH)
