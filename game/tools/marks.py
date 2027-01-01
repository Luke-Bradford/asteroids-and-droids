"""Draw the sheet of marks: everything painted, stuck or written on the ship.

python game/tools/marks.py <folder with the fonts> [over|landing|sides|mills|seats|fronts|plant|shaft|melt|dray|mess|aft|garden|berths|quarters|vault|commons_deck|airlock|ward|sitter|parasol_deck|ward_shell|parasol_left|weigh_house|ring|kettle_out|sock|boards|carried|watch]
The fonts are free ones from https://github.com/google/fonts (SairaStencilOne, BarlowCondensed-Medium and -SemiBold, ReenieBeanie: Open Font
License; PermanentMarker: Apache). Writes assets/marks/marks.png (colour, and how much of it is there) and marks.json (where each one is).
With a place's name, only that place's own sheet: landing.png and landing.json. A new sheet moves nothing that is on an old one.
A mark says what somebody aboard needed to know. None of it is there to fill a wall.
"""
import json
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

FONTS, OUT, SIZE = Path(sys.argv[1]), Path(__file__).resolve().parent.parent / "assets" / "marks", 4096
STENCIL, TEXT, BOLD, HAND, PEN = "SairaStencilOne-Regular", "BarlowCondensed-Medium", "BarlowCondensed-SemiBold", "PermanentMarker-Regular", "ReenieBeanie"
CREAM, BLACK, YELLOW, RED, WHITE, GREEN = (196, 188, 166), (30, 30, 29), (196, 146, 34), (150, 38, 26), (205, 203, 194), (46, 92, 66)
OLD_CREAM = (150, 143, 124)  # the same after a hundred years, for plates that are read by a lamp held close
rng = np.random.default_rng(4)
random.seed(4)


def font(name, size):
    return ImageFont.truetype(str(FONTS / f"{name}.ttf"), size)


def noise(w, h, cell, octaves=4):
    out, amp, total = np.zeros((h, w), np.float32), 1.0, 0.0
    for _ in range(octaves):
        small = rng.random((max(2, int(h / cell) + 2), max(2, int(w / cell) + 2)), np.float32)
        out += amp * np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
        total, amp, cell = total + amp, amp * 0.55, max(2, cell / 2)
    return out / total


def worn(img, much, cell=90):
    """Paint and paper that a hundred years have been at: gone in patches, thin at its edges, scratched through."""
    a = np.asarray(img).astype(np.float32)
    h, w = a.shape[:2]
    n = noise(w, h, cell) * 0.75 + noise(w, h, 7, 2) * 0.25
    keep = np.clip((n - (0.30 + much * 0.26)) * 9 + 0.5, 0, 1)
    lines = Image.new("L", (w, h), 255)
    d = ImageDraw.Draw(lines)
    for _ in range(int(much * w * h / 9000)):
        x, y, t = random.uniform(0, w), random.uniform(0, h), random.gauss(0.2, 0.5)
        k = random.uniform(10, 120)
        d.line([(x, y), (x + k * np.cos(t), y + k * np.sin(t))], fill=random.randint(0, 150), width=1)
    a[..., 3] *= keep * np.asarray(lines, np.float32) / 255
    a[..., :3] *= (0.86 + 0.24 * noise(w, h, cell * 1.5))[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def words(lines, name, size, colour, pad=8, gap=1.0, middle=False, much=0.5, spread=0):
    """Letters alone, straight on the metal."""
    f = font(name, size)
    boxes = [f.getbbox(t) for t in lines]
    w, step = max(b[2] for b in boxes) + pad * 2, int(size * gap)
    img = Image.new("L", (w, step * len(lines) + pad * 2 + size // 4), 0)
    d = ImageDraw.Draw(img)
    for k, t in enumerate(lines):
        d.text(((w - boxes[k][2]) / 2 if middle else pad, pad + k * step), t, font=f, fill=255)
    img = img.crop((0, max(0, img.getbbox()[1] - pad), w, min(img.height, img.getbbox()[3] + pad)))
    if spread:  # sprayed through a stencil: soft, and a little got under it
        img = ImageChops.lighter(img.filter(ImageFilter.GaussianBlur(1.0)), img.filter(ImageFilter.GaussianBlur(spread)).point(lambda v: int(v * 0.5)))
    out = Image.new("RGBA", img.size, (*colour, 255))
    out.putalpha(img)
    return worn(out, much)


def plate(lines, ground=CREAM, ink=BLACK, size=44, head=None, wide=None, much=0.12, rim=True, foot=None):
    """A plate or a sticker: a ground, a rule round it, and what it has to say."""
    f, b, t = font(TEXT, size), font(BOLD, int(size * 1.35)), font(TEXT, int(size * 0.62))
    rows = ([(head, b)] if head else []) + [(x, f) for x in lines] + ([(foot, t)] if foot else [])
    w = wide or max(k.getbbox(x)[2] for x, k in rows) + size * 2
    h = sum(int(k.size * 1.12) for _, k in rows) + size
    img = Image.new("RGBA", (int(w), int(h)), (*ground, 255))
    d, y = ImageDraw.Draw(img), size * 0.42
    if rim:
        d.rounded_rectangle((5, 5, w - 6, h - 6), 10, outline=(*ink, 255), width=3)
    for x, k in rows:
        d.text((size, y), x, font=k, fill=(*ink, 255))
        y += int(k.size * 1.12)
    a = Image.new("L", img.size, 0)
    ImageDraw.Draw(a).rounded_rectangle((0, 0, w - 1, h - 1), 12, fill=255)
    img.putalpha(a)
    return worn(img, much, 140)


def arrow(text, ground=GREEN, ink=WHITE, size=54, much=0.35):
    """Which way it goes, and what it is: on a pipe."""
    f = font(BOLD, size)
    w, h = f.getbbox(text)[2] + size * 3, int(size * 1.5)
    img = Image.new("RGBA", (w, h), (*ground, 255))
    d = ImageDraw.Draw(img)
    d.text((size * 0.5, size * 0.02), text, font=f, fill=(*ink, 255))
    x = w - size * 2
    d.polygon([(x, h * 0.36), (x + size * 0.9, h * 0.36), (x + size * 0.9, h * 0.12), (x + size * 1.7, h * 0.5), (x + size * 0.9, h * 0.88), (x + size * 0.9, h * 0.64), (x, h * 0.64)], fill=(*ink, 255))
    return worn(img, much)


def bars(w, h, step=90):
    """Black on yellow, leaning."""
    img = Image.new("RGBA", (w, h), (*YELLOW, 255))
    d = ImageDraw.Draw(img)
    for x in range(-h, w + h, step * 2):
        d.polygon([(x, h), (x + step, h), (x + step + h, 0), (x + h, 0)], fill=(*BLACK, 255))
    return worn(img, 0.75, 120)


def tally(n):
    img = Image.new("L", (700, 220), 0)
    d = ImageDraw.Draw(img)
    for k in range(n):
        x = 40 + k * 66 + random.randint(-6, 6)
        d.line([(x + random.randint(-7, 7), 20 + random.randint(-8, 8)), (x + random.randint(-9, 9), 190 + random.randint(-14, 14))], fill=235, width=4)
    out = Image.new("RGBA", img.size, (62, 58, 52, 255))
    out.putalpha(img.filter(ImageFilter.GaussianBlur(0.8)))
    return out


def kicked(strew=0.35, faint=1.0):
    """Where boots went, year after year: black rubber smeared on, and in the middle of it the paint gone."""
    img = Image.new("RGBA", (760, 460), (0, 0, 0, 0))
    for k in range(70):
        one = Image.new("RGBA", img.size, (0, 0, 0, 0))
        x, y, a = random.gauss(380, 110), random.gauss(230, 55), random.gauss(0.15, strew)
        long, wide = random.uniform(30, 150), random.uniform(3, 16)
        tone = (150, 150, 146) if k > 48 else (28, 27, 26)
        ImageDraw.Draw(one).line([(x - long * np.cos(a), y - long * np.sin(a)), (x + long * np.cos(a), y + long * np.sin(a))], fill=(*tone, random.randint(60, 190)), width=int(wide))
        img = Image.alpha_composite(img, one.filter(ImageFilter.GaussianBlur(random.uniform(0.8, 3.5))))
    if faint < 1.0:
        img.putalpha(img.getchannel("A").point(lambda v: int(v * faint)))
    return worn(img, 0.45, 60)


def scorched():
    """What an arc left on the sheet behind it: a black heart, soot thrown up and out of it, and beads of copper."""
    y, x = np.mgrid[0:420, 0:360].astype(np.float32)
    x, y = (x - 180) / 180, (y - 300) / 300
    far = np.hypot(x * (1.25 - 0.35 * np.clip(-y, 0, 1)), np.where(y < 0, y, y * 2.4))
    ragged = noise(360, 420, 46) - 0.5
    a = np.clip(1.0 - (far + ragged * 0.55) * 1.12, 0, 1) ** 1.5
    img = np.zeros((420, 360, 4), np.float32)
    img[..., :3] = np.array((30, 26, 22)) + (np.array((78, 56, 36)) - np.array((30, 26, 22))) * np.clip(1.0 - a[..., None] * 2.2, 0, 1)
    img[..., 3] = np.clip(a * 1.25, 0, 0.94) * 255
    out = Image.fromarray(img.astype(np.uint8))
    d = ImageDraw.Draw(out)
    for _ in range(46):
        t, r = random.uniform(0, 6.3), abs(random.gauss(0, 95))
        q, k = (180 + r * np.cos(t), 270 + r * np.sin(t) * 0.8), random.uniform(1.0, 3.4)
        d.ellipse((q[0] - k, q[1] - k, q[0] + k, q[1] + k), fill=(random.randint(92, 130), 66, 44, 255))
    return out


def ring(r=700, thick=52):
    """A painted ring on the floor, trodden through on one side."""
    img = Image.new("L", (r * 2, r * 2), 0)
    ImageDraw.Draw(img).ellipse((4, 4, r * 2 - 4, r * 2 - 4), outline=255, width=thick)
    out = Image.new("RGBA", img.size, (*YELLOW, 255))
    out.putalpha(img)
    return worn(out, 1.0, 160)


def marks():
    for k in "123":
        yield f"big{k}", words([k], STENCIL, 620, CREAM, much=0.75, spread=5)
    yield "store", words(["ENERGY STORE"], STENCIL, 150, BLACK, much=0.45, spread=3)
    for k in range(141, 156):
        yield f"fr{k}", words([f"FR {k}"], STENCIL, 84, CREAM, much=0.6, spread=2)
    yield "deck", words(["DECK 0  FR 141-155", "PORT"], STENCIL, 74, BLACK, much=0.6, spread=2)
    yield "magnet", plate(["No tools, no loose steel", "past the yellow line"], YELLOW, BLACK, 60, "STRONG MAGNETS")
    yield "stand", plate(["Do not stand on a lid", "while its stop is drawn"], YELLOW, BLACK, 56, "WHEEL TURNS BELOW")
    yield "isolate", plate(["Draw the great switch", "before you open this door"], CREAM, RED, 50, "LIVE BEHIND")
    yield "bus", plate(["Main bus, 900 volts", "Bare metal. Keep off."], RED, WHITE, 56, "LIVE")
    yield "vacuum", plate(["Pit under vacuum", "Vent before you lift the lid", "It takes forty minutes"], CREAM, BLACK, 46)
    yield "routine", plate(["1  Bearings floating, lamp steady", "2  Stop drawn to the paint line", "3  Listen before you walk away", "4  Write it in the book"], CREAM, BLACK, 40, "START OF WATCH", foot="Station 0-143  issue 6")
    yield "crane", plate(["Safe load 4 t"], YELLOW, BLACK, 74)
    yield "exit", plate(["Garden"], GREEN, WHITE, 120, rim=False)
    for k in range(1, 4):
        yield f"bear{k}", plate([f"Bearing supply, wheel {k}", "Cells only. Never the mill."], CREAM, BLACK, 42, f"BS-{k}")
        yield f"conv{k}", plate([f"Converter, wheel {k}", "140 kW in and out"], CREAM, BLACK, 42, f"CV-{k}")
    yield "vac", plate(["Vacuum pump controls", "Pits 1, 2, 3"], CREAM, BLACK, 42, "VP-1")
    yield "light", plate(["Lights and sockets", "Deck 0"], CREAM, BLACK, 42, "DB-0")
    yield "air", plate(["Air handling", "Clean the screen monthly"], CREAM, BLACK, 42, "AH-7")
    yield "smoke", plate(["Bottle, inert gas", "Leave the room first"], RED, WHITE, 48, "FIRE")
    for name, text, g in (("cold_in", "CHILLED WATER IN", GREEN), ("cold_out", "CHILLED WATER OUT", GREEN), ("vac_line", "VACUUM", (70, 72, 74)), ("dry_air", "DRY AIR", (52, 84, 118))):
        yield name, arrow(text, g)
    for k in range(1, 13):
        yield f"tag{k}", plate([f"{random.choice('ABCDK')}{random.randint(10, 99)}-{random.randint(100, 999)}"], random.choice((CREAM, CREAM, YELLOW)), BLACK, 40, rim=False)
    yield "note_kick", words(["third one sticks.", "kick it.   R."], PEN, 110, (40, 48, 96), gap=0.8, much=0.1)
    yield "note_quiet", words(["she sings when she is full"], PEN, 120, (52, 52, 52), much=0.15)
    yield "note_tape", plate(["DOES NOT WORK", "since march"], (182, 170, 132), (34, 40, 84), 64, rim=False, much=0.2)
    yield "hand_off", words(["LEAVE IT ON"], HAND, 130, RED, much=0.35)
    yield "tally", tally(9)
    yield "kick", kicked()
    yield "bars", bars(1800, 120)
    yield "ring", ring()


def later():
    """Drawn after rooms had been built on the ones above, so they go below them: a model keeps where on the sheet its marks were."""
    yield "arc", scorched()
    yield "throw", plate(["Wheel store to main bus", "Nobody in the pits", "One throw, both hands. Never slowly."], CREAM, BLACK, 46, "GREAT SWITCH")
    yield "maker", plate(["Lid stop  400 kN", "Grease yearly", "Tay Forge, Dundee  2291"], (150, 152, 150), BLACK, 44, "LS-40")


def wept(seed, w=240, h=440):
    """Rust and dirty water that ran down a wall from an edge or a nut, dried, and ran again."""
    q, a = np.random.default_rng(seed), np.zeros((h, w), np.float32)
    down = np.arange(h, dtype=np.float32) / h
    for _ in range(46):
        x, wide, long, much = q.normal(w / 2, w * 0.16), 1.0 + q.exponential(2.6), q.uniform(0.15, 0.98), q.uniform(0.05, 0.30)
        path = x + np.cumsum(q.normal(0, 0.16, h))
        fade = np.clip(1 - down / long, 0, 1) ** 0.8 * np.clip(down * 30, 0, 1)
        a = 1 - (1 - a) * (1 - much * fade[:, None] * np.exp(-((np.arange(w)[None] - path[:, None]) / (wide * (1 + 0.8 * down[:, None]))) ** 2))
    a = np.clip(a * (0.3 + 1.0 * noise(w, h, 60)), 0, 0.6)
    a[a < 0.04] = 0
    img = np.zeros((h, w, 4), np.uint8)
    img[..., :3] = (62, 40, 24)
    img[..., 3] = a * 255
    return Image.fromarray(img)


def spilt(seed, w=400, h=325):
    """Oil that dripped in one place for years, was trodden about, and took the dust."""
    q = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    n = noise(w, h, 130)
    a = np.zeros((h, w), np.float32)
    for _ in range(9):
        cx, cy, r = q.normal(w / 2, w * 0.10), q.normal(h / 2, h * 0.09), q.uniform(40, 150)
        d = np.hypot((x - cx) / 1.2, y - cy) / r + (n - 0.5) * 1.5
        a = np.maximum(a, np.clip((1 - d) * 3.0, 0, 1) * q.uniform(0.25, 0.75))
    for _ in range(60):
        cx, cy, r = q.normal(w / 2, w * 0.17), q.normal(h / 2, h * 0.17), q.uniform(2, 9)
        a = np.maximum(a, np.clip((r - np.hypot(x - cx, y - cy)) / 2, 0, 1) * q.uniform(0.3, 0.7))
    edge = np.clip(np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 60, 0, 1)
    img = np.zeros((h, w, 4), np.uint8)
    img[..., :3] = (20, 18, 15)
    img[..., 3] = np.clip(a * edge * (0.5 + 0.8 * noise(w, h, 40)), 0, 0.85) * 255
    return Image.fromarray(img)


def dripped(seed, w=400, h=325):
    """Oil that dripped in one place for years: a stain that ends where the oil ended, darkest along that edge, thin in the middle where boots took it,
    a second smaller one that ran out of it, and drops all round."""
    q = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    n, fine = noise(w, h, 110), noise(w, h, 22, 3)
    a = np.zeros((h, w), np.float32)
    for cx, cy, r in ((w * 0.44, h * 0.50, h * 0.27), (w * 0.62, h * 0.62, h * 0.15), (w * 0.70, h * 0.36, h * 0.07)):
        d = np.hypot((x - cx) / 1.25, y - cy) / r + (n - 0.5) * 1.1 + (fine - 0.5) * 0.25
        inside, rim = np.clip((1 - d) * 14, 0, 1), np.exp(-np.abs(1 - d) / 0.09)
        a = np.maximum(a, inside * (0.34 + 0.30 * rim + 0.30 * (fine - 0.4)))
    for _ in range(46):
        cx, cy, r = q.normal(w * 0.5, w * 0.16), q.normal(h * 0.5, h * 0.16), q.uniform(1.5, 5.5)
        a = np.maximum(a, np.clip((r - np.hypot(x - cx, y - cy)) / 1.2, 0, 1) * q.uniform(0.35, 0.65))
    edge = np.clip(np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 20, 0, 1)
    img = np.zeros((h, w, 4), np.uint8)
    img[..., :3], img[..., 3] = (24, 21, 17), np.clip(a * edge, 0, 0.78) * 255
    return Image.fromarray(img)


def landing():
    """What is written where the watch came in to Mill Hall 4."""
    yield "deck", words(["DECK 2", "MILL HALL 4"], STENCIL, 190, CREAM, much=0.42, spread=4)
    for s in "PS":
        for k in range(1, 8):
            yield f"{s.lower()}{k}", words([f"L {k} {s}"], STENCIL, 64, CREAM, much=0.3, spread=2)
    yield "live", plate(["Feeds the door locks", "2 kW, day and night"], YELLOW, BLACK, 46, "NEVER OFF")
    yield "lamps", plate(["Landing and stair lamps"], CREAM, BLACK, 38, "LL-2")
    yield "dust", plate(["Mask on before", "you go down"], YELLOW, BLACK, 56, "DUST")
    yield "sets", plate(["Breathing sets, 4", "Count them every watch"], CREAM, BLACK, 42, "BS-4")
    yield "watch", plate(["1  Read the book", "2  Count the sets", "3  Walk the rail", "4  Ring down before the mills turn"], CREAM, BLACK, 40, "CHANGE OF WATCH", foot="Mill Hall 4  issue 11")
    yield "boots", plate(["Boots off", "past this door"], CREAM, BLACK, 60, "CREW SIDE")
    yield "stores", plate(["Stores"], CREAM, BLACK, 90)
    yield "load", plate(["Safe load 5 t, spread"], CREAM, BLACK, 40, "LANDING")
    yield "shut", plate(["900 volts"], CREAM, RED, 44, "LIVE BEHIND")
    yield "tape", plate(["STUCK. go round", "by the hall"], (182, 170, 132), (34, 40, 84), 64, rim=False, much=0.2)
    yield "three", words(["three.", "who has the other?"], PEN, 120, (40, 48, 96), gap=0.8, much=0.1)
    yield "quiet", words(["people sleep behind this"], PEN, 120, (52, 52, 52), much=0.15)
    yield "tally", tally(7)
    yield "edge", bars(1800, 90, 70)
    for k in range(1, 4):
        yield f"wept{k}", wept(k)
    for k in range(1, 3):
        yield f"spilt{k}", dripped(k)
    yield "on", words(["ON"], BOLD, 130, BLACK, much=-0.25)
    yield "off", words(["OFF"], BOLD, 130, BLACK, much=-0.25)


def scaled(seed, w=150, h=420):
    """Clean water that wept from a joint for years and left its lime behind: pale, in thin runs."""
    img = np.asarray(wept(seed, w, h)).copy()
    img[..., :3] = (168, 158, 136)
    img[..., 3] = np.clip(img[..., 3].astype(np.float32) * 0.8, 0, 120)
    return Image.fromarray(img)


def bloomed(seed, w=300, h=300):
    """Where hands went to the same place for years: a grey bloom, thickest in its middle, and a finger or two dragged off it."""
    q = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.hypot((x - w / 2) / (w * 0.36), (y - h / 2) / (h * 0.30))
    a = np.clip(1.05 - d, 0, 1) ** 1.3 * (0.35 + 0.9 * noise(w, h, 50))
    img = np.zeros((h, w, 4), np.uint8)
    img[..., :3] = (52, 44, 34)
    img[..., 3] = np.clip(a, 0, 0.42) * 0.5 * 255
    out = Image.fromarray(img)
    for _ in range(5):
        one = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        x0, y0 = q.normal(w / 2, 40), q.normal(h / 2, 26)
        ImageDraw.Draw(one).line([(x0, y0), (x0 + q.normal(0, 22), y0 + q.uniform(30, 90))], fill=(52, 44, 34, 34), width=int(q.uniform(9, 15)))
        out = Image.alpha_composite(out, one.filter(ImageFilter.GaussianBlur(5)))
    return out


def splashed(seed, w=420, h=300):
    """Fat that spat from a pan and was wiped at, not off."""
    q, img = np.random.default_rng(seed), Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for _ in range(240):
        x, y, r = q.normal(w / 2, w * 0.19), h - abs(q.normal(0, h * 0.36)) - 8, abs(q.normal(0, 2.4)) + 0.7
        d.ellipse((x - r, y - r * 1.3, x + r, y + r * 1.3), fill=(92, 62, 28, int(q.uniform(60, 190))))
    return img


def rings(seed, w=300, h=220):
    """Wet feet of cups, set down and lifted."""
    q, img = np.random.default_rng(seed), Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for _ in range(5):
        one = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        x, y, a = q.uniform(70, w - 70), q.uniform(70, h - 70), q.uniform(0, 360)
        ImageDraw.Draw(one).arc((x - 52, y - 52, x + 52, y + 52), a, a + q.uniform(150, 350), fill=(70, 52, 34, int(q.uniform(70, 150))), width=5)
        img = Image.alpha_composite(img, one.filter(ImageFilter.GaussianBlur(1.6)))
    return img


def card(w, h, draw, ground=(188, 178, 150), much=0.10):
    """A sheet of paper somebody drew or wrote on, gone brown."""
    img = Image.new("RGBA", (w, h), (*ground, 255))
    draw(ImageDraw.Draw(img))
    return worn(img, much, 160)


def beds(d):
    """Forty-one of them in two rows, and a stroke for each who lay down. One has none."""
    d.text((26, 14), "BEDS", font=font(BOLD, 46), fill=BLACK)
    for k in range(41):
        x, y = 28 + (k // 21) * 180, 74 + (k % 21) * 27
        d.text((x, y), f"{k + 1}", font=font(TEXT, 25), fill=BLACK)
        d.text((x + 40, y - 4), f"{random.choice('ABCDEFGHIJKLMNOPRSTVW')}. {random.choice('ABCDEFGHIKLMNOPRSTVWY')}", font=font(PEN, 34), fill=(44, 48, 84))
        if k != 16:
            d.line([(x + 112, y + 16), (x + 120, y + 24), (x + 138 + random.randint(-4, 4), y + random.randint(0, 6))], fill=(60, 56, 50), width=3)


def round_card(d):
    """Who watered, day by day. Many hands to begin with. Then one."""
    d.text((26, 12), "WATER ROUND", font=font(BOLD, 46), fill=BLACK)
    for k in range(15):
        y = 74 + k * 38
        d.line([(20, y + 34), (440, y + 34)], fill=(120, 112, 94), width=2)
        for j in range(7):
            who = random.choice("JKTBRMS") if k * 7 + j < 47 else "N"
            d.text((34 + j * 58, y - 6), who, font=font(PEN, 46), fill=(44, 48, 84) if who != "N" else (50, 48, 44))
    for j in range(1, 7):
        d.line([(20 + j * 58, 72), (20 + j * 58, 644)], fill=(120, 112, 94), width=2)


def tree_drawn(d):
    def grow(x, y, a, long, wide):
        e = (x + long * np.cos(a), y - long * np.sin(a))
        d.line([(x, y), e], fill=(64, 58, 50), width=max(1, int(wide)))
        if long > 13:
            for turn in (-0.45, 0.10, 0.52):
                grow(*e, a + turn + random.gauss(0, 0.12), long * random.uniform(0.60, 0.76), wide * 0.62)
    grow(170, 400, 1.62, 105, 9)
    d.line([(40, 402), (310, 398)], fill=(64, 58, 50), width=2)
    for _ in range(120):
        x, y = random.gauss(180, 62), random.gauss(150, 48)
        d.line([(x, y), (x + 7, y - 5)], fill=(70, 88, 50), width=3)


def quarters():
    """What is written where people lived: whose hook, how much water, who watered, and what somebody wanted the next one to know."""
    for k in range(1, 12):
        yield f"c{k}", words([f"C {k}"], STENCIL, 96, (74, 82, 87), much=0.35, spread=2)
    for k in range(1, 42):
        yield f"n{k}", words([f"{k}"], BOLD, 54, BLACK, pad=4, much=0.25)
    for name, text, g in (("p_water", "WATER", (52, 84, 118)), ("p_warm", "WARM WATER", (120, 74, 40)), ("p_grey", "TO THE GARDEN", GREEN), ("p_air", "AIR", (70, 72, 74))):
        yield name, arrow(text, g, size=44)
    yield "water", plate(["4 litres each, each day", "Basin water goes to the bed"], CREAM, BLACK, 40, "WATER", much=0.02)
    yield "hob", plate(["Off at the wall", "before you leave it"], CREAM, BLACK, 40, "HOT PLATE", much=0.02)
    yield "aid", plate(["Dressings, burn gel", "Write down what you take"], GREEN, WHITE, 42, "FIRST AID", much=0.02)
    yield "air", plate(["Air return", "Brush it monthly"], CREAM, BLACK, 38, "AR-3", much=0.02)
    yield "air2", plate(["Air return", "Brush it monthly"], CREAM, BLACK, 38, "AR-7", much=0.02)
    yield "bedwater", plate(["Bed water, main valve"], CREAM, BLACK, 38, "BW-1", much=0.02)
    yield "suits", plate(["Two at a time", "Look each other over"], CREAM, BLACK, 44, "CREW LOCK", much=0.02)
    yield "bed1", plate(["Blankets 1 to 20"], CREAM, BLACK, 44, much=0.02)
    yield "bed2", plate(["Blankets 21 to 41"], CREAM, BLACK, 44, much=0.02)
    yield "books", plate(["Bring them back"], CREAM, BLACK, 44, "BOOKS", much=0.02)
    yield "mend", plate(["Needles, cord, glue"], CREAM, BLACK, 38, "MENDING", much=0.02)
    yield "lamps1", plate(["Gallery lamps 1 to 5"], CREAM, BLACK, 34, "GL-1", much=0.02)
    yield "lamps2", plate(["Gallery lamps 6 to 10"], CREAM, BLACK, 34, "GL-2", much=0.02)
    yield "stay", plate(["Do not close", "with anyone below"], YELLOW, BLACK, 44, "FLOOR HATCH", much=0.02)
    for k in range(1, 9):
        yield f"tag{k}", plate([f"{random.choice('ACGW')}{random.randint(10, 99)}-{random.randint(100, 999)}"], CREAM, BLACK, 30, rim=False, much=0.02)
    tape = (182, 170, 132)
    yield "t_leak", plate(["leaks. bowl under it"], tape, (34, 40, 84), 48, rim=False, much=0.2)
    yield "t_out", plate(["lamp gone", "no spare"], tape, (34, 40, 84), 48, rim=False, much=0.2)
    yield "t_salt", plate(["last of the salt"], tape, (34, 40, 84), 48, rim=False, much=0.2)
    for name, text in (("s_beans", "beans"), ("s_greens", "greens"), ("s_wheat", "wheat"), ("s_onion", "onion"), ("s_dill", "dill"), ("s_chard", "chard"), ("s_flax", "flax"), ("s_what", "?")):
        yield name, plate([text], tape, (40, 48, 96), 40, rim=False, much=0.15)
    yield "h_move", words(["your move.  T."], PEN, 90, (40, 48, 96), much=0.1)
    yield "h_first", words(["read this one first"], PEN, 90, (52, 52, 52), much=0.1)
    yield "h_knock", words(["knock three times", "then wait"], PEN, 100, (40, 48, 96), gap=0.8, much=0.1)
    yield "beds", card(380, 656, beds)
    yield "round", card(460, 662, round_card)
    yield "tree", card(340, 440, tree_drawn)
    yield "tally", tally(9)
    yield "kick", scuffed().resize((500, 302), Image.LANCZOS)
    for k in (1, 2, 3):
        yield f"scale{k}", scaled(40 + k)
    for k in (1, 2):
        yield f"hand{k}", bloomed(60 + k)
        yield f"rings{k}", rings(70 + k)
    yield "splash", splashed(80)
    yield "spilt", spilt(9)
    # The two ends of the room, and the last door.
    yield "c0", words(["C 0"], STENCIL, 96, (74, 82, 87), much=0.35, spread=2)
    yield "to_mill", plate(["Boots off as you come in", "Suit seals: look before you go out"], CREAM, BLACK, 42, "MILL HALL 4", much=0.02)
    yield "hold", plate(["41 places", "Not to be opened", "while the lamp is lit"], CREAM, BLACK, 48, "SLEEPING HOLD", much=0.02)
    yield "tags", words(["TURN YOUR TAG AS YOU GO IN"], BOLD, 60, CREAM, much=0.1)
    yield "cold_in", arrow("COLD, IN", (52, 84, 118), size=44)
    yield "cold_out", arrow("COLD, BACK", (52, 84, 118), size=44)
    yield "cold", words(["HOLD"], STENCIL, 150, (196, 190, 172), much=0.40, spread=3)
    yield "h_open", words(["leave this one off.  N."], PEN, 100, (40, 48, 96), much=0.1)
    for k in (1, 2, 3):
        yield f"burn{k}", burnt(k)


def vault():
    """What the floor, the windows and the far wall of the same room have written on them, and what feet did to it."""
    want = {"stay", "kick", "spilt", "splash", "rings1", "rings2", "hand1", "hand2", "tag3", "tag7", "tag8", "c2", "c9", "scale1", *(f"n{k}" for k in range(29, 35))}
    yield from ((name, img) for name, img in quarters() if name in want)
    for k in (1, 2):
        yield f"worn{k}", rubbed(90 + k)
    for k in (1, 2):
        yield f"damp{k}", damp_mark(120 + k)
    for k in range(3, 9):  # which bay it is, to be read from the floor
        yield f"bay{k}", words([f"C {k}"], STENCIL, 190, (206, 202, 186), much=0.10, spread=2)
    yield "tree2", card(340, 440, tree_drawn)
    yield "h_tree", words(["how it was.  N."], PEN, 90, (40, 48, 96), much=0.1)


def commons_floor():
    """What is written on the commons' floor, seats and tables: a lid that says to be left, three small numbers, what is
    under each seat, how a pane comes out, and what cups left."""
    want = {"stay", "splash", "rings1", "rings2", "tag3", "tag7", "tag8"}
    yield from ((name, img) for name, img in quarters() if name in want)
    for name, text in (("blankets", "BLANKETS"), ("cushions", "CUSHIONS  1 OF 3"), ("games", "GAMES  CARDS")):
        yield name, words([text], STENCIL, 84, (58, 62, 62), much=0.30, spread=2)
    yield "chain", plate(["Hang the chain across", "whenever the leaf is open"], CREAM, BLACK, 40, "WHEEL ROOM", much=0.02)
    yield "pane", plate(["Turn the clips, lift it out", "Wash it flat. Never the one behind"], CREAM, BLACK, 40, "HAND PANE", much=0.02)


def damp_mark(seed, w=520, h=520):
    """Where wet came through behind a panel and dried, more than once: hardly a tint inside, brown and thin at each edge it reached, and nowhere round."""
    q = np.random.default_rng(seed)
    x, y = np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h))
    a = np.arctan2(y, x)
    ragged = sum(q.normal() / k ** 0.9 * np.sin(a * k + q.uniform(0, 6.28)) for k in range(2, 16))
    ragged = 0.13 * ragged / np.abs(ragged).max()
    fine = 0.07 * (noise(w, h, 40, 2) - 0.5) + 0.03 * (noise(w, h, 9) - 0.5)
    alpha, patchy = np.zeros((h, w)), np.clip(noise(w, h, 60, 2) * 1.7 - 0.35, 0.05, 1)
    for size, dx, dy, much in ((0.78, 0.0, 0.0, 0.62), (0.52, q.uniform(-0.14, 0.14), 0.12, 0.50)):
        d = np.hypot((x - dx) * q.uniform(0.95, 1.35), y - dy) - size - ragged * size * 1.3 - fine
        inside = np.clip(-d / 0.02, 0, 1)
        alpha = np.maximum(alpha, inside * (0.13 + 1.25 * much * np.exp(np.minimum(d, 0) / 0.035) * patchy))
    alpha *= np.clip((1 - np.maximum(np.abs(x), np.abs(y))) / 0.06, 0, 1)
    tone = np.array([92, 68, 40]) + (noise(w, h, 24)[..., None] - 0.5) * 26
    return Image.fromarray(np.dstack([np.broadcast_to(tone, (h, w, 3)), alpha * 255]).astype(np.uint8), "RGBA")


def burnt(seed, w=620, h=270):
    """Paint along a weld, seen from the cold side: soot where the metal glowed, blisters, and further out only yellowed. The same at both ends, so
    that one length can follow another."""
    q = np.random.default_rng(seed)
    x, y = np.meshgrid(np.arange(w), np.linspace(-1, 1, h))
    way = np.zeros(w)  # how ragged its edge is, along it
    for k in range(3, 40):
        way += q.normal() / k ** 0.7 * np.sin(x[0] / w * 2 * np.pi * k + q.uniform(0, 6))
    way = way / np.abs(way).max() * np.minimum(1, np.minimum(np.arange(w), w - np.arange(w)) / 40)
    off = np.abs(y) / (1 + 0.26 * way) + 0.10 * (noise(w, h, 26) - 0.5)
    soot, brown = np.clip((0.46 - off) / 0.16, 0, 1), np.clip((0.95 - off) / 0.55, 0, 1)
    spots = (noise(w, h, 13, 2) > 0.62) & (off < 0.72) & (off > 0.36)
    a = np.maximum(soot * 0.94, np.maximum(brown ** 1.5 * 0.55, spots * 0.75))
    tone = soot[..., None] * np.array([20, 19, 18]) + (1 - soot[..., None]) * np.array([84, 62, 38])
    tone = np.where(spots[..., None], np.array([44, 36, 28]), tone)
    return Image.fromarray(np.dstack([tone, a * 255]).astype(np.uint8), "RGBA")


def scuffed():
    """Where a toe goes under a door to open it: a few soft streaks of rubber, all much the same way, and no more than that."""
    img = Image.new("RGBA", (760, 460), (0, 0, 0, 0))
    for k in range(16):
        one = Image.new("RGBA", img.size, (0, 0, 0, 0))
        x, y, a = random.gauss(380, 120), random.gauss(230, 60), random.gauss(0.10, 0.12)
        long, wide = random.uniform(30, 110), random.uniform(5, 18)
        ImageDraw.Draw(one).line([(x - long * np.cos(a), y - long * np.sin(a)), (x + long * np.cos(a), y + long * np.sin(a))], fill=(34, 33, 31, random.randint(30, 90)), width=int(wide))
        img = Image.alpha_composite(img, one.filter(ImageFilter.GaussianBlur(random.uniform(3, 8))))
    return img


def frosted(seed, w=420, h=360):
    """Where ice stood and melted: one faint edge, where the last of the water stopped, and a little dulled inside it."""
    q = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    n = noise(w, h, 110, 5)
    d = np.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2)) + (n - 0.5) * 0.75 + q.normal(0, 0.02)
    part = np.clip((noise(w, h, 90) - 0.42) * 5, 0, 1)
    a = np.exp(-((d - 0.62) / 0.022) ** 2) * 0.20 * part + np.clip((0.62 - d) * 4, 0, 1) * 0.05
    img = np.zeros((h, w, 4), np.uint8)
    img[..., :3] = (150, 148, 138)
    img[..., 3] = np.clip(a, 0, 0.3) * 255
    return Image.fromarray(img)


def lane(seed, w=980, h=450):
    """Two metres of a sheet floor that everybody walked one way along: no shine left, and drawn over from end to end. Its edges are nowhere."""
    q = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    across, along = np.abs(y - h / 2) / (h / 2) + (noise(w, h, 170, 5) - 0.5) * 0.5, np.abs(x - w / 2) / (w / 2) + (noise(w, h, 210, 5) - 0.5) * 0.10
    soft = np.clip((0.78 - across) / 0.55, 0, 1) * np.clip((0.95 - along) / 0.24, 0, 1)
    soft = soft * soft * (3 - 2 * soft)
    lines = Image.new("RGBA", (w, h), (139, 122, 103, 0))
    pen = ImageDraw.Draw(lines)
    for k in range(900):
        u, v, long, turn = q.uniform(0, w), q.normal(h / 2, h * 0.17), q.uniform(14, 90), math.radians(q.normal(0, 9))
        pen.line((u, v, u + long * math.cos(turn), v + long * math.sin(turn)), fill=(160, 143, 122, int(q.uniform(90, 160))), width=int(q.uniform(1, 3)))
    a = np.asarray(lines.filter(ImageFilter.GaussianBlur(0.9)), np.float32).copy()
    bloom = 0.30 + 0.30 * noise(w, h, 40)
    a[..., 3] = np.clip(np.maximum(a[..., 3], bloom * 255), 0, 255) * soft
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def rubbed(seed, w=460, h=340, bloom=1.0):
    """Where boots turned on a sheet floor, year after year: its shine gone to a pale bloom, fine arcs scratched round and round, and black heel marks."""
    q = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2)) + (noise(w, h, 120, 5) - 0.5) * 0.35
    soft = np.clip((0.95 - d) * 1.5, 0, 1)
    soft = soft * soft * (3 - 2 * soft)  # with no edge one could draw a line along
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = (150, 148, 132)
    img[..., 3] = soft * (0.12 + 0.24 * noise(w, h, 24)) * bloom * 255
    out = Image.fromarray(img.astype(np.uint8))
    lines = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pen = ImageDraw.Draw(lines)
    for k in range(120):
        r, at_ = q.uniform(40, 420), q.uniform(0, 360)
        cx, cy = w / 2 + q.normal(0, 60), h / 2 + q.normal(0, 50)
        dark = k % 7 == 0
        pen.arc((cx - r, cy - r, cx + r, cy + r), at_, at_ + q.uniform(4, 26), fill=(26, 25, 23, int(q.uniform(50, 120))) if dark else (170, 164, 144, int(q.uniform(30, 90))), width=int(q.uniform(3, 8)) if dark else 1)
    keep = np.asarray(lines.filter(ImageFilter.GaussianBlur(0.7)), np.float32).copy()
    keep[..., 3] *= soft
    out.alpha_composite(Image.fromarray(keep.astype(np.uint8)))
    return out


def rolled(seed, much, w=900, h=44):
    """What a hard rubber wheel leaves on a deck: black, most along the two edges of the tread, and only where the plate stood up to meet it."""
    q = np.random.default_rng(seed)
    y = np.abs(np.arange(h, dtype=np.float32) - (h - 1) / 2) / (h / 2)
    across = np.clip((1 - y) * 6, 0, 1) * (0.55 + 0.45 * np.exp(-((y - 0.68) / 0.16) ** 2))
    along = np.interp(np.arange(w), np.linspace(0, w, 19), q.uniform(0.12, 1.0, 19)).astype(np.float32)
    grain_ = np.clip((noise(w, h, 9, 3) - 0.36) * 4, 0, 1) * (0.5 + 0.5 * noise(w, h, 60))
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = (24, 23, 21)
    img[..., 3] = np.minimum(0.86, across[:, None] * along[None] * (0.35 + 0.65 * grain_) * much) * 255
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def number(n, colour, much, size=230):
    """A figure as big as a hand, cut out of card with one bridge left in it and dabbed round: seen from far off, and worn off fine."""
    f = font(BOLD, size)
    b = f.getbbox(str(n))
    img = Image.new("L", (b[2] - b[0] + 16, b[3] - b[1] + 16), 0)
    d = ImageDraw.Draw(img)
    d.text((8 - b[0], 8 - b[1]), str(n), font=f, fill=255)
    d.line([(0, img.height * 0.5), (img.width, img.height * 0.5)], fill=0, width=5)
    img = img.filter(ImageFilter.GaussianBlur(1.6))
    out = Image.new("RGBA", img.size, (*colour, 255))
    out.putalpha(img)
    return worn(out, much, 14)


def sign(n):
    """A hoop's number on enamel, black on cream, to be read down the aisle from the door."""
    img = Image.new("RGBA", (300, 300), (*CREAM, 255))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((9, 9, 290, 290), 16, outline=(*BLACK, 255), width=7)
    f = font(BOLD, 290 if n < 10 else 250)
    b = f.getbbox(str(n))
    d.text((150 - (b[0] + b[2]) / 2, 150 - (b[1] + b[3]) / 2), str(n), font=f, fill=(*BLACK, 255))
    a = Image.new("L", img.size, 0)
    ImageDraw.Draw(a).rounded_rectangle((0, 0, 299, 299), 22, fill=255)
    img.putalpha(a)
    return worn(img, -0.30, 60)


def legend(names, w=900, h=62):
    """What is cut into the strip over a row of switches, and filled with paint."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d, f = ImageDraw.Draw(img), font(BOLD, 40)
    for k, t in enumerate(names):
        x = (k + 0.5) * w / len(names)
        d.text((x - f.getbbox(t)[2] / 2, 4), t, font=f, fill=(*BLACK, 255))
    return worn(img, -0.30, 60)


def almanac():
    """A month torn off a printer, days struck through as far as the ninth."""
    img = Image.new("RGBA", (300, 250), (196, 188, 164, 255))
    d, f, g = ImageDraw.Draw(img), font(BOLD, 34), font(TEXT, 25)
    d.text((16, 8), "MAY", font=f, fill=(*BLACK, 255))
    d.line([(14, 50), (286, 50)], fill=(*BLACK, 255), width=2)
    for k in range(31):
        x, y = 18 + (k % 7) * 39, 58 + (k // 7) * 37
        d.text((x, y), str(k + 1), font=g, fill=(*BLACK, 255))
        if k < 9:
            d.line([(x - 3, y + 25 + random.randint(-2, 2)), (x + 25, y + 5 + random.randint(-2, 2))], fill=(44, 50, 104, 255), width=3)
    return worn(img, -0.20, 120)


def plotted(seed, title, w=300, h=400):
    """A sheet out of a printer: ruled faintly, a line that comes down for days and lies flat, and what somebody wrote beside it."""
    q = random.Random(seed)
    img = Image.new("RGBA", (w, h), (198, 193, 176, 255))
    d = ImageDraw.Draw(img)
    for k in range(1, 12):
        d.line([(24, 60 + k * 24), (w - 20, 60 + k * 24)], fill=(172, 168, 152, 255), width=1)
        d.line([(24 + k * 21, 60), (24 + k * 21, 350)], fill=(176, 172, 156, 255), width=1)
    d.text((24, 18), title, font=font(BOLD, 28), fill=(*BLACK, 255))
    for c in range(3):
        pts = [(24 + t * 2.5, 80 + 235 * (1 - np.exp(-t / (22 + c * 12))) + c * 7 + q.uniform(-2, 2)) for t in range(101)]
        d.line(pts, fill=((40, 40, 42), (90, 60, 40), (60, 66, 96))[c] + (255,), width=2)
    d.text((110, 120), q.choice(("4 days, 6 h", "slow again", "good one")), font=font(PEN, 46), fill=(40, 48, 96, 255))
    return worn(img, 0.12, 120)


def listed(head, rows, w=330, size=30, much=0.12):
    """A list somebody ruled by hand and others wrote in."""
    img = Image.new("RGBA", (w, 70 + len(rows) * int(size * 1.35)), (202, 198, 184, 255))
    d = ImageDraw.Draw(img)
    d.text((18, 8), head, font=font(BOLD, 36), fill=(*BLACK, 255))
    for k, r in enumerate(rows):
        y = 58 + k * int(size * 1.35)
        d.line([(14, y + size * 1.2), (w - 14, y + size * 1.2)], fill=(150, 146, 132, 255), width=1)
        for i, x in enumerate(r):
            d.text((18 + i * (w - 30) / len(r) + random.randint(0, 6), y - 6 + random.randint(-2, 3)), x, font=font(PEN, int(size * 1.35)), fill=random.choice(((40, 48, 96), (46, 44, 42), (92, 40, 34))) + (255,))
    return worn(img, much, 120)


def plant():
    """What is written round the long fire. Nine people minded it, three at a time, and most of what they did was to keep it cold."""
    yield "deck", words(["DECK 0  FR 156-208", "MAIN"], STENCIL, 104, CREAM, much=0.5, spread=3)
    for k in range(1, 12):
        yield f"qd{k}", plate([f"Hoop {k}. Opens the string", "if it warms. Do not reset twice."], CREAM, BLACK, 26, f"QD-{k}", rim=False)
        yield f"box{k}", plate(["40 kA. Wait ten minutes", "after the string is open."], YELLOW, BLACK, 24, f"HOOP {k}", rim=False)
    for n in range(156, 210, 2):
        yield f"fr{n}", words([f"FR {n}"], STENCIL, 50, CREAM, much=0.5, spread=1)
    yield "magnet", plate(["No tools, no loose steel,", "no pacemakers past the line"], YELLOW, BLACK, 44, "STRONG MAGNETS")
    yield "clear", words(["KEEP CLEAR OF RING"], STENCIL, 76, YELLOW, much=0.42, spread=2)
    yield "gas", plate(["It takes the air from the top down.", "Keep low. Walk. Do not go back."], YELLOW, BLACK, 38, "COLD GAS")
    yield "burns", plate(["The bare pipe takes skin off"], CREAM, BLACK, 32, "COLD")
    yield "nocut", plate(["DO NOT CUT"], (186, 182, 170), RED, 50, "COLD LINE")
    yield "sets", plate(["Escape sets, 6", "Ten minutes each"], (46, 92, 66), WHITE, 38, "AIR")
    yield "watchair", plate(["Under 18, leave by the fore door"], CREAM, BLACK, 32, "AIR WATCH")
    yield "string", plate(["Hoops 1 to 11, in one line", "Shut the string down from the desk,", "not here"], CREAM, BLACK, 32, "STRING SUPPLY")
    yield "dump", plate(["Takes the string when it opens", "Hot for an hour after"], CREAM, BLACK, 32, "STRING DUMP")
    yield "bake", plate(["Jacket heaters, vessel 1 to 11", "150 C. Never with the hoops cold"], CREAM, BLACK, 32, "BAKE")
    yield "vac", plate(["Vessel and jackets"], CREAM, BLACK, 32, "VACUUM")
    yield "survey", plate(["Do not paint, do not lean on"], CREAM, BLACK, 24, "SURVEY POINT", rim=False)
    yield "bus", plate(["String return, 40 kA", "Bare metal. Keep off."], RED, WHITE, 38, "LIVE")
    yield "beam", plate(["Beam trunk. 900 kV when it fires"], RED, WHITE, 34, "KEEP OUT FROM UNDER")
    yield "maker", plate(["Hoop, 40 kA  28 t", "Cold mass 19 t", "Tay Forge, Dundee  2291"], (150, 152, 150), BLACK, 26, "LF-11")
    yield "pumpmaker", plate(["Cold pump, 2 off", "Oil: none. Ever."], (150, 152, 150), BLACK, 28, "CP-2")
    yield "full", plate(["Read the glass, not the label"], CREAM, BLACK, 32, "FUEL")
    yield "dt", words(["D"], BOLD, 150, BLACK, much=0.2, spread=2)
    yield "tt", words(["T"], BOLD, 150, BLACK, much=0.2, spread=2)
    yield "lift", plate(["4 lifting points", "Never by the box"], YELLOW, BLACK, 26, "28 t", rim=False)
    for name, text, g in (("cold_out", "COLD OUT", GREEN), ("cold_back", "COLD BACK", GREEN), ("breather", "BREATHER", (52, 84, 118)), ("dry", "DRY AIR", (52, 84, 118)), ("heat", "WARM OUT", (92, 62, 40))):
        yield name, arrow(text, g, size=40)
    for k in range(1, 13):
        yield f"tag{k}", plate([f"{random.choice('CLQV')}{random.randint(1, 11)}-{random.randint(10, 99)}"], random.choice((CREAM, CREAM, YELLOW)), BLACK, 26, rim=False)
    yield "note_ok", words(["leak test ok 14/3  R."], PEN, 62, (40, 48, 96), much=0.1)
    yield "note_ok2", words(["ok  B."], PEN, 74, (46, 44, 42), much=0.1)
    yield "note_leaks", words(["this one leaks. only a bit"], HAND, 44, (52, 50, 46), much=0.3)
    yield "note_slow", words(["slowest. every time"], HAND, 44, (150, 142, 120), much=0.3)
    yield "note_seven", words(["not this one"], HAND, 60, (40, 40, 40), much=0.25)
    yield "note_tape", plate(["TEMPORARY", "april"], (182, 170, 132), (34, 40, 84), 42, rim=False, much=0.2)
    yield "note_warm", words(["shut the curtain", "it costs us 2 kW"], PEN, 58, (46, 44, 42), gap=0.8, much=0.1)
    yield "plot1", plotted(3, "COOLDOWN 41")
    yield "plot2", plotted(5, "COOLDOWN 44")
    yield "roster", listed("WATCH", [("A", "Ros", "Ito", "Bek"), ("B", "Oke", "Lund", "Ama"), ("C", "Teo", "Vik", "June"), ("", "swap?", "", "no")])
    yield "tea", listed("CUPS", [("Ito", "IIII II"), ("Ros", "IIII IIII"), ("June", "III"), ("Bek", "owes 4")], 230, 26)
    yield "tally", tally(11).resize((490, 154), Image.LANCZOS)
    yield "arc", scorched()
    yield "kick", kicked(0.10, 0.5).resize((456, 276), Image.LANCZOS)
    yield "edge", bars(1500, 70, 54)
    for k in range(1, 4):
        yield f"wept{k}", wept(k + 20)
    yield "spilt1", spilt(8)
    yield "spilt2", spilt(9)
    yield "ring1", frosted(4)
    yield "ring2", frosted(6)
    for k in range(1, 12):
        yield f"walk{k}", number(k, CREAM, 0.26 if k != 4 else 0.04)  # that one came out worn past reading
        yield f"num{k}", sign(k)
    yield "rub1", rubbed(3)
    yield "rub2", rubbed(5)
    yield "toggles", legend(["VESSEL", "PUMPS", "BAKE", "STRING", "GUNS", "BELL"])
    yield "deskmaker", plate(["Watch desk, 1 off", "Tay Forge, Dundee  2291"], (150, 152, 150), BLACK, 26, "WD-1")
    yield "cab", plate(["1 lamp   2 heater   3 air", "4 glass   5 kettle  no"], CREAM, BLACK, 32, "CAB")
    yield "dress", plate(["Dressings. Cold burns: warm", "water, never hands"], (46, 92, 66), WHITE, 32, "FIRST AID")
    yield "drill", plate(["1  Mask on, ten minutes", "2  Everybody out by the fore door", "3  Shut it. Count nine.", "4  Nobody goes back for a coat"], CREAM, BLACK, 32, "IF THE COLD LETS GO")
    yield "almanac", almanac()
    yield "wheel", rolled(11, 1.5)
    yield "wheelturn", rolled(12, 2.4)
    yield "logbook", plate(["Hoops 1 to 11, every hour", "from 3 February", "to"], CREAM, BLACK, 30, "WATCH LOG 44", much=0.1)
    for k, (word, n) in enumerate((("LOG", 38), ("LOG", 41), ("LOG", 44), ("OIL", 6), ("BAKE", 12)), 1):
        yield f"spine{k}", plate([word], CREAM, BLACK, 24, str(n), rim=False, much=0.12)


def sides():
    """What is written down the sides of Mill Hall 4: what a thing is and how much it holds. Nothing that tells anybody what to do."""
    yield "deck", words(["DECK 2", "MILL HALL 4"], STENCIL, 190, CREAM, much=0.2, spread=4)
    for k, holds in enumerate((14, 13, 13, 10, 15, 13), 1):
        yield f"tank{k}", plate(["Mill coolant", f"{holds} cubic metres"], CREAM, BLACK, 40, f"SETTLING {k}", much=0.05)
    yield "main", words(["MILL COOLANT, COLD"], STENCIL, 96, CREAM, much=0.35, spread=3)
    yield "hands1", palmed(71, wide=0.42, clear=2)
    yield "hands2", palmed(72, wide=0.42, clear=1)
    yield "boots", kicked(0.10, 0.5).resize((456, 276), Image.LANCZOS)
    yield "fan", plate(["Hall extract", "48 cubic metres a second"], CREAM, BLACK, 38, "HX")
    yield "purge", plate(["Nitrogen, 5 bottles", "Lays dust that has caught"], CREAM, BLACK, 38, "N2")
    yield "pumps", plate(["Hall extract fan", "Starter and brake"], CREAM, BLACK, 38, "HX-S")
    yield "stirs", plate(["Hall supply fan", "Starter and brake"], CREAM, BLACK, 38, "HS-S")
    yield "lifts", plate(["Welding set, 400 A", "Back to bay 9 when done"], CREAM, BLACK, 38, "W-3")
    yield "doors", plate(["Side door 2", "Bolts and seal heater"], CREAM, BLACK, 38, "D-2")
    yield "warm", plate(["Walk heaters", "Pipe trace, bays 5 to 12"], CREAM, BLACK, 38, "WH-3")
    yield "cleared", words(["CLEARED FOR MILL 4", "PLANT TO FOLLOW"], STENCIL, 110, CREAM, much=0.16, spread=3)
    yield "trunk", plate(["Extract trunk, 1.2 m", "Dust door: look every 10 days"], CREAM, BLACK, 38, "HX-T")
    yield "trunk2", plate(["Supply trunk, 1.2 m", "Dust door: look every 10 days"], CREAM, BLACK, 38, "HS-T")
    yield "sheet_a", plate(["Side sheet, 21 kg", "Two to lift it"], CREAM, BLACK, 38, "P-6A", much=0.1)
    yield "sheet_b", plate(["Side sheet, 40 kg", "Two to lift it"], CREAM, BLACK, 38, "P-6B", much=0.1)
    yield "switch", plate(["Frame lights, bay 7", "Hand lamp sockets, 24 V"], CREAM, BLACK, 38, "L-7", much=0.08)
    yield "drum_a", plate(["Bearing grease", "180 kg"], CREAM, BLACK, 38, "G-2", much=0.1)
    yield "drum_b", plate(["Damper oil", "200 litres"], CREAM, BLACK, 38, "O-5", much=0.12)
    yield "drum_c", plate(["Bearing grease", "180 kg"], CREAM, BLACK, 38, "G-2", much=0.14)
    yield "case_a", plate(["Filter cloths, hall fan", "24 to a case"], CREAM, BLACK, 38, "F-11", much=0.1)
    yield "case_b", plate(["Flange rings, 200", "50 to a case"], CREAM, BLACK, 38, "R-4", much=0.1)
    yield "case_c", plate(["Lamp tubes, roof", "Glass: this way up"], CREAM, BLACK, 38, "L-1", much=0.1)
    yield "outof", plate(["Header 2 open", "Blanked at both ends"], YELLOW, BLACK, 48, "OUT OF USE", much=0.2)
    yield "spares", words(["PIPE 100 TO 400   FLANGES   VALVES   LAGGING"], STENCIL, 90, CREAM, much=0.3, spread=2)


def trodden(seed, w=620, h=470):
    """Where two feet stood for years: the coat gone through in the middle, a worn rim round it, and dirt trodden out past that."""
    q = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    n, fine = noise(w, h, 120), noise(w, h, 9, 3)
    d = np.hypot((x - w * 0.5) / (w * 0.40), (y - h * 0.52) / (h * 0.38)) + (n - 0.5) * 0.9 + (fine - 0.5) * 0.45 + q.uniform(-0.03, 0.03)
    bare, rim = np.clip((0.62 - d) * 7, 0, 1), np.exp(-((d - 0.72) / 0.09) ** 2)
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = np.array((118, 118, 114)) * bare[..., None] + np.array((92, 86, 74)) * (1 - bare)[..., None]
    img[..., 3] = np.clip(bare * (0.40 + 0.35 * noise(w, h, 22, 3)) + rim * 0.40 + np.clip(1.05 - d, 0, 1) * 0.18, 0, 0.9) * 255
    edge = np.clip(np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 25, 0, 1)
    img[..., 3] *= edge
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def leaned(seed, tone, w=700, h=240):
    """What she leaned on left its paint on her: long, dry, all one way, and scratched to metal where it hurt."""
    q = random.Random(seed)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for k in range(90):
        one = Image.new("RGBA", img.size, (0, 0, 0, 0))
        x, y, long, a = q.gauss(w / 2, w * 0.13), q.gauss(h / 2, h * 0.16), q.uniform(20, w * 0.30), q.gauss(0.03, 0.05)
        c = (168, 168, 164) if k > 74 else tuple(int(v * q.uniform(0.85, 1.05)) for v in tone)
        ImageDraw.Draw(one).line([(x - long * np.cos(a), y - long * np.sin(a)), (x + long * np.cos(a), y + long * np.sin(a))], fill=(*c, q.randint(60, 200)), width=int(q.uniform(1, 9)))
        img = Image.alpha_composite(img, one)
    a = np.asarray(img).astype(np.float32)
    a[..., 3] *= np.clip((noise(w, h, 30) - 0.32) * 5, 0, 1)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def handled(seed, w=300, h=300):
    """Skin grease and dirt round what hands went to."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2)) + (noise(w, h, 60) - 0.5) * 0.7
    img = np.zeros((h, w, 4), np.uint8)
    img[..., :3] = (66, 58, 46)
    img[..., 3] = np.clip((0.95 - d) * 0.7, 0, 0.42) * np.clip(np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 30, 0, 1) * (0.5 + noise(w, h, 12, 3)) * 255
    return Image.fromarray(img)


def palmed(seed, w=300, h=300, wide=0.40, clear=None):
    """A door that was pushed open by the flat of a hand some thousands of times: one brown bloom of all of them in the middle, and round its edge, where
    fewer came down, hands one can make out. `w` dots are `wide` metres. `clear`: how many of those there are, and they lean one way as an arm does; more
    of them, turned every way, look like one hand with a dozen fingers."""
    q, m = random.Random(seed), w / wide * 2
    all_ = np.zeros((h * 2, w * 2), np.float32)
    for k in range(46):
        one = Image.new("L", (w * 2, h * 2), 0)
        pen, out = ImageDraw.Draw(one), k % 7 == 0 if clear is None else k < clear
        a, s = math.radians(q.gauss(-18, 26)), q.uniform(0.86, 1.08) * m
        cx, cy = w + q.gauss(0, 0.075 if out else 0.036) * m, h + q.gauss(0, 0.075 if out else 0.040) * m
        if clear is not None:
            if out:
                a, cx, cy = math.radians(-14 - 9 * k + q.uniform(-3, 3)), w + (-0.050 + 0.105 * k) * m, h + (-0.030 + 0.070 * k) * m
            else:
                cx, cy = w + q.gauss(0.004, 0.026) * m, h + q.gauss(0.010, 0.030) * m
        spot = lambda x, y: (cx + (x * math.cos(a) - y * math.sin(a)) * s, cy + (x * math.sin(a) + y * math.cos(a)) * s)
        blob = lambda x, y, r: pen.ellipse((spot(x, y)[0] - r * s, spot(x, y)[1] - r * s, spot(x, y)[0] + r * s, spot(x, y)[1] + r * s), fill=255)
        for x, y, r in ((-0.020, 0.026, 0.019), (0.022, 0.020, 0.017), (0.016, 0.034, 0.013), (-0.026, 0.004, 0.013), (-0.028, -0.010, 0.010), (-0.010, -0.014, 0.010), (0.010, -0.013, 0.010), (0.027, -0.007, 0.010)):
            blob(x, y, r)
        for x, lean, long_ in ((-0.031, -0.16, 0.062), (-0.010, -0.04, 0.072), (0.012, 0.06, 0.068), (0.033, 0.18, 0.052), (0.048, 1.0, 0.040)):
            foot = 0.026 if lean < 0.9 else -0.012
            for j, r in enumerate((0.0076, 0.0072, 0.0082)):  # each length of a finger comes down by itself, and the tip of it hardest
                for t in (-0.0055, 0.0, 0.0055) if j < 2 else (-0.003, 0.002):
                    d = foot + long_ * (j + 0.35) / 3 + t
                    blob(x + math.sin(lean) * d, -math.cos(lean) * d, r - abs(t) * 0.25)
        soft = np.asarray(one.filter(ImageFilter.GaussianBlur(0.0036 * m)), np.float32) / 255
        soft = np.clip((soft - 0.28) / 0.50, 0, 1) if out else np.asarray(one.filter(ImageFilter.GaussianBlur(q.uniform(5, 9) if clear is None else q.uniform(17, 26))), np.float32) / 255
        soft = soft * (0.35 + 0.65 * noise(w * 2, h * 2, 70, 3)) if out else soft  # a hand is never flat on a door all over
        all_ = 1 - (1 - all_) * (1 - soft * (q.uniform(0.18, 0.32) if out else q.uniform(0.015, 0.045)))
    drags = Image.new("L", (w * 2, h * 2), 0)
    pen = ImageDraw.Draw(drags)
    for _ in range(5):  # and some slid off it, all four fingers together
        a, x0, y0, long_ = math.radians(q.gauss(28, 14)), w + q.gauss(0, 0.05) * m, h + q.gauss(0.01, 0.05) * m, q.uniform(0.05, 0.11) * m
        for k in range(4):
            x1, y1 = x0 + k * 0.021 * math.cos(a) * m, y0 - (k * 0.021 * math.sin(a) + 0.006 * (k % 3)) * m
            much, far = q.randint(26, 58), q.uniform(0.7, 1.1)
            for j in range(30):  # hard where it came down, and thinner as it goes
                t = j / 29
                cx, cy, r_ = x1 + math.sin(a) * long_ * t * far, y1 + math.cos(a) * long_ * t * far, 0.0062 * m * (1 - 0.6 * t)
                pen.ellipse((cx - r_, cy - r_, cx + r_, cy + r_), fill=int(much * (1 - t) ** 0.8))
    all_ = 1 - (1 - all_) * (1 - np.asarray(drags.filter(ImageFilter.GaussianBlur(3)), np.float32) / 255)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    a = np.asarray(Image.fromarray((all_ * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS), np.float32) / 255
    a *= np.clip(np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 16, 0, 1) * (0.70 + 0.5 * noise(w, h, 10, 3))
    img = np.dstack([np.full((h, w), v, np.float32) for v in (62, 52, 40)] + [np.clip(a, 0, 0.72) * 255])
    return Image.fromarray(img.astype(np.uint8))


def dray():
    """What is written in the tender and on her. Two people worked her, and most of it is about a load that must not shift."""
    yield "name", words(["HARROW", "TENDER"], STENCIL, 200, (58, 60, 60), much=0.55, spread=4)
    yield "number", words(["T 2"], STENCIL, 330, (58, 60, 60), much=0.5, spread=5)
    yield "nostep", words(["NO STEP"], STENCIL, 60, (150, 60, 40), much=0.5, spread=2)
    yield "jets", plate(["Stand off 5 m"], CREAM, RED, 44, "JETS", rim=False)
    yield "fuel", words(["OXYGEN"], STENCIL, 90, (58, 60, 60), much=0.45, spread=3)
    yield "burn", words(["METHANE"], STENCIL, 90, (150, 146, 130), much=0.45, spread=3)
    yield "way", plate(["Turn to open", "Nine seconds. Do not force."], CREAM, BLACK, 34, "HATCH")
    yield "lead", plate(["Earth her here first"], YELLOW, BLACK, 32)
    yield "sling", plate(["Arm, 4 t"], YELLOW, BLACK, 50)
    yield "load", words(["4 t MAX"], STENCIL, 170, CREAM, much=0.42, spread=3)
    for k in range(1, 5):
        yield f"rail{k}", words([str(k)], STENCIL, 90, CREAM, much=0.4, spread=2)
    yield "straps", words(["COUNT THE STRAPS"], HAND, 88, (40, 40, 40), much=0.25)
    yield "twelve", words(["12 out", "12 back"], PEN, 120, (40, 48, 96), gap=0.75, much=0.1)
    yield "lash", plate(["Lash to the rails, not the pipes", "Two straps each way", "No load past the line"], CREAM, BLACK, 34, "CARGO")
    yield "leak", plate(["Patches 6, mallet, paste", "Find it with smoke, not fingers"], GREEN, WHITE, 34, "LEAK KIT")
    yield "fire", plate(["Inert gas. Mask on first"], CREAM, RED, 36, "FIRE")
    yield "box", plate(["Lamps, hatch, floor"], CREAM, BLACK, 30, "DB-T2", rim=False)
    yield "gear", plate(["Hatch gear", "Grease every tenth trip"], CREAM, BLACK, 28, "HG-1", rim=False)
    yield "air", arrow("AIR", (52, 84, 118), size=44)
    yield "hot", arrow("WARM OUT", (92, 62, 40), size=40)
    yield "plant", plate(["The pipes take skin off", "No one sleeps in here"], YELLOW, BLACK, 36, "14 kW, ALWAYS")
    yield "badge", plate(["Badge on before", "you open the door"], CREAM, BLACK, 30, "BADGES", rim=False)
    for k in range(1, 45):
        yield f"b{k}", words([str(k)], TEXT, 54, (70, 68, 62), much=0.3)
    yield "scrub", plate(["Change both every 40 man hours", "Cold to the hand is finished"], CREAM, BLACK, 26, "AIR BOX", rim=False)
    yield "hose1", plate(["1"], (52, 84, 118), WHITE, 40, rim=False)
    yield "hose2", plate(["2"], (150, 38, 26), WHITE, 40, rim=False)
    yield "cast", listed("CAST OFF", [("hatch", "x"), ("line", "x"), ("straps  12", "x"), ("air  2 h", "x"), ("tell them", "")], 270, 30)
    yield "trips", listed("TRIPS", [("41", "Ito", "9 t"), ("42", "Ama", "8 t"), ("43", "Ito", "8 t"), ("44", "Ama", "people"), ("45", "", "")], 330, 30)
    yield "dead", plate(["DEAD", "use the left one"], (182, 170, 132), (34, 40, 84), 60, rim=False, much=0.2)
    yield "cup", words(["Ito's. hands off"], PEN, 70, (40, 48, 96), much=0.1)
    yield "head", words(["head!"], HAND, 90, (160, 52, 34), much=0.3)
    yield "home", words(["home is behind you"], PEN, 92, (52, 52, 52), much=0.12)
    yield "maker", plate(["Work tender  hull 2 of 2", "Dry 21 t   load 18 t", "Tay Forge, Dundee  2290"], (150, 152, 150), BLACK, 30, "WT-9")
    for k in range(1, 9):
        yield f"tag{k}", plate([f"{random.choice('ABDT')}{random.randint(1, 9)}-{random.randint(10, 99)}"], random.choice((CREAM, CREAM, YELLOW)), BLACK, 26, rim=False)
    yield "panel1", panel([["ROLL", "YAW", "PITCH", "HOLD"], ["JET 1", "JET 2", "JET 3", "JET 4"]])
    yield "panel2", panel([["PLANT", "FLOOR", "LAMPS", "HEAT"], ["AIR", "FAN", "VALVE", "VENT"]])
    yield "panel3", panel([["RANGE", "CLOSE", "DRIFT", "RING"], ["ARM", "FIRE", "SAFE", "PURGE"]])
    yield "panel4", panel([["PUMP 1", "PUMP 2", "CROSS", "DUMP"], ["LAMP A", "LAMP B", "DOCK", "RADIO"]])
    for k, row in {"00": "LAMPS 1|LAMPS 2|FLOOR|FAN|HEAT|PUMP 1|PUMP 2|RADIO", "01": "HATCH|ARM|HOIST|DOCK|VALVES|VENT|SPARE|SPARE",
                   "40": "JET 1|JET 2|JET 3|JET 4|JET 5|JET 6|JET 7|JET 8", "41": "ENGINE|IGNITE|TANK 1|TANK 2|GYRO 1|GYRO 2|EYE|SPARE"}.items():
        yield f"cb{k}", strip_of(row.split("|"))
    yield "seat", plate(["Lower it on to the ring", "Shut all three clamps", "Then the handle, up"], CREAM, BLACK, 30, "PLANT", rim=False)
    yield "fins", arrow("TO THE FINS", (92, 62, 40), size=54, much=0.12)
    yield "off", words(["METRES OFF"], TEXT, 60, (206, 204, 194), much=0.2)
    yield "closing", words(["METRES A SECOND"], TEXT, 60, (206, 204, 194), much=0.2)
    yield "warn", panel([["AIR", "HEAT", "FIRE", "HATCH"], ["PLANT", "JETS", "LINE", "VENT"]], 792, 420, BLACK, False)
    yield "tally", tally(8).resize((420, 132), Image.LANCZOS)
    yield "edge", bars(1100, 60, 46)
    yield "kick1", kicked().resize((560, 340), Image.LANCZOS)
    yield "kick2", kicked().resize((560, 340), Image.LANCZOS)
    yield "stood1", trodden(3)
    yield "stood2", trodden(5)
    yield "rub1", leaned(4, (178, 170, 148))
    yield "rub2", leaned(9, (178, 170, 148))
    yield "rub3", leaned(13, (44, 46, 48))
    yield "hand1", handled(3)
    yield "hand2", handled(8)


def strip_of(names, each=170, h=62, ink=(206, 204, 194)):
    """A strip of names, one over each of a row of things a hundred millimetres apart."""
    img = Image.new("L", (each * len(names), h), 0)
    f = font(BOLD, 44)
    for k, t in enumerate(names):
        ImageDraw.Draw(img).text(((k + 0.5) * each - f.getbbox(t)[2] / 2, 4), t, font=f, fill=235)
    out = Image.new("RGBA", img.size, (*ink, 255))
    out.putalpha(img)
    return worn(out, 0.10, 90)


def panel(rows, w=760, h=330, tone=(206, 204, 194), over=True):
    """The lettering of a board of switches: a word over each, and a fine line round every group; or one word in the middle of each lamp."""
    img = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(img)
    f = font(BOLD, 40)
    high = h / len(rows)
    for j, row in enumerate(rows):
        if over:
            d.rounded_rectangle((6, j * high + 6, w - 6, (j + 1) * high - 8), 12, outline=190, width=3)
        for i, t in enumerate(row):
            x = (i + 0.5) * w / len(row)
            d.text((x - f.getbbox(t)[2] / 2, j * high + (12 if over else high / 2 - 28)), t, font=f, fill=235)
    out = Image.new("RGBA", (w, h), (*tone[:3], 255))
    out.putalpha(img)
    return worn(out, 0.12, 120)


def mills():
    """On the mills themselves, the ring drive and its cabinet."""
    yield "drum", words(["MILL HALL 4   SHELL 60"], STENCIL, 170, CREAM, much=0.45, spread=4)
    yield "ring", plate(["Three phase, 48 pole, 5.6 MW", "Water in at 30 C"], CREAM, BLACK, 40, "RING DRIVE")
    yield "volts", plate(["3300 volts"], YELLOW, BLACK, 60, "LIVE BEHIND", much=0.16)
    yield "tested", plate(["Cores tested", "good to next refit"], (150, 162, 140), BLACK, 40, much=0.22)
    for k in (1, 2, 3):
        yield f"liners{k}", plate([f"MILL {k}   LININGS   SHELL SIDE"], CREAM, BLACK, 40, rim=False, much=0.2)
    yield "sparering", plate(["Ring drive, one length of eight", "Keep dry. Keep capped."], YELLOW, BLACK, 42, "SPARE", much=0.18)
    for k in (1, 2, 3):
        yield f"x{k}", plate([f"X{k}"], (206, 204, 196), BLACK, 120, rim=False, much=0.06)
    # Who made each machine, and which of them it is.
    tin = (150, 152, 150)
    yield "makerpilot", plate(["Gas pilot, 12 kW", "Tay Forge, Dundee  2288"], tin, BLACK, 34, "GP-12")
    yield "makergive", plate(["Fabricator, bed 1.2 m", "Larne Instrument Co  2290"], tin, BLACK, 34, "FB-3")
    yield "makerdrive", plate(["Ring drive panel, 3 phase", "Volta, Turku  2289"], (52, 60, 62), CREAM, 34, "RD-3300")
    yield "makercold", plate(["Mill coolant, 3 windows", "Tay Forge, Dundee  2288"], tin, BLACK, 34, "CW-3")
    yield "makermaw", plate(["Reclaim mouth, 4.4 m", "Heat paint only. HT 600", "Tay Forge, Dundee  2291"], tin, BLACK, 34, "RM-44")
    # And on the bulkhead under the landing.
    yield "tunnel", words(["PIPE TUNNEL"], STENCIL, 110, CREAM, much=0.3, spread=3)
    yield "seen", words(["holed 6 may", "plated 7 may   J.R."], HAND, 74, (188, 186, 176), much=0.3)
    yield "boots", kicked(0.10, 0.5).resize((456, 276), Image.LANCZOS)
    for k in range(1, 6):
        yield f"wept{k}", wept(k + 40, 240, 560)


def fern(seed, w=620, h=560):
    """Frost that has stood on cold plate: needles from many small places, thick where they meet, and nothing at the rim but a few."""
    q = random.Random(seed)
    img = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(img)
    hubs = [(q.gauss(w / 2, w * 0.25), q.gauss(h / 2, h * 0.21)) for _ in range(15)]
    lobes = [(q.uniform(0.10, 0.22), k, q.uniform(0, 6.283)) for k in (2, 3, 5)]
    for _ in range(2600):
        cx, cy = q.choice(hubs)
        a, r = q.uniform(0, 6.283), abs(q.gauss(0, 0.13)) * w
        x, y = cx + r * np.cos(a), cy + r * np.sin(a)
        far = np.hypot((x - w / 2) / (w * 0.46), (y - h / 2) / (h * 0.46))
        far *= 1.12 + sum(m * np.sin(k * np.arctan2(y - h / 2, x - w / 2) + t) for m, k, t in lobes)  # nowhere round
        if far > 1:
            continue
        long, lean = q.uniform(8, 46) * (1.1 - far * 0.6), a + q.gauss(0, 0.30)
        tone = int(q.uniform(50, 200) * (1 - far ** 3))
        ex, ey = x + long * np.cos(lean), y + long * np.sin(lean)
        d.line([(x, y), (ex, ey)], fill=tone, width=q.choice((1, 1, 2, 3)))
        for t in (0.3, 0.5, 0.7, 0.85):
            for s in (-1, 1):
                b, k = lean + s * 1.0, long * 0.34 * (1 - t * 0.6)
                px, py = x + (ex - x) * t, y + (ey - y) * t
                d.line([(px, py), (px + k * np.cos(b), py + k * np.sin(b))], fill=int(tone * 0.8), width=1)
    soft = np.asarray(img.filter(ImageFilter.GaussianBlur(16)), np.float32) * 0.75
    a = np.clip(np.asarray(img.filter(ImageFilter.GaussianBlur(0.7)), np.float32) + soft * (0.5 + noise(w, h, 60)), 0, 235)
    out = Image.new("RGBA", (w, h), (176, 188, 196, 255))
    out.putalpha(Image.fromarray(a.astype(np.uint8)))
    return out


def mess():
    """In the Kettle's passage and her mess. Six people's few plates, and over them what sixty more had to be told, or told each other."""
    yield "name", words(["KETTLE"], STENCIL, 200, (58, 60, 60), much=0.45, spread=4)
    yield "hatch", plate(["Winds by hand", "Shuts itself"], CREAM, BLACK, 34, "HATCH")
    yield "coldside", plate(["Bare metal here takes skin off", "Gloves"], YELLOW, BLACK, 34, "HATCH")
    yield "shut", plate(["The warm goes out by it"], CREAM, BLACK, 36, "KEEP SHUT")
    yield "leaf", words(["SHUT IT", "BEHIND YOU"], STENCIL, 120, (42, 40, 36), much=0.5, spread=3)
    yield "dryer", plate(["Made for six", "Takes 15 litres a day", "Empty it at noon"], CREAM, BLACK, 32, "AIR DRYER")
    yield "sixtysix", words(["66 of us, 160 litres", "wipe the ribs, every watch"], PEN, 110, (40, 48, 96), gap=0.78, much=0.12)
    yield "eleven", words(["wait here", "next six only"], HAND, 80, (40, 40, 40), gap=1.05, much=0.25)
    at_ = lambda m: f"{m // 60:02d}.{m % 60:02d}"
    yield "sittings", listed("SITTINGS, 40 MINUTES", [(str(k + 1), at_(320 + 40 * k), at_(800 + 40 * k), "" if k < 10 else "crew") for k in range(11)], 430, 34)
    yield "days", listed("RIBS, WIPE DOWN", [("6", "Marsh"), ("7", "Odile"), ("8", "Tom B."), ("window", "both boys"), ("duct", "Reyes")], 330, 34)
    yield "sixty", words(["sixty came in", "sixty went out"], PEN, 130, (52, 50, 48), gap=0.80, much=0.14)
    yield "head", words(["HEAD"], STENCIL, 90, (58, 60, 60), much=0.4, spread=2)
    yield "longway", plate(["30 m to the plant", "No heat in it. Coat on"], CREAM, BLACK, 34, "THE LONG WAY")
    yield "litre", plate(["a litre each", "at a meal", "count it"], (182, 170, 132), (34, 40, 84), 50, rim=False, much=0.2)
    yield "wipe", plate(["Wipe up floating water at once"], CREAM, BLACK, 32, rim=False)
    yield "hot", plate(["HOT"], (92, 62, 40), WHITE, 40, rim=False)
    yield "cold", plate(["COLD"], (52, 84, 118), WHITE, 40, rim=False)
    yield "oven", strip_of(["WARM", "FAN", "DOOR", "LAMP"], 170, 62)
    yield "waste", plate(["Bag it first. Shut it hard"], CREAM, BLACK, 30, "WASTE", rim=False)
    yield "keep", plate(["4 C", "No longer than it must be open"], CREAM, BLACK, 30, "COLD CHEST", rim=False)
    yield "drawer1", plate(["TRAYS"], CREAM, BLACK, 34, rim=False)
    yield "drawer2", plate(["KNIVES"], CREAM, BLACK, 34, rim=False)
    for k in range(1, 7):
        yield f"cup{k}", words([str(k)], BOLD, 60, (44, 44, 42), much=0.3)
        yield f"place{k}", words([str(k)], BOLD, 60, (206, 196, 168), much=0.35)
    for k, t in enumerate(["DRY FOOD 1", "DRY FOOD 2", "DRY FOOD 3", "TEA, SALT", "SOAP", "CLOTHS", "FILTERS", "DRY FOOD 4", "DRY FOOD 5", "LAMPS", "CUPS, SPOONS", "FIRST AID"]):
        yield f"case{k + 1}", plate([t], (190, 186, 172), BLACK, 30, rim=False, much=0.18)
    for k in range(1, 9):
        yield f"rib{k}", words([f"RIB {k}"], STENCIL, 60, (58, 60, 60) if k < 6 else CREAM, much=0.4, spread=1)
    yield "count", words(["66 x 2 1/2 = 165"], PEN, 80, (190, 178, 150), much=0.15)
    for k in range(1, 5):
        yield f"rime{k}", fern(k * 5 + 2)
    yield "scuff1", kicked(0.10, 0.5).resize((560, 340), Image.LANCZOS)
    yield "scuff2", leaned(21, (60, 56, 50))
    yield "drag1", trodden(23)
    yield "drag2", leaned(24, (150, 146, 134))
    yield "elbow1", handled(5)
    yield "elbow2", handled(11)
    for k in range(1, 5):
        yield f"creep{k}", creeping(k * 3 + 1)
    for k in range(1, 4):
        yield f"scrape{k}", scraped(k * 13)


def garden():
    """On the case of seed in the Kettle: what is in it, how many, and whose hands it was in. They had counted it, so they said so."""
    w, h, ink = 1240, 860, (34, 34, 32)
    img = Image.new("RGBA", (w, h), (146, 138, 117, 255))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((14, 14, w - 15, h - 15), 18, outline=(*ink, 255), width=6)
    d.text((62, 26), "SEED", font=font(BOLD, 190), fill=(*ink, 255))
    d.line([(62, 246), (w - 62, 246)], fill=(*ink, 255), width=5)
    for k, (what, many) in enumerate((("Wheat", "8000"), ("Beans", "200"), ("Greens", "400"))):
        f, y = font(TEXT, 108), 252 + k * 108
        d.text((62, y), what, font=f, fill=(*ink, 255))
        d.text((w - 62 - f.getbbox(many)[2], y), many, font=f, fill=(*ink, 255))
    d.line([(62, 592), (w - 62, 592)], fill=(*ink, 255), width=5)
    d.text((62, 600), "Counted twice. None eaten.", font=font(TEXT, 88), fill=(*ink, 255))
    d.text((62, 712), "Packed by Odile and Wyn", font=font(PEN, 124), fill=(26, 30, 72, 255), stroke_width=1)
    a = Image.new("L", img.size, 0)
    ImageDraw.Draw(a).rounded_rectangle((0, 0, w - 1, h - 1), 26, fill=255)
    img.putalpha(a)
    yield "seed", worn(img, 0.04, 160)


def aft():
    """Behind the Kettle's mess: the long way nobody warmed, the cells sixty more slept in, the plant's room and the hold."""
    for k in range(6, 30, 6):
        yield f"at{k}", words([f"{k} M"], STENCIL, 84, (196, 192, 178), much=0.45, spread=2)
    yield "boots", plate(["One pair to a pocket", "Dry them first"], CREAM, BLACK, 34, "BOOTS", rim=False)
    yield "steam", plate(["For ice in the way", "Shut it at the plant first"], YELLOW, BLACK, 34, "STEAM HOSE")
    yield "coat", plate(["Five minutes without one", "is long enough"], CREAM, BLACK, 36, "COAT ON")
    for k in range(1, 4):
        yield f"scrape{k}", scraped(k * 9)
    for k, n in enumerate((10, 10, 10, 10, 9, 9)):
        yield f"cell{k + 1}", beside(words([f"CELL {k + 1}"], STENCIL, 96, (58, 60, 60), much=0.4, spread=2), words([f"{n} in here"], PEN if k % 2 else HAND, 78, (44, 48, 92), much=0.12))
    yield "names", words(["Marsh, Odile, Reyes", "Tom B. and Tom H.", "Ines and the boys", "Pell   Anders   Wyn", "all of us, 41 days"], PEN, 96, (46, 44, 42), gap=0.84, much=0.12)
    yield "quiet", words(["SOME ARE ASLEEP"], STENCIL, 96, (58, 60, 60), much=0.4, spread=2)
    for k, t in enumerate(("Odile", "WYN", "Tom H.")):
        yield f"tape{k + 1}", plate([t], (196, 188, 164), (40, 40, 60), 46, rim=False, much=0.15)
    for k, t in enumerate(("SEALS", "TAP PARTS", "WIRE, CLIPS", "FILTERS", "PIPE ENDS", "LAGGING", "HAND TOOLS", "SEALS, OLD", "PUMP, SPARE", "RAGS")):
        yield f"kit{k + 1}", plate([t], (190, 186, 172), BLACK, 30, rim=False, much=0.18)
    yield "levels", strip_of(["TENT", "NECK", "PLATES", "WAYS", "BEDS", "MESS"], 170, 58, (44, 44, 42))
    yield "minded", plate(["Read at every watch. Write it down"], CREAM, BLACK, 32, rim=False)
    yield "log", listed("PLANT, BY WATCH", [("4", "steady"), ("8", "steady"), ("12", "steady"), ("16", "ways 2 C"), ("20", "steady")], 330, 34)
    yield "never", plate(["It has no switch", "Only choose where it goes"], YELLOW, BLACK, 40, "ALWAYS HOT")
    yield "gate", plate(["Shut it behind you", "Five turns"], CREAM, BLACK, 36, "TO THE HOLD")
    yield "hold", words(["KETTLE", "HOLD"], STENCIL, 300, (88, 92, 92), much=0.55, spread=4)
    yield "toplant", words(["TO THE PLANT >"], STENCIL, 90, (74, 78, 78), much=0.45, spread=2)
    yield "tomess", words(["TO THE MESS >"], STENCIL, 90, (74, 78, 78), much=0.45, spread=2)
    yield "scrapers", plate(["Walk the plates every day", "Hang them up dry"], CREAM, BLACK, 36, "SCRAPERS")
    for k in range(1, 5):
        yield f"rime{k}", fern(k * 7 + 3)
    yield "drag1", trodden(31)
    yield "drag2", slid_over(43, 860, 296)
    yield "scuff1", kicked(0.10, 0.5).resize((560, 340), Image.LANCZOS)
    for k in range(2, 6):
        yield f"scuff{k}", kicked_at(33 + k, 420 + 50 * k, 150 + 14 * k)
    for k in (1, 2):
        yield f"slid{k}", slid_over(40 + k)
    lip = slid_over(44, 900, 170)  # the same on steel, that was dragged bright
    lip.putalpha(lip.getchannel("A").point(lambda v: min(235, int(v * 2.4))))
    yield "lip", lip
    yield "elbow1", handled(15)
    yield "elbow2", handled(17)
    for k in range(4, 6):
        yield f"scrape{k}", scraped(k * 9)
    for k in range(1, 4):
        yield f"creep{k}", creeping(k * 5 + 2).resize((700, 210), Image.LANCZOS)
    yield "log2", listed("PLANT, BY WATCH", [("24", "steady"), ("4", "steady"), ("8", "beds 9 C"), ("12", "ways off"), ("16", "steady")], 330, 34)
    # The hold, where ice was landed, lashed down and sent on. Which frame one is at; how much came in; what to mind.
    for k in range(1, 5):
        yield f"frame{k}", words([str(k)], STENCIL, 360, (150, 148, 136), much=0.42, spread=3)
    yield "tally", tallied()
    for k in (1, 2):
        yield f"stood{k}", stood(k * 13)
    yield "lash", words(["LASH TO THE RAIL", "NOT TO THE PADDING"], STENCIL, 110, (62, 64, 62), much=0.42, spread=2)
    yield "high", words(["TWO HIGH, NO MORE"], STENCIL, 110, (62, 64, 62), much=0.40, spread=2)
    yield "relined", beside(words(["RELINED"], STENCIL, 84, (62, 64, 62), much=0.3, spread=2), words(["half of it. No more board."], PEN, 104, (44, 48, 92), much=0.10))
    yield "net", plate(["Haul it tight", "before she turns"], YELLOW, BLACK, 40, "NET 2", much=0.24)
    yield "beam", words(["500 KG   ONE BLOCK"], STENCIL, 90, (58, 60, 60), much=0.4, spread=2)
    # What whoever cut the boards wrote on them, and what is on every one of the cold plates, by which it was put back in its place.
    for k, t in enumerate(("2.1 x 1.4", "this edge up", "last good one", "port 3, low")):
        yield f"cut{k + 1}", words([t], PEN if k % 2 else HAND, 84, (62, 60, 58), much=0.18)
    yield "plate1", beside(words(["A 6"], STENCIL, 90, (52, 54, 54), much=0.35, spread=2), words(["dry side out"], HAND, 60, (70, 72, 74), much=0.2))
    yield "plate2", beside(words(["C 2"], STENCIL, 90, (52, 54, 54), much=0.45, spread=2), words(["bent, still good"], PEN, 74, (44, 48, 92), much=0.12))


def tallied(w=900, h=640):
    """Blocks in and blocks out, a stroke for each and one through every four, in grease pencil on the board by the way in."""
    q, img = random.Random(5), Image.new("RGBA", (w, h), (46, 46, 44, 0))
    d, ink = ImageDraw.Draw(img), (44, 44, 46, 230)
    for row, (word, many) in enumerate((("IN", 43), ("OUT", 41))):
        y = 60 + row * 300
        d.text((10, y + 40), word, font=font(HAND, 96), fill=ink)
        for k in range(many):
            five, at_ = divmod(k, 5)
            line, col = divmod(five, 5)
            x, top = 230 + col * 132, y + line * 128
            if at_ < 4:
                x += at_ * 21 + q.uniform(-3, 3)
                d.line([(x, top + q.uniform(-6, 6)), (x + q.uniform(-6, 6), top + 92 + q.uniform(-9, 9))], fill=ink, width=q.choice((6, 7, 8)))
            else:
                d.line([(x - 12, top + 74 + q.uniform(-8, 8)), (x + 82, top + 18 + q.uniform(-8, 8))], fill=ink, width=7)
    d.text((470, h - 96), "two short. Wyn", font=font(PEN, 92), fill=(44, 48, 92, 235))
    return worn(img.filter(ImageFilter.GaussianBlur(0.7)), 0.12)


def stood(seed, w=820, h=820):
    """Where a block of ice stood for a passage, and what it stood on: a square of matting, glued and held by eight bolts, so that it should not slide. Somebody
    had the matting up. What is left is its footprint: the floor under it is cleaner than about it, dirt lies in a line where its edge was, glue that was
    combed on has come away with it in places and in others kept a skin of the rubber; and the holes, each with a bright ring where the washer turned."""
    q = random.Random(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    n, fine, slow = noise(w, h, 90), noise(w, h, 7, 3), noise(w, h, 260)
    half, up = w * 0.36, h * (0.33 + 0.03 * q.random())
    wander = (n - 0.5) * 7 + (fine - 0.5) * 5
    ex, ey = np.abs(x - w / 2) - half + wander, np.abs(y - h / 2) - up + wander.T[:h, :w]
    out = np.maximum(ex, ey)  # how far out from its edge
    inside = np.clip(-out / 2.5, 0, 1)
    colour, a = np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32)

    def over(tone, much):
        much = np.clip(much, 0, 1)
        total = much + a * (1 - much)
        colour[:] = np.where(total[..., None] > 1e-4, (np.array(tone, np.float32) * much[..., None] + colour * (a * (1 - much))[..., None]) / np.maximum(total, 1e-4)[..., None], tone)
        a[:] = total
    over((112, 108, 96), inside * (0.16 + 0.10 * slow))
    # The glue, combed on in one sweep after another, no two quite the one way.
    for k in range(3):
        lean, y0 = q.uniform(-0.10, 0.10), h / 2 - up + (k + 0.5) * up * 2 / 3
        band = np.clip((up / 3 * 0.92 - np.abs(y - y0 - (x - w / 2) * lean * 0.2)) / 3, 0, 1)
        ridges = 0.5 + 0.5 * np.cos((y - (x - w / 2) * lean + 5 * np.sin(x / 90 + k)) * 6.283 / 9.5)
        held = np.clip((noise(w, h, 330, 5) - 0.42) * 12, 0, 1) * np.clip((fine - 0.22) * 4, 0, 1)
        over((98, 84, 58), inside * band * held * (0.12 + 0.50 * ridges))
        rubber = np.clip((noise(w, h, 60, 3) - 0.68) * 14, 0, 1) * held
        over((26, 26, 27), inside * band * rubber * 0.92)
    # Along its edge what a broom could not reach; gone where the straps went under.
    line = np.exp(-(out / 3.2) ** 2) * np.clip((n - 0.25) * 3.5, 0.10, 1) + 0.30 * np.exp(-np.maximum(out, 0) / 16) * (out > 0) * np.clip((slow - 0.3) * 2, 0, 1)
    for at_ in (0.34, 0.68):
        line *= 1 - 0.9 * (np.abs(x - w * at_) < 15)
    over((34, 32, 28), line * 0.80)
    # And the bolts, two to a side.
    for sx in (-1, 1):
        for t in (-0.78, 0.0, 0.78):
            for cx, cy in ((w / 2 + sx * (half - 26), h / 2 + t * up), *(((w / 2 + sx * half * 0.42, h / 2 + t / 0.78 * (up - 26)),) if t else ())):
                r = np.hypot(x - cx - q.uniform(-2, 2), y - cy - q.uniform(-2, 2))
                over((150, 150, 146), np.clip(1 - np.abs(r - 9.0) / 3.2, 0, 1) * (0.35 + 0.6 * fine))
                over((12, 12, 12), np.clip((6.0 - r) / 1.2, 0, 1) * 0.96)
    # Where a bar was got under it: a few short bright scores at one corner, all one way.
    for k in range(9):
        cx, cy, long = w / 2 - half * q.uniform(0.35, 0.95), h / 2 + up * q.uniform(0.80, 1.04), q.uniform(20, 70)
        u, v = (x - cx) * 0.94 + (y - cy) * 0.34, -(x - cx) * 0.34 + (y - cy) * 0.94
        over((158, 154, 142), np.clip(1.4 - np.abs(v), 0, 1) * np.clip((long - np.abs(u)) / 14, 0, 1) * 0.8)
    a *= np.clip(np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 30, 0, 1)
    return Image.fromarray(np.dstack([colour, a * 255]).clip(0, 255).astype(np.uint8))


def scraped(seed, w=600, h=230):
    """What a broad blade did to paint. No two alike: pushed straight, swung round, let chatter, gone over crosswise, or only a corner of it dug in."""
    q, kind = np.random.default_rng(seed), seed % 5
    a = np.zeros((h, w), np.float32)
    passes = ((5, 24, 40, 0.0, 0.0), (4, 16, 30, 70.0, 0.0), (3, 34, 60, 14.0, 0.0), (6, 12, 26, 0.0, 0.34), (3, 3, 9, 34.0, 0.10))[kind]  # how many, how wide from and to, how bent, how far across
    for n in range(passes[0]):
        y, x0, x1 = q.normal(h / 2, h * 0.16), q.uniform(14, w * 0.42), q.uniform(w * 0.58, w - 14)
        wide, bent, lean = q.uniform(passes[1], passes[2]), passes[3] * q.uniform(0.7, 1.2), (passes[4] if n % 2 else -passes[4]) * q.uniform(0.6, 1.2)
        for t in np.arange(-wide / 2, wide / 2, 0.7):
            if q.random() < 0.55:
                continue
            i0, i1 = max(4, int(x0 + q.normal(0, 26))), min(w - 4, int(x1 + q.normal(0, 40)))
            if i1 - i0 < 30:
                continue
            x = np.arange(i0, i1)
            j = (y + t + bent * (((x - w / 2) / (w / 2)) ** 2 - 0.4) + lean * (x - w / 2) + q.normal(0, 0.5)).astype(int)
            line = np.interp(x - i0, [0, 12, (i1 - i0) * 0.7, i1 - i0], [0, 1, 0.7, 0]) * q.uniform(0.12, 0.70)
            if kind == 2:  # it jumped, all along its edge at once
                line *= np.clip(np.sin((x + t * 0.2) * 0.21 + n) * 2.2 + 0.2, 0, 1)
            fits = (j >= 3) & (j < h - 3)
            a[j[fits], x[fits]] = np.maximum(a[j[fits], x[fits]], line[fits])
    a *= 0.55 + 0.45 * noise(w, h, 40)
    img = np.zeros((h, w, 4), np.uint8)
    img[..., :3] = (142, 146, 144)
    img[..., 3] = np.clip(a * 255, 0, 190)
    return Image.fromarray(img).filter(ImageFilter.GaussianBlur(0.5))


def gone_by(seed, w=560, h=60):
    """What a rubber corner left on paint, going by: dark, long, thinning out."""
    q, a = np.random.default_rng(seed), np.zeros((h, w), np.float32)
    for _ in range(int(q.integers(4, 8))):
        y, x0, long, wide, lean = q.uniform(12, h - 12), q.uniform(6, w * 0.4), q.uniform(0.25, 0.6) * w, q.uniform(2, 8), q.normal(0, 0.012)
        for t in np.arange(-wide / 2, wide / 2, 0.8):
            i0, i1 = int(x0 + q.normal(0, 9)), min(w - 4, int(x0 + long + q.normal(0, 40)))
            if i1 - i0 < 30 or q.random() < 0.25:
                continue
            x = np.arange(i0, i1)
            j = (y + t + lean * (x - x0)).astype(int)
            fits = (j >= 2) & (j < h - 2) & (x > 2)
            a[j[fits], x[fits]] = np.maximum(a[j[fits], x[fits]], (np.interp(x - i0, [0, 10, (i1 - i0) * 0.5, i1 - i0], [0, 1, 0.6, 0]) * q.uniform(0.25, 0.8))[fits])
    a *= 0.35 + 0.65 * noise(w, h, 30)
    img = np.zeros((h, w, 4), np.uint8)
    img[..., :3], img[..., 3] = (44, 43, 41), np.clip(a * 255, 0, 170)
    return Image.fromarray(img).filter(ImageFilter.GaussianBlur(0.6))


def turned_on(seed, w=200, h=60):
    """What the foot of something heavy did to the floor as it was turned about its other foot: bright, and part of a circle."""
    q, big = np.random.default_rng(seed), 4
    im = Image.new("L", (w * big, h * big), 0)
    d = ImageDraw.Draw(im)
    for _ in range(9):
        r, x, y = q.uniform(190, 230) * big, w * big * q.uniform(0.47, 0.53), (h + 145) * big + q.normal(0, 5 * big)
        a0 = 270 + q.uniform(-24, -8)
        d.arc((x - r, y - r, x + r, y + r), a0, a0 + q.uniform(12, 40), fill=int(q.uniform(50, 230)), width=int(q.integers(2, 7)))
    a = np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) * (0.4 + 0.6 * noise(w, h, 24)) * np.clip(np.minimum(np.arange(w), np.arange(w)[::-1]) / 16, 0, 1)[None]
    img = np.zeros((h, w, 4), np.uint8)
    img[..., :3], img[..., 3] = (150, 152, 150), np.clip(a, 0, 190)
    return Image.fromarray(img)


def creeping(seed, w=1000, h=300):
    """Frost that came through at an edge and grew away from it: thick along the foot where the damp got out, thin between, and bare where none did."""
    q = random.Random(seed)
    img = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(img)
    leaks = [(q.uniform(w * 0.08, w * 0.92), q.uniform(40, 150), q.uniform(0.45, 1.0)) for _ in range(4)]
    for _ in range(5600):
        x = q.uniform(12, w - 12)
        much = (0.22 + 0.60 * max([m * np.exp(-((x - c) / s) ** 2) for c, s, m in leaks])) * min(1.0, x / 210, (w - x) / 210)
        if q.random() > much + 0.02:
            continue
        up = abs(q.gauss(0, 0.13)) * much * h * 0.75
        lean, long = -np.pi / 2 + q.gauss(0, 0.55), q.uniform(5, 26) * (0.35 + 0.65 * much)
        y = h - 2 - up
        tone = int(q.uniform(30, 205) * (1 - 0.6 * up / h))
        ex, ey = x + long * np.cos(lean), y + long * np.sin(lean)
        d.line([(x, y), (ex, ey)], fill=tone, width=q.choice((1, 1, 2, 3)))
        for t in (0.35, 0.6, 0.8):
            for s in (-1, 1):
                b, k = lean + s, long * 0.34 * (1 - t * 0.6)
                px, py = x + (ex - x) * t, y + (ey - y) * t
                d.line([(px, py), (px + k * np.cos(b), py + k * np.sin(b))], fill=int(tone * 0.8), width=1)
    soft = np.asarray(img.filter(ImageFilter.GaussianBlur(5)), np.float32) * 0.35
    a = np.clip(np.asarray(img.filter(ImageFilter.GaussianBlur(0.7)), np.float32) + soft * (0.5 + noise(w, h, 60)), 0, 240)
    a *= np.clip(np.minimum(np.arange(w), np.arange(w)[::-1]) / 30, 0, 1)[None, :] * np.clip(np.arange(h) / 20, 0, 1)[:, None]
    out = Image.new("RGBA", (w, h), (196, 203, 206, 255))
    out.putalpha(Image.fromarray(a.astype(np.uint8)))
    return out


def beside(a, b, gap=34):
    out = Image.new("RGBA", (a.width + gap + b.width, max(a.height, b.height)), (0, 0, 0, 0))
    out.paste(a, (0, (out.height - a.height) // 2))
    out.paste(b, (a.width + gap, (out.height - b.height) // 2))
    return out


def sooted(seed, w=640, h=420):
    """What was blown up out of the furnace each time the lid stood open: soot, thick at one edge and gone at the other, and wiped where somebody knelt."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    near = 1.0 - y / h  # the edge it came from is the top one
    side = np.clip(1.2 - np.abs(x / w - 0.5) * 2.4, 0, 1)
    a = np.clip(near ** 1.7 * side * 1.5 + (noise(w, h, 90) - 0.5) * 0.5 * near + (noise(w, h, 9, 2) - 0.5) * 0.35 * near, 0, 1)
    a *= np.clip(near * 9, 0, 1) * np.clip((0.96 - near) * 30 + 1, 0, 1)
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3], img[..., 3] = (24, 22, 20), a * 215
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    q = np.random.default_rng(seed)
    hold = out.getchannel("A")
    d = ImageDraw.Draw(hold)
    for _ in range(9):
        cx, cy, r = q.uniform(w * 0.2, w * 0.8), q.uniform(h * 0.05, h * 0.5), q.uniform(40, 150)
        a0 = q.uniform(20, 120)
        d.arc((cx - r, cy - r, cx + r, cy + r), a0, a0 + q.uniform(20, 70), fill=int(q.uniform(10, 60)), width=int(q.uniform(4, 16)))
    out.putalpha(ImageChops.darker(out.getchannel("A"), hold.filter(ImageFilter.GaussianBlur(2.0))))
    return out


def shaft():
    """What is written down the shaft of Long Tom: which landing, what it bears, what goes past in the pipes, and what somebody wanted remembered."""
    for k in range(1, 9):
        yield f"n{k}", words([str(k)], STENCIL, 300, BLACK, much=0.24 + 0.02 * k, spread=5)
    for k in range(1, 8):
        yield f"bears{k}", plate(["Two thirds floor, 2400 kg"], CREAM, BLACK, 32, f"LANDING {k} OF 8", much=0.10 + 0.02 * (k % 4))
    yield "bears8", plate(["Shaft foot, 6000 kg"], CREAM, BLACK, 38, "LANDING 8 OF 8", much=0.18)
    yield "down", arrow("WATER 98 C, TO THE WINGS", (52, 60, 62), CREAM, 52)
    yield "back", arrow("WATER 41 C, FROM THE WINGS", (52, 60, 62), CREAM, 52)
    yield "argon", arrow("ARGON 4 BAR", YELLOW, BLACK, 52)
    for k in range(1, 8):
        yield f"v{k}", plate([f"T{k}-{'ABC'[k % 3]}"], (150, 152, 150), BLACK, 58, rim=False, much=0.08)
    yield "maker", plate(["Shaft section, 12 m, proved 40 t", "Tay Forge, Dundee  2261"], (150, 152, 150), BLACK, 34, "SS-9")
    yield "lid", plate(["Furnace lid, 610 kg", "Seal rope changed 14 Aug"], CREAM, BLACK, 40, "LID 1", much=0.2)
    yield "bricks", words(["MAGNESITE", "BRICK  48"], STENCIL, 92, BLACK, much=0.35, spread=3)
    yield "dock", words(["DOCK"], STENCIL, 160, BLACK, much=0.4, spread=4)
    yield "holed", words(["holed 11 march", "plated 14 march  D.O."], HAND, 74, (44, 42, 38), much=0.28)
    yield "rope", words(["rope 3 is new", "rope 1 is not"], HAND, 72, (44, 42, 38), much=0.3)
    yield "pours", tally(9)
    yield "tray", plate(["Landing lamps 24 V", "Winch 440 V"], YELLOW, BLACK, 40, "LIVE", much=0.2)
    yield "spare", words(["SPARE LAMP  LDG 1 TO 7"], STENCIL, 70, BLACK, much=0.3, spread=2)
    for k in (1, 2, 3):
        yield f"boots{k}", rubbed(k + 70).resize((400, 296), Image.LANCZOS)
    for k in (1, 2):
        yield f"kick{k}", kicked(0.25, 0.8).resize((456, 276), Image.LANCZOS)
    for k in (1, 2, 3):
        yield f"soot{k}", sooted(k + 90).resize((480, 315), Image.LANCZOS)


def melt():
    """What is written in the Pour of Long Tom: whose bank is which, what goes past in the pipes, the last nine heats, and where soot and boots went."""
    for k in range(1, 8):
        yield f"rib{k}", words([str(k)], STENCIL, 190, CREAM, much=-0.10 + 0.02 * k, spread=4)
    rows = ["HEAT   IN    OUT   BARS  FOR", "2261  06:10  07:31   4   HARROW", "2262  07:50  09:04   4   HARROW", "2263  09:20  10:37   4   PLAIN JANE", "2264  13:05  14:22   4   PLAIN JANE", "2265  14:40  15:55   4   HARROW",
            "2266  16:15  17:31   4   HARROW", "2267  05:55  07:20   4   ODD FELLOW", "2268  07:45  09:02   4   ODD FELLOW", "2269  09:20  10:40   2+  HOLD", "2270  11:10"]
    yield "heats", logged(words(rows, HAND, 60, (40, 42, 48), gap=1.32, much=-0.6).size, HEATS)
    yield "heathead", plate(["The Pour, heats this month"], CREAM, BLACK, 44, "HEAT BOOK", much=0.10)
    yield "dry", plate(["In the sun since 06:00. Goes in after 11.", "Wet scrap killed two at Kessock."], YELLOW, BLACK, 40, "NOT DRY", much=0.15)
    yield "bank1", plate(["Capacitor bank 1  1000 kVAr", "Let it stand 10 min before you open it"], YELLOW, BLACK, 40, "BANK 1", much=0.12)
    yield "bank2", plate(["Capacitor bank 2  1000 kVAr", "Let it stand 10 min before you open it"], YELLOW, BLACK, 40, "BANK 2", much=0.24)
    yield "bank3", words(["cans to the homes", "14 of 40  taken 6 may"], HAND, 74, (44, 42, 38), much=-0.4)
    yield "hot", arrow("WATER 98 C, TO THE WINGS", (52, 60, 62), CREAM, 52)
    yield "cold", arrow("WATER 41 C, FROM THE WINGS", (52, 60, 62), CREAM, 52)
    yield "argon", arrow("ARGON 4 BAR", YELLOW, BLACK, 52)
    yield "drained", words(["drained 8 may", "both sides"], HAND, 74, (44, 42, 38), much=-0.4)
    yield "swl", plate(["Safe load 5 t", "Proved 8 t   HW-2"], (150, 152, 150), BLACK, 40, None, much=0.2)
    for k in (1, 2, 3):
        yield f"burnt{k}", charred(k * 11)
    yield "rail", plate(["Safe load 1 t on this rail"], CREAM, BLACK, 44, None, much=0.2)
    yield "maker", plate(["Cold hearth furnace 4 t  3000 kW", "Tay Forge, Dundee  2258"], (150, 152, 150), BLACK, 36, "CH-4", much=0.12)
    yield "winchplate", plate(["Hoist winch 4.2 kW  gear 186:1", "Rope 110 mm  320 m"], (150, 152, 150), BLACK, 36, "W-1", much=0.16)
    yield "spoons", words(["put them back"], HAND, 80, (44, 42, 38), much=-0.4)
    yield "bricks", words(["TRENCH  LEADS UNDER"], STENCIL, 84, BLACK, much=0.4, spread=3)
    yield "pit", words(["OPEN PIT"], STENCIL, 150, BLACK, much=0.45, spread=4)
    for k in (1, 2, 3):
        yield f"boots{k}", rubbed(k + 170).resize((400, 296), Image.LANCZOS)
    for k in (1, 2, 3):
        yield f"soot{k}", sooted(k + 190).resize((480, 315), Image.LANCZOS)
    for k in (1, 2, 3):
        yield f"spat{k}", spattered(k + 10)
    for k in (1, 2):
        yield f"trail{k}", trailed(k + 40)
    for k in (1, 2, 3):
        yield f"drift{k}", dusted(k + 50)
    for k, (n, uf, heat) in enumerate((("B1-04", 212, 1187), ("B2-31", 208, 1192), ("B1-17", 215, 1187), ("B3-09", 211, 1204), ("B2-22", 209, 1190), ("B1-38", 214, 1201), ("B3-26", 210, 1188))):
        yield f"can{k}", plate([f"{uf} uF   1.2 kV", f"proved  no. {heat}{(k * 37) % 90 + 10}"], (150, 152, 150) if k % 3 else (168, 160, 138), BLACK, 34, n, much=0.06 + 0.05 * (k % 3))


HEATS = [(("HEAT", "IN", "OUT", "BAR", "FOR"), 0), (("2261", "06:10", "07:31", "4", "HARROW"), 1), (("2262", "07:50", "09:04", "4", "\""), 1), (("2263", "09:20", "10:37", "4", "PLAIN JANE"), 2), (("2264", "13:05", "14:22", "4", "\""), 2),
         (("2265", "14:40", "15:55", "4", "HARROW"), 3), (("2266", "16:15", "17:31", "4", "\""), 3), (("2267", "05:55", "07:20", "4", "ODD FELLOW"), 1), (("2268", "07:45", "09:02", "4", "\""), 1), (("2269", "09:20", "10:40", "2+", "HOLD"), 2), (("2270", "11:10"), 2)]


def logged(size, rows, seed=2261):
    """A list kept by hand over a week, by three people taking turns: no letter twice alike, each hand its own slant, weight and haste, a ditto where the
    line above says it already. Its own dice, so that nothing else on the sheet moves when a word here is changed."""
    q, big = np.random.default_rng(seed), 3
    w, h = size[0] * big, size[1] * big
    img = Image.new("L", (w, h), 0)
    step, places = h / (len(rows) + 0.35), (0.012, 0.178, 0.345, 0.530, 0.640)
    hands = {0: (1.0, 0.02, 0.8, 1.0), 1: (0.98, 0.13, 1.0, 1.0), 2: (0.86, -0.05, 1.5, 1.4), 3: (1.08, 0.24, 1.8, 0.7)}  # how large, how far it leans, how unsteady, how thick
    for k, (row, who) in enumerate(rows):
        large, lean, shaky, thick = hands[who]
        base, climbs = (k + 0.22) * step + q.normal(0, 4), q.normal(0, 0.006)
        for text, x in zip(row, places):
            pen = x * w + q.normal(0, 9)
            for c in text:
                f = font(HAND, int(step * 0.72 * large * (1 + q.normal(0, 0.035) * shaky)))
                wide = f.getlength(c)
                if c != " ":
                    one = Image.new("L", (int(wide) + 120, int(step * 1.6)), 0)
                    ImageDraw.Draw(one).text((60, step * 0.2), c, font=f, fill=255, stroke_width=int(thick))
                    s = lean + q.normal(0, 0.035) * shaky
                    a = math.radians(q.normal(0, 2.2) * shaky)
                    mx, my = one.width / 2, one.height / 2
                    one = one.transform(one.size, Image.AFFINE, (math.cos(a), math.sin(a) + s, mx - mx * math.cos(a) - my * (math.sin(a) + s), -math.sin(a), math.cos(a) * (1 + q.normal(0, 0.03) * shaky), my + mx * math.sin(a) - my * math.cos(a)), Image.BICUBIC)
                    img.paste(255, (int(pen) - 60, int(base + climbs * pen + q.normal(0, 2.2) * shaky - step * 0.2)), one)
                pen += wide * (1.0 + q.normal(0, 0.03) * shaky) + 3
    d = ImageDraw.Draw(img)  # one figure struck out and mended
    x, y = places[2] * w, 5.62 * step
    d.line([(x - 12, y + 6), (x + w * 0.05, y - 2), (x + w * 0.115, y + 5)], fill=235, width=9)
    a = np.asarray(img.filter(ImageFilter.GaussianBlur(1.2)).resize(size, Image.LANCZOS), np.float32) / 255
    small = Image.fromarray((q.random((size[1] // 40 + 2, size[0] // 40 + 2), np.float32) * 255).astype(np.uint8)).resize(size, Image.BICUBIC)
    fade = 0.62 + 0.38 * np.clip(np.asarray(small, np.float32) / 255 * 1.5, 0, 1)  # where the pen ran dry
    out = np.zeros((size[1], size[0], 4), np.float32)
    out[..., :3] = (38, 40, 47)
    out[..., 3] = a * fade * 255
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def trailed(seed, w=800, h=300):
    """Three metres of a way across a steel floor that everybody took: its tread rubbed pale, scratched along, a heel here and there. No edge to it but
    at its ends, where the next begins."""
    q = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    across, along = np.abs(y - h / 2) / (h / 2) + (noise(w, h, 150, 5) - 0.5) * 0.55, np.abs(x - w / 2) / (w / 2)
    soft = np.clip((1.0 - across) / 0.95, 0, 1) * np.clip((1.0 - along) / 0.16, 0, 1) * np.clip((h / 2 - np.abs(y - h / 2)) / 50, 0, 1)
    soft = soft * soft * (3 - 2 * soft)
    lines = Image.new("RGBA", (w, h), (150, 146, 134, 0))
    pen = ImageDraw.Draw(lines)
    for k in range(6500):  # short, and all along the way: long ones that cross are a net
        u, v, long, turn = q.uniform(0, w), q.normal(h / 2, h * 0.17), q.uniform(4, 18), math.radians(q.normal(0, 4))
        pen.line((u, v, u + long * math.cos(turn), v + long * math.sin(turn)), fill=(176, 172, 159, int(q.uniform(25, 115))), width=1)
    for k in range(9):
        u, v, r, turn = q.uniform(w * 0.06, w * 0.94), q.normal(h / 2, h * 0.16), q.uniform(30, 90), q.uniform(0, 360)
        pen.arc((u - r, v - r, u + r, v + r), turn, turn + q.uniform(8, 24), fill=(30, 29, 27, int(q.uniform(40, 100))), width=int(q.uniform(2, 4)))
    a = np.asarray(lines.filter(ImageFilter.GaussianBlur(0.8)), np.float32).copy()
    a[..., 3] = np.clip(np.maximum(a[..., 3], (0.03 + 0.15 * noise(w, h, 9) * noise(w, h, 60) * 2) * 255), 0, 255) * soft
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def charred(seed, w=400, h=300):
    """Where something white hot was set down on dark iron: a skin of grey scale left in the middle, thin and flaked, and the iron black round it."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    off = np.hypot((x - w / 2) / (w * 0.46), (y - h / 2) / (h * 0.44)) + (noise(w, h, 110, seed) - 0.5) * 0.75 + (noise(w, h, 24, seed + 1) - 0.5) * 0.30
    fine = noise(w, h, 7, seed + 2)
    grey, black = np.clip((0.62 - off) / 0.50, 0, 1) * np.clip((fine - 0.34) / 0.22, 0, 1), np.clip((1.0 - off) / 0.45, 0, 1)
    tone = np.array([19, 18, 17]) * (1 - grey[..., None]) + np.array([128, 122, 114]) * grey[..., None]
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = tone
    img[..., 3] = np.maximum(black * 0.80, grey * 0.80) * np.clip(np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) / 14, 0, 1) * 255
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def dusted(seed, w=420, h=300):
    """Dust and scale where no boot goes: thick in the middle, thin to nothing, with grit in it."""
    q = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2)) + (noise(w, h, 110, 5) - 0.5) * 0.7
    edge = np.clip(np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) / 30, 0, 1)
    soft = np.clip((1.0 - d) / 0.8, 0, 1) * edge
    fine = q.random((h, w)).astype(np.float32)
    img = np.zeros((h, w, 4), np.float32)
    tone = 0.75 + 0.5 * noise(w, h, 18)
    for k, c in enumerate((92, 86, 77)):
        img[..., k] = c * tone
    img[..., 3] = np.clip(soft * (0.30 + 0.60 * noise(w, h, 34)) * (0.72 + 0.56 * fine), 0, 0.85) * 255
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    grit = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pen = ImageDraw.Draw(grit)
    for _ in range(420):
        u, v = q.normal(w / 2, w * 0.19), q.normal(h / 2, h * 0.19)
        rad, tone = abs(q.normal(0, 1.3)) + 0.5, int(q.uniform(22, 130))
        pen.ellipse((u - rad, v - rad * 0.8, u + rad, v + rad * 0.8), fill=(tone, tone - 3, max(0, tone - 9), 235))
    out.alpha_composite(grit)
    return out


def spattered(seed, w=420, h=300):
    """Where melted steel was thrown and froze: drops, the biggest nearest the middle, each with a burnt rim round it."""
    q = np.random.default_rng(seed)
    img = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for _ in range(90):
        a, far = q.uniform(0, 6.283), abs(q.normal(0, 0.40))
        x, y = w + math.cos(a) * far * w * 0.9, h + math.sin(a) * far * h * 0.9
        r = max(1.5, q.uniform(2, 15) * max(0.25, 1 - far))
        d.ellipse((x - r * 1.7, y - r * 1.5, x + r * 1.7, y + r * 1.5), fill=(26, 24, 22, 110))
        d.ellipse((x - r, y - r * 0.85, x + r, y + r * 0.85), fill=(96, 94, 90, 250))
        d.ellipse((x - r * 0.6, y - r * 0.6, x + r * 0.2, y + r * 0.1), fill=(150, 148, 142, 220))
    return img.resize((w, h), Image.LANCZOS)


def dabbed(d, box, colour, q, long, high, n, lean=0.0, spread=9):
    """Paint laid on by a brush too small for the wall: short strokes, no two of quite the same colour."""
    x0, y0, x1, y1 = box
    for _ in range(n):
        x, y = q.uniform(x0, x1), q.uniform(y0, y1)
        a, tone = long * q.uniform(0.4, 1.3), q.gauss(0, spread)
        d.line([(x - a / 2, y - lean * a / 2), (x, y + q.uniform(-2, 2)), (x + a / 2, y + lean * a / 2)], fill=tuple(int(max(0, min(255, c + tone + q.gauss(0, 2)))) for c in colour) + (255,), width=max(1, int(high * q.uniform(0.5, 1.2))))


def horizon(w=3900, h=430):
    """The wall at the far end of the bunks: hills over water, by several hands, out of what paint there was. It was not finished: at the right it
    thins out to the first coat, and then to pencil on bare enamel."""
    q = random.Random(212)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    line = h * 0.60  # where the water starts
    for k in range(34):  # the sky, from grey down to cream
        t = k / 33
        c = tuple(int(a + (b - a) * t ** 0.8) for a, b in zip((118, 134, 140), (206, 194, 164)))
        dabbed(d, (0, line * t - 14, w, line * t + 14), c, q, 170, 17, 330, spread=5)
    for k in range(16):  # long thin cloud
        x, y = q.uniform(0, w), q.uniform(h * 0.10, h * 0.42)
        dabbed(d, (x - 260, y - 7, x + 260, y + 7), (214, 208, 190), q, 130, 7, 34, spread=4)

    def ridge(x, a, b, s):
        return a * h + b * h * (0.55 * math.sin(x / 410 + s) + 0.30 * math.sin(x / 173 + s * 2.3) + 0.15 * math.sin(x / 71 + s * 4.1))
    for a, b, s, c in ((0.46, 0.085, 0.4, (128, 136, 128)), (0.52, 0.060, 2.6, (98, 110, 92)), (0.565, 0.034, 4.9, (72, 84, 62))):
        for x in range(0, w, 7):
            y = ridge(x, a, b, s)
            dabbed(d, (x, y, x + 8, line + 2), c, q, 34, 9, 6, lean=0.25 * math.cos(x / 410 + s), spread=8)
    for k in range(40):  # the water, darker as it comes nearer
        t = k / 39
        c = tuple(int(a + (b - a) * t) for a, b in zip((150, 152, 140), (62, 78, 82)))
        dabbed(d, (0, line + (h - line) * t - 3, w, line + (h - line) * t + 6), c, q, 90 + 120 * t, 5 + 5 * t, 210, spread=8)
    dabbed(d, (1690, line, 1790, h), (196, 186, 158), q, 50, 5, 90, spread=8)  # light on it
    # A house at the water's edge, with one window lit, and a jetty; poplars; a boat drawn up.
    d.polygon([(1640, line - 2), (1640, line - 34), (1672, line - 56), (1706, line - 34), (1706, line - 2)], fill=(196, 190, 172, 255))
    d.polygon([(1632, line - 32), (1672, line - 62), (1714, line - 32), (1706, line - 30), (1672, line - 54), (1640, line - 30)], fill=(74, 66, 58, 255))
    d.rectangle((1680, line - 26, 1692, line - 14), fill=(222, 176, 84, 255))
    d.rectangle((1652, line - 24, 1664, line - 3), fill=(80, 74, 66, 255))
    d.line([(1700, line + 2), (1842, line + 13)], fill=(66, 58, 50, 255), width=6)
    for k in range(6):
        d.line([(1712 + k * 25, line + 4 + k * 2), (1712 + k * 25, line + 20 + k * 3)], fill=(58, 52, 46, 255), width=4)
    for k, (x, t) in enumerate(((1500, 92), (1524, 104), (1549, 88), (1572, 97), (1600, 70), (2230, 60), (2262, 74))):
        for j in range(60):
            u = j / 59
            half = 8 * math.sin(math.pi * min(1, u * 0.9 + 0.12)) + 1
            x1 = x + q.uniform(-half, half)
            d.line([(x1, line - u * t), (x1 + q.uniform(-2, 2), line - u * t - 9)], fill=(int(60 + q.gauss(0, 7)), int(70 + q.gauss(0, 7)), int(46 + q.gauss(0, 5)), 255), width=4)
    for x, y in ((1980, 96), (2010, 84), (2052, 104), (2075, 90), (2350, 120)):  # birds, two strokes each
        d.arc((x - 13, y, x, y + 9), 190, 340, fill=(60, 62, 62, 255), width=3)
        d.arc((x, y, x + 13, y + 9), 200, 350, fill=(60, 62, 62, 255), width=3)
    a = np.asarray(img).astype(np.float32)
    x = np.arange(w, dtype=np.float32)[None, :] / w
    y = np.arange(h, dtype=np.float32)[:, None] / h
    ragged = noise(w, h, 70, 4)
    done = np.clip((0.735 + 0.10 * np.sin(y * 5.0) - x) * 16 + (ragged - 0.5) * 7, 0, 1)
    edge = np.clip(np.minimum(y, 1 - y) * 30 + (noise(w, h, 40) - 0.5) * 3, 0, 1) * np.clip(x * 90 + (noise(w, h, 30) - 0.5) * 2, 0, 1)
    a[..., 3] *= done * edge
    stroke = np.asarray(Image.fromarray((rng.random((h, w // 26)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
    a[..., :3] *= (0.93 + 0.14 * stroke)[..., None]
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    pencil = Image.new("L", (w, h), 0)  # and what was still to do
    e = ImageDraw.Draw(pencil)
    for a_, b, s in ((0.46, 0.085, 0.4), (0.52, 0.060, 2.6), (0.565, 0.034, 4.9)):
        e.line([(x_, ridge(x_, a_, b, s) + q.uniform(-1, 1)) for x_ in range(int(w * 0.66), w - 60, 9)], fill=120, width=2)
    e.line([(w * 0.62, line), (w - 40, line + 3)], fill=130, width=2)
    for t in range(5):
        x_ = w * 0.83 + t * 26
        e.line([(x_, line), (x_ + 2, line - 70 - (t % 3) * 14)], fill=95, width=2)
    e.arc((w * 0.905, h * 0.12, w * 0.905 + 64, h * 0.12 + 64), 0, 350, fill=120, width=2)
    e.text((w * 0.905 + 76, h * 0.20), "moon?", font=font(PEN, 44), fill=150)
    lead = Image.new("RGBA", (w, h), (70, 72, 76, 255))
    lead.putalpha(pencil)
    out = Image.alpha_composite(lead, out)
    return worn(out, -0.20, 160)


def days(n=212, wide=1500):
    """One stroke for every day, by whoever was up first, in fives."""
    rows, each, gap = 6, 29, 56
    img = Image.new("L", (wide, rows * 112), 0)
    d, q, k = ImageDraw.Draw(img), random.Random(9), 0
    while k < n:
        five, x, y = k // 5, 24 + (k // 5 % 8) * (each * 4 + gap), 14 + (k // 40) * 110
        hand = random.Random(five * 7 + 1)
        lean, thick, tone = hand.uniform(-5, 9), hand.choice((3, 4, 4, 5)), hand.randint(150, 235)
        i = k % 5
        if i < 4:
            d.line([(x + i * each + q.uniform(-3, 3), y + q.uniform(-5, 5)), (x + i * each + lean + q.uniform(-3, 3), y + 78 + q.uniform(-7, 7))], fill=tone, width=thick)
        else:
            d.line([(x - 16 + q.uniform(-4, 4), y + 62 + q.uniform(-8, 8)), (x + 3 * each + 18 + q.uniform(-4, 4), y + 16 + q.uniform(-8, 8))], fill=tone, width=thick)
        k += 1
    out = Image.new("RGBA", img.size, (52, 50, 48, 255))
    out.putalpha(img.filter(ImageFilter.GaussianBlur(0.7)))
    return worn(out, 0.05, 60)


def grew(name, marks_, w=300, h=900, low=0.80, high=1.16):
    """How tall somebody was, and on what day: strokes on a door post. `low`, `high`: metres."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for day, tall in marks_:
        y = h - 30 - (tall - low) / (high - low) * (h - 90)
        ink = random.choice(((40, 48, 96, 255), (46, 44, 42, 255)))
        d.line([(10, y + random.uniform(-3, 3)), (130, y + random.uniform(-3, 3))], fill=ink, width=4)
        d.text((144, y - 34), day, font=font(PEN, 56), fill=ink)
    d.text((40, 0), name, font=font(PEN, 70), fill=(40, 48, 96, 255))
    return img


def ghost(seed, w=240, h=170):
    """Where a picture hung: the wall as it was when it was put up, the smoke and breath of years stopped at its edge, and a shred of tape in each corner."""
    q = random.Random(seed)
    m = 26
    a = np.zeros((h, w, 4), np.float32)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    off = np.maximum(np.maximum(m - x, x - (w - m)), np.maximum(m - y, y - (h - m)))
    a[..., :3] = np.where((off < 0)[..., None], (222, 216, 200), (92, 80, 62))
    a[..., 3] = np.where(off < 0, 108, np.clip(1 - off / m, 0, 1) ** 2 * 86) * (0.75 + 0.5 * noise(w, h, 40))
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for cx, cy in ((m, m), (w - m, m), (m, h - m), (w - m, h - m)):
        if q.random() < 0.8:
            t, s = q.uniform(0.6, 1.0) * (1 if (cx < w / 2) != (cy < h / 2) else -1), q.uniform(9, 14)
            e = [(cx + s * (i * math.cos(t) * 1.4 - j * math.sin(t) * 0.8), cy + s * (i * math.sin(t) * 1.4 + j * math.cos(t) * 0.8)) for i, j in ((-1, -1), (1, -1), (q.uniform(0.6, 1), 1), (-1, 1))]
            d.polygon(e, fill=(176, 158, 112, 225))
    return img


def crayoned(kind, w=300, h=220):
    """A child's, on the back of a form."""
    q = random.Random(kind * 5)
    img = Image.new("RGBA", (w, h), (206, 200, 184, 255))
    d = ImageDraw.Draw(img)
    blue, brown, green, ochre, dark = (62, 78, 118), (104, 66, 46), (74, 98, 62), (190, 138, 48), (58, 56, 54)

    def rub(pts, c, width=5):
        for _ in range(3):
            d.line([(x + q.uniform(-2, 2), y + q.uniform(-2, 2)) for x, y in pts], fill=(*c, 210), width=width, joint="curve")
    if kind == 1:  # home, with the water on its roof and everybody at the window
        rub([(40, 150), (260, 150), (260, 96), (40, 96), (40, 150)], dark)
        for x in (75, 130, 185, 232):
            rub([(x + 22 * math.cos(t / 3), 78 + 17 * math.sin(t / 3)) for t in range(20)], blue)
        for x in range(60, 250, 32):
            rub([(x + 7 * math.cos(t), 118 + 8 * math.sin(t)) for t in range(8)], ochre, 4)
            d.line([(x, 126), (x, 146)], fill=(*brown, 255), width=4)
        rub([(150, 150), (150, 212)], ochre, 9)
    elif kind == 2:  # somebody with very long arms and a blanket
        rub([(150 + 26 * math.cos(t / 3), 48 + 22 * math.sin(t / 3)) for t in range(20)], dark)
        rub([(126, 76), (174, 76), (166, 144), (134, 144), (126, 76)], dark)
        rub([(126, 84), (60, 110), (44, 150)], dark), rub([(174, 84), (240, 110), (256, 150)], dark)
        rub([(138, 146), (134, 204)], dark), rub([(162, 146), (168, 204)], dark)
        for k in range(12):
            rub([(40, 150 + k * 3), (262, 151 + k * 3)], brown, 4)
        d.ellipse((140, 40, 160, 58), fill=(*ochre, 255))
        d.text((206, 6), "TUCK", font=font(PEN, 52), fill=(*blue, 255))
    else:  # a thing with leaves, twice as big as the person beside it
        rub([(110, 212), (112, 120), (108, 60)], brown, 8)
        for k in range(17):
            a = q.uniform(0, 6.3)
            x, y = 110 + 52 * math.cos(a) * q.random(), 62 + 40 * math.sin(a) * q.random()
            rub([(x - 13, y), (x, y - 10), (x + 13, y), (x, y + 10), (x - 13, y)], green, 5)
        rub([(222, 150), (222, 188)], blue, 6), rub([(212, 212), (222, 188), (232, 212)], blue), rub([(206, 164), (238, 164)], blue)
        rub([(222 + 10 * math.cos(t), 138 + 10 * math.sin(t)) for t in range(8)], dark, 4)
    return worn(img, -0.10, 90)


def cup_ring(seed, w=130):
    """What a wet cup leaves: a line as thin as its foot, there where the cup leaned and gone where it did not."""
    q = np.random.default_rng(seed)
    y, x = np.mgrid[0:w, 0:w].astype(np.float32)
    d = np.hypot(x - w / 2, y - w / 2)
    t = np.arctan2(y - w / 2, x - w / 2)
    lean, gone = q.uniform(0, 6), sum(np.exp(-((np.angle(np.exp(1j * (t - q.uniform(-3.1, 3.1))))) / q.uniform(0.12, 0.40)) ** 2) for _ in range(3))
    a = np.exp(-((d - w * 0.36) / 1.5) ** 2) * np.clip(0.45 + 0.6 * np.sin(t + lean) + 0.5 * noise(w, w, 20) - gone, 0, 1)
    img = np.zeros((w, w, 4), np.uint8)
    img[..., :3], img[..., 3] = (50, 36, 23), np.clip(a, 0, 1) * 190
    return Image.fromarray(img)


def soft_strokes(w, h, strokes, blur):
    """Many strokes laid one over another, each (x, y, half its length, lean, width, tone, how strong). None of them has an end one could point at, and
    all of them have skipped."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for k, (x, y, long, a, wide, tone, much) in enumerate(strokes):
        x0, x1, y0, y1 = (int(v) for v in (x - long - 24, x + long + 24, y - long * abs(math.sin(a)) - wide - 24, y + long * abs(math.sin(a)) + wide + 24))
        one = Image.new("RGBA", (x1 - x0, y1 - y0), (*tone, 0))
        pen, bow = ImageDraw.Draw(one), long * 0.10 * math.sin(k * 2.4)
        spot = lambda t: (x - x0 + long * t * math.cos(a) - bow * (1 - t * t) * math.sin(a), y - y0 + long * t * math.sin(a) + bow * (1 - t * t) * math.cos(a))  # noqa: B023, E731
        for i in range(-7, 7):
            pen.line([spot(i / 7), spot((i + 1) / 7)], fill=(*tone, int(much * math.cos((i + 0.5) / 7 * 1.5))), width=max(1, round(wide * (0.45 + 0.55 * math.cos((i + 0.5) / 7 * 1.5)))))
        one = one.filter(ImageFilter.GaussianBlur(blur[k % len(blur)]))
        whole = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        whole.paste(one, (x0, y0))
        img = Image.alpha_composite(img, whole)
    a = np.asarray(img).copy()
    a[..., 3] = a[..., 3] * np.clip(0.15 + 1.5 * noise(w, h, 7, 3), 0, 1)
    return Image.fromarray(a)


def bagged(seed, way, w=1100, h=230):
    """Where bags swung against a wall on the way through a door: above the rail, thickest at the door and lowest down. `way`: at which end the door is."""
    q, strokes = np.random.default_rng(seed), []
    for k in range(520):
        x, up = q.exponential(w * 0.25) + 30, q.exponential(h * 0.24) + 8
        if x > w - 60 or up > h - 24:
            continue
        near = 1 - x / w
        pale = k % 5 == 0
        strokes.append((x if way < 0 else w - x, h - up, q.exponential(26) + 8, q.normal(0.10 * way, 0.20), q.uniform(1, 2.4) if pale else min(q.exponential(3.5), 8) + 1.2, (150, 146, 128) if pale else (52, 46, 37), q.uniform(30, 70) if pale else q.uniform(34, 100) * (0.45 + 0.55 * near)))
    return soft_strokes(w, h, strokes, (1.0, 2.2, 4.0))


def toed(seed, w=260, h=170):
    """Under a ladder: where toes found the board before they found the rung."""
    q = np.random.default_rng(seed)
    return soft_strokes(w, h, [(q.normal(w / 2, w * 0.15), q.normal(h * 0.52, h * 0.15), q.uniform(6, 24), q.normal(1.35, 0.30), q.exponential(3) + 1.2, (40, 37, 33), q.uniform(40, 110)) for _ in range(60)], (1.0, 2.0, 3.4))


def leant(seed, w=1300, h=110):
    """A line along a wall at the height of a shoulder, from sixty people getting into boots there: no more than a shine gone brown."""
    q = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    long, fine = noise(w, h, 240, 4), noise(w, h, 9, 3)
    a = np.exp(-((y - h * (0.5 + 0.16 * (long - 0.5))) / (h * (0.13 + 0.10 * long))) ** 2) * np.clip((long - 0.22) * 1.9, 0.10, 1) * (0.55 + 0.6 * fine)
    a *= np.clip(np.minimum(x, w - x) / 130, 0, 1)
    img = np.zeros((h, w, 4), np.uint8)
    img[..., :3], img[..., 3] = (74, 63, 47), np.clip(a, 0, 1) * 150
    return Image.alpha_composite(Image.fromarray(img), soft_strokes(w, h, [(q.uniform(120, w - 120), q.normal(h / 2, h * 0.09), q.uniform(14, 90), q.normal(0, 0.03), q.uniform(1, 3), (52, 46, 38), q.uniform(30, 80)) for _ in range(34)], (0.8, 1.5)))


def pushed(seed, w=170, h=430):
    """Skin grease down the edge of a panel that is pushed at the same place each time: thick at its left side, nothing at its right."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    n = noise(w, h, 60, 4)
    a = np.clip(1 - x / w * (1.15 + 0.7 * (n - 0.5)), 0, 1) ** 1.5 * np.exp(-((y - h * 0.5) / (h * (0.22 + 0.10 * n))) ** 2) * np.clip(np.minimum(y, h - y) / 40, 0, 1)
    img = np.zeros((h, w, 4), np.uint8)
    img[..., :3], img[..., 3] = (68, 57, 42), np.clip(a * (0.55 + 0.6 * noise(w, h, 13, 3)), 0, 1) * 205
    return Image.fromarray(img)


def limed(seed, w=460, h=330):
    """Water off a tap, dried where it landed for forty years: each drop a pale ring, the most of them low down, and some that ran."""
    q, img = np.random.default_rng(seed), Image.new("RGBA", (w, h), (0, 0, 0, 0))
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    haze = np.zeros((h, w, 4), np.uint8)
    haze[..., :3] = (120, 112, 88)
    haze[..., 3] = np.clip((y / h - 0.35) * 1.5, 0, 1) * np.clip(np.minimum(x, w - x) / 110, 0, 1) * np.clip((h - y) / 30, 0, 1) * (0.3 + noise(w, h, 40)) * 105
    d = ImageDraw.Draw(img)
    for k in range(420):
        u, v, r_ = q.normal(w * 0.55, w * 0.17), h - 12 - abs(q.normal(0, h * 0.33)), q.exponential(1.1) + 0.6
        if not (12 < u < w - 12 and 12 < v < h - 10):
            continue
        d.ellipse((u - r_, v - r_ * 1.15, u + r_, v + r_ * 1.15), fill=(184, 178, 156, int(q.uniform(40, 120))) if k % 3 else (80, 68, 48, int(q.uniform(90, 180))))
        if k % 17 == 0:
            d.line((u, v, u + q.normal(0, 1), min(h - 6, v + q.uniform(20, 90))), fill=(88, 77, 56, int(q.uniform(60, 120))), width=2)
    return Image.alpha_composite(Image.fromarray(haze), img.filter(ImageFilter.GaussianBlur(0.7)))


def trod(seed, w=2000, h=120):
    """The grey down the middle of a runner that everybody walked along. It has no edge."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    n = noise(w, h, 170, 5)
    a = np.clip(1.25 - np.abs(y - h * (0.5 + 0.22 * (noise(w, h, 420, 3) - 0.5))) / (h * (0.36 + 0.14 * (n - 0.4))), 0, 1)
    a = a * a * (3 - 2 * a) * np.clip(np.minimum(x, w - x) / 40, 0, 1) * np.clip(np.minimum(y, h - y) / 16, 0, 1) * (0.72 + 0.30 * noise(w, h, 26, 4))
    img = np.zeros((h, w, 4), np.uint8)
    img[..., :3], img[..., 3] = (78, 76, 70), np.clip(a, 0, 1) * 138
    return Image.fromarray(img)


def berth_plan(w=960, h=620):
    """The deck, as it was printed for whoever was new aboard: the four rooms and what stands in them, laid out as tools/blender/homes.py has them."""
    ink, img = (46, 54, 66), Image.new("RGBA", (w, h), (186, 180, 156, 255))
    d, k = ImageDraw.Draw(img), 26.0
    px = lambda x, z: (w / 2 + (x - 1.2) * k, h * 0.50 + z * k)  # noqa: E731
    box = lambda x0, z0, x1, z1, t=2, fill=None: d.rectangle((*px(x0, z0), *px(x1, z1)), outline=ink, width=t, fill=fill)  # noqa: E731
    box(-14.95, -7.45, 17.35, 7.45, 6)
    for x, half in ((-3.4, 1.14), (3.4, 1.14), (12.4, 0.89)):
        for a, b in ((-7.45, -half), (half, 7.45)):
            d.line((*px(x, a), *px(x, b)), fill=ink, width=5)
    for z in (-6.95, -3.2, 3.2, 6.95):
        for n in range(5):
            x = -4.80 - 2.18 * n
            box(x - 1.05, z - 0.45, x + 1.05, z + 0.45, 2, (164, 160, 140, 255))
            t = str(1 + 2 * (n + 5 * (-6.95, -3.2, 3.2, 6.95).index(z)))
            d.text(px(x, z), t, font=font(TEXT, 19), fill=ink, anchor="mm")
    box(-2.35, -0.68, 2.2, 0.68)
    for n in range(12):
        d.line((*px(-2.2 + 0.38 * n, -0.68), *px(-2.2 + 0.38 * n, 0.68)), fill=ink, width=1)
    d.rounded_rectangle((*px(6.3, -1.5), *px(10.3, 1.5)), 10, outline=ink, width=3)
    for z in (-4.7, 4.7):
        box(5.4, z - 0.42, 10.4, z + 0.42)
    for z in (-3.7, 3.7):
        d.ellipse((*px(14.0, z - 0.95), *px(15.9, z + 0.95)), outline=ink, width=3)
    for x, z, t in ((-9.2, 0, "BERTHS 1 TO 40"), (0.0, -3.4, "STAIR"), (0.0, 4.4, "PLANT"), (7.9, -6.6, "GALLEY HATCH"), (8.3, 0, "WINDOW"), (15.0, 0, "BOATS")):
        d.text(px(x, z), t, font=font(BOLD, 22), fill=ink, anchor="mm")
    d.text((38, 26), "LONG TOM   BERTH DECK", font=font(BOLD, 40), fill=ink)
    d.text((38, h - 58), "Frame 1 to 14. Drawn 2284, corrected 2291", font=font(TEXT, 26), fill=ink)
    for n in range(6):  # a scale of five metres
        d.line((w - 190 + n * k, h - 48, w - 190 + n * k, h - 36), fill=ink, width=2)
    d.line((w - 190, h - 36, w - 190 + 5 * k, h - 36), fill=ink, width=2)
    d.text((w - 48, h - 38), "5 m", font=font(TEXT, 20), fill=ink, anchor="lm")
    tone = np.asarray(img).copy()  # behind a frame it has gone brown, and nothing has been at it
    tone[..., :3] = np.clip(tone[..., :3] * (0.86 + 0.24 * noise(w, h, 160, 4))[..., None] * np.array((1.0, 0.985, 0.94)), 0, 255)
    return Image.fromarray(tone)


def names_of_homes():
    """Who slept where, as mill/mill_homes.gd has it."""
    import re
    told = (Path(__file__).resolve().parent.parent / "mill/mill_homes.gd").read_text(encoding="utf8")
    return re.findall(r'"([A-Z]+)"', re.search(r"const NAMES[^=]*= \[(.*?)\]", told, re.S).group(1))


TWICE = ("AHN", "BAPTISTE", "CORREIA", "DAHL", "EKE", "FAROUK", "GUPTA", "HORVAT", "IVERSEN", "JENSEN", "KEITA", "LOPEZ", "MARSH", "NAKAMURA", "OSEI", "PATEL", "RUIZ", "SATO", "TERRY", "UDDIN")


def berths():
    """What is written in the homes at Long Tom. Sixty people and forty beds: twenty of them were shared, one asleep while the other worked."""
    yield "horizon", horizon()  # much under 0: kept clean, and only a little rubbed
    yield "days", days()
    yield "bunks", words(["BUNKS 1 TO 40"], STENCIL, 130, (52, 58, 54), much=0.06, spread=3)
    yield "table", words(["TABLE"], STENCIL, 130, (52, 58, 54), much=0.06, spread=3)
    yield "boats", words(["BOATS"], STENCIL, 130, (52, 58, 54), much=0.06, spread=3)
    yield "wash", words(["WASH"], STENCIL, 110, (52, 58, 54), much=0.06, spread=3)
    yield "boat1", words(["BOAT 1"], STENCIL, 150, CREAM, much=0.14, spread=4)
    yield "boat2", words(["BOAT 2"], STENCIL, 150, CREAM, much=0.14, spread=4)
    yield "maker", plate(["40 berths, 1 table", "0.80 g at two turns a minute", "Tay Forge, Dundee  2284"], (150, 152, 150), BLACK, 34, "HOMES, LONG TOM", much=-0.12)
    yield "sleep", plate(["Twenty asleep at any hour.", "Doors by hand, boots by the stair."], CREAM, BLACK, 40, "QUIET PAST HERE", much=-0.12)
    yield "glass", plate(["Stand on the frame, not the glass"], CREAM, BLACK, 36, "WINDOW", much=-0.12)
    yield "water", plate(["Overhead tanks, 6", "Drink from the tap, wash from the wall"], (46, 92, 66), WHITE, 36, "WATER", much=-0.12)
    yield "plantlabel", plate(["1 kW and never more", "Do not open. Do not turn off."], YELLOW, BLACK, 36, "SMALL PLANT", much=-0.12)
    yield "stall", plate(["House droid. Feeds itself."], CREAM, BLACK, 32, "STALL", much=-0.12)
    yield "hand", plate(["Knows one hand"], CREAM, BLACK, 32, "BOAT DOOR", much=-0.12)
    yield "well", plate(["Lid off only with a boat under it"], YELLOW, BLACK, 40, "OPEN WELL", much=-0.12)
    yield "turns", plate(["Turn it when you lie down. Turn it when you get up."], CREAM, BLACK, 34, "IN BED", rim=False, much=-0.12)
    yield "rota", listed("WATER, 2 MIN", [("1", "Oke", "Kim", "Ros"), ("2", "Lamb", "Gill", "-"), ("3", "Hal", "Ama", "Yil"), ("4", "Tor", "", "swap")], 360, 30, much=-0.15)
    yield "turnsheet", listed("WHO COOKS", [("mon", "Reyes"), ("tue", "Reyes"), ("wed", "Blom, sorry"), ("thu", "Reyes"), ("fri", "Reyes")], 330, 30, much=-0.15)
    yield "take", listed("TAKE", [("water", "480"), ("bread", "95"), ("seed", "12"), ("coats", "150"), ("tools", "60"), ("us", "3 870")], 380, 38, much=-0.15)
    yield "leave", listed("LEAVE", [("books",), ("the fiddle",), ("irons",), ("pots, but one",), ("beds",)], 330, 38, much=-0.15)
    yield "grew", grew("Mina", (("day 3", 0.93), ("40", 0.945), ("88", 0.962), ("131", 0.98), ("170", 0.995), ("212", 1.012)), low=0.90, high=1.04)
    for k in range(1, 4):
        yield f"crayon{k}", crayoned(k)
    for k in range(1, 9):
        yield f"ghost{k}", ghost(k, *((240, 170), (170, 230), (150, 150), (300, 190))[k % 4])
    for k in range(1, 5):
        yield f"cup{k}", cup_ring(k)
    for n in names_of_homes():
        yield f"n_{n}", words([n], TEXT, 40, (44, 42, 40), much=0.12, pad=4)
    for k, n in enumerate(TWICE):
        yield f"t_{k}", plate([n.lower().capitalize() + (", nights" if k % 3 else ", days")], (186, 174, 136), (34, 40, 84) if k % 2 else (44, 42, 40), 44, rim=False, much=0.2)
    for k in range(1, 21):
        yield f"b{k}", number(k, (58, 66, 60), 0.24, 150)
    for k in range(1, 25):
        yield f"p{k}", words([f"{random.choice('ABCD')} {random.randint(1, 48)}"], TEXT, 30, (84, 82, 74), much=0.2, pad=4)
    for name, text, g in (("air", "AIR", (52, 84, 118)), ("cold", "COLD WATER", GREEN), ("hot", "WARM WATER", (92, 62, 40)), ("drain", "DRAIN", (70, 70, 66))):
        yield name, arrow(text, g, size=40)
    for k in range(1, 6):
        yield f"wept{k}", wept(k + 60, 240, 460)
    for k in range(1, 4):
        rub = rubbed(k + 20, 620, 420)
        rub.putalpha(rub.getchannel("A").point(lambda v: int(v * 0.6)))
        yield f"rub{k}", rub
    yield "kick", kicked(0.10, 0.5).resize((456, 276), Image.LANCZOS)
    yield "kick2", kicked(0.22, 0.4).resize((456, 276), Image.LANCZOS)
    yield "spilt1", spilt(18)
    yield "spilt2", spilt(19)
    yield "castings", tally(9).resize((420, 132), Image.LANCZOS)
    yield "note_wake", words(["wake me at six"], PEN, 60, (40, 48, 96), much=0.1)
    yield "note_back", words(["your turn to sleep", "bread under the cup"], PEN, 60, (46, 44, 42), gap=0.8, much=0.1)
    yield "note_move", words(["your move"], PEN, 60, (40, 48, 96), much=0.1)
    yield "note_quiet", words(["not after ten, please"], PEN, 60, (46, 44, 42), much=0.1)
    yield "aid", plate(["Burns: water, ten minutes"], (46, 92, 66), WHITE, 32, "FIRST AID", much=-0.12)
    for k, (word, n) in enumerate((("CASTS", 211), ("SLAG", 4), ("WEIGHTS", 31), ("BREAD", 1), ("POEMS", 2)), 1):
        yield f"spine{k}", plate([word], CREAM, BLACK, 24, str(n), rim=False, much=-0.12)
    yield "queue", words(["1"], HAND, 200, (196, 192, 180), much=0.55)
    yield "queue2", words(["2"], HAND, 200, (196, 192, 180), much=0.55)
    yield "lane", lane(6)
    yield "lake", listed("LAKE", [("sky", "grey 3, white 2"), ("water", "blue 2, soot 1"), ("trees", "green, soot"), ("the jetty", "longer"), ("moon?", "")], 330, 38, much=-0.15)
    # What the walls had from hands, bags, boots and water, and what hangs on them.
    for k, way in ((1, 1), (2, -1), (3, 1), (4, -1)):
        yield f"bags{k}", bagged(k + 30, way)
    for k in range(1, 4):
        yield f"toes{k}", toed(k + 40)
    for k in range(1, 3):
        yield f"lean{k}", leant(k + 50)
        yield f"push{k}", pushed(k + 60)
    yield "limed", limed(5)
    yield "trod", trod(7)
    yield "plan", berth_plan()
    yield "firepoint", plate(["Powder, 4 kg", "Weighed day 180"], CREAM, BLACK, 40, "FIRE POINT 2", much=-0.12)
    yield "powder", plate(["4 kg", "full 6.1"], CREAM, BLACK, 40, "POWDER", rim=False, much=-0.12)
    for k, word in enumerate(("Salt", "Yeast", "Tea", "Soap"), 1):
        yield f"tin{k}", plate([word], (190, 180, 146), (44, 42, 40), 44, rim=False, much=0.15)


def bumped(size, seed=17):
    """What the corners of carts left on a wall, all at one height: long flat smears of black rubber, and through them, finer, the scratches where
    a bolt got down to the metal."""
    q, w, h = random.Random(seed), 1000, 604
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for k in range(46):
        bare = k > 27
        x, y, a = q.gauss(w / 2, 150), q.gauss(h / 2, 74), q.gauss(0.0, 0.05)
        long, wide = q.uniform(60, 250) * (0.7 if bare else 1), q.uniform(1.5, 4) if bare else q.uniform(4, 26)
        ends = [(max(24, min(w - 24, x + s * long * np.cos(a))), max(24, min(h - 24, y + s * long * np.sin(a)))) for s in (-1, 1)]
        one = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(one).line(ends, fill=(*((168, 166, 158) if bare else (24, 23, 22)), q.randint(150, 235) if bare else q.randint(60, 165)), width=max(2, int(wide)))
        img = Image.alpha_composite(img, one.filter(ImageFilter.GaussianBlur(0.8 if bare else q.uniform(1.5, 6))))
    return worn(img, 0.40, 50).resize(size, Image.LANCZOS)


def dragged(seed, w, h=52):
    """What the corner of a cart cut into a wall as it was pushed past: one long line down to the metal, thin, leant on harder here than there, and a
    fainter one or two that keep it company for a part of the way."""
    q = np.random.default_rng(seed)
    img = np.zeros((h, w, 4), np.float32)
    x, y = np.arange(w), np.arange(h)[:, None]
    ends = np.clip(np.minimum(x / (w * 0.10), (w - x) / (w * 0.04)), 0, 1)
    for off, thick, much, a, b in ((0, 2.3, 1.0, 0.0, 1.0), (12, 1.2, 0.65, 0.12, 0.55), (-10, 1.2, 0.55, 0.48, 0.94)):
        line = h / 2 + off + 7 * (noise(w, h, 900, 2)[0] - 0.5) + 2.4 * (noise(w, h, 120, 3)[1] - 0.5)
        lean = np.clip((noise(w, h, 170, 3)[2] - 0.30) * 4, 0.10, 1) * ends * much * ((x > a * w) & (x < b * w))
        lean *= np.clip((q.random(w) + 0.75), 0, 1)
        d = y - line
        dark = np.exp(-((d - 2.2) / (thick * 2.3)) ** 4) * 0.88 * np.sqrt(lean)  # the rubber and dirt that stayed along the lower lip of it
        pale = np.exp(-(d / thick) ** 2) * 0.95 * lean
        for a_, colour in ((dark, (22, 21, 19)), (pale, (226, 224, 216))):
            old = img[..., 3]
            new = a_ + old * (1 - a_)
            img[..., :3] = np.where(new[..., None] > 0.001, (np.array(colour) * a_[..., None] + img[..., :3] * (old * (1 - a_))[..., None]) / np.maximum(new, 0.001)[..., None], img[..., :3])
            img[..., 3] = new
    img[..., 3] *= 255
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def bared(seed, w=64, h=84):
    """The edge of a post that everything pushed past it caught on: paint gone in slivers that run the way they went, bright under it."""
    q = random.Random(seed)
    img = Image.new("RGBA", (w * 4, h * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    all_ = [(h * 2 + q.gauss(0, h * 0.52), min(abs(q.gauss(0, w * 1.5)) + 10, w * 4 - 40), q.uniform(3, 11), q.randint(196, 234)) for _ in range(34)]
    for more, ink in ((7, (30, 26, 23)), (0, None)):  # first the broken edge of the paint and the dirt in it, then the metal
        for y, long, t, tone in all_:
            d.polygon([(0, y - t - more), (long * 0.6, y - t * 0.6 - more), (long + more * 3, y), (long * 0.5, y + t * 0.7 + more), (0, y + t + more)], fill=(*(ink or (tone, tone - 2, tone - 9)), 240))
    return img.resize((w, h), Image.LANCZOS)


def swung(seed, w=300, h=470):
    """What a suit does to the wall behind its hook in a ship that is never still: the ring of its neck and its buckles draw the same few short arcs,
    all about the hook, and where its shoulders lie the paint has gone a little dark and smooth."""
    q = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    hook = (w / 2, -86.0)
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = (74, 66, 54)
    soft = noise(w, h, 60, 4)
    for dx in (-62, 62):  # the shoulders
        img[..., 3] += np.exp(-((x - w / 2 - dx) / 40) ** 2 - ((y - 130) / 62) ** 2) * (0.10 + 0.22 * soft) * 255
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    for far, count in ((150, 9), (292, 14), (430, 7)):  # neck ring, buckles, what hung off the belt
        lean = q.normal(0, 2.5)
        for _ in range(count):
            one = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            r, mid, half = far + q.normal(0, 7), 90 + lean + q.normal(0, 5), q.uniform(2.0, 9.0)
            pale = q.random() < 0.62
            ImageDraw.Draw(one).arc((hook[0] - r, hook[1] - r, hook[0] + r, hook[1] + r), mid - half, mid + half, fill=(214, 206, 186, int(q.uniform(60, 170))) if pale else (44, 40, 34, int(q.uniform(50, 130))), width=int(q.integers(1, 4)))
            out.alpha_composite(one.filter(ImageFilter.GaussianBlur(0.6)))
    return out


def booted(seed, w=420, h=170):
    """Toes and heels against the foot of a wall, of people who sat and pulled boots on: short black strokes of rubber, no two alike."""
    q = random.Random(seed)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for _ in range(q.randint(6, 10)):
        x, y, a = q.uniform(60, w - 60), h - 24 - abs(q.gauss(0, h * 0.30)), q.gauss(0, 0.55)
        long, bend = q.uniform(14, 46), q.uniform(-9, 9)
        line = [(x + (t - 0.5) * 2 * long * np.cos(a) - bend * (1 - (2 * t - 1) ** 2) * np.sin(a), max(8, y + (t - 0.5) * 2 * long * np.sin(a) + bend * (1 - (2 * t - 1) ** 2) * np.cos(a))) for t in [k / 8 for k in range(9)]]
        for j in range(q.randint(1, 3)):
            one = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            ImageDraw.Draw(one).line([(u + j * 2, v + j * 5) for u, v in line], fill=(24, 23, 21, q.randint(90, 200)), width=q.randint(2, 7), joint="curve")
            out.alpha_composite(one.filter(ImageFilter.GaussianBlur(q.uniform(0.7, 1.8))))
    return worn(out, 0.30, 40)


def settled(seed, w=1900, h=92):
    """Dust along the foot of a wall: thick where the wall meets what sticks out of it, and thinning up to nothing, higher in the corners the air never
    stirred than where people walked by."""
    y = np.arange(h)[:, None].astype(np.float32)
    top = 10 + 46 * noise(w, h, 420, 3)[seed % h] + 10 * noise(w, h, 60, 3)[(seed * 7) % h]
    up_ = h - y
    a = np.clip(1 - up_ / top, 0, 1) ** 1.3 * (0.55 + 0.45 * noise(w, h, 9, 2)) * 1.05
    ends = np.clip(np.minimum(np.arange(w) / 60, (w - np.arange(w)) / 60), 0, 1)
    img = np.zeros((h, w, 4), np.uint8)
    img[..., :3] = (158, 143, 119)
    img[..., 3] = np.clip(a * ends, 0, 1) * 255
    return Image.fromarray(img)


def before_out(d):
    """What was gone through, aloud, before the outer door: printed; and ticked in pencil, one column each time, rubbed out and begun again."""
    d.rounded_rectangle((6, 6, 673, 553), 10, outline=(*BLACK, 255), width=3)
    d.text((34, 22), "BEFORE THE OUTER DOOR", font=font(BOLD, 48), fill=BLACK)
    for k, line in enumerate(("Helmet down and turned", "Gloves on, rings locked", "Air above half", "Line clipped", "Lamp works", "Somebody knows")):
        y = 100 + k * 73
        d.text((34, y), f"{k + 1}  {line}", font=font(TEXT, 42), fill=BLACK)
        for j in range(4):
            x = 478 + j * 47
            d.rectangle((x, y + 6, x + 34, y + 40), outline=BLACK, width=2)
            if j < 3 or k < 4:
                n = random.randint(-3, 3)
                d.line([(x + 6, y + 24 + n), (x + 14, y + 35), (x + 33 + n, y + 4 + n)], fill=(92, 90, 88), width=4)


def airlock():
    """Between the mill and the crew: how to come in clean, and how to go out and come back."""
    want = {"suits", "kick", "spilt", "hand1", "hand2", "tag1", "tag2", "tag3", "scale1"}
    yield from ((name, bumped(img.size) if name == "kick" else img) for name, img in quarters() if name in want)
    for k in (1, 2):
        yield f"worn{k}", rubbed(110 + k)
    yield "living", words(["LIVING SIDE"], STENCIL, 260, (74, 82, 87), pad=20, much=0.25, spread=3)
    yield "blow", plate(["Stand on the grating", "Press, shut your eyes", "Turn once round", "Sleds: hatches shut first"], CREAM, BLACK, 48, "BLOW DOWN", much=0.02)
    yield "hose", plate(["Boots, then the floor"], CREAM, BLACK, 40, "RINSE", much=0.02)
    yield "masks", plate(["Pull to the face and walk out", "Hang it back clean"], YELLOW, BLACK, 42, "8 MASKS", much=0.02)
    yield "to_crew", plate(["Boots off past this door", "Someone is always asleep"], CREAM, BLACK, 44, "CREW", much=0.02)
    yield "two", words(["ONE DOOR AT A TIME"], BOLD, 70, CREAM, much=0.15)
    yield "clip", plate(["Clip on before the outer door"], YELLOW, BLACK, 42, "LINES", much=0.02)
    yield "h_line", words(["short one is mine.  K."], PEN, 90, (40, 48, 96), much=0.1)
    yield "drag1", dragged(5, 1900)
    yield "drag2", dragged(8, 1240)
    yield "drag3", dragged(13, 620)
    for k in range(1, 5):
        yield f"bared{k}", bared(20 + k)
        yield f"swung{k}", swung(30 + k)
        yield f"booted{k}", booted(40 + k)
    for k in range(1, 4):
        yield f"settled{k}", settled(50 + k * 9)
    yield "before_out", card(680, 560, before_out, WHITE, 0.03)


SLOTS = ["Marta", "Joss", "Idris", "Old Bram", "Nell", "Sister Coe", "Teodor", "Fay", "Lund", "Aoife", "Pip", "Ruben", "Hanne", "Wick", "Dora", "Tomas", "Mr Oyelaran", "Greet", "Sunniva", "Kit", "Ansel", "Bea", "Yusuf", "Carrow", "Effie", "Matron", "Ilse", "Gareth", "Noor", "Dunstan", "Vera", "Lok", "Maud", "Petr", "Sorrel", "", "", "", "", ""]


def chalked(rows, w, h, watches):
    """The slate at the mast: a stroke for every watch that the crown was felt and was cold, five and five, till nobody was there to put one."""
    q = random.Random(12)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    chalk = lambda: (*[int(v * q.uniform(0.86, 1.0)) for v in (214, 212, 202)], q.randint(150, 225))
    d.text((40, 14), "COLD, BY HAND", font=font(HAND, 74), fill=chalk())
    d.line([(36, 112), (w - 50, 108)], fill=chalk(), width=5)
    x, y, k = 48, 140, 0
    while k < watches:
        for i in range(5):
            if k >= watches:
                break
            lean = q.uniform(-4, 4)
            if i < 4:
                d.line([(x + i * 15 + lean, y + q.uniform(-3, 3)), (x + i * 15 - lean, y + 58 + q.uniform(-4, 4))], fill=chalk(), width=q.choice((4, 5, 6)))
            else:
                d.line([(x - 10, y + 46), (x + 60, y + 12)], fill=chalk(), width=5)
            k += 1
        x += 96
        if x > w - 110:
            x, y = 48 + q.randint(-6, 10), y + 80
    soft = img.filter(ImageFilter.GaussianBlur(0.9))
    dust = np.zeros((h, w, 4), np.uint8)
    dust[..., :3], dust[..., 3] = (170, 170, 164), np.clip(noise(w, h, 130) - 0.42, 0, 1) * 150
    out = Image.fromarray(dust)
    out.alpha_composite(soft)
    return worn(out, 0.06, 80)


def parasol_deck():
    """Outside the wards of the hospital ship: at the foot of her stem, along the side that the light goes over, on the ward's door, and in the linen room.
    Most of it was written by people who had to go about with a shaft of sunlight coming round every five minutes, and got used to it."""
    ink = (52, 58, 60)
    yield "name", words(["PARASOL"], STENCIL, 560, ink, much=0.42, spread=6)
    yield "knock", words(["KNOCK THREE TIMES.", "WAIT.", "SOMEBODY MAY BE AWAKE."], STENCIL, 120, (38, 42, 42), much=0.30, spread=2)
    yield "slate", chalked(8, 1240, 860, 206)
    yield "drag", plate(["Slows her, does not hold her", "Give it a minute"], CREAM, BLACK, 40, "SHADE DRAG", much=0.2)
    yield "crown", plate(["Two fingers clear all round", "Must stay in the dark"], YELLOW, BLACK, 44, "NOTHING TOUCHES", much=0.2)
    yield "cells", plate(["Door motor, 900 W"], CREAM, BLACK, 36, "LIGHT CELL", much=0.25)
    yield "sheets", plate(["Forty. Count them out", "Count them in"], CREAM, BLACK, 40, "FILM, ON FRAMES", much=0.15)
    yield "ward", words(["WARD"], STENCIL, 300, ink, much=0.4, spread=4)
    yield "linen", words(["LINEN"], STENCIL, 260, ink, much=0.42, spread=4)
    yield "lock", words(["LOCK 2"], STENCIL, 170, ink, much=0.18, spread=3)
    yield "stem", words(["STEM"], STENCIL, 200, ink, much=0.45, spread=3)
    for k in range(1, 13):
        yield f"m{k}", words([f"M {k}"], STENCIL, 150, ink, much=0.42, spread=2)
    for k in range(1, 11):
        yield f"w{k}", words([f"W {k}"], STENCIL, 90, ink, much=0.42, spread=2)
    for k, t in enumerate(("FR 4", "FR 9", "FR 14", "VOID 3", "VOID 4", "TANK 2")):
        yield f"fr{k + 1}", words([t], STENCIL, 110, (142, 144, 136), much=0.5, spread=2)
    for k, t in enumerate(("P 7", "P 12", "P 31", "P 40", "S 2")):
        yield f"p{k + 1}", words([t], STENCIL, 84, (96, 100, 100), much=0.5, spread=2)
    yield "wards", arrow("WARDS", (74, 80, 80), WHITE, 90, 0.35)
    yield "bring", plate(["bring it back"], (196, 188, 164), (40, 40, 60), 60, rim=False, much=0.15)
    for k in range(6):
        yield f"cord{k + 1}", plate([str((k + 1) * 10)], (196, 188, 164), (40, 40, 40), 80, rim=False, much=0.1)
    # By hand, in the two places where they stood while it went over.
    yield "five", words(["5 min round", "4 min 58"], HAND, 110, (44, 46, 48), gap=1.0, much=0.25)
    yield "count", words(["dark at the trolley", "= time to go"], PEN, 150, (40, 48, 96), gap=0.78, much=0.12)
    yield "who", words(["Marta  Joss  Idris", "Nell and the twins", "Lund, twice"], PEN, 130, (52, 50, 48), gap=0.8, much=0.15)
    yield "tally", tally(13)
    yield "tally2", tally(8)
    yield "sew", words(["needle is up there"], PEN, 130, (52, 50, 48), much=0.12)
    yield "out", listed("OUT", [("sheet 9", "Joss", "shade"), ("sheet 10", "Joss", "shade"), ("cord, 1", "Idris", "shade"), ("sheet 22", "Nell", "bed 8"), ("blankets 6", "Coe", "boats"), ("sheet 31", "Lund", ""), ("blankets 9", "Coe", "boats"), ("sheet 7", "Fay", "trolley")], 560, 40)
    yield "in", listed("IN", [("sheet 12", "Marta"), ("sheet 3", "Bram"), ("", ""), ("", ""), ("", "")], 380, 40)
    for k, n in enumerate(SLOTS):
        q = random.Random(k)
        ground = tuple(int(v * q.uniform(0.86, 1.02)) for v in (198, 191, 168))
        img = plate([" "], ground, (40, 44, 80), 46, rim=False, wide=330, much=0.10)
        d = ImageDraw.Draw(img)
        d.text((14, 20), f"{k + 1}", font=font(BOLD, 52), fill=(*BLACK, 255))
        d.text((84 + q.randint(0, 14), 14 + q.randint(-4, 6)), n, font=font(q.choice((PEN, PEN, HAND)), 62 if len(n) < 9 else 46), fill=(*q.choice(((40, 48, 96), (46, 44, 42), (60, 40, 34))), 255), stroke_width=1)
        yield f"slot{k + 1}", img
    for k in range(1, 4):
        yield f"grease{k}", handled(60 + k)
    yield "palm", trodden(77, 460, 520)  # a hand, and not two feet: but it wears a coat of paint through in the same way
    for k in range(1, 4):
        yield f"scuff{k}", [kicked(0.10, 0.6).resize((560, 340), Image.LANCZOS), leaned(81, (60, 56, 50)), leaned(83, (150, 146, 134))][k - 1]
    for k in range(1, 6):
        yield f"scrape{k}", scraped(k * 17 + 2)
    for k in range(1, 3):
        yield f"stood{k}", trodden(90 + k)
    line = Image.new("RGBA", (62, 800), (150, 122, 60, 255))  # the way to walk; the sun has had the yellow out of it
    yield "stripe", worn(line, 0.62, 70)
    # The linen room: which bay this is; what trolleys rubbed off on the wall; and what the feet of a rack did to the floor. None of them is taller than what
    # was on the sheet before, so that nothing on it moves.
    for k in range(1, 7):
        yield f"bay{k}", words([f"L {k}"], STENCIL, 46, (70, 76, 77), pad=4, much=0.06, spread=1)
    for k in range(1, 4):
        yield f"rub{k}", gone_by(k * 7 + 1)
    for k in range(1, 3):
        yield f"arc{k}", turned_on(k * 5 + 2)


# The hands on the rails of the Parasol's ward. Letters are drawn here a stroke at a time, as a stick of chalk makes them, for every one of these
# was written by somebody else and no two may look like the same font. On a grid 6 wide and 9 high; small letters are 6 high.
LETTERS = {
    "A": "00 39 60;13 53", "B": "00 09 48 56 35 05;35 62 50 00", "C": "67 48 17 04 12 40 62", "D": "00 09 47 64 42 00", "E": "69 09 00 60;05 45", "F": "69 09 00;05 45", "G": "67 38 07 02 30 62 64 34",
    "H": "09 00;69 60;05 65", "I": "39 30", "J": "49 42 20 02", "K": "09 00;69 04 60", "L": "09 00 50", "M": "00 09 34 69 60", "N": "00 09 60 69", "O": "39 17 04 12 30 52 64 57 39", "P": "00 09 48 66 44 04",
    "Q": "39 17 04 12 30 52 64 57 39;42 7-1", "R": "00 09 48 66 45 05;25 60", "S": "68 39 07 35 62 30 01", "T": "09 69;39 30", "U": "09 03 30 63 69", "V": "09 30 69", "W": "09 20 35 40 69", "X": "09 60;69 00", "Y": "09 35 69;35 30", "Z": "09 69 00 60",
    "a": "55 26 03 20 53;56 52 60", "b": "09 00;04 36 53 30 01", "c": "55 26 03 20 51", "d": "55 26 03 20 53;59 51 60", "e": "03 53 46 26 03 20 51", "f": "58 39 27 20;06 46", "g": "55 26 03 20 53;56 5-1 3-3 0-2", "h": "09 00;04 36 54 50",
    "i": "26 20;28 29", "j": "36 3-1 1-3;38 39", "k": "09 00;46 03 50", "l": "19 11 30", "m": "06 00;04 26 34 30;34 56 64 60", "n": "06 00;04 36 54 50", "o": "26 05 02 20 42 45 26", "p": "06 0-3;04 36 53 30 01", "q": "55 26 03 20 53;56 5-3",
    "r": "06 00;04 26 45", "s": "55 26 05 43 20 01", "t": "28 21 40;06 46", "u": "06 02 20 53;56 50", "v": "06 20 46", "w": "06 10 34 50 66", "x": "06 40;46 00", "y": "06 23;56 0-3", "z": "06 46 00 50",
    ".": "10 11", " ": "", "7": "09 69 20", "'": "19 17",
    "0": "39 17 04 12 30 52 64 57 39", "1": "17 39 30", "2": "07 29 49 57 55 00 60", "3": "08 39 57 35 53 30 01", "4": "49 03 63;46 40", "5": "59 09 05 36 53 30 01", "8": "35 07 39 57 35 02 30 62 35", "9": "46 15 07 29 48 46 30", "6": "59 26 03 11 30 52 44 25 04",
}
ROUND = set("BCDGJOPQRSUabcdefghjmnopqrstuwy")
# Whose hand: letters (print is stiff, script leans and runs), how high in mm, lean, how wide, how it wanders, how hard it presses, how far apart. And
# how that hand keeps count: gates of five, sixes, all in a row, threes, boxes of five, or the five strokes of the one word half the world counts by.
HANDS = {
    "nurse": (44, 0.10, 0.80, 0.4, 0.75, 1.15, "six"), "I. Halloran": (46, 0.28, 0.72, 0.8, 0.62, 1.05, "gate"), "Ines": (58, 0.16, 0.95, 0.9, 0.80, 1.10, "threes"), "TOMASZ": (50, -0.04, 0.92, 1.2, 1.15, 1.20, "gate"),
    "Adaeze": (54, 0.22, 0.86, 0.6, 0.85, 1.02, "six"), "BRANDT": (62, 0.0, 0.70, 0.7, 1.35, 1.10, "row"), "wen": (56, 0.05, 1.00, 0.8, 0.95, 1.15, "word"), "Okafor": (60, 0.12, 0.88, 1.0, 1.10, 1.08, "gate"),
    "MILO": (48, 0.14, 1.05, 1.5, 0.90, 1.35, "row"), "Sunniva": (48, 0.34, 0.78, 0.5, 0.60, 0.98, "threes"), "DELGADO": (44, 0.06, 0.82, 0.8, 1.20, 1.12, "box"), "Priya": (60, 0.18, 0.92, 0.7, 0.82, 1.06, "six"),
    "COOK": (72, -0.06, 1.00, 1.3, 1.50, 1.12, "gate"), "Rosa M.": (50, 0.24, 0.90, 0.9, 0.78, 1.10, "row"), "PEARL 7": (64, -0.03, 0.96, 3.4, 1.00, 1.25, "child"), "Pearls dad": (46, 0.10, 0.84, 1.0, 1.05, 1.04, "gate"),
    "Yusuf": (56, -0.10, 0.90, 0.8, 0.88, 1.10, "threes"), "HAAKON": (56, 0.0, 0.76, 0.5, 1.10, 1.24, "gate"), "Lindiwe": (52, 0.20, 0.82, 0.6, 0.70, 1.04, "box"), "old Petrov": (42, 0.30, 0.80, 2.4, 0.72, 1.02, "row"),
    "MAREK": (58, 0.08, 0.86, 1.1, 1.30, 1.06, "gate"), "Josune": (56, 0.14, 1.00, 0.7, 0.84, 1.08, "six"), "B. Quist": (48, 0.26, 0.76, 0.9, 0.95, 1.06, "threes"), "Noor": (62, 0.12, 1.04, 0.6, 0.76, 1.12, "gate"),
    "Ilse": (60, 0.06, 0.90, 1.8, 0.66, 1.14, ""), "Ilse2": (60, 0.06, 0.90, 1.8, 0.80, 1.14, "row"), "nurse_": (118, 0.05, 0.86, 0.5, 2.40, 1.10, "six"), "S-1": (46, 0.0, 1.0, 0.0, 0.85, 1.0, "even"),
}
# The rails in the order they were woken: how many hours it took. Each name kept count on the next rail. S-1 kept count on the last of all, and
# ran down first.
WOKEN = [("I. Halloran", 18), ("Ines", 18), ("TOMASZ", 18), ("Adaeze", 17), ("BRANDT", 18), ("wen", 18), ("Okafor", 18), ("MILO", 16), ("Sunniva", 18), ("DELGADO", 17), ("Priya", 18), ("COOK", 18),
         ("Rosa M.", 18), ("PEARL 7", 12), ("Pearls dad", 18), ("Yusuf", 18), ("HAAKON", 18), ("Lindiwe", 17), ("old Petrov", 18), ("MAREK", 18), ("Josune", 16), ("B. Quist", 18), ("Noor", 18), ("Ilse", 13)]


def eased(pts, n=7):
    """A curve through points, as a wrist makes it."""
    q = [pts[0], *pts, pts[-1]]
    out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * b[i] + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t ** 3) for i in (0, 1)))
    return out + [pts[-1]]


class Chalked:
    """A slate being written on: `w` by `h` dots, a dot to the millimetre, drawn four times as big."""

    def __init__(self, w, h, seed):
        self.w, self.h, self.q, self.on = w, h, random.Random(seed), Image.new("L", (w * 4, h * 4), 0)

    def line(self, pts, hard, thick=5.2):
        """One pull of the chalk: never quite as wide or as hard from one end to the other."""
        d, a = ImageDraw.Draw(self.on), self.q.uniform(0, 9)
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) * 1.5))
            for k in range(n):
                x, y = x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n
                r = thick * 2 * (0.62 + 0.30 * hard) * (0.86 + 0.14 * math.sin(a + (x + y) * 0.11))
                d.ellipse((x * 4 - r, y * 4 - r * 0.86, x * 4 + r, y * 4 + r * 0.86), fill=int(min(255, 150 + 85 * hard)))

    def write(self, text, x, y, hand):
        """Words from `x`, standing on `y`. Gives back where they end."""
        high, lean, wide, wander, hard, apart, _ = HANDS[hand]
        u, q = high / 9, self.q
        drift = q.uniform(-0.012, 0.03) * (1 + wander)
        x0 = x
        for ch in text:
            far = 0
            for stroke in LETTERS[ch].split(";") if LETTERS[ch] else []:
                pts = []
                for c in stroke.split(" "):
                    a, b = int(c[0]), int(c[1:])
                    far = max(far, a)
                    a, b = a + q.gauss(0, 0.13) * wander, b + q.gauss(0, 0.13) * wander
                    pts.append((x + a * u * wide + b * u * lean, y - b * u + (x - x0) * -drift))
                if ch == "R" and hand == "PEARL 7":  # she is seven
                    pts = [(2 * x + 6 * u * wide - a, b) for a, b in pts]
                self.line(eased(pts) if ch in ROUND else pts, hard)
            x += (far + 1.9 + q.gauss(0, 0.18) * wander) * u * wide * apart if ch != " " else 4.6 * u * wide
        return x

    def count(self, n, x, y, hand):
        """`n` hours, one stroke for each, from `x`, standing on `y`."""
        high, lean, _, wander, hard, _, way = HANDS[hand]
        q, h = self.q, {"child": 52, "word": 50, "box": 38, "even": 46}.get(way, 40 + high * 0.14)

        def one(x, h=h, lean=lean):
            w = max(0.35, wander)
            self.line([(x + q.gauss(0, 1.1) * w, y + q.gauss(0, 1.6) * w), (x + h * lean * 0.6 + q.gauss(0, 1.3) * w, y - h + q.gauss(0, 2.0) * w)], hard)
        for k in range(n):
            if way == "even":
                self.line([(x, y), (x, y - 46)], hard, 4.4)
                x += 17
                continue
            if way == "gate":
                if k % 5 == 4:
                    self.line([(x - 52 + q.gauss(0, 2), y - h * 0.18 + q.gauss(0, 2)), (x - 3 + q.gauss(0, 2), y - h * 0.86 + q.gauss(0, 2))], hard)
                    x += 12
                    continue
                one(x)
                x += 11.5 + q.gauss(0, 0.8) * wander
            elif way == "word":  # across, down, a short one across, a short one down, and across the foot
                j = k % 5
                a = [((4, 48), (40, 49)), ((22, 48), (22, 3)), ((22, 27), (38, 28)), ((9, 27), (9, 3)), ((0, 2), (45, 3))][j]
                self.line([(x + c + q.gauss(0, 0.7), y - d + q.gauss(0, 0.7)) for c, d in a], hard, 4.2)
                x += 58 if j == 4 else 0
            elif way == "box":
                j = k % 5
                a = [((0, 0), (0, 38)), ((0, 38), (36, 38)), ((36, 38), (36, 0)), ((36, 0), (0, 0)), ((0, 0), (36, 38))][j]
                self.line([(x + c + q.gauss(0, 1.1), y - d + q.gauss(0, 1.1)) for c, d in a], hard, 4.2)
                x += 52 if j == 4 else 0
            elif way == "child":
                one(x, h * q.uniform(0.62, 1.1), q.uniform(-0.25, 0.3))
                x += q.uniform(18, 34)
            else:
                one(x)
                x += (13.5 if way != "row" else 17) + q.gauss(0, 0.9) * wander + (13 if way == "six" and k % 6 == 5 else 11 if way == "threes" and k % 3 == 2 else 0)
        return x

    def done(self, sleeve=0.10):
        """Chalk takes to the tops of the paint and misses the hollows; and a sleeve has been across it."""
        a = np.asarray(self.on.resize((self.w, self.h), Image.BOX), np.float32) / 255
        fine, broad = noise(self.w, self.h, 2.2, 2), noise(self.w, self.h, 40)
        on = np.clip(a * 1.25 - np.clip((fine - 0.40) * 2.6, 0, 1) * 0.72 * (0.7 + 0.6 * broad), 0, 1)
        dust = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7)), np.float32) / 255
        drawn = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).transform((self.w, self.h), Image.AFFINE, (1, 0, -14, 0, 1, 3)).filter(ImageFilter.BoxBlur(9)), np.float32) / 255
        on = np.maximum(on * (0.80 + 0.3 * broad), dust * 0.20 + drawn * sleeve * 3 * broad)
        out = np.dstack([np.full(a.shape, v, np.float32) * (0.94 + 0.10 * broad) for v in (198, 196, 187)] + [np.clip(on, 0, 1) * 255])
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def ward():
    """The beds of the Parasol: a number to each, the hours in chalk under it, and a name."""
    by = "nurse"
    for k, (name, hours) in enumerate(WOKEN, 1):
        c = Chalked(664, 176, 900 + k)
        end = c.count(hours, 26 + c.q.uniform(0, 14), 76 + c.q.uniform(-4, 4), "S-1" if k == len(WOKEN) else by)
        long = Chalked(2400, 176, 1).write(name, 0, 100, name)
        c.write(name, min(max(24, c.q.uniform(30, 120) + (hours < 14) * 60), 640 - long), 157 + c.q.uniform(-5, 3), name)
        yield f"chalk{k}", c.done(0.05 + 0.10 * c.q.random())
        by = name
    for k in range(1, 25):
        yield f"bed{k}", words([str(k)], STENCIL, 104, CREAM, pad=6, much=0.30, spread=2)
    yield "cold", plate(["One degree an hour", "Never faster", "Somebody sits"], CREAM, BLACK, 30, "TO WAKE", much=0.06)
    yield "post", plate(["Cold post. Bare hands stick"], CREAM, BLACK, 26, rim=False, much=0.12)
    for k in range(1, 4):
        wiped = rubbed(300 + k, 300, 200)  # by a sleeve, here, not a boot: hardly there at all
        wiped.putalpha(wiped.getchannel("A").point(lambda v: v // 4))
        yield f"rubbed{k}", wiped
        yield f"cast{k}", bloomed(320 + k, 260, 260)


def dial():
    """The face of a nurse's watch, stopped."""
    img = Image.new("RGBA", (840, 840), (0, 0, 0, 0))
    d, c = ImageDraw.Draw(img), 420
    d.ellipse((4, 4, 836, 836), fill=(198, 192, 172, 255))
    for k in range(60):
        a, long, w = k * math.tau / 60, 44 if k % 5 == 0 else 22, 12 if k % 5 == 0 else 5
        d.line([(c + 392 * math.sin(a), c - 392 * math.cos(a)), (c + (392 - long) * math.sin(a), c - (392 - long) * math.cos(a))], fill=(34, 34, 32, 255), width=w)
    f = font(BOLD, 122)
    for k in range(1, 13):
        a, b = k * math.tau / 12, f.getbbox(str(k))
        d.text((c + 288 * math.sin(a) - (b[0] + b[2]) / 2, c - 288 * math.cos(a) - (b[1] + b[3]) / 2), str(k), font=f, fill=(34, 34, 32, 255))
    for turn, long, w in ((4.62 / 12, 196, 30), (37 / 60, 318, 20), (52 / 60, 350, 8)):
        a = turn * math.tau
        d.line([(c - 60 * math.sin(a), c + 60 * math.cos(a)), (c + long * math.sin(a), c - long * math.cos(a))], fill=(26, 27, 30, 255), width=w)
    d.ellipse((c - 24, c - 24, c + 24, c + 24), fill=(60, 60, 58, 255))
    out = worn(img, 0.02, 300).resize((280, 280), Image.LANCZOS)
    return out


def darned(seed, w=400, h=300, tone=(66, 86, 104)):
    """A hole in a blanket made good: threads laid side by side, and others taken over one and under the next. Whoever did it was not in a hurry."""
    img, r = Image.new("RGBA", (w, h), (0, 0, 0, 0)), random.Random(seed)
    d = ImageDraw.Draw(img)
    x0, x1, y0, y1, step = 34, w - 34, 34, h - 34, 11
    ends = lambda lo, hi, t: (lo + r.uniform(-15, 9) + 22 * (2 * t - 1) ** 4, hi + r.uniform(-9, 15) - 22 * (2 * t - 1) ** 4)
    down = [(x0 + k * step + r.uniform(-1.4, 1.4), *ends(y0, y1, k * step / (x1 - x0)), r.uniform(0.82, 1.12)) for k in range(int((x1 - x0) / step) + 1)]
    across = [(y0 + k * step + r.uniform(-1.4, 1.4), *ends(x0, x1, k * step / (y1 - y0)), r.uniform(0.82, 1.12)) for k in range(int((y1 - y0) / step) + 1)]
    ink = lambda f, dark=1.0: tuple(int(min(255, c * f * dark)) for c in tone) + (255,)
    for x, a, b, f in down:
        d.line([(x + 1.5, a), (x + 1.5, b)], fill=ink(f, 0.45), width=9), d.line([(x, a), (x, b)], fill=ink(f), width=7)
        d.line([(x - 1.5, a), (x - 1.5, b)], fill=ink(f, 1.30), width=2)
    for j, (y, a, b, f) in enumerate(across):
        for i in range(-1, len(down)):
            if (i + j) % 2:
                continue
            u = max(a, down[i][0] - step * 0.62 if i >= 0 else a)
            v = min(b, (down[i][0] if i >= 0 else x0) + step * 0.62)
            if v > u:
                d.line([(u, y + 2), (v, y + 2)], fill=ink(f, 0.42), width=9), d.line([(u, y), (v, y)], fill=ink(f, 0.94), width=7), d.line([(u + 2, y - 1.5), (v - 2, y - 1.5)], fill=ink(f, 1.32), width=2)
    return worn(img, 0.02, 200)


def hem_stitch(seed, w=960, h=160, many=13):
    """The yarn a blanket is bound with: over the edge of the binding and back, by hand, no two of them quite alike. It meets itself at its ends."""
    img, r = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0)), random.Random(seed)
    d = ImageDraw.Draw(img)
    step, low = w * 2 / many, 92
    for k in range(many):
        x, lean = (k + 0.5) * step + r.uniform(-6, 6), r.uniform(-7, 7)
        top, foot, f = low - 34 + r.uniform(-8, 8), low + 104 + r.uniform(-10, 10), r.uniform(0.82, 1.1)
        d.line([(x + 5, top + 6), (x + lean + 5, foot + 6)], fill=(20, 14, 10, 170), width=46)
        d.line([(x, top), (x + lean, foot)], fill=tuple(int(c * f) for c in (178, 156, 116)) + (255,), width=34)
        for q in range(5):  # the twist of it
            y = top + (foot - top) * (q + 0.5) / 5
            d.line([(x + lean * (q + 0.5) / 5 - 15, y + 10), (x + lean * (q + 0.5) / 5 + 15, y - 10)], fill=tuple(int(c * f * 0.66) for c in (178, 156, 116)) + (255,), width=7)
    d.line([(0, low - 36), (w * 2, low - 36)], fill=(24, 17, 12, 90), width=7)  # where it draws the binding in
    return img.resize((w, h), Image.LANCZOS)


def leant_on(seed, wide=0.300, high=0.262, w=900):
    """A chest that people were held against, night after night, in its own metres: the grease of hair and cheeks down the pad, its two edges and the
    seam across it handled bright, dirt drawn out of the gap between its covers, and one low corner knocked on every bed rail there was."""
    q = np.random.default_rng(seed)
    h, m = round(w * high / wide), w / wide
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    x, y = x / m - wide / 2, high - y / m  # from its middle, and up from its foot
    n, fine = noise(w, h, 90, 5), noise(w, h, 16, 3)
    layers = []
    greased = np.exp(-((x - 0.012) / 0.040) ** 2 - ((y - 0.170) / 0.060) ** 2) * (0.35 + 0.8 * n)
    layers.append(((58, 48, 34), greased * 0.55))
    gap = 0.126 + 0.0015 * (n - 0.5)
    down = np.clip(gap - y, 0, 1)
    layers.append(((30, 28, 24), (np.exp(-np.abs(y - gap) / 0.0045) * 0.85 + np.exp(-down / 0.018) * (y < gap) * 0.42 * np.clip((fine - 0.36) * 4, 0, 1)) * np.clip((0.145 - np.abs(x)) / 0.02, 0, 1) * (0.4 + 0.8 * n)))
    for side in (-1, 1):
        near = np.exp(-(((x - side * 0.066) / 0.011) ** 2)) * np.exp(-((y - 0.185 + 0.02 * side) / 0.052) ** 2)
        layers.append(((126, 124, 112), near * np.clip((fine - 0.30) * 2.4, 0, 1) * 0.62))
        layers.append(((34, 31, 26), np.exp(-(((x - side * 0.084) / 0.012) ** 2)) * np.exp(-((y - 0.180) / 0.060) ** 2) * 0.42 * n))
    out = np.zeros((h, w, 4), np.float32)
    for tone, a in layers:
        a = np.clip(a, 0, 0.9)[..., None]
        out[..., :3] = out[..., :3] * (1 - a) + np.array(tone, np.float32) * a
        out[..., 3:] = out[..., 3:] * (1 - a) + a
    out[..., :3] /= np.maximum(out[..., 3:], 1e-3)
    out[..., 3] *= 255
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    lines = Image.new("RGBA", (w, h), (120, 126, 124, 0))
    pen = ImageDraw.Draw(lines)
    for k in range(150):  # the corner, and a few that went right across
        far = k > 142
        u, v = (q.uniform(-0.11, 0.11), q.uniform(0.02, 0.24)) if far else (q.normal(-0.090, 0.016), q.normal(0.028, 0.013))
        long, turn = q.uniform(0.010, 0.040) if far else q.uniform(0.002, 0.013), math.radians(q.normal(12 if far else 28, 16))
        a, b = ((u + wide / 2) * m, (high - v) * m), ((u + long * math.cos(turn) + wide / 2) * m, (high - v - long * math.sin(turn)) * m)
        pen.line((*a, *b), fill=(128, 134, 130, int(q.uniform(90, 215))) if k % 5 else (24, 26, 26, 150), width=int(q.uniform(1, 3 if far else 6)))
    img.alpha_composite(lines.filter(ImageFilter.GaussianBlur(0.8)))
    return img


def sitter():
    """The droid of the ward: its number, its watch, and the place in its blanket that somebody mended."""
    yield "s1", words(["S-1"], STENCIL, 150, (38, 44, 46), pad=8, much=0.25, spread=2)
    yield "s1_plate", plate(["Palms 37 C, never more", "Chest opens at the middle"], CREAM, BLACK, 30, "S-1  WARD NIGHTS", much=0.10)
    yield "watch", dial()
    yield "darn", darned(5)
    yield "hem_stitch", hem_stitch(11)
    yield "held", handled(17)
    yield "s1_chest", leant_on(3)


# The ward's own walls, roof, floor and lobby. There is no wet there and no air: what marks them is hands, light and cold.
NURSES = ("Abara", "Lind", "Osei", "Moreau", "Kaur", "Reyes", "Holm", "Vance", "Tan")


def bleached(seed, w=650, h=1250, wide=1.30, tie=0.10, bar=0.045):
    """What a hundred years of one strip of sun did to a dark floor: a metre of it pale, soft at its edges by as much as the sun is wide, and dark
    still under every bar of the roof light. `w` dots are `wide` metres; it is as long as from one bar to the next and has half of one at each end."""
    m = w / wide
    x, y = np.abs(np.arange(w) - w / 2) / m, np.arange(h) / m
    edge = lambda d, soft: np.clip(0.5 - d / soft, 0, 1) ** 2 * (3 - 2 * np.clip(0.5 - d / soft, 0, 1))
    long = h / m
    across = edge(x - 0.5, 0.052)
    under = np.maximum.reduce([edge(np.abs(y - c) - t / 2, 0.034) for c, t in ((0, tie), (long, tie), (long / 2, bar))])
    broad, fine, grain_ = noise(w, h, 260, 4), noise(w, h, 40, 4), noise(w, h, 5, 2)
    a = across[None] * (1 - under * 0.92)[:, None] * (0.50 + 0.16 * broad + 0.10 * fine)
    # It was walked on while it paled: down the middle the top of it is polished off again, in strokes that go the way people went.
    drawn = np.asarray(Image.fromarray((np.random.default_rng(seed).random((h // 26, w // 5)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
    # People kept to one side going and to the other coming back, and turned in at the beds: two lanes, each as wide as a trolley.
    side = np.arange(w) / m - wide / 2
    lane = np.exp(-(((np.abs(side) - 0.265) / 0.150) ** 2) ** 1.5)[None] * (0.86 + 0.28 * noise(w, h, 420, 2))
    a *= 1 - np.clip(0.62 * lane * (0.78 + 0.40 * drawn), 0, 0.88)
    a *= 0.90 + 0.18 * grain_
    img = np.dstack([np.full((h, w), v, np.float32) * (0.92 + 0.14 * fine) for v in (166, 163, 146)] + [np.clip(a, 0, 1) * 255])
    out, heels = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)), Image.new("RGBA", (w, h), (0, 0, 0, 0))
    q, pen = random.Random(seed), ImageDraw.Draw(heels)
    for k in range(22):  # heels and trolley wheels: most of them along the lanes, some swinging out of one towards a bed
        s, y0 = q.choice((-1, 1)), q.uniform(40, h - 40)
        x0, r = w / 2 + s * (0.265 + q.gauss(0, 0.075)) * m, q.uniform(60, 300)
        if k % 3 == 0:
            at_ = q.uniform(-24, 24) + (0 if s > 0 else 180)
            pen.arc((x0 - r * (1 + s), y0 - r, x0 + r * (1 - s), y0 + r), at_, at_ + q.uniform(9, 30), fill=(24, 23, 21, q.randint(35, 85)), width=q.randint(2, 4))
        else:
            long_, lean = q.uniform(8, 34), q.gauss(0, 7)
            for j in range(q.randint(1, 3)):  # a heel that caught, and went on catching a little beside itself
                a, b = x0 + j * q.uniform(3, 7), y0 + j * q.uniform(-14, 14)
                pen.line((a, b - long_ / 2, a + lean, b + long_ / 2), fill=(24, 23, 21, q.randint(30, 90)), width=q.randint(1, 3))
    out.alpha_composite(heels.filter(ImageFilter.GaussianBlur(1.6)))
    return out


def crazed(seed, w=560, h=500):
    """Where a sheet floor was kept at a hundred below on one side and at a room's warmth on the other: it went pale and then into fine cracks, which
    run round the cold and out from it, closer together the nearer they are."""
    q = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    ring_ = lambda c: max(abs(c[0]) / (w * 0.30), abs(c[1]) / (h * 0.27))
    d = np.maximum(np.abs(x - w / 2) / (w * 0.30), np.abs(y - h / 2) / (h * 0.27)) + (noise(w, h, 120) - 0.5) * 0.35
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = (150, 152, 142)
    img[..., 3] = np.clip((1.62 - d) / 0.62, 0, 1) ** 1.6 * (0.05 + 0.13 * noise(w, h, 30)) * 255
    lines = Image.new("L", (w * 2, h * 2), 0)
    pen = ImageDraw.Draw(lines)
    for k in range(150):  # each walks off along or away from the cold, turning as it goes, and stops where it meets warm floor
        a = q.uniform(0, math.tau)
        c = np.array([math.cos(a) * w * 0.31, math.sin(a) * h * 0.28]) * q.uniform(1.0, 1.35)
        out = math.atan2(c[1], c[0])
        turn = out + (0 if q.random() < 0.55 else math.pi / 2) + q.normal(0, 0.25)
        for _ in range(int(q.integers(4, 22))):
            turn += q.normal(0, 0.30)
            n = c + np.array([math.cos(turn), math.sin(turn)]) * q.uniform(4, 9)
            if ring_(n) > 1.75:
                break
            pen.line([((c[0] + w / 2) * 2, (c[1] + h / 2) * 2), ((n[0] + w / 2) * 2, (n[1] + h / 2) * 2)], fill=int(q.uniform(120, 235)), width=2)
            c = n
    dark = np.asarray(lines.resize((w, h), Image.LANCZOS), np.float32) / 255
    img[..., :3] = img[..., :3] * (1 - dark[..., None]) + np.array((16, 18, 17)) * dark[..., None]
    img[..., 3] = np.maximum(img[..., 3], dark * 215)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def gripped(seed, w=110, h=620, bare=True):
    """The edge of a frame that everybody going by took hold of: darkened by hands over the length of an arm's reach, and where most of them closed on
    it the paint rubbed through. That is on its two corners, where fingers hook round it, and the flat between them is only polished; it goes thin,
    then to its ground coat, then to metal, in long strokes up and down, for that is how a hand slides."""
    q = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    high = q.uniform(0.42, 0.56) * h
    long_ = lambda few: np.asarray(Image.fromarray((q.random((max(2, h // 90), few)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
    up = np.exp(-((y - high) / (h * 0.21)) ** 2)
    d = np.abs(y - high) / (h * 0.46) + (noise(w, h, 90, 4) - 0.5) * 0.5
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3], img[..., 3] = (47, 41, 32), np.clip((1.0 - d) * 1.4, 0, 1) * (0.22 + 0.30 * noise(w, h, 90)) * 255
    if bare:
        near = np.maximum(np.exp(-x / (w * 0.10)) * q.uniform(0.85, 1.1), np.exp(-(w - 1 - x) / (w * 0.10)) * q.uniform(0.6, 1.0))
        gone = up * (near * 1.25 + 0.16) + (long_(26) - 0.5) * 0.30 * up + (noise(w, h, 14, 3) - 0.5) * 0.16 * up
        for least, soft, tone, much in ((0.30, 0.16, (92, 99, 92), 0.75), (0.50, 0.05, (118, 108, 86), 0.9), (0.57, 0.07, (150, 149, 143), 1.0)):
            on = np.clip((gone - least) / soft, 0, 1) * much
            img[..., :3] = img[..., :3] * (1 - on[..., None]) + np.array(tone) * on[..., None]
            img[..., 3] = np.maximum(img[..., 3], on * 250)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def leaned_back(seed, w=560, h=330):
    """Wall behind a bed's head, where whoever sat up to be fed leaned back: two shoulders and a head, never twice in one place, a darkening and no more."""
    q = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    a = np.zeros((h, w), np.float32)
    for _ in range(7):
        c = w / 2 + q.normal(0, w * 0.09)
        for dx, dy, rx, ry in ((0, 0.24, 0.12, 0.17), (-0.17, 0.66, 0.17, 0.26), (0.17, 0.66, 0.17, 0.26)):
            a += np.exp(-((x - c - dx * w) / (rx * w)) ** 2 - ((y - dy * h) / (ry * h)) ** 2) * q.uniform(0.04, 0.10)
    a *= (0.35 + 1.1 * noise(w, h, 70)) * np.clip(np.minimum.reduce([x, w - 1 - x, y, h - 1 - y]) / 30, 0, 1)
    return Image.fromarray(np.dstack([np.full((h, w), v, np.float32) for v in (66, 55, 40)] + [np.clip(a, 0, 0.5) * 255]).astype(np.uint8))


def pencilled(lines, seed, size=40, tone=(58, 58, 60)):
    """A word written on a wall by somebody with a pencil, standing up."""
    q, f = random.Random(seed), font(PEN, size)
    w = max(f.getbbox(t)[2] for t in lines) + 40
    img = Image.new("RGBA", (w, int(len(lines) * size * 0.95) + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for k, t in enumerate(lines):
        d.text((12 + q.uniform(0, 14), 6 + k * size * 0.92), t, font=f, fill=(*tone, 220))
    return worn(img.rotate(q.uniform(-2.5, 3.0), Image.BICUBIC, expand=True), 0.12, 60)


def brushed(text, seed, size=150, tone=(40, 46, 43)):
    """Letters by hand with a brush and what was left in the tin."""
    q, f, x = random.Random(seed), font(HAND, size), 20
    img = Image.new("RGBA", (int(f.getbbox(text)[2] * 1.12) + 60, int(size * 1.5)), (0, 0, 0, 0))
    for ch in text:
        one = Image.new("L", (size * 2, int(size * 1.5)), 0)
        ImageDraw.Draw(one).text((size // 3, size * 0.12 + q.uniform(-4, 4)), ch, font=f, fill=255)
        one = one.rotate(q.uniform(-3, 3), Image.BICUBIC)
        img.paste(Image.new("RGBA", one.size, (*tone, 255)), (int(x) - size // 3, 0), one)
        x += f.getlength(ch) * q.uniform(1.0, 1.05)
    dry = np.asarray(img, np.float32).copy()  # the bristles, where the paint ran short
    lines = np.asarray(Image.fromarray((np.random.default_rng(seed).random((img.height // 3, 40)) * 255).astype(np.uint8)).resize(img.size, Image.BICUBIC), np.float32) / 255
    dry[..., 3] *= np.clip(1.35 - lines * 0.75, 0, 1)
    return worn(Image.fromarray(np.clip(dry, 0, 255).astype(np.uint8)), 0.22, 80)


def nights():
    """The slate by the door: whose night it is, nine names down and seven nights across, and under it what the last of them wrote."""
    c = Chalked(1240, 860, 61)
    hands = ("I. Halloran", "Ines", "Adaeze", "Okafor", "Priya", "Sunniva", "Josune", "Noor", "nurse")
    c.write("Nights", 40, 78, "nurse")
    for k, n in enumerate(NURSES):
        y = 158 + k * 62
        c.write(n, 40, y, hands[k])
        for j in range(7):
            x = 420 + j * 106
            if (j * 4 + k * 5) % 9 in (0, 4):
                c.line([(x, y - 14), (x + 12, y), (x + 40, y - 40)], 0.9, 4.6)
            elif (j + k) % 5 == 2:
                c.line([(x + 2, y - 16), (x + 34, y - 17)], 0.6, 4.2)
    for y in (96,):
        c.line([(36, y), (1190, y + 5)], 0.7, 3.6)
    c.line([(392, 100), (388, 690)], 0.6, 3.4)
    c.write("all awake", 60, 790, "nurse")
    c.write("Abara", 760, 800, "I. Halloran")
    return c.done(0.10)


def ward_shell():
    """What was painted, written and worn on the ward's own walls."""
    for k in range(1, 4):
        yield f"bleach{k}", bleached(700 + k)
    for k in range(1, 25):
        yield f"no{k}", words([str(k)], STENCIL, 150, (52, 60, 55), pad=8, much=0.34, spread=2)
    yield "nights", nights()
    for k in range(1, 4):
        yield f"craze{k}", crazed(720 + k)
        yield f"rest{k}", leaned_back(730 + k)
        yield f"boots{k}", booted(740 + k)
        yield f"trod{k}", rubbed(750 + k, 560, 420, 0.30)
    for k in range(1, 7):
        yield f"grip{k}", gripped(760 + k, bare=k % 2 == 1)
    for k in range(1, 3):
        yield f"palm{k}", palmed(770 + k)
        yield f"scrape{k}", dragged(780 + k, 1100)
        yield f"toe{k}", scuffed()
    yield "softly", brushed("SHUT IT SOFTLY", 5, 128)
    yield "listen", pencilled(["then listen"], 8, 62)
    for k, lines in enumerate((["18.1  18.1  18.0", "18.1  quiet"], ["turned at 2, at 5"], ["she likes the lamp off"], ["18.4 ?", "18.1 it was me"], ["pulse 3", "pulse 3", "pulse 4!"], ["hums. let him"], ["feet up at six"]), 1):
        yield f"note{k}", pencilled(lines, 20 + k)
    for k, n in enumerate(NURSES, 1):
        yield f"hook{k}", worn(strip_name(n, k), 0.10, 90)
    for k in range(1, 25):
        yield f"flag{k}", words([str(k)], BOLD, 46, (206, 200, 184), pad=4, much=0.10)
    yield "calls", plate(["A flag is down: somebody pulled.", "Go. Then put it up."], CREAM, BLACK, 34, "CALLS", much=0.08)
    yield "coldfloor", words(["COLD BELOW", "NOT BAREFOOT"], STENCIL, 64, (196, 190, 172), middle=True, much=0.26, spread=2)
    yield "linen", words(["BLANKETS", "take two"], STENCIL, 76, (52, 60, 55), middle=True, much=0.36, spread=2)
    for k in range(1, 5):
        yield f"screw{k}", screwed(810 + k)
    yield "row", rowed(5)
    yield "roofcord", plate(["Roof light. Shut it before", "you let anybody sleep"], CREAM, BLACK, 28, rim=False, much=0.14)


def screwed(seed, d=56):
    """A screw sunk flush in painted sheet: painted over with it, but for its socket and the rim where a driver slipped."""
    q, n = random.Random(seed), d * 4
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    pen, c = ImageDraw.Draw(img), n / 2
    disc = lambda r, tone, dx=0, dy=0: pen.ellipse((c - r + dx, c - r + dy, c + r + dx, c + r + dy), fill=tone)
    disc(n * 0.47, (30, 28, 24, 90))
    disc(n * 0.42, (34, 31, 27, 235))
    disc(n * 0.38, (128, 123, 108, 255))
    disc(n * 0.31, (112, 108, 96, 255), n * 0.012, n * 0.012)
    pen.regular_polygon((c, c, n * 0.17), 6, rotation=q.uniform(0, 60), fill=(26, 25, 23, 255))
    for _ in range(3):
        a = q.uniform(0, math.tau)
        pen.line((c + n * 0.18 * math.cos(a), c + n * 0.18 * math.sin(a), c + n * 0.36 * math.cos(a + 0.4), c + n * 0.36 * math.sin(a + 0.4)), fill=(186, 183, 174, 230), width=int(n * 0.03))
    return img.resize((d, d), Image.LANCZOS)


def rowed(seed, w=2500, h=36, every=192):
    """A strip over a joint, with a screw every fifteen centimetres and the dirt that stayed under its edges when the rest was wiped."""
    q = random.Random(seed)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for y in (1, h - 3):
        d.line((0, y, w, y), fill=(30, 28, 24, 130), width=3)
    for k in range(w // every):
        if q.random() < 0.06:  # one is gone
            d.ellipse((every * (k + 0.5) - 5, h / 2 - 5, every * (k + 0.5) + 5, h / 2 + 5), fill=(14, 13, 12, 255))
            continue
        one = screwed(seed * 40 + k, 20)
        img.alpha_composite(one, (int(every * (k + 0.5)) - 10, h // 2 - 10 + q.randint(-1, 1)))
    return img


def strip_name(name, seed):
    """A name on a strip of cloth tape, in its owner's own hand."""
    q = random.Random(seed * 7)
    f = font(HAND if seed % 3 else PEN, 54 if seed % 3 else 78)
    w = int(f.getlength(name)) + 60
    img = Image.new("RGBA", (w, 84), (188, 180, 156, 255))
    ImageDraw.Draw(img).text((26 + q.uniform(-6, 6), 2 if seed % 3 else -6), name, font=f, fill=(36, 38, 44, 255))
    return img


def parasol_left():
    """What was chalked on the deck of the Parasol the night they left her: white where the plate is dark, black wax where it is pale. And the tags
    that hung on the line, one to a bed."""
    blue = (17, 17, 19)

    def said(w, h, seed, draw, tint=None, sleeve=0.10):
        c = Chalked(w, h, seed)
        draw(c)
        img = c.done(sleeve)
        if tint:
            a = np.asarray(img).copy()
            a[..., :3] = np.clip(np.array(tint, np.float32) * (a[..., :3].mean(2, keepdims=True) / 192.0), 0, 255)
            a[..., 3] = np.minimum(255, a[..., 3] * 2.4)  # it is a wax one, and takes better
            img = Image.fromarray(a)
        return img

    def way(c, x0, x1, y, hard=1.2):  # an arrow, in three pulls
        c.line([(x0, y + 4), ((x0 + x1) / 2, y - 3), (x1, y)], hard, 9)
        for s in (-1, 1):
            c.line([(x1 + 3, y), (x1 - 74, y + s * 52 + 5)], hard, 9)

    yield "boats", said(620, 210, 1, lambda c: (way(c, 40, 560, 150), c.write("BOATS", 60, 88, "BRANDT")))
    yield "ward", said(560, 210, 2, lambda c: (way(c, 40, 520, 150), c.write("WARD", 60, 88, "BRANDT")), blue)
    yield "lock", said(560, 210, 3, lambda c: (way(c, 40, 520, 150), c.write("LOCK", 60, 88, "BRANDT")), blue)
    yield "along", said(420, 130, 4, lambda c: way(c, 30, 380, 66), blue)
    yield "stop", said(900, 130, 5, lambda c: c.write("WAIT HERE", 20, 96, "COOK"), blue)
    yield "stop2", said(900, 130, 6, lambda c: c.write("WAIT HERE", 20, 96, "MAREK"), blue)
    yield "dark", said(1000, 120, 7, lambda c: c.write("dark from here", 20, 84, "MAREK"))
    for k in range(2):  # where the dark begins: pulled round on a string, by somebody who had to stop and move along
        yield f"edge{k + 1}", said(1240, 60, 10 + k, lambda c: c.line([(x, 30 + c.q.gauss(0, 1.0)) for x in range(6, 1236, 60)], 1.25, 8), sleeve=0.03)
    yield "edge4", said(1240, 60, 14, lambda c: c.line([(x, 30 + c.q.gauss(0, 1.2)) for x in range(6, 1236, 60)], 1.25, 8), blue, 0.03)
    yield "over", said(520, 470, 20, lambda c: (c.write("OVER", 30, 84, "BRANDT"), c.count(15, 40, 230, "HAAKON"), c.count(8, 44, 330, "HAAKON"), c.count(1, 330, 410, "Ilse2")), blue, 0.05)
    yield "each", said(620, 150, 21, lambda c: (c.write("one to a round", 24, 64, "Josune"), c.write("no time to stop", 40, 128, "Josune")))
    yield "shut", said(520, 110, 22, lambda c: c.write("NOT THIS ONE", 16, 78, "TOMASZ"))
    yield "last", said(700, 170, 23, lambda c: (c.write("for the last bed", 30, 70, "Adaeze"), c.write("if she wants it", 24, 142, "Adaeze")), blue)
    yield "air", words(["AIR OUT"], STENCIL, 70, (52, 58, 60), much=0.42, spread=2)
    yield "blind", plate(["Wind down before the light", "Count with it"], CREAM, BLACK, 40, "WARD BLIND", much=0.2)
    yield "reel", plate(["40 m. Air and heat", "Wind it home dry"], CREAM, BLACK, 40, "HOSE", much=0.2)
    yield "b1", words(["BOARD 1"], STENCIL, 80, (52, 58, 60), much=0.35, spread=2)
    yield "b2", words(["BOARD 2"], STENCIL, 80, (52, 58, 60), much=0.42, spread=2)
    yield "head", words(["HEAD"], STENCIL, 80, (52, 58, 60), much=0.35, spread=2)
    for k, (name, _) in enumerate(WOKEN[:12], 1):
        q = random.Random(500 + k)
        img = plate([" "], tuple(int(v * q.uniform(0.88, 1.02)) for v in (204, 198, 178)), (40, 44, 80), 40, rim=False, wide=300, much=0.08)
        d = ImageDraw.Draw(img)
        d.text((12, 10), str(k), font=font(BOLD, 50), fill=(*BLACK, 255))
        d.text((82, 10 + q.randint(-3, 5)), name.split(".")[-1].strip() or name, font=font(q.choice((PEN, HAND)), 46), fill=(40, 48, 96, 255), stroke_width=1)
        yield f"tag{k}", img
    for k in (1, 2):
        yield f"grease{k}", handled(160 + k)
        yield f"scrape{k}", scraped(k * 46 - 18)


def cut_in(lines, size, deep=5, chalk=(205, 202, 190), gap=1.0, name=BOLD, faint=1.0):
    """Letters cut in stone with a point: one side of each stroke is in shade, the other catches the light, and chalk was rubbed into the foot of it."""
    f = font(name, size)
    boxes = [f.getbbox(t) for t in lines]
    w, step = max(b[2] for b in boxes) + deep * 6, int(size * gap)
    a = Image.new("L", (w, step * len(lines) + size // 3), 0)
    for k, t in enumerate(lines):
        ImageDraw.Draw(a).text(((w - boxes[k][2]) / 2, k * step), t, font=f, fill=255)
    a = a.filter(ImageFilter.GaussianBlur(deep * 0.35))
    up, down = (np.asarray(ImageChops.offset(a, d, d), np.float32) / 255 for d in (-max(1, deep // 2), max(1, deep // 2)))
    on, h, w = np.asarray(a, np.float32) / 255, *a.size[::-1]
    n, fine = noise(w, h, 40), noise(w, h, 5, 2)
    full = np.clip(on * 1.4 - 0.2 - np.clip((fine - 0.52) * 2.2, 0, 1) * 0.6 - np.clip((n - 0.55) * 3, 0, 1) * 0.5, 0, 1) * faint
    dark, light = np.clip(up - on, 0, 1), np.clip(down - on, 0, 1)
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = np.array(chalk) * full[..., None] + np.array((24, 23, 22)) * (1 - full)[..., None]
    img[..., 3] = np.clip(on * (0.55 + 0.4 * full) + dark * 0.55, 0, 1) * 255
    lit = light > np.maximum(on, dark)
    img[lit, :3], img[lit, 3] = (150, 146, 138), light[lit] * 90
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def proved(seed, w=220):
    """A plug of lead, dressed flat with a hammer, and a stamp in it for each time it was proved."""
    q = random.Random(seed)
    y, x = np.mgrid[0:w, 0:w].astype(np.float32)
    d = np.hypot(x - w / 2, y - w / 2) / (w / 2)
    tone = 92 + (noise(w, w, 26) - 0.5) * 60 + (noise(w, w, 6, 2) - 0.5) * 34
    img = Image.fromarray(np.clip(tone, 0, 255).astype(np.uint8))
    f, o = font(BOLD, 34), ImageDraw.Draw(img)
    for k in range(q.randint(3, 5)):
        a, r = k * 1.7 + q.uniform(-0.3, 0.3), w * q.uniform(0.17, 0.25)
        cx, cy = w / 2 + math.cos(a) * r, w / 2 + math.sin(a) * r
        o.rounded_rectangle((cx - 21, cy - 21, cx + 21, cy + 21), 5, fill=46, outline=150, width=2)
        o.text((cx - 9, cy - 22), "TWGS"[k % 4], font=f, fill=128)
    a = np.dstack([np.asarray(img, np.float32) * c for c in (1.0, 1.0, 1.03)] + [np.clip((1 - d) * 40, 0, 1) * 255])
    a[..., :3] *= np.clip(1.15 - np.exp(-((d - 0.96) / 0.03) ** 2) * 0.8, 0, 1)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def lain(seed, w=880):
    """Where a hoop lay on steel for years and was taken up again: its rim worn through the paint at each place it was set down, and it was never set down twice in one.
    So no ring: a few arcs that miss each other by a hand, worn to the metal where it rocked, and the shoes' scars."""
    q = random.Random(seed)
    img = Image.new("L", (w, w), 0)
    d = ImageDraw.Draw(img)
    for _ in range(4):
        cx, cy, r = w / 2 + q.gauss(0, 24), w / 2 + q.gauss(0, 24), w * 0.42
        for _ in range(3):
            a, long = q.uniform(0, 360), q.uniform(18, 74)
            for _ in range(q.randint(5, 9)):  # each many fine ones, none as long as the next
                b, c, e = a + q.gauss(0, 7), long * q.uniform(0.35, 1.0), r + q.gauss(0, 2.6)
                d.arc((cx - e, cy - e, cx + e, cy + e), b, b + c, fill=q.randint(70, 215), width=q.choice((1, 1, 2, 3)))
        k = q.randint(0, 3)
        a = math.radians(45 + 90 * k + q.gauss(0, 5))
        x, y, s = cx + math.cos(a) * w * 0.33, cy + math.sin(a) * w * 0.33, 22
        for _ in range(3):
            o = q.gauss(0, 3)
            d.line((x - s * math.sin(a) + o, y + s * math.cos(a), x + s * math.sin(a) + o, y - s * math.cos(a)), fill=q.randint(60, 170), width=q.choice((2, 3, 4)))
    a = np.asarray(img.filter(ImageFilter.GaussianBlur(0.7)), np.float32) / 255
    on = np.clip(a * (0.30 + 0.95 * noise(w, w, 60)), 0, 0.9)
    return Image.fromarray(np.dstack([np.full((w, w), v, np.float32) for v in (118, 116, 110)] + [on * 255]).astype(np.uint8))


def slid_over(seed, w=900, h=220):
    """Stones pushed and dragged one way over a plate, year after year: long bright scores, all but side by side."""
    q = random.Random(seed)
    img = Image.new("L", (w, h), 0)
    for _ in range(120):
        y, x, long = q.gauss(h / 2, h * 0.17), q.uniform(-60, w), q.uniform(60, w * 0.6)
        ImageDraw.Draw(img).line([(x, y), (x + long, y + q.gauss(0, 7))], fill=q.randint(40, 210), width=q.choice((1, 1, 2, 2, 4)))
    a = np.asarray(img.filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255 * (0.4 + 0.9 * noise(w, h, 60))
    x = np.linspace(0, 1, w)[None]
    a *= np.clip(np.minimum(x, 1 - x) * 7, 0, 1)
    return Image.fromarray(np.dstack([np.full((h, w), v, np.float32) for v in (158, 157, 152)] + [np.clip(a, 0, 0.8) * 255]).astype(np.uint8))


def nicked(seed, w=700, h=130):
    """Along the foot of a hoop's mouth: enamel gone in thousands of short nicks, thickest at the lip. The upper edge is the lip."""
    q = random.Random(seed)
    grey, red, bare = (Image.new("L", (w, h), 0) for _ in range(3))
    for _ in range(420):
        x, y, long, a = q.gauss(w / 2, w * 0.22), min(h - 8, abs(q.gauss(0, h * 0.30))), q.uniform(4, 26), q.gauss(1.35, 0.35)
        line = (x, y, x + long * math.cos(a), y + long * math.sin(a))
        wide = q.choice((2, 3, 4, 6))
        for img, more in ((grey, 6), (red, 3), (bare, 0)):
            ImageDraw.Draw(img).line(line, fill=255, width=wide + more)
    g, r, b = (np.asarray(i.filter(ImageFilter.GaussianBlur(0.8)), np.float32)[..., None] / 255 for i in (grey, red, bare))
    col = np.array((92, 94, 92), np.float32) * (1 - r) + np.array((96, 44, 32), np.float32) * r
    col = col * (1 - b) + np.array((146, 146, 142), np.float32) * b
    y = np.linspace(0, 1, h)[:, None]
    x = np.linspace(0, 1, w)[None]
    a = np.clip(np.maximum(np.maximum(g, r), b)[..., 0] * np.clip((1.0 - y) * 4, 0, 1) * np.clip(np.minimum(x, 1 - x) * 9, 0, 1), 0, 1)
    return Image.fromarray(np.dstack([col, a * 255]).astype(np.uint8))


def leaned_on(seed, w=460, h=300):
    """Where a pair of forearms lay, every day somebody else's: the paint gone thin and pale and its edge ragged, with fine scratches across it."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    rough, fine = noise(w, h, 46, seed), noise(w, h, 7, seed + 1)
    d = np.full((h, w), 9.0, np.float32)
    for side in (-1, 1):
        a, cx, cy = side * -0.42, w * (0.5 + 0.21 * side), h * 0.50
        u, v = (x - cx) * math.cos(a) + (y - cy) * math.sin(a), -(x - cx) * math.sin(a) + (y - cy) * math.cos(a)
        d = np.minimum(d, np.hypot(u / (w * 0.085), v / (h * 0.40)))
    d += (rough - 0.5) * 0.9 + (fine - 0.5) * 0.35
    thin = np.clip((1.05 - d) / 0.55, 0, 1)
    through = np.clip((0.55 - d) / 0.10, 0, 1)
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = np.array((176, 158, 130), np.float32) * (1 - through[..., None]) + np.array((168, 166, 160), np.float32) * through[..., None]
    img[..., 3] = (thin * 0.30 + through * 0.38) * (0.75 + 0.5 * (fine - 0.5)) * 255
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    pen, q = ImageDraw.Draw(out), random.Random(seed)
    for _ in range(46):
        a, b, long, turn = q.uniform(60, w - 60), q.uniform(50, h - 50), q.uniform(14, 70), q.uniform(-0.5, 0.5)
        pen.line([(a, b), (a + long * math.cos(turn), b + long * math.sin(turn))], fill=(196, 186, 166, q.randint(30, 90)) if q.random() < 0.6 else (74, 62, 48, q.randint(30, 80)), width=1)
    edge = np.clip(np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 20, 0, 1)
    a = np.asarray(out).copy()
    a[..., 3] = (a[..., 3] * edge).astype(np.uint8)
    return Image.fromarray(a)


def fainter(img, much):
    a = np.asarray(img).copy()
    a[..., 3] = (a[..., 3] * much).astype(np.uint8)
    return Image.fromarray(a)


def struck_along(seed, w=1500, h=230):
    """The height at which crates go by a wall: a belt of long thin scores, some to the primer, and rubber and paint off what made them. A dot to the millimetre."""
    q = np.random.default_rng(seed)
    a, dark = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
    for n in range(64):
        y, x0, long = q.normal(h * 0.5, h * 0.17), q.uniform(0, w * 0.8), q.gamma(1.6, 130) + 30
        x = np.arange(max(6, int(x0)), min(w - 6, int(x0 + long)))
        if len(x) < 20:
            continue
        lean, wide = q.normal(0, 0.035), max(1, int(q.gamma(1.3, 1.5)))
        into, hard = dark if n % 2 == 0 else a, q.uniform(0.45, 1.0)
        for k in range(wide):
            j = (y + k + lean * (x - x0) + np.sin(x * 0.013 + n) * 1.6).astype(int)
            ok = (j > 2) & (j < h - 3)
            line = np.interp(x, [x[0], x[0] + 14, x[-1]], [0, 1, 0]) * hard * (0.5 + 0.5 * q.random())
            into[j[ok], x[ok]] = np.maximum(into[j[ok], x[ok]], line[ok])
    much = 0.35 + 0.65 * noise(w, h, 90)
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = np.where((a >= dark)[..., None], np.array((118, 112, 100), np.float32), np.array((34, 32, 30), np.float32))
    img[..., 3] = np.maximum(a, dark * 0.85) * much * 235
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def sat_against(seed, w=1100, h=420):
    """A wall people sat against for weeks: one low cloud of grease a back wide, three times over, and the paint rubbed to a shine it does not show here."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    q, a = random.Random(seed), np.zeros((h, w), np.float32)
    for k in range(3):
        cx, cy = w * (0.22 + 0.28 * k) + q.gauss(0, 24), h * 0.46 + q.gauss(0, 18)
        d = np.hypot((x - cx) / q.uniform(150, 190), (y - cy) / q.uniform(120, 160))
        a = 1 - (1 - a) * (1 - np.clip(1.15 - d, 0, 1) ** 1.3 * q.uniform(0.6, 1.0))
        d = np.hypot((x - cx) / 62, (y - cy + h * 0.40) / 48)  # and a head
        a = 1 - (1 - a) * (1 - np.clip(1.1 - d, 0, 1) * 0.35)
    a *= (0.55 + 0.45 * noise(w, h, 70)) * np.clip(np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 50, 0, 1)
    img = np.zeros((h, w, 4), np.uint8)
    img[..., :3], img[..., 3] = (52, 45, 35), np.clip(a * 0.46, 0, 0.5) * 255
    return Image.fromarray(img)


def boats_board(w=2200, h=860):
    """The board on the gallery's front: every boat that went through, OUT and BACK, in the keepers' hands, a dot to a millimetre and a half. The two columns
    agree all the way down but for the last three."""
    c = Chalked(w, h, 77)
    for x in (640, 900, 1226, 1650, 1900):
        c.line([(x, 26), (x + 3, h - 20)], 0.55, 3.4)
    c.line([(24, 116), (w - 24, 110)], 0.8, 4.4)
    for x, t in ((40, "BOAT"), (690, "OUT"), (922, "BACK"), (1262, "BOAT"), (1675, "OUT"), (1925, "BACK")):
        c.write(t, x, 92, "COOK")
    for k, (name, n) in enumerate((("TWO SISTERS", 12), ("ANNA K", 9), ("LONG TOM", 60), ("GRAY LARK", 21), ("KETTLE", 66), ("ANNA K", 9), ("TWO SISTERS", 12))):
        y, who = 204 + k * 98, ("Josune", "Ilse2", "Josune", "COOK", "Ilse2")[k % 5]
        c.write(name, 40, y, who)
        c.write(str(n), 720, y, who)
        c.write(str(n), 990, y, ("Josune", "Ilse", "COOK")[k % 3])
    for k, (name, n) in enumerate((("LONG TOM", 60), ("KETTLE", 66), ("PARASOL", 160))):
        y = 204 + k * 98
        c.write(name, 1250, y, "Ilse2")
        c.write(str(n), 1725, y, "Ilse2")
    return c.done(0.10)


def in_fives(seed, many, w=900, h=360):
    """Days, by whoever waited with what they had sent for: four and a stroke through them. The last lot is not full."""
    def strokes(c):
        q, left = random.Random(seed), many
        for k in range(many // 5 + 1):
            x, y = 26 + (k % 9) * 94 + q.gauss(0, 5), 104 + (k // 9) * 112 + q.gauss(0, 4)
            n = min(4, left)
            for i in range(n):
                c.line([(x + i * 17 + q.gauss(0, 1.6), y + q.gauss(0, 3)), (x + i * 17 + q.gauss(0, 2.4) + 3, y - 74 + q.gauss(0, 6))], q.uniform(0.7, 1.1), 3.8)
            if left >= 5:
                c.line([(x - 13, y - 14 + q.gauss(0, 5)), (x + 66, y - 58 + q.gauss(0, 5))], 1.0, 3.8)
            left -= 5
            if left <= 0:
                break
    return pencil(w, h, seed, strokes)


def claims(lines, seed, tint=(188, 176, 142)):
    """A label of waxed cloth with a hole in it, as was wired to whatever waited in the pen."""
    w, h = 420, 210
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(34, 4), (w - 4, 4), (w - 4, h - 4), (34, h - 4), (4, h - 36), (4, 36)], fill=(*tint, 255))
    for y in (76, 124, 172):
        d.line([(60, y), (w - 22, y)], fill=(120, 108, 84, 255), width=2)
    d.ellipse((18, h / 2 - 10, 38, h / 2 + 10), fill=(60, 54, 44, 255))
    ink = Chalked(w * 2, h * 2, seed)
    for k, t in enumerate(lines):
        ink.write(t, 124, 138 + k * 96, ("Josune", "Ilse2", "Josune")[(seed + k) % 3])
    a = np.asarray(ink.done(0.0).resize((w, h), Image.LANCZOS)).copy()
    a[..., :3], a[..., 3] = (44, 46, 56), np.minimum(235, a[..., 3].astype(np.float32) * 1.8)
    img.alpha_composite(Image.fromarray(a))
    return worn(img, 0.05, 120)


def weighed_in():
    """What the weigh house's walls got when they were drawn bay by bay: which bay, what struck them, who leant there, and the boats' board."""
    for k in range(1, 17):
        yield f"bay{k}", words([str(k)], STENCIL, 170, (150, 146, 130), much=0.36, spread=3)
    yield "boats", boats_board().resize((1650, 645), Image.LANCZOS)
    for k in (1, 2):
        yield f"load{k}", struck_along(300 + k)
        yield f"fives{k}", in_fives(60 + k, (43, 27)[k - 1])
    yield "backs", sat_against(9).resize((660, 252), Image.LANCZOS)
    yield "hundred", pencil(520, 560, 12, lambda c: [c.write("100", 20, 86, "Josune"), c.write("100", 20, 170, "Josune"), c.write("100", 20, 254, "COOK"), c.write("98 filed", 20, 338, "Ilse"), c.write("100", 20, 422, "Ilse"), c.write("100", 20, 506, "Josune")])
    yield "shake", plate(["Both back to the stop. Let go", "Count a hundred", "If they still keep step it is good"], OLD_CREAM, BLACK, 40, "PROVE EVERY STONE", much=0.06)
    yield "edge", words(["NOTHING ON THE EDGE"], STENCIL, 60, (150, 118, 40), much=0.40, spread=2)
    for k, t in enumerate((["LAMP GLASS", "22 kg", "for Kettle"], ["BEARINGS", "61 kg", "Long Tom"], ["CLOTH 4 bolts", "48 kg", "Parasol"])):
        yield f"claim{k + 1}", claims(t, 21 + k)


def weigh_house():
    """In the weigh house of the Turnstile, and on its hoops and stones. What is written there was written to be believed by two sides at once."""
    for k in (20, 40, 60):
        yield f"n{k}", cut_in([str(k)], 230, 9)
    yield "names1", cut_in(["J. ABARA", "H. LINDQVIST", "OLD PETROV", "NAN & TOBY"], 40, 3, faint=0.35, name=TEXT)
    for k in range(1, 4):
        yield f"lead{k}", proved(k)

    c = Chalked(1220, 1000, 41)
    c.write("HARROW", 70, 200, "nurse_")
    c.write("41", 900, 200, "nurse_")
    for row, many in enumerate((9, 9, 7)):
        for k in range(many * 4):
            x, y = 76 + (k // 4) * 122 + (k % 4) * 21, 440 + row * 190
            c.line([(x + c.q.gauss(0, 1.6), y + c.q.gauss(0, 3)), (x + 5 + c.q.gauss(0, 2.0), y - 112 + c.q.gauss(0, 4))], c.q.uniform(0.7, 1.15), 5.6)
    yield "slate", c.done(0.05)

    def said(w, h, seed, draw, tint=(52, 58, 66)):  # a wax pencil, on pale paint
        c = Chalked(w, h, seed)
        draw(c)
        a = np.asarray(c.done(0.02)).copy()
        a[..., :3], a[..., 3] = tint, np.minimum(235, a[..., 3].astype(np.float32) * 1.9)
        return Image.fromarray(a)
    yield "paid", said(900, 560, 5, lambda c: (c.write("LONG TOM", 20, 100, "COOK"), c.write("60", 640, 100, "COOK"), c.write("KETTLE", 20, 230, "COOK"), c.write("66", 640, 230, "COOK"), c.write("PARASOL", 20, 360, "COOK"), c.write("160", 560, 360, "COOK"),
                                              [c.line([(12, y), (400, y - 9), (760, y - 4)], 1.1, 7) for y in (72, 202, 332)], c.write("none came", 60, 500, "Ilse")))
    yield "sum", said(560, 330, 6, lambda c: (c.write("60 60 60 40", 20, 70, "Josune"), c.write("60 60 20", 20, 150, "Josune"), c.line([(16, 176), (430, 172)], 1.0, 6), c.write("360", 250, 270, "Josune")))
    ink = (58, 62, 62)
    yield "house", words(["WEIGH HOUSE"], STENCIL, 300, (70, 74, 76), much=0.35, spread=4)
    yield "gate", words(["TURNSTILE"], STENCIL, 150, (70, 74, 76), much=0.4, spread=3)
    yield "unpaid", words(["NOT YET PAID FOR"], STENCIL, 130, CREAM, much=0.24, spread=3)
    yield "stand", words(["STAND CLEAR", "OF THE PAN"], STENCIL, 90, (150, 118, 40), much=0.32, spread=2)
    for k in (1, 2):
        yield f"pan{k}", words([f"PAN {k}"], STENCIL, 150, (196, 192, 180), much=0.34, spread=3)
        yield f"lain{k}", lain(k)
        yield f"drag{k}", slid_over(k)
        yield f"nick{k}", nicked(k)
        yield f"grease{k}", fainter(handled(200 + k, 420, 300), 0.5)
        yield f"scrape{k}", scraped(k * 46 - 18)
    yield "nick3", nicked(7, 460, 110)
    yield "kick", kicked(faint=0.7)
    yield "scuff", scuffed()
    for k in (20, 40, 60):
        yield f"rack{k}", plate([f"{k}"], OLD_CREAM, BLACK, 90, wide=190, much=0.05)
    yield "bolt", plate(["Down draws it. Up shoots it", "Ask who is in there first"], OLD_CREAM, BLACK, 40, "GATE BOLT", much=0.05)
    yield "reed", plate(["Wait till it stands", "Then write it down"], OLD_CREAM, BLACK, 48, "REED", much=0.05)
    yield "pull", plate(["The floor stops pulling here"], (196, 146, 34), BLACK, 52, "MIND THE SILL", much=0.05)
    yield "hang", plate(["One on, one off", "No stone leaves without its number"], OLD_CREAM, BLACK, 44, "STONES", much=0.05)
    yield "glass", words(["DO NOT LEAN A HOOP ON THE GLASS"], STENCIL, 54, CREAM, much=0.24, spread=2)
    for k in (1, 2):
        yield f"side{k}", words([f"7-{k}"], STENCIL, 130, ink, much=0.09, spread=2)
        yield f"back{k}", plate(["What goes in here comes out of the other", "Three seconds late", "Keep the two of them even"], (150, 152, 150), BLACK, 46, f"SLEEVE 7-{k}", much=0.07, foot="Wound in one length. Do not open")
    yield "set", words(["CURRENT SET 2219"], STENCIL, 46, ink, much=0.14, spread=1)
    # The white the reed stands before: one mark in the middle and, to either side, nothing but how far off it is.
    w, h = 1700, 300
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for k in range(-7, 8):
        x = w / 2 + k * 108
        d.rectangle((x - (11 if k == 0 else 4), 20 if k == 0 else 150, x + (11 if k == 0 else 4), 280), fill=(*BLACK, 255))
    yield "level", worn(img, 0.16)
    yield from weighed_in()


FORTY = ["OKAFOR", "LINDQVIST", "REYES", "HADDAD", "MBEKI", "TANAKA", "PRICE", "SORENSEN", "ACHTERBERG", "NOVAK", "DUARTE", "OYELARAN", "KIM", "FERRARI", "WALSH", "IBRAHIM", "PETROV", "CHAUDHRY", "LAMB", "ESTEVEZ",
         "NGUYEN", "BRANDT", "KAMARA", "SILVA", "DOYLE", "RAHMAN", "HOLT", "YILMAZ", "COHEN", "ABARA", "FOURNIER", "GILL", "MORITA", "SANTOS", "VANCE", "KOWALSKI", "ADEYEMI", "BLOM", "TORRES", "QUILL"]  # as in mill/mill_homes.gd
WROTE = [h for h in HANDS if h not in ("nurse_", "S-1", "PEARL 7")]  # whose hands there are to write with


def pencil(w, h, seed, draw, tint=(46, 48, 52), rub=0.02, much=1.7):
    """On a painted wall, with whatever was left that would mark it."""
    c = Chalked(w, h, seed)
    draw(c)
    a = np.asarray(c.done(rub)).copy()
    a[..., :3], a[..., 3] = tint, np.minimum(225, a[..., 3].astype(np.float32) * much)
    return Image.fromarray(a)


def noted(text, hand, seed, tint=(44, 46, 52), rub=0.02, much=1.8, scale=1.0):
    """A line in somebody's hand, and no more of the sheet than it needs."""
    img = pencil(int(Chalked(4000, 10, 1).write(text, 0, 5, hand)) + 60, 170, seed, lambda c: c.write(text, 24, 116, hand), tint, rub, much)
    img = img.crop(img.getbbox())
    return img.resize((max(4, int(img.width * scale)), max(4, int(img.height * scale))), Image.LANCZOS)


def year_of(seed, weeks=52, w=500, h=396):
    """A year on the wall, a dot to the millimetre: a stroke for a day, seven to a column, and no two in the same hand, for there were forty of them
    and each had one day in forty. So a stroke leans as whoever made it always leaned, and every fortieth is the same."""
    q = random.Random(seed)
    hands = [(random.Random(k * 13 + 5).gauss(0.04, 0.16), random.Random(k * 7 + 1).uniform(30, 47), random.Random(k * 3 + 2).uniform(0.35, 1.5), random.Random(k * 11).uniform(2.0, 3.9)) for k in range(40)]
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for part, tint in enumerate(((44, 46, 50), (52, 44, 38), (40, 50, 72))):
        def strokes(c, part=part):
            r = random.Random(seed * 3)
            for day in range(weeks * 7):
                who = (day + seed * 13) % 40
                x, y = 6 + (day // 7) * 9.5 + r.gauss(0, 0.9), 50 + (day % 7) * 55 + r.gauss(0, 2.2)
                lean, high, hard, thick = hands[who]
                bend = r.gauss(0, 1.0)
                if (who * 7) % 11 % 3 != part:
                    continue
                c.line([(x - lean * high / 2, y), (x + bend, y - high / 2), (x + lean * high / 2 + r.gauss(0, 0.8), y - high * r.uniform(0.92, 1.06))], hard, thick)
        out.alpha_composite(pencil(w, h, seed * 5 + part, strokes, tint, 0.0, 1.5 if part else 1.8))
    return out


def scribbled(kind):
    """What somebody drew by their bed, with the same pencil. None of them is good."""
    def circle(c, x, y, rx, ry, a=0.0, b=6.5, hard=0.8, thick=3.4):
        c.line([(x + rx * math.cos(t) + c.q.gauss(0, 0.5), y + ry * math.sin(t) + c.q.gauss(0, 0.5)) for t in np.linspace(a, b, 40)], hard, thick)

    def curve_(c, pts, hard=0.8, thick=3.4):
        c.line(eased(pts), hard, thick)

    def tree(c):
        curve_(c, [(118, 230), (114, 170), (120, 120)]), curve_(c, [(134, 230), (136, 170), (130, 120)])
        for k in range(9):
            a = k * 0.72
            circle(c, 126 + 52 * math.cos(a), 84 + 38 * math.sin(a), 24, 19, a, a + 5.2, 0.7)
        c.line([(60, 232), (200, 229)], 0.6)

    def fish(c):
        curve_(c, [(30, 120), (90, 82), (160, 104), (214, 74)]), curve_(c, [(30, 120), (92, 156), (160, 134), (216, 164)]), c.line([(214, 74), (204, 120), (216, 164)], 0.8)
        circle(c, 66, 112, 5, 5)
        for k in range(4):
            curve_(c, [(98 + k * 17, 100), (106 + k * 17, 118), (98 + k * 17, 136)], 0.5, 2.6)

    def cat(c):
        circle(c, 92, 90, 32, 27), c.line([(66, 74), (62, 44), (84, 64)], 0.9), c.line([(100, 63), (120, 42), (120, 74)], 0.9)
        curve_(c, [(112, 112), (176, 116), (190, 180), (188, 220)]), curve_(c, [(78, 114), (74, 170), (78, 220)]), c.line([(78, 220), (188, 221)], 0.7), curve_(c, [(188, 218), (226, 214), (222, 168), (206, 156)])
        for s in (-1, 1):
            circle(c, 92 + s * 12, 86, 2.5, 4), c.line([(92 + s * 12, 100), (92 + s * 52, 94 + s * 3)], 0.4, 2.2), c.line([(92 + s * 12, 103), (92 + s * 50, 108)], 0.4, 2.2)

    def boat(c):
        curve_(c, [(30, 150), (70, 194), (170, 196), (216, 146)]), c.line([(30, 150), (216, 146)], 0.9), c.line([(120, 148), (117, 34)], 0.9), curve_(c, [(118, 36), (178, 90), (190, 136)]), c.line([(190, 136), (122, 138)], 0.8)
        for k in range(3):
            curve_(c, [(16 + k * 74, 214), (40 + k * 74, 206), (62 + k * 74, 216), (84 + k * 74, 208)], 0.6)

    def hand(c):
        edge = [(74, 236), (70, 178), (40, 142), (34, 118), (48, 112), (80, 140), (76, 84), (72, 44), (84, 36), (94, 46), (100, 104), (106, 34), (118, 24), (128, 36), (126, 104), (142, 44), (156, 38), (162, 52), (150, 116), (172, 78), (184, 76), (188, 90), (168, 146), (158, 196), (156, 236)]
        curve_(c, edge, 0.7, 3.0)

    def ring_(c):
        circle(c, 122, 118, 84, 80), circle(c, 122, 118, 70, 66, 0.4, 6.4, 0.6)
        for k in range(5):
            a = k * math.pi / 5
            c.line([(122 - 15 * math.cos(a), 118 - 15 * math.sin(a)), (122 + 15 * math.cos(a), 118 + 15 * math.sin(a))], 0.8, 2.8)

    def bird(c):
        curve_(c, [(26, 104), (76, 70), (118, 108), (160, 66), (222, 88)], 1.0, 4.2), curve_(c, [(70, 182), (100, 162), (124, 184), (150, 160), (184, 170)], 0.9, 3.6)

    def cup_(c):
        curve_(c, [(64, 118), (70, 210), (150, 212), (160, 116)]), circle(c, 112, 116, 48, 11), curve_(c, [(158, 134), (200, 130), (196, 180), (154, 186)])
        for k in range(3):
            curve_(c, [(86 + k * 25, 98), (94 + k * 25, 78), (84 + k * 25, 60), (92 + k * 25, 34)], 0.5)

    def two(c):
        for x, h in ((80, 1.0), (164, 0.72)):
            y = 226 - 176 * h
            circle(c, x, y + 20 * h, 18 * h, 21 * h), c.line([(x, y + 42 * h), (x - 2, y + 118 * h)], 0.9), curve_(c, [(x - 2, y + 118 * h), (x - 16 * h, 200), (x - 20 * h, 228)]), curve_(c, [(x - 2, y + 118 * h), (x + 14 * h, 202), (x + 18 * h, 228)])
        c.line([(80, 104), (122, 152), (164, 148)], 0.9), c.line([(80, 104), (48, 160)], 0.9), c.line([(164, 148), (192, 186)], 0.9)

    def leaf_(c):
        curve_(c, [(46, 212), (110, 150), (196, 48)]), curve_(c, [(60, 198), (58, 100), (196, 48)]), curve_(c, [(60, 198), (160, 172), (196, 48)])
        for k in range(4):
            t = 0.25 + k * 0.16
            x, y = 60 + 136 * t, 198 - 150 * t
            c.line([(x, y), (x - 24, y - 26)], 0.5, 2.6), c.line([(x, y), (x + 31, y + 4)], 0.5, 2.6)
    return pencil(240, 246, 70 + kind, (tree, fish, cat, boat, hand, ring_, bird, cup_, two, leaf_)[kind], (50, 50, 54) if kind % 3 else (46, 54, 76), 0.03)


def forty_room():
    """The storm room, where forty slept and one had the day. A stroke a day, seven to the week, a century of it; and what else was written on the way."""
    for k in range(24):
        yield f"year{k}", year_of(k + 1)
    yield "yearlast", year_of(31, 23)
    for k in range(1, 104):
        yield f"y{k}", noted(str(k), WROTE[(k * 5) % len(WROTE)], 400 + k)
    said = ["all well", "tap mended", "all well", "cold set loud", "quiet now", "knee bad", "new seal", "cut hair", "all forty", "ship hummed", "lamp mended", "all well", "nobody came", "it knocked", "did not open", "slow day", "wool gone",
            "turned Lamb", "Kim coughs", "dreamt rain", "all well", "read it again", "my birthday", "tea is gone", "found tea", "sat with Holt", "soap done", "warm again", "bled the pump", "all well", "still here", "sang a bit", "swept", "nineteen deg", "eighteen deg", "socks"]
    for k, line in enumerate(said):
        yield f"note{k}", noted(line, WROTE[(k * 7 + 3) % len(WROTE)], 600 + k, (44, 46, 52) if k % 4 else (44, 54, 80), 0.03, 1.7, 0.8)
    for k, name in enumerate(FORTY):  # on a tape round the rail, inked by whoever sleeps there
        hand = WROTE[(k * 11 + 2) % len(WROTE)]
        ink = noted(name, hand, 700 + k, (34, 34, 44), 0.0, 2.2, 0.62)
        tape = Image.new("RGBA", (ink.width + 30, ink.height + 16), (*[int(v * (0.92 + 0.16 * ((k * 37) % 10) / 10)) for v in (176, 166, 140)], 255))
        tape.alpha_composite(ink, (15, 8))
        yield f"name{k}", tape
    for k in range(10):
        yield f"drew{k}", scribbled(k)

    def sheet(rows, w, h, seed, tone=(188, 180, 156)):
        big = int(w * 1.5), int(h * 1.5)
        paper = Image.new("RGBA", big, (*tone, 255))
        paper.alpha_composite(pencil(*big, seed, lambda c: [c.write(t, x * 1.5, y * 1.4, who) for t, x, y, who in rows], (40, 40, 50), 0.0, 1.9))
        a = np.asarray(paper).astype(np.float32)
        a[..., :3] *= (0.90 + 0.16 * noise(*big, 160))[..., None]  # gone brown in patches, and where thumbs held it
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS)
    yield "day", sheet([(t, 26, 74 + k * 62, "Okafor") for k, t in enumerate(("whoever has the day", "look at all forty", "feel their feet", "water. cold. air", "the pot twice", "turn one row", "then your stroke", "wake the next at six"))], 640, 560, 81)
    yield "left", sheet([("told by Reyes", 22, 66, "Ines"), ("cock 14 drips", 22, 128, "Ines"), ("cup under it", 22, 186, "Ines")], 470, 220, 82, (176, 170, 150))
    ink = (40, 40, 52)  # on the paper of the book itself
    yield "page1", pencil(700, 500, 83, lambda c: [c.write(t, 10, 60 + k * 82, "Yusuf" if k < 4 else "HAAKON") for k, t in enumerate(("turned the left side", "Blom warm at the feet", "so I put wool on her", "nothing at the door", "OKAFOR next"))], ink, 0.0, 1.9).resize((490, 350), Image.LANCZOS)
    yield "page2", pencil(700, 500, 84, lambda c: [c.write(t, 10, 60 + k * 82, "HAAKON") for k, t in enumerate(("she got up well", "two cups", "lamp again"))], ink, 0.0, 1.9).resize((490, 350), Image.LANCZOS)
    yield "store", words(["STORM ROOM"], STENCIL, 150, (74, 80, 78), much=0.36, spread=3)
    yield "berths", words(["40 BERTHS"], STENCIL, 96, (74, 80, 78), much=0.36, spread=2)
    yield "water", plate(["In the walls. 9,400 litres", "Boil what comes brown"], CREAM, BLACK, 34, "WATER", much=0.08)
    yield "cold", plate(["Mats at two degrees", "One pump runs, one rests", "Change them on Sundays"], CREAM, BLACK, 32, "COLD SET", much=0.08)
    yield "pot", plate(["Air, water and current in", "Meal out, half a kilo a day", "Scald it when it smells sweet"], CREAM, BLACK, 32, "THE POT", much=0.08)
    for k in range(3):  # two hands, one scale: cold in green ink, warm in brown
        d_ = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
        d = ImageDraw.Draw(d_)
        d.ellipse((4, 4, 216, 216), fill=(196, 190, 170, 255))
        for j in range(31):
            a = math.radians(135 + j * 9)
            r0 = 78 if j % 5 else 66
            d.line([(110 + r0 * math.cos(a), 110 + r0 * math.sin(a)), (110 + 92 * math.cos(a), 110 + 92 * math.sin(a))], fill=(*BLACK, 255), width=3 if j % 5 else 5)
        a = math.radians((198, 262, 236)[k])
        d.line([(110 - 20 * math.cos(a), 110 - 20 * math.sin(a)), (110 + 80 * math.cos(a), 110 + 80 * math.sin(a))], fill=(120, 34, 22, 255), width=6)
        d.text((84, 146), ("C", "BAR", "L")[k], font=font(BOLD, 30), fill=BLACK)
        yield f"dial{k}", d_
    for k in range(2):
        yield f"grip{k}", fainter(handled(500 + k, 260, 260), 0.30)
        yield f"burn{k}", burnt(60 + k, 560, 230)
        yield f"ring{k}", cup_ring(90 + k)
    yield "limed", limed(9, 240, 200)
    yield "worn", leaned_on(77)
    yield "scuff", scuffed().resize((500, 302), Image.LANCZOS)


def ring_yard():
    """The Gate's ring, its yard and the weigh house from outside: numbers for whoever has to find a thing again, weights cut in stone, the names of
    those who asked to be left there, and strokes in pairs, out and in, by whoever walked the twelfth blind."""
    dark, pale, cut = (40, 44, 46), (150, 150, 143), (26, 24, 22)

    def said(w, h, seed, draw, sleeve=0.10):
        c = Chalked(w, h, seed)
        draw(c)
        return c.done(sleeve)

    for k in range(1, 13):  # which length this is
        before = random.getstate(), rng.bit_generator.state
        mark = words([str(k)], STENCIL, 330, pale, much=0.42, spread=3)
        if k == 12:  # it is read from the house, eighty metres off, so somebody has been over it since; and no other mark is to be worn otherwise for that
            after = random.getstate(), rng.bit_generator.state
            random.setstate(before[0])
            rng.bit_generator.state = before[1]
            mark = words([str(k)], STENCIL, 330, pale, much=0.10, spread=3)
            random.setstate(after[0])
            rng.bit_generator.state = after[1]
        yield f"n{k}", mark
    for k in range(8):  # on the black: which panel, and which lot it came from
        yield f"p{k}", words([f"{'ABCDEFGH'[k]} {(k * 37) % 72 + 1:02d}", f"LOT {(k * 53) % 90 + 7:02d} / 4 OF 6"], TEXT, 64, (118, 118, 112), much=0.34)
    yield "house", words(["WEIGH HOUSE"], STENCIL, 300, dark, much=0.50, spread=3)
    yield "door", words(["WEIGH HOUSE"], STENCIL, 90, dark, much=0.40, spread=2)
    yield "floor", words(["FLOOR PULLS", "FROM THIS LINE"], STENCIL, 110, dark, much=0.46, spread=2, middle=True)
    yield "foot", words(["TO TWELVE"], STENCIL, 100, dark, much=0.40, spread=2)
    yield "walk", words(["WALK 12"], STENCIL, 110, (176, 172, 158), much=0.50, spread=2)
    for k in (1, 2):  # on the two bottles by its door
        yield f"purge{k}", words([f"PURGE {k}", "210 BAR FULL"], STENCIL, 90, dark, much=0.34, spread=2)
    yield "eleven", words(["11"], STENCIL, 200, dark, much=0.36, spread=2)
    yield "one", words(["1"], STENCIL, 200, dark, much=0.36, spread=2)
    yield "bar", plate(["900 kg with cloth", "Runs out only"], CREAM, BLACK, 44, "BLIND 12", much=0.18)
    yield "strapped", plate(["Carries all of it", "while 12 is warm"], CREAM, BLACK, 44, "STRAP", much=0.18)
    yield "sling", plate(["Check twine yearly", "Never oil"], CREAM, BLACK, 36, "SLINGS", much=0.24)
    yield "lap", plate(["Lap 1 to 18", "Clean copper. No glove prints"], CREAM, BLACK, 36, "WRIST", much=0.24)
    yield "hook", plate(["60 kg each", "One at a time"], CREAM, BLACK, 44, "STONES", much=0.2)
    yield "shade", plate(["Behind here it stays dark", "No lamps left on"], CREAM, BLACK, 36, "COLD SIDE", much=0.2)
    for k in range(4):  # the wrong way round, but that is how each was found: strokes, two and two
        def pairs(c, k=k):
            for row in range(3 if k < 3 else 2):
                x, y = 34, 112 + row * 108
                for n in range(9 if row < 2 or k == 1 else 6):
                    for s in (0, 1):
                        a = x + s * 19 + c.q.gauss(0, 1.4)
                        c.line([(a + c.q.gauss(0, 1.5), y + c.q.gauss(0, 3)), (a + 5 + c.q.gauss(0, 1.5), y - 62 + c.q.gauss(0, 4))], 1.05)
                    x += 60 + c.q.gauss(0, 2.5)
                if k == 3 and row == 1:  # out, and nobody to bring it in
                    c.line([(x + 6, y + 2), (x + 13, y - 64)], 1.2)
        yield f"pairs{k + 1}", said(620, 360, 40 + k, pairs, 0.08)
    yield "outin", said(430, 120, 50, lambda c: c.write("OUT  IN", 26, 88, "BRANDT"))
    yield "nights", said(560, 120, 51, lambda c: c.write("two nights", 24, 78, "Josune"))
    yield "sticks", said(620, 120, 52, lambda c: c.write("shoe drags here", 20, 78, "MAREK"))
    for kg in (20, 40, 60):  # cut in with a point, and dark in the cut
        yield f"kg{kg}", words([str(kg)], STENCIL, 220, cut, much=0.08)
    for k, names in enumerate((["I. HALLORAN", "HER BOYS"], ["OKAFOR", "LONG TOM"], ["ALL OF", "DECK FOUR"], ["M. DELGADO", "STAYED"], ["LINDIWE", "AND CO."], ["YUSUF", "KETTLE"])):
        yield f"name{k + 1}", words(names, BOLD, 74, cut, much=0.14, middle=True)
    yield "new", words(["REPL. 88"], STENCIL, 90, dark, much=0.30, spread=2)
    for k in (1, 2):
        yield f"grease{k}", handled(260 + k)
        yield f"scrape{k}", scraped(k * 41 - 12)
    # On the weigh house's frame, its porch and what stands on its roof (tools/blender/ring_guard.py).
    for k in range(1, 5):
        yield f"post{k}", words([f"POST {k}"], STENCIL, 88, dark, much=0.36, spread=2)
    yield "nostep", words(["NO STEP"], STENCIL, 86, dark, much=0.34, spread=2)
    yield "load", words(["900 KG"], STENCIL, 84, dark, much=0.44, spread=2)
    yield "shutter", words(["SHUTTER 1"], STENCIL, 82, dark, much=0.40, spread=2)
    yield "oxygen", plate(["This house only", "Fill from the dock side"], CREAM, BLACK, 36, "OXYGEN", much=0.24)
    yield "lockgas", plate(["Six turns of the lock", "Leave one full"], CREAM, BLACK, 36, "LOCK GAS", much=0.24)
    yield "cold", plate(["Edge to the sun", "Loop 3 shut off"], CREAM, BLACK, 36, "COLD PLATE", much=0.24)


def sat_on(seed, size=820, inner=0.335, outer=0.425, half=0.5):
    """Where hoops came to rest on their iron: a round track that is clean, and grease worked out to either side of it."""
    q = np.random.default_rng(seed)
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) / size * 2 * half - half
    r, a = np.hypot(x, y), np.arctan2(y, x)
    push = 0.010 * np.sin(a * 3 + 1.1) + 0.006 * np.sin(a * 7 + 0.4)
    n = noise(size, size, 60) * 0.6 + noise(size, size, 9, 2) * 0.4
    out = np.zeros((size, size, 4), np.float32)
    lip = np.exp(-((r - outer - 0.012 + push) / 0.014) ** 2) + 0.8 * np.exp(-((r - inner + 0.012 + push) / 0.012) ** 2)
    film = np.clip((r - outer) / 0.05, 0, 1) * np.clip((half - r) / 0.03, 0, 1) * 0.35
    out[..., :3] = (22, 20, 17)
    out[..., 3] = np.clip((lip * 0.85 + film) * np.clip((n - 0.30) * 4, 0, 1), 0, 1) * 235
    for _ in range(26):  # and the odd one set down askew
        c, rr = (q.normal(0, 0.012), q.normal(0, 0.012)), q.uniform(inner + 0.01, outer - 0.01)
        d, b = np.hypot(x - c[0], y - c[1]), q.uniform(-math.pi, math.pi)
        on = np.exp(-((d - rr) / 0.0012) ** 2) * (np.abs(np.angle(np.exp(1j * (a - b)))) < q.uniform(0.15, 0.7)) * 150
        up = on > out[..., 3]
        out[up, :3] = (150, 146, 138)
        out[..., 3] = np.maximum(out[..., 3], on)
    return Image.fromarray(out.astype(np.uint8))


def sock():
    """On the cloth passage the boat runs out to the crew's lock, and on the seat for a hoop by the great plant's last coil."""
    yield "feed", words(["FEED, OUT"], STENCIL, 190, CREAM, much=0.10, spread=3)
    yield "seat", plate(["From the last coil", "Set the hoop square, then let go"], CREAM, BLACK, 44, "FEED, OUT", much=0.10, foot="11 x")
    yield "track1", sat_on(1)
    yield "claws", plate(["All six claws", "Then air", "Then the door"], (196, 146, 34), BLACK, 46, "BEFORE ANYBODY", much=0.16)
    yield "sock", plate(["16 bays, 8.1 m", "Fold it dry", "Fold it the same way"], CREAM, BLACK, 40, "PASSAGE", much=0.20)
    yield "end", words(["SHIP END"], STENCIL, 110, CREAM, much=0.42, spread=2)
    yield "drive", plate(["Out", "In"], CREAM, BLACK, 40, "LATTICE", much=0.2)
    yield "roll", plate(["No hands", "Rope runs"], (196, 146, 34), BLACK, 46, "HAUL", much=0.24)
    for k in (1, 2, 3):
        yield f"scrape{k}", scraped(k * 53 - 21)
    for k in (1, 2):
        yield f"grease{k}", handled(310 + k)
        yield f"tread{k}", trodden(60 + k)


def knocked(seed, w=704, h=132, dots=11):
    """Along the top of it a sheet's edge that is knocked on everything: paint off in shell-shaped chips, a rim of primer round the steel, most at
    the corners. `dots` to the millimetre."""
    q = random.Random(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    rag = (noise(w, h, 26, 3) - 0.5) * 1.1 + (noise(w, h, 7, 2) - 0.5) * 0.7
    deep = np.full((h, w), 99.0, np.float32)
    for _ in range(46):
        a = q.random()
        cx = w * (0.10 * q.random() ** 1.5 if a < 0.32 else 1 - 0.16 * q.random() ** 1.3 if a < 0.72 else q.random())
        r = q.uniform(0.7, 2.6) * dots * (1.3 if a < 0.72 else 0.9)
        deep = np.minimum(deep, np.hypot((x - cx) / (r * q.uniform(1.0, 1.9)), (y - q.uniform(-0.3, 0.5) * r) / r))
    for _ in range(12):  # and here and there one that something flying did
        r = q.uniform(0.3, 0.8) * dots
        deep = np.minimum(deep, np.hypot((x - q.uniform(0.05, 0.95) * w) / (r * q.uniform(1, 2)), (y - q.uniform(0.2, 0.85) * h) / r))
    deep = deep + rag * 0.55
    steel, primer = np.clip((0.86 - deep) * 9, 0, 1), np.clip((1.06 - deep) * 9, 0, 1)
    tone = 0.75 + 0.5 * noise(w, h, 14, 3)
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = (np.array((104, 103, 100)) * tone[..., None]) * steel[..., None] + np.array((52, 38, 30)) * (1 - steel)[..., None]
    img[..., 3] = np.maximum(primer * 0.95, np.clip(1 - y / h * 1.4, 0, 1) * 0.22 * noise(w, h, 60, 3)) * 255
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    pen = ImageDraw.Draw(out)
    for _ in range(16):  # what scraped along over it
        a, b, long, turn = q.uniform(0.05, 0.9) * w, q.uniform(0.1, 0.8) * h, q.uniform(3, 12) * dots, q.gauss(1.4, 0.35)
        pen.line([(a, b), (a + long * math.cos(turn), b + long * math.sin(turn))], fill=(112, 108, 98, q.randint(60, 150)), width=q.choice((1, 1, 2)))
    return out


def reached(img, seed):
    """A letter on the back of a hand that is pushed into gaps: scraped along the way the hand goes in, most at the end that goes first."""
    q, (w, h) = random.Random(seed), img.size
    gone_ = Image.new("L", (w, h), 0)
    pen = ImageDraw.Draw(gone_)
    for _ in range(34):
        a, b, long, lean = q.gauss(0.62, 0.22) * w, h * q.random() ** 1.7 * 0.8, h * q.uniform(0.05, 0.42), q.gauss(0.0, 0.05)
        pen.line([(a, b), (a + long * lean, b + long)], fill=q.randint(120, 255), width=q.choice((1, 1, 2, 2, 3, 5)))
    rag = noise(w, h, 9, 3)
    keep = 1 - np.clip(np.asarray(gone_.filter(ImageFilter.GaussianBlur(0.7)), np.float32) / 255 * (0.5 + rag), 0, 1)
    y = np.mgrid[0:h, 0:w][0] / h
    keep *= np.clip((noise(w, h, 24, 3) - (0.50 - y * 1.6)) * 12, 0, 1)
    out = img.copy()
    out.putalpha(Image.fromarray((np.asarray(img.getchannel("A"), np.float32) * keep).astype(np.uint8)))
    return out


def half_a_word(lines, size, turn, aside, w=480, h=432):
    """What was on a plate before it was cut out: the middle of some words, as the saw happened to lie."""
    big = words(lines, STENCIL, size, CREAM, gap=1.05, much=0.0, spread=3).rotate(turn, expand=True, resample=Image.BICUBIC)
    x, y = big.width // 2 - w // 2 - aside, big.height // 2 - h // 2
    return worn(big.crop((x, y, x + w, y + h)), 0.35)


def laid_up(w=840, h=64, strands=6, turn=100):
    """The strands of a cord, unrolled: dark between them, a thin line of shine on each. `turn`: how many dots along one goes once round."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    t = (y / h * strands + x / turn * strands) % 1.0
    far = np.abs(t - 0.5) * 2
    dark, shine = np.clip((far - 0.55) / 0.35, 0, 1) * 0.85, np.clip(1 - np.abs(t - 0.42) / 0.10, 0, 1) * (0.35 + 0.5 * noise(w, h, 40))
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = np.where((shine > dark)[..., None], (214, 206, 184), (18, 15, 11))
    img[..., 3] = np.maximum(dark, shine) * 255
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def repair():
    """On M-1, and on the others of its make."""
    yield "load", plate(["60 KG"], CREAM, BLACK, 60, rim=False, much=0.2)
    yield "hand_r", reached(words(["R"], STENCIL, tall(27, 11), (26, 27, 27), much=0.0, spread=3), 82)
    yield "hand_l", reached(words(["L"], STENCIL, tall(27, 11), (26, 27, 27), much=0.0, spread=3), 76)
    yield "lid_front", knocked(17)
    yield "tally", fives(14, 560, 150)
    yield "wire", laid_up()
    yield "fore_front", knocked(29, 960, 160, 10)
    yield "arm_no", worn(words(["R-60"], STENCIL, tall(15, 9), (26, 27, 27), much=0.0, spread=3), 0.12)
    yield "half_word", half_a_word(["KEEP CLEAR", "OF THE DOOR"], 190, 11, 120)
    yield "half_other", half_a_word(["BAY 41"], 330, -90, 0, 480, 360)
    yield "fore_rub", gone(31, 620, 240, along=1.0)
    yield "load_big", worn(words(["60 KG", "MAX"], STENCIL, 150, (26, 27, 27), middle=True, gap=0.95, much=0.0, spread=3), 0.15)
    yield "lift", worn(words(["LIFT", "HERE"], STENCIL, 110, (26, 27, 27), middle=True, gap=0.95, much=0.0, spread=3), 0.08)
    yield "half_long", half_a_word(["DECK 12 PUMPS"], 300, 0, 60, 560, 270)
    yield "feed", worn(words(["28 V"], STENCIL, 90, CREAM, much=0.0, spread=2), 0.1)
    yield "lip", knocked(53, 900, 90, 6)
    yield "maker", plate(["SIGHT 3", "NO. 0417"], CREAM, BLACK, 46, much=0.25)
    yield "guard", gone(77, 420, 640, bare=0.5, along=0.2)
    yield "small_hands", small_hands(6)
    yield "runs", ran_down(12)
    yield "splash", thrown_up(9)
    yield "lift_b", worn(words(["LIFT", "HERE"], STENCIL, 110, (26, 27, 27), middle=True, gap=0.95, much=0.0, spread=3), 0.16, 60)
    yield "row_a", screw_row(3, (2,))
    yield "row_b", screw_row(4, ())


def pin_grease(seed, w=520, h=460, run=0.5):
    """Round a pin that is greased every week: what came out of it and was never wiped, black where it is thick, thrown a little way and gone down."""
    q = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy, few = w * 0.5, h * 0.40, min(w, h) * 0.5
    n, fine = noise(w, h, few * 0.35), noise(w, h, 9, 3)
    d = np.hypot((x - cx) / few, (y - cy) / few * np.where(y > cy, 1 - 0.35 * run, 1.15)) + (n - 0.5) * 0.9
    thick, film = np.clip((0.62 - d) * 5, 0, 1), np.clip((1.05 - d) * 1.3, 0, 1) * 0.55
    for _ in range(26):
        a, r = q.uniform(0, math.tau), few * q.uniform(0.55, 1.0)
        thick = np.maximum(thick, np.clip((q.uniform(2, 9) - np.hypot(x - cx - r * math.cos(a), y - cy - r * math.sin(a))) * 0.8, 0, 1))
    tone = np.array((17, 15, 12)) + (np.array((52, 43, 31)) - np.array((17, 15, 12))) * np.clip(film * 1.6 - thick, 0, 1)[..., None]
    tone = tone + (np.clip((fine - 0.62) * 5, 0, 1) * thick * 26)[..., None]
    edge = np.clip(np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) / 20, 0, 1)
    a = np.clip(np.maximum(thick * 0.93, film * (0.5 + 0.8 * n)), 0, 1) * edge * 255
    return Image.fromarray(np.dstack([tone, a]).clip(0, 255).astype(np.uint8))


def door_struck(seed, w=760, h=260, many=9):
    """Paint that has met the same door frame for years: not a patch but strokes, each a bundle of scratches side by side, lifting off at both ends. Where
    they fall over one another it is down to steel."""
    q = np.random.default_rng(seed)
    a = np.zeros((h, w), np.float32)
    for _ in range(many):
        one = Image.new("L", (w, h), 0)
        pen, lean = ImageDraw.Draw(one), q.normal(0, 0.07)
        cx, cy, long, wide = q.normal(w / 2, w * 0.10), q.normal(h / 2, h * 0.16), q.uniform(0.18, 0.40) * w, q.uniform(8, 34)
        for _ in range(int(wide * 1.3)):
            y, reach, slip = cy + q.normal(0, wide * 0.5), long * q.uniform(0.25, 1.0), q.normal(0, long * 0.16)
            pen.line([(cx + slip - reach, y - reach * lean), (cx + slip + reach, y + reach * lean)], fill=int(q.uniform(60, 235)), width=int(q.choice((1, 1, 2, 2, 3))))
        a = 1 - (1 - a) * (1 - np.asarray(one.filter(ImageFilter.GaussianBlur(0.7)), np.float32) / 255)
    drawn = np.asarray(Image.fromarray((noise(w // 12, h, 9, 3) * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR), np.float32) / 255  # it lifts and bites along the stroke
    a *= np.clip(drawn * 2.0 - 0.35, 0, 1)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    a *= np.clip(np.minimum(np.minimum(x, w - 1 - x) / 50, np.minimum(y, h - 1 - y) / 14), 0, 1)
    tone = np.array((60, 55, 48)) + (np.array((112, 110, 104)) - np.array((60, 55, 48))) * np.clip(a * 1.5 - 0.35, 0, 1)[..., None]
    return Image.fromarray(np.dstack([tone, np.clip(a * 1.5, 0, 0.95) * 255]).clip(0, 255).astype(np.uint8))


def pinch_bars(w=230, h=520, wide=58):
    """Slanting bars where a hand would be crushed. Turned upside down they are the same bars, so one lid serves both arms."""
    img = Image.new("L", (w, h), 0)
    pen = ImageDraw.Draw(img)
    for k in range(-6, 7):
        c = h / 2 + k * wide * 2
        pen.polygon([(0, c + w / 2 - wide / 2), (w, c - w / 2 - wide / 2), (w, c - w / 2 + wide / 2), (0, c + w / 2 + wide / 2)], fill=255)
    out = Image.new("RGBA", (w, h), (138, 92, 18, 255))
    out.putalpha(img.filter(ImageFilter.GaussianBlur(1.0)))
    return worn(out, 0.40)


def wiped_glass(w=1040, h=184, dots=4):
    """The dust on a long low window that has one wiper: all of it grey but the fan that the blade can reach, and a crescent of dirt where it turns back."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    x, y = (x - w * 0.62) / dots, (h - y) / dots + 9  # in millimetres from the spindle, that stands under the glass
    r, a = np.hypot(x, y), np.degrees(np.arctan2(x, y))
    clean = np.clip((r - 13) / 1.5, 0, 1) * np.clip((52 - r) / 1.0, 0, 1) * np.clip((62 - np.abs(a)) / 2.0, 0, 1)
    bank = np.exp(-((np.abs(a) - 63) / 2.6) ** 2) * (r < 53) + np.exp(-((r - 53) / 1.3) ** 2) * (np.abs(a) < 64)
    dust = 0.05 * (0.30 + 1.2 * noise(w, h, 90, 4)) + 0.04 * noise(w, h, 5, 2)
    arcs = 0.10 * np.clip(noise(w, h, 60, 2) * 2 - 0.8, 0, 1) * (np.sin(r * 5.1) > 0.75)
    edge = np.clip(1 - np.minimum(np.minimum(np.arange(w), w - 1 - np.arange(w))[None], np.minimum(np.arange(h), h - 1 - np.arange(h))[:, None]) / 14, 0, 1)
    a = np.clip(dust * (1 - 0.92 * clean) + 0.16 * bank * noise(w, h, 9, 2) + arcs * clean + 0.22 * edge, 0, 0.75)
    return Image.fromarray(np.dstack([np.full((h, w), v, np.float32) for v in (104, 98, 86)] + [a * 255]).astype(np.uint8))


def hauler():
    """On H-4. Sizes are in millimetres, at three or six dots to each: see put() in tools/blender/hauler.py."""
    yield "swl", words(["SWL", "400 KG"], STENCIL, tall(47, 4), (138, 131, 110), much=0.16, spread=2, gap=0.88)
    yield "clear", words(["KEEP", "CLEAR"], STENCIL, tall(33, 4), (138, 131, 110), much=0.18, spread=2, gap=0.86)
    yield "knocks", words(["elbow", "knocks"], HAND, tall(27, 4), (118, 115, 105), much=0.12, gap=0.90)
    for k in (1, 2):
        yield f"greased{k}", pin_grease(700 + k, 360, 320, run=0.4 + 0.5 * k)
    yield "rub1", door_struck(711, 760, 260, 10)
    yield "rub2", door_struck(712, 560, 200, 5)
    yield "scores", slid_over(714, 900, 220)
    yield "bars", pinch_bars()
    yield "range", words(["0.3 - 9 M"], STENCIL, tall(20, 5), (138, 131, 110), much=0.10, spread=1)
    yield "wiped", wiped_glass()
    yield "step", words(["NO STEP"], STENCIL, tall(44, 3), (138, 131, 110), much=0.30, spread=2)
    yield "tare", words(["TARE 1.9 T"], STENCIL, tall(44, 3), (138, 131, 110), much=0.36, spread=2)
    yield "shoved", door_struck(716, 1200, 200, 26)
    yield "wall", words(["11.0-16  LOAD 900 KG"], BOLD, tall(17, 4), (58, 56, 52), much=0.25)
    yield "ran", runs(717, 420, 260)
    yield "boots", kicked_at(718, 620, 200)


def decks():
    """Stencilled on the deck of Mill Hall 4, through a hundred years of boots: which frame one stands at, three things it was not to be used for, and one that nobody saw to."""
    for k in range(1, 12):
        yield f"f{k}", words([f"FR {k * 8}"], STENCIL, 110, (116, 110, 94), much=0.62, spread=3)
    yield "clear", words(["KEEP CLEAR"], STENCIL, 230, (116, 110, 94), much=0.52, spread=4)
    yield "load", words(["5 T TO THE METRE", "NOTHING STOOD ON THE LIDS"], STENCIL, 96, (116, 110, 94), much=0.46, spread=3)
    yield "lash", words(["LASH HERE", "BEFORE SHE TURNS"], STENCIL, 96, (116, 110, 94), much=0.66, spread=3)
    yield "leaks", words(["still leaks", "told them 9 may"], HAND, 84, (150, 144, 124), much=0.34)


def climb():
    """On S-6, and on the dead one of another make."""
    ink = (26, 27, 27)
    yield "name", worn(words(["S-6"], BOLD, 330, ink, much=0.0, spread=3), 0.10)
    for k in range(6):  # each leg by its number: two have been changed since, and theirs were cut out of tin
        face, much = ((BOLD, 0.03), (STENCIL, 0.03), (BOLD, 0.0), (BOLD, 0.02), (BOLD, 0.02), (STENCIL, 0.0))[k]
        yield f"leg{k + 1}", worn(words([str(k + 1)], face, 250, ink, pad=30, much=0.0, spread=2), much, 90)
    yield "jaws", worn(words(["JAWS 3 KN"], BOLD, 100, (124, 119, 104), much=0.0, spread=1), 0.10)
    yield "coil", worn(words(["COIL"], BOLD, 90, (124, 119, 104), much=0.0, spread=1), 0.10)
    yield "c2", plate(["C-2"], (112, 109, 96), INK, 210, much=0.05)
    yield "bare_a", gone(601, 620, 300, bare=0.40, grease=0.16, along=0.02, many=130, tone=(98, 95, 88), ragged=1.35)
    yield "bare_b", gone(602, 520, 330, bare=0.34, grease=0.14, along=-0.05, many=150, tone=(98, 95, 88), ragged=1.35)
    yield "bare_c", gone(603, 560, 260, bare=0.44, grease=0.16, along=0.06, many=120, tone=(98, 95, 88), ragged=1.35)
    yield "scrape_a", door_struck(604, 760, 260, 10)
    yield "scrape_b", door_struck(605, 700, 200, 5)
    yield "mud", thrown_up(606, 460, 300)
    yield "ran", ran_down(607)


# what is on it, how wide it is and how high. One to a line, or two branches cannot both add one.
def gone(seed, w, h, bare=0.55, grease=0.42, along=0.0, many=26, tone=(116, 115, 110), ragged=0.75):
    """Where one hard thing or one hand came down on paint for years: bare in the middle, a ragged rim of what was under the paint, scratches that run
    out of it `along` its length, and old grease past that."""
    q = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    few = min(w, h)
    n, fine = noise(w, h, few * 0.45, 5), noise(w, h, 7, 3)
    d = np.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2)) + (n - 0.5) * ragged + (fine - 0.5) * 0.4 * ragged
    metal, rim, dirt = np.clip((bare - d) * 11, 0, 1), np.exp(-((d - bare - 0.05) / 0.055) ** 2), np.clip((0.98 - d) * 1.5, 0, 1) * (0.45 + noise(w, h, 24, 3))
    lines = Image.new("L", (w, h), 0)
    pen = ImageDraw.Draw(lines)
    for _ in range(many):
        a, long = along + q.normal(0, 0.16), q.uniform(0.10, 0.34) * w
        cx, cy = w / 2 + q.normal(0, w * 0.17), h / 2 + q.normal(0, h * 0.17)
        pen.line([(cx - long * np.cos(a), cy - long * np.sin(a)), (cx + long * np.cos(a), cy + long * np.sin(a))], fill=int(q.uniform(70, 230)), width=int(q.choice((1, 1, 2, 3))))
    cut = np.asarray(lines.filter(ImageFilter.GaussianBlur(0.7)), np.float32) / 255 * np.clip((1.05 - d) * 3, 0, 1)
    metal = np.maximum(metal * (0.80 + 0.20 * fine), cut * 0.9)
    img, much = np.zeros((h, w, 4), np.float32), np.clip(np.maximum(np.maximum(metal, rim * 0.62), dirt * grease), 0, 1)
    ground = np.array((52, 45, 36)) * np.ones((h, w, 1))
    ground = ground + (np.array((88, 84, 76)) - ground) * np.clip(rim, 0, 1)[..., None]
    img[..., :3] = ground + (np.array(tone) * (0.84 + 0.18 * noise(w, h, 40, 3) + 0.10 * cut)[..., None] - ground) * np.clip(metal, 0, 1)[..., None]
    img[..., 3] = much * np.clip(np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) / 12, 0, 1) * 255
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def ran_down(seed, w=260, h=420):
    """What came out from under a thing: water with dust and old oil in it, thickest where it left it and dry before it got to the bottom."""
    q = np.random.default_rng(seed)
    much, y, x = np.zeros((h, w), np.float32), *np.mgrid[0:h, 0:w].astype(np.float32)
    for _ in range(13):
        at, wide, long, top = q.uniform(0.12, 0.88) * w, q.uniform(2.0, 11.0), q.uniform(0.25, 0.98) * h, q.uniform(0, 0.05) * h
        way = at + 5 * np.sin(y / q.uniform(40, 90) + q.uniform(0, 6))
        down = np.clip((y - top) / long, 0, 1)
        much = np.maximum(much, np.exp(-((x - way) / (wide * (1.1 - 0.5 * down))) ** 2) * (1 - down) ** 0.7 * (y > top) * q.uniform(0.35, 0.95))
    seam = np.exp(-y / (0.10 * h)) * (0.4 + noise(w, h, 60, 3) * 0.7)
    much = np.maximum(much, seam) * (0.55 + 0.6 * noise(w, h, 12, 3)) * np.clip(np.minimum(x, w - 1 - x) / 40, 0, 1) * np.clip(y / 5, 0, 1)
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = np.array((36, 30, 23))
    img[..., 3] = np.clip(much, 0, 1) * 240
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def thrown_up(seed, w=560, h=190):
    """What feet throw up against the bottom of a thing: grey mud that dried, thick along the edge, in lobes above it, and single drops above those."""
    q = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    up = 1 - y / h  # none at the bottom, one at the top
    reach = 0.22 + 0.75 * noise(w, 1, 90, 4) ** 1.3 * np.ones((h, 1))
    much = np.clip((reach - up + (noise(w, h, 22, 3) - 0.5) * 0.5) * 2.4, 0, 1) * (0.35 + 0.75 * noise(w, h, 9, 3))
    for _ in range(150):
        cx, high, r = q.uniform(0.03, 0.97) * w, q.beta(1.4, 2.4), q.uniform(0.8, 3.4)
        d = np.hypot(x - cx, (y - (1 - high) * h) / q.uniform(1.0, 1.7))
        much = np.maximum(much, np.clip((r - d) * 0.9, 0, 1) * q.uniform(0.5, 0.95))
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = np.array((62, 55, 45)) * (0.8 + 0.4 * noise(w, h, 30, 3))[..., None]
    img[..., 3] = np.clip(much, 0, 1) * np.clip(np.minimum(x, w - 1 - x) / 50, 0, 1) * np.clip(y / 6, 0, 1) * 225
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def screw_row(seed, lost, n=6, w=900, h=36):
    """Small screws along the edge of a cover, `n` of them to 220 mm, too small to be worth drawing any other way: a dark ring, a head, the slot that
    a key goes in. `lost`: holes."""
    q = random.Random(seed)
    k4 = 4
    img = Image.new("RGBA", (w * k4, h * k4), (30, 28, 25, 0))
    d = ImageDraw.Draw(img)
    for k in range(n):
        x, y, r = ((k + 0.5) * w / n + q.uniform(-3, 3)) * k4, (h / 2 + q.uniform(-1, 1)) * k4, 12.5 * k4
        for e in range(5, 0, -1):
            d.ellipse([x - r - e * k4, y - r - e * k4, x + r + e * k4, y + r + e * k4], fill=(34, 30, 25, 30 + 28 * (6 - e)))
        if k in lost:
            d.ellipse([x - r * 0.8, y - r * 0.8, x + r * 0.8, y + r * 0.8], fill=(8, 8, 8, 255))
            continue
        t = q.choice((118, 126, 96, 84))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(t, t - 2, t - 7, 255))
        d.ellipse([x - r * 0.8, y - r * 0.8, x + r * 0.8, y + r * 0.8], fill=(t + 16, t + 14, t + 8, 255))
        a = q.uniform(0, 1)
        d.polygon([(x + r * 0.45 * math.cos(a + i * math.tau / 6), y + r * 0.45 * math.sin(a + i * math.tau / 6)) for i in range(6)], fill=(10, 10, 10, 255))
    return img.resize((w, h), Image.LANCZOS)


def small_hands(seed, w=480, h=480):
    """Where somebody not yet a metre tall held on, twice, with jam on."""
    q = random.Random(seed)
    img = Image.new("L", (w, h), 0)
    for cx, cy, lean, much in ((180, 290, -14, 205), (330, 260, 16, 150)):
        one = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(one)
        d.ellipse([cx - 58, cy - 20, cx + 56, cy + 84], fill=much)
        d.ellipse([cx - 30, cy + 8, cx + 30, cy + 58], fill=int(much * 0.6))  # the hollow of the palm touches least
        for k, (x, long) in enumerate(((-46, 72), (-16, 96), (15, 92), (44, 70))):
            tip = (cx + x * 1.35, cy - 10 - long)
            d.line([(cx + x * 0.9, cy + 24), tip], fill=int(much * q.uniform(0.6, 0.95)), width=23)
            d.ellipse([tip[0] - 13, tip[1] - 14, tip[0] + 13, tip[1] + 12], fill=much)
        d.line([(cx + 50, cy + 46), (cx + 98, cy + 6)], fill=int(much * 0.8), width=24)
        d.ellipse([cx + 86, cy - 8, cx + 112, cy + 18], fill=much)
        img = ImageChops.lighter(img, one.rotate(lean, center=(cx, cy), resample=Image.Resampling.BICUBIC))
    soft = np.asarray(img.filter(ImageFilter.GaussianBlur(3.2)), np.float32) / 255 * np.clip(noise(w, h, 40, 4) * 1.9 - 0.25, 0.15, 1)
    out = Image.new("RGBA", (w, h), (70, 52, 38, 255))
    out.putalpha(Image.fromarray(np.clip(soft * 215, 0, 255).astype(np.uint8)))
    return out


def fives(n, w=700, h=150):
    """Counted in chalk: four strokes, and the fifth through them."""
    q = random.Random(n)
    img = Image.new("L", (w, h), 0)
    d, x = ImageDraw.Draw(img), 26
    for k in range(n):
        if k % 5 == 4:
            d.line([(x - 118 + q.randint(-6, 6), 118 + q.randint(-8, 8)), (x - 2 + q.randint(-6, 8), 34 + q.randint(-8, 8))], fill=q.randint(150, 205), width=6)
            x += 26
        else:
            d.line([(x + q.randint(-4, 4), 20 + q.randint(-7, 7)), (x + q.randint(-5, 5), 128 + q.randint(-9, 9))], fill=q.randint(140, 210), width=q.choice((5, 6, 7)))
            x += 28
    grain = 0.55 + 0.6 * noise(w, h, 5, 2)
    out = Image.new("RGBA", (w, h), (206, 204, 194, 255))
    out.putalpha(Image.fromarray(np.clip(np.asarray(img.filter(ImageFilter.GaussianBlur(1.1)), np.float32) * grain, 0, 255).astype(np.uint8)))
    return out


def missed(seed, w=360, h=166):
    """Under a socket, whose middle is at the top edge of this: every time a plug came in low, in the dark, and found the plate first. `w` is 0.25 m."""
    q = np.random.default_rng(seed)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for _ in range(54):
        a, r = q.normal(np.pi / 2, 0.55), 99 + abs(q.normal(0, 20))
        x, y, long, lean = w / 2 + r * np.cos(a), r * np.sin(a), q.uniform(5, 30), a + q.normal(0, 0.7)
        one = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        tone = int(q.uniform(112, 150))
        ImageDraw.Draw(one).line([(x, y), (x + long * np.cos(lean), y + long * np.sin(lean))], fill=(tone, tone, tone - 5, int(q.uniform(90, 235))), width=int(q.choice((1, 2, 2, 3))))
        out.alpha_composite(one.filter(ImageFilter.GaussianBlur(0.6)))
    return out


def struck(seed, x, y, w=380):
    """The face of a palm plate, 114 mm of it, round a place `x`, `y` mm off its middle where the red is gone (the steel there is drawn, not painted):
    a broad ragged border of the primer that was under the red, laid over the edge of the steel so that no clean edge shows; a film of dirt on the steel;
    round about it the red worn thin and dark, broken in places."""
    m = w / 114
    v, u = np.mgrid[0:w, 0:w].astype(np.float32)
    a, b = (u - w / 2 - x * m) / m, -(v - w / 2 + y * m) / m
    d = np.hypot((a - 0.17 * b) / 32, (b + 0.16 * a) / 39)
    broad, fine = noise(w, w, 70, 4) - 0.5, noise(w, w, 8, 3) - 0.5
    ramp = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    primer = ramp((d - 0.80 + broad * 0.60 + fine * 0.42) / 0.10) * ramp((1.11 - d + broad * 0.45 + fine * 0.50) / 0.10)
    primer = np.maximum(primer, ((d > 0.92) & (d < 1.075)) * 0.94)  # the steel's own drawn edge never shows
    film = ramp((0.95 - d) / 0.2) * (0.30 + 0.35 * noise(w, w, 46, 4))
    thin = ramp((1.62 - d + broad * 0.5) / 0.5) * (0.22 + 0.42 * noise(w, w, 30, 4))
    tone = 1 + 0.34 * broad + 0.40 * fine
    layers = ((np.array((58, 24, 20)), thin), (np.array((58, 54, 50)), film), (np.array((84, 44, 36)), primer * 0.94))
    img, cover = np.zeros((w, w, 3), np.float32), np.zeros((w, w), np.float32)
    for colour, over in layers:
        total = over + cover * (1 - over)
        img = (colour * tone[..., None] * over[..., None] + img * (cover * (1 - over))[..., None]) / np.maximum(total, 1e-4)[..., None]
        cover = total
    cover = cover * np.clip((w / 2 - 3 - np.hypot(u - w / 2, v - w / 2)) / 3, 0, 1) * 255
    return Image.fromarray(np.clip(np.dstack((img, cover)), 0, 255).astype(np.uint8))


def runs(seed, w=200, h=440):
    """What crept out of a seam at a few places, and ran: each a drop wide where it starts and nothing where it ends."""
    q, a, down = np.random.default_rng(seed), np.zeros((h, w), np.float32), np.arange(h, dtype=np.float32) / h
    for k in range(7):
        x, long, much = q.uniform(0.18, 0.82) * w, q.choice((0.22, 0.34, 0.5, 0.95)) * q.uniform(0.8, 1.0), q.uniform(0.18, 0.5)
        t = np.clip(down / long, 0, 1)
        path, wide = x + np.cumsum(q.normal(0, 0.22, h)), 0.8 + q.uniform(3.0, 6.5) * (1 - t) ** 1.4
        side = np.exp(-(np.abs(np.arange(w)[None] - path[:, None]) / wide[:, None]) ** 2.4)
        a = np.maximum(a, side * much * (np.clip(1 - t, 0, 1) ** 0.7 * np.clip(down * 40, 0, 1))[:, None])
    bloom = np.clip(1 - down * 9, 0, 1)[:, None] * np.clip(np.minimum(np.arange(w), w - 1 - np.arange(w)) / 40, 0, 1)[None] * 0.30  # the damp along the seam itself
    a = np.clip(np.maximum(a, bloom) * (0.45 + 0.9 * noise(w, h, 40, 4)), 0, 0.6)
    img = np.zeros((h, w, 4), np.uint8)
    img[..., :3], img[..., 3] = (56, 40, 27), a * 255
    return Image.fromarray(img)


def gone_downward(seed, w, h, **more):
    """As gone(), but it starts from an edge above it: worst there, and run out downward."""
    return gone(seed, w, h * 2, **more).crop((0, h, w, h * 2))


def kicked_at(seed, w=620, h=140):
    """Along a plinth, the toes of boots: long faint smears of rubber, mostly level."""
    q = random.Random(seed)
    img = np.zeros((h, w), np.float32)
    for _ in range(q.randint(16, 24)):
        one = Image.new("L", (w, h), 0)
        x, y, long, wide = q.gauss(w / 2, w * 0.17), q.gauss(h * 0.45, h * 0.18), q.uniform(40, 170), q.randint(5, 20)
        rise, sag = q.gauss(0, 5), q.gauss(0, 7)
        ImageDraw.Draw(one).line([(x + (t - 0.5) * long, y + (t - 0.5) * rise + sag * (2 * t - 1) ** 2) for t in [k / 10 for k in range(11)]], fill=q.randint(40, 120), width=wide, joint="curve")
        img = np.maximum(img, np.asarray(one.filter(ImageFilter.GaussianBlur(q.uniform(2.5, 6))), np.float32) * np.clip(noise(w, h, 5, 2) * 1.8 - 0.25, 0, 1))
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    img *= np.clip(np.minimum(np.minimum(x, w - 1 - x) / 40, np.minimum(y, h - 1 - y) / 10), 0, 1)
    out = np.zeros((h, w, 4), np.uint8)
    out[..., :3], out[..., 3] = (23, 22, 20), np.clip(img * 1.25, 0, 190)
    return Image.fromarray(out)


def dried(seed, w=540, h=500):
    """A tray under a drip: a crust for every time the water stood and went, none of them quite round, widest where it stood last."""
    q = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = np.abs(x - w / 2) / (w / 2), np.abs(y - h / 2) / (h / 2)
    d = (u ** 4 + v ** 4) ** 0.25 + (noise(w, h, 150, 3) - 0.5) * 0.10 + (noise(w, h, 24, 3) - 0.5) * 0.03  # it takes the shape of the tray
    a = np.zeros((h, w), np.float32)
    for r, much, wide in ((0.55, 0.34, 0.05), (0.68, 0.18, 0.03), (0.86, 0.62, 0.09)):
        side, rough = np.clip((noise(w, h, 130, 3) - 0.24) * 3, 0.10, 1), 0.45 + 0.8 * noise(w, h, 7, 2)
        a = np.maximum(a, np.clip(1 - np.abs(d - r) / wide, 0, 1) ** 0.8 * much * side * rough)
    a = np.maximum(a, np.clip(0.88 - d, 0, 1) * 0.14 * (0.4 + noise(w, h, 40)))
    img = np.zeros((h, w, 4), np.uint8)
    img[..., :3], img[..., 3] = (168, 158, 138), np.clip(a * np.clip((0.97 - d) * 14, 0, 1), 0, 0.85) * 255
    return Image.fromarray(img)


def smoked_over(seed, w=420, h=360):
    """What heat leaves on the paint over a slot: brown, then black, thickest at its foot, drawn up in tongues."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    up_, tongues = 1 - y / h, noise(w, h, 70, 4)
    side = np.clip(np.minimum(x, w - 1 - x) / (w * 0.22), 0, 1)
    a = np.clip(1.0 - up_ * (1.1 + 1.5 * tongues), 0, 1) ** 1.6 * side * np.clip((h - 1 - y) / 14, 0, 1)
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = np.array((62, 42, 26)) + (np.array((20, 17, 15)) - np.array((62, 42, 26))) * np.clip(a * 1.6, 0, 1)[..., None]
    img[..., 3] = np.clip(a * 0.95, 0, 0.86) * 255
    return Image.fromarray(img.astype(np.uint8))


def heights(seed, n=9, w=170, h=600):
    """How high the glow stood on good days: a cut in the paint for each, made with whatever was in the hand."""
    q = random.Random(seed)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for k in range(n):
        y, x0, long, lean = h * (0.08 + 0.84 * (k + q.uniform(0.1, 0.9)) / n), q.uniform(8, 24), q.uniform(36, 74), q.uniform(-5, 5)
        for t, ink in ((5, (40, 40, 34, 170)), (2, (168, 168, 160, 235))):
            d.line([(x0, y), (x0 + long, y + lean)], fill=ink, width=t)
        if k in (2, 6, 7):  # gone over twice
            d.line([(x0 + 6, y + 4), (x0 + long * 0.8, y + lean + 5)], fill=(150, 150, 142, 210), width=2)
            d.text((x0 + long + 8, y - 15), {2: "11/90", 6: "3/91", 7: "7/91"}[k], font=font(HAND, 26), fill=(176, 176, 168, 235))
    return img.filter(ImageFilter.GaussianBlur(0.5))


def swing(word, seed, w=560, h=200):
    """Which way a wheel is wound, cast in the plate behind it: a word, and the part of a circle that a hand goes."""
    img = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(img)
    f, r, cx, cy = font(BOLD, 64), 620, w / 2, 40 + 620
    d.arc((cx - r, cy - r, cx + r, cy + r), 270 - 21, 270 + 21, fill=255, width=9)
    a = math.radians(270 + 21)
    x, y = cx + (r - 4) * math.cos(a), cy + (r - 4) * math.sin(a)
    t = a + math.pi / 2
    d.polygon([(x + 36 * math.cos(t), y + 36 * math.sin(t)), (x + 21 * math.cos(t + 1.75), y + 21 * math.sin(t + 1.75)), (x + 21 * math.cos(t - 1.75), y + 21 * math.sin(t - 1.75))], fill=255)
    box = f.getbbox(word)
    d.text((cx - box[2] / 2, 92), word, font=f, fill=255)
    out = Image.new("RGBA", (w, h), (*CREAM, 255))
    out.putalpha(img)
    return worn(out, 0.18)


def boards():
    """On what is fixed to the ship and worked by hand. A word names the thing beside it, and never says what to do. The rest is wear: where a palm came
    down, where a canister was rested, where a plug missed."""
    bare = (134, 134, 128)
    for name, word in (("burner", "BURNER"), ("coldfeed", "COLD FEED"), ("reclaim", "RECLAIM"), ("bed", "BED"), ("bus", "BUS"), ("metal", "METAL"), ("copper", "COPPER"), ("chips", "CHIPS"), ("resin", "RESIN"), ("relay", "RELAY"), ("lance", "LANCE")):
        yield name, words([word], BOLD, 88, CREAM, much=-0.25)
    yield "onoff", words(["ON / OFF"], TEXT, 64, CREAM, much=-0.25)
    yield "on", words(["ON"], BOLD, 72, CREAM, much=-0.25)
    yield "off", words(["OFF"], BOLD, 72, CREAM, much=-0.25)
    yield "phasesout", words(["PHASES OUT"], BOLD, 88, CREAM, much=-0.25)
    yield "stencila", words(["A"], STENCIL, 260, CREAM, much=0.36, spread=4)
    yield "stencilb", words(["B"], STENCIL, 260, CREAM, much=0.36, spread=4)
    yield "mill1", words(["MILL 1"], STENCIL, 260, CREAM, much=0.36, spread=4)
    yield "open", words(["OPEN"], BOLD, 72, bare, much=0.10)
    yield "locked", words(["LOCKED"], BOLD, 72, bare, much=0.10)
    yield "sinkO", words(["O"], BOLD, 130, BLACK, much=0.10)
    yield "sinkI", words(["I"], BOLD, 130, BLACK, much=0.10)
    yield "goodwater", words(["good water  J.R."], HAND, 92, (188, 186, 172), much=0.24)
    yield "airin", words(["AIR IN"], STENCIL, 170, CREAM, much=0.30, spread=3)
    yield "changed", words(["mat changed", "12 Feb  K.M.", "3 June  J.R.", "9 Nov  J.R.", "2 May  J.R."], HAND, 92, (188, 186, 172), much=0.10)
    yield "wait7", plate(["Wait 7 minutes after OFF"], YELLOW, BLACK, 60, rim=False, much=0.14)
    yield "v900", words(["900 V"], STENCIL, 170, BLACK, much=0.12, spread=2)
    yield "fuse", words(["FUSE", "900 V  63 A"], BOLD, 88, CREAM, much=-0.25)
    for k in (1, 2, 3):
        yield f"line{k}", words([f"LINE {k}"], BOLD, 88, CREAM, much=-0.25)
    yield "shut4", words(["Shut 4 may.", "Split.  J.R."], HAND, 92, (188, 186, 172), much=0.02)
    yield "slush", plate(["Loose plug. Never seal."], CREAM, BLACK, 44, "NITROGEN SLUSH  63 K", much=0.12)
    yield "gripL", words(["L"], BOLD, 88, CREAM, much=1.0)
    yield "gripR", words(["R"], BOLD, 88, CREAM, much=0.9)
    yield "clip", plate(["Clip on first"], BLACK, CREAM, 66, "130 m", much=0.14)
    yield "w400", words(["900 V  400 W"], BOLD, 60, CREAM, much=-0.25)
    yield "sock900", words(["900 V"], BOLD, 110, CREAM, much=-0.30)
    yield "busbig", words(["BUS"], STENCIL, 260, BLACK, much=0.14, spread=3)
    yield "winds", swing("OPEN", 3)
    yield "sighttally", tally(9).resize((420, 132), Image.LANCZOS)
    # Wear.
    yield "palm1", struck(3, 10, -9)
    yield "palm2", struck(4, 14, -6)
    yield "palm3", struck(5, 5, -14)
    yield "palm4", struck(6, 13, 3)
    yield "rested1", gone_downward(5, 640, 170, bare=0.40, grease=0.30, along=0.9, many=90)
    yield "rested2", gone_downward(16, 420, 210, bare=0.46, grease=0.30, along=1.9, many=60)
    yield "rested3", gone_downward(27, 700, 170, bare=0.34, grease=0.25, along=1.4, many=110)
    yield "edge1", gone(7, 620, 90, 0.60, 0.35, 0.0, 50)
    yield "edge2", gone(18, 380, 96, 0.70, 0.35, 0.3, 40)
    yield "greased", words(["Greased 6 May   J.R."], HAND, 66, (196, 194, 180), much=0.0)
    yield "sat", gone(8, 520, 420, 0.42, 0.36, 0.1, 60)
    yield "elbow", gone(9, 300, 300, 0.30, 0.45, 0.4, 26)
    for k in range(1, 5):
        yield f"missed{k}", missed(k + 10)
    for k in range(1, 4):
        yield f"grease{k}", handled(k + 60, 300, 300)
    yield "dried", dried(2)
    yield "soot1", smoked_over(1)
    yield "soot2", smoked_over(2)
    yield "heights", heights(9)
    yield "boots1", kicked(0.10, 0.75).resize((608, 368), Image.LANCZOS)
    yield "boots2", kicked(0.22, 0.6).resize((608, 368), Image.LANCZOS)
    for k in range(1, 5):
        yield f"toes{k}", kicked_at(k)
    for k in range(1, 5):
        yield f"wept{k}", runs(k + 70)
    yield "melt1", frosted(31)
    yield "chalk", worn(fives(17), 0.10, 30)


def sled():
    """On the sled: where it is lifted by, and what hands have left on the four bars."""
    for k in range(2):
        yield f"lift{k}", words(["LIFT HERE"], STENCIL, 150, CREAM, much=0.26 + 0.10 * k, spread=3)
    for k in range(4):  # black grease, thick where the fingers close
        img = np.asarray(handled(90 + k, 420, 200)).astype(np.float32).copy()
        img[..., :3] = (24, 20, 17)
        img[..., 3] = np.clip(img[..., 3] * 2.3, 0, 225)
        yield f"held{k}", Image.fromarray(img.astype(np.uint8))
    for k in range(2):
        yield f"rubbed{k}", gone(40 + k, 520, 150, 0.40, 0.45, 0.1, 40)


# --- the printer's front and the grinder's cheeks -------------------------------------------------------

def soot_up(seed, w=1400, h=760, wide=0.36, strong=0.9):
    """What a hundred years of hot parts sent up over a lintel: thickest at the foot of it, drawn out into tongues, gone before the top."""
    q = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    up = 1 - y / h
    side = (x / w - 0.5) + (noise(w, h, 260, 3) - 0.5) * 0.10 * up
    spread = wide * (1 + 0.16 * up)
    body = np.exp(-np.abs(side / spread) ** 5) * np.clip(1 - up / 0.92, 0, 1) ** 1.5
    tongues = np.zeros(w, np.float32)
    for _ in range(26):
        tongues += np.exp(-((np.arange(w) - q.uniform(0.12, 0.88) * w) / q.uniform(9, 46)) ** 2) * q.uniform(-0.55, 0.5)
    much = body * (0.78 + tongues[None, :] * np.clip(up * 2.2, 0, 1)) + (noise(w, h, 70, 4) - 0.5) * 0.34 * body
    much *= np.clip(np.minimum(x, w - 1 - x) / 60, 0, 1) * np.clip(y / 40, 0, 1)
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3], img[..., 3] = (17, 14, 12), np.clip(much * strong * 1.25, 0, 0.95) * 255
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def burnt_corner(seed, w=560, h=560):
    """Paint cooked off a heavy plate round a corner of a hot mouth, which is this picture's lower right one: bare and blued nearest the heat, then
    scale, then paint that has browned, less and less of it."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    n, fine = noise(w, h, 150, 5), noise(w, h, 7, 3)
    d = np.hypot((w - x) / w, (h - y) / h) + (n - 0.5) * 0.42 + (fine - 0.5) * 0.10  # none at the corner
    rgb = np.array((70, 67, 64), np.float32) * np.ones((h, w, 1))
    for at_, thick, tone in ((0.20, 0.10, (86, 72, 54)), (0.34, 0.08, (60, 46, 50)), (0.45, 0.08, (42, 48, 60))):
        rgb += (np.array(tone, np.float32) - rgb) * (np.exp(-((d - at_) / thick) ** 2) * 0.55)[..., None]
    rgb *= (0.78 + 0.44 * fine)[..., None]
    rgb += (np.array((22, 18, 15)) - rgb) * np.clip((d - 0.46) * 7, 0, 1)[..., None]
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = rgb
    t = np.clip((1.02 - d) / 0.55, 0, 1)
    img[..., 3] = t * t * (3 - 2 * t) * 0.92 * (0.80 + 0.35 * fine) * 255 * np.clip(np.minimum(x, y) / 110, 0, 1)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def hauled(seed, w=1000, h=560, many=70, tone=(158, 153, 143), slant=0.05, deep=1.0):
    """What was swung against a plate and dragged on past it, from the left edge of the picture inwards: bright cuts that all go one way, each
    starting hard and dying out, the dark of rubbed-off paint and rust beside them."""
    q, up = np.random.default_rng(seed), 3
    light, dark = Image.new("L", (w * up, h * up), 0), Image.new("L", (w * up, h * up), 0)
    a, b = ImageDraw.Draw(light), ImageDraw.Draw(dark)
    lots = [(q.uniform(0.10, 0.90) * h, q.normal(slant, 0.05)) for _ in range(9)]
    for _ in range(many):
        y0, lean = lots[q.integers(len(lots))]
        y0, lean = y0 + q.normal(0, h * 0.045), lean + q.normal(0, 0.016)
        x0, long = abs(q.normal(0, 0.24)) * w + 6, q.uniform(0.08, 0.70) * w
        bow, thick, full = q.normal(0, 0.008) * h, q.choice((1, 2, 3, 4, 5, 7, 10)), q.uniform(60, 235)
        n = max(6, int(long / 3))
        pts = [((x0 + long * t / n) * up, (y0 + lean * long * t / n + bow * math.sin(math.pi * t / n)) * up) for t in range(n + 1)]
        beat, late = q.uniform(5, 16), q.uniform(0, 6)
        for t in range(n):
            u = t / n
            v = full * (1 - u) ** 0.7 * (0.72 + 0.28 * math.sin(t * 3 / beat + late))
            r = max(1, thick * up * min(1.0, 0.25 + u * 9) * (1 - 0.6 * u))
            a.line([pts[t], pts[t + 1]], fill=int(v), width=round(r))
            b.line([(pts[t][0], pts[t][1] + r * 0.6), (pts[t + 1][0], pts[t + 1][1] + r * 0.6)], fill=int(v * 0.8), width=round(r + 4))
    light, dark = light.resize((w, h), Image.LANCZOS), dark.resize((w, h), Image.LANCZOS)
    edge = np.clip(np.minimum(np.arange(h), np.arange(h)[::-1]) / 24, 0, 1)[:, None] * np.clip((w - np.arange(w)) / 90, 0, 1)[None, :]
    l, k = np.asarray(light, np.float32) / 255 * edge, np.asarray(dark.filter(ImageFilter.GaussianBlur(1.1)), np.float32) / 255 * edge * 0.75
    # The edge that everything met first is all but bare.
    near = np.clip(1 - np.arange(w)[None, :] / (w * (0.03 + 0.26 * noise(w, h, 120, 3))), 0, 1) ** 1.3 * np.clip((noise(w, h, 38, 5) - 0.36) * 3.2, 0, 1) * (0.45 + 0.8 * noise(w, h, 6, 3)) * edge * 0.42
    l = np.maximum(l, near)
    much = np.maximum(l, k)
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = np.array((20, 18, 16)) + (np.array(tone) - np.array((20, 18, 16))) * np.clip(l / np.maximum(much, 0.01), 0, 1)[..., None]
    img[..., 3] = np.clip(much * deep, 0, 0.95) * 255
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def slid_out(seed, w=1500, h=392):
    """The top of a shelf where every part made there was pulled out over the edge, which is this picture's foot: fine cuts, most of them straight out,
    thick in the middle and thin to the sides, and the plate polished under them."""
    q = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    cuts = Image.new("L", (w * 2, h * 2), 0)
    d = ImageDraw.Draw(cuts)
    for _ in range(620):
        x0, lean = q.normal(0.5, 0.155) * w * 2, q.normal(0, 0.09) + (0.6 * q.normal() if q.random() < 0.06 else 0)
        y1 = h * 2 * (1 - (abs(q.normal(0, 0.25)) if q.random() < 0.25 else 0))  # most of them go out over the edge
        long = h * 2 * min(0.9, 0.05 + abs(q.normal(0, 0.34)))
        d.line([(x0, y1), (x0 + lean * long, y1 - long)], fill=int(30 + 200 * q.random() ** 3), width=int(q.choice((1, 1, 2, 2, 3, 5))))
    cuts = np.asarray(cuts.resize((w, h), Image.LANCZOS), np.float32) / 255
    mid = np.exp(-np.abs((x / w - 0.5) / 0.25) ** 2.6)
    sheen = np.clip(mid * (0.25 + 0.75 * y / h) * 0.62 + (noise(w, h, 160, 4) - 0.5) * 0.5 * mid, 0, 1)
    much = np.clip(sheen * 0.75 + cuts * 0.50, 0, 0.92) * np.clip(np.minimum(np.minimum(x, w - 1 - x) / 160, y / 120), 0, 1)
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = np.array((132, 128, 120)) * (0.82 + 0.35 * cuts + 0.10 * noise(w, h, 14, 2))[..., None]
    img[..., 3] = much * 255
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def flaked(seed, w=420, h=110):
    """Paint that gives out along a bar: whole at the left of the picture, gone at the right."""
    x = np.arange(w)[None, :] / w
    keep = np.clip((0.55 - x + (noise(w, h, 40, 5) - 0.5) * 0.9) * 14, 0, 1)
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = np.array((110, 102, 84)) * (0.86 + 0.22 * noise(w, h, 30, 3))[..., None]
    rim = np.clip(keep * (1 - keep) * 4, 0, 1)[..., None]
    img[..., :3] = img[..., :3] * (1 - rim) + np.array((48, 38, 29)) * rim
    img[..., 3] = keep * 250
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def filled_to(w=1500, h=30, metres=3.0):
    """A strip of steel beside a glass: a cut every five centimetres, a longer one at the half, and a figure at each metre."""
    img = Image.new("L", (w, h * 3), 0)
    d, n = ImageDraw.Draw(img), round(metres * 20)
    for k in range(n + 1):
        x, long = 6 + (w - 12) * k / n, (1.0 if k % 20 == 0 else 0.72 if k % 10 == 0 else 0.42)
        d.line([(x, h * 3), (x, h * 3 * (1 - long))], fill=235, width=5 if k % 10 == 0 else 3)
    out = Image.new("RGBA", img.size, (*CREAM, 255))
    out.putalpha(img)
    return out.resize((w, h), Image.LANCZOS)


def fronts():
    """On the printer's front and the grinder's cheeks. What is written: the printer's name, that it is hot, and who signed each hundredth part. On
    the grinder nothing is, for it stands twice. The rest is wear."""
    ink, pen = (38, 32, 24), (26, 24, 22)
    yield "fb3", words(["FB-3"], STENCIL, 300, ink, much=0.40, spread=4)
    yield "hot", words(["HOT"], STENCIL, 200, CREAM, much=0.42, spread=3)
    yield "hundreds", words(["100   K.M.", "200   K.M.", "300   Osk", "400   K.M.", "500   J.R.", "600   J.R.", "700   Ines", "800   J.R."], HAND, 74, pen, gap=1.16, much=0.10)
    yield "level", filled_to()
    yield "soot1", soot_up(3, 1800, 400, 0.40)
    yield "soot2", soot_up(8, 1720, 320, 0.43)
    yield "soot3", soot_up(12, 1200, 380, 0.36, 0.7)
    left = burnt_corner(5)
    yield "burnt1", left
    yield "burnt2", ImageOps.mirror(burnt_corner(9))
    yield "slid", slid_out(4)
    yield "flake1", flaked(2)
    yield "flake2", ImageOps.mirror(flaked(6))
    for k in range(1, 6):
        yield f"haul{k}", hauled(k * 7, many=(80, 50, 100, 62, 38)[k - 1])
    for k in range(1, 4):
        yield f"spat{k}", spattered(k + 40)
    for k in range(1, 4):
        yield f"mud{k}", thrown_up(k + 20, 1240, 150)
    for k in range(1, 4):
        yield f"toe{k}", kicked_at(k + 9)
    for k in range(1, 5):
        yield f"ran{k}", runs(k + 30)
    yield "grip1", rubbed_bare(21, 260, 420)
    yield "grip2", rubbed_bare(22, 300, 200)
    yield "leant", rubbed_bare(25, 560, 150, much=0.6)
    yield "hand1", handled(81, 300, 300)
    yield "hand2", handled(82, 300, 300)


# --- what is carried ----------------------------------------------------------------------------------

TIN, INK = (152, 147, 132), (34, 34, 32)  # nothing that is held in a lamp's beam may be paler than this


def tall(mm, dots=8):
    """The size a letter of the Barlow has to be asked for in, to stand so many millimetres high at `dots` to the millimetre."""
    return round(mm * dots / 0.70)


def printed(rows, dots=8, ground=None, ink=INK, wide=0, high=0, much=0.10, edge=0):
    """Lines of (words, millimetres high), each under the last: on a plate of its own if `ground` is given, or straight on the thing."""
    fonts = [font(BOLD, tall(mm, dots)) for _, mm in rows]
    boxes = [f.getbbox(x, anchor="ls") for f, (x, _) in zip(fonts, rows)]
    pad = round((4 if ground else 1.5) * dots)
    w, h = max(wide * dots, max(b[2] for b in boxes) + pad * 2), max(high * dots, round(sum(mm * 1.62 for _, mm in rows) * dots - rows[-1][1] * 0.62 * dots) + pad * 2)
    img = Image.new("RGBA", (int(w), int(h)), (*(ground or ink), 255 if ground else 0))
    d, y = ImageDraw.Draw(img), pad
    for f, (x, mm) in zip(fonts, rows):
        y += round(mm * dots)
        d.text((pad, y), x, font=f, fill=(*ink, 255), anchor="ls")
        y += round(mm * 0.62 * dots)
    if ground:
        a = Image.new("L", img.size, 0)
        ImageDraw.Draw(a).rounded_rectangle((0, 0, w - 1, h - 1), round(2 * dots), fill=255)
        img.putalpha(a)
        if edge:
            d.rounded_rectangle((edge, edge, w - 1 - edge, h - 1 - edge), dots, outline=(*ink, 255), width=3)
    return worn(img, much, 90)


def punched(n, row=10, step=76, seed=6):
    """A mark with a centre punch for every time it was filled: rows of ten by eye, never quite level, some hit twice."""
    q = random.Random(seed)
    w, h = step * (row + 1), step * (math.ceil(n / row) + 1)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    dark, light = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
    for k in range(n):
        cx, cy = step * (1 + k % row) + q.gauss(0, 5), step * (1 + k // row) + q.gauss(0, 5) + (k % row) * q.uniform(-0.6, 0.6)
        for _ in range(2 if q.random() < 0.12 else 1):
            r = q.uniform(11, 15)
            d = np.hypot(x - cx, y - cy)
            dark = np.maximum(dark, np.clip((r - d) / 4, 0, 1) * np.clip(1.05 - ((x - cx) + (y - cy)) / r * 0.35, 0.35, 1))
            rim = np.exp(-((d - r - 1.5) / 3.0) ** 2) * np.clip(((x - cx) + (y - cy)) / r * 0.7 + 0.25, 0, 1)
            light = np.maximum(light, rim)
            cx, cy = cx + q.gauss(0, 14), cy + q.gauss(0, 14)
    on = np.maximum(dark, light * 0.75)
    tone = np.where(light * 0.75 > dark, 150, 14)
    return Image.fromarray(np.dstack([tone, tone, tone, np.clip(on, 0, 0.95) * 255]).astype(np.uint8))


def rubbed_bare(seed, w=500, h=260, tone=(112, 110, 104), under=(62, 50, 40), much=1.0):
    """Paint gone where one hand always closed or one strap always lay: metal in the middle, its edge in ragged bites, the grease of hands round it."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    n, fine = noise(w, h, min(w, h) * 0.30), noise(w, h, 8, 3)
    d = np.hypot((x - w / 2) / (w * 0.40), (y - h / 2) / (h * 0.38)) + (n - 0.5) * 1.1 + (fine - 0.5) * 0.45
    bare, greased = np.clip((0.66 - d) * 8, 0, 1), np.clip((1.12 - d) * 1.6, 0, 1) * 0.42
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = np.array(tone) * bare[..., None] + np.array(under) * (1 - bare)[..., None]
    img[..., 3] = np.clip(np.maximum(bare * (0.62 + 0.36 * noise(w, h, 18, 3)), greased) * much, 0, 0.95) * 255
    img[..., 3] *= np.clip(np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 18, 0, 1)
    out, q = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)), random.Random(seed)
    pen = ImageDraw.Draw(out)
    for _ in range(26):
        a, b, long, turn = q.gauss(w / 2, w * 0.14), q.gauss(h / 2, h * 0.13), q.uniform(10, w * 0.16), q.gauss(0.2, 0.7)
        pen.line([(a, b), (a + long * math.cos(turn), b + long * math.sin(turn))], fill=(140, 138, 132, q.randint(70, 180)) if q.random() < 0.6 else (30, 28, 26, 150), width=1)
    return out


def chipped(seed, w=220, h=150):
    """A piece the size of a thumbnail out of a glaze: a shell-shaped hollow, rough and paler than what is round it, dark along one lip."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    n, fine = noise(w, h, 46), noise(w, h, 7, 3)
    d = np.hypot((x - w / 2) / (w * 0.38), (y - h / 2) / (h * 0.36)) + (n - 0.5) * 1.0
    on = np.clip((0.86 - d) * 14, 0, 1)
    waves = 0.5 + 0.5 * np.sin(np.hypot(x - w * 0.2, y + 10) / 5.5)
    tone = 62 + waves * 14 + (fine - 0.5) * 50 - np.clip((x - w * 0.46) / w, 0, 1) * 60
    rim = np.exp(-((d - 0.84) / 0.05) ** 2)
    tone = tone * (1 - rim * 0.6)
    return Image.fromarray(np.dstack([tone * 1.02, tone, tone * 0.92, on * 235]).clip(0, 255).astype(np.uint8))


def smeared(seed, w=570, h=345, lean=0.10, n=13):
    """Where boots, skids and other things' corners went along it: black rubbed on, all but one way, each smear made of the grain of what made it, and a
    few thin scores through to what is under the paint."""
    q, on, lit = random.Random(seed), np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    grain = noise(w * 2, h, 5, 3)
    for k in range(n):
        cx, cy, a = q.gauss(w / 2, w * 0.13), q.gauss(h / 2, h * 0.17), q.gauss(0.06, lean)
        long, wide, bend = q.uniform(0.10, 0.30) * w, q.uniform(4, 17), q.gauss(0, 0.0006)
        u = (x - cx) * math.cos(a) + (y - cy) * math.sin(a)
        v = (y - cy) * math.cos(a) - (x - cx) * math.sin(a) + bend * u * u
        taper = np.clip(1 - np.abs(u / long) ** 2.5, 0, 1)
        rows = np.interp(v.ravel(), np.arange(-60, 61), np.random.default_rng(seed * 50 + k).uniform(0.15, 1.0, 121)).reshape(v.shape)  # its own threads
        one = taper * np.clip(1.3 - np.abs(v / wide) ** 3, 0, 1) * rows * q.uniform(0.35, 0.85)
        on = 1 - (1 - on) * (1 - one * np.clip(grain[:, k * 9:k * 9 + w] * 2.2 - 0.45, 0, 1))
        if k % 3 == 0:
            lit = np.maximum(lit, np.clip(1.4 - np.abs(v + wide * 0.6), 0, 1) * np.clip(1 - np.abs(u / long * 1.4) ** 3, 0, 1) * 0.7)
    edge = np.clip(np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 24, 0, 1)
    tone = np.where(lit > on * 0.6, 132, 24)
    return Image.fromarray(np.dstack([tone, tone, tone * 0.97, np.clip(np.maximum(on, lit) * edge, 0, 0.86) * 255]).astype(np.uint8))


def worn_pad(seed, w=960, h=380, dots=10, pitch=12):
    """Ribbed rubber where the heels of two hands turned on it: the ribs' tops worn to the canvas in them, and in the worst of it to the tube. Ribs stand
    `pitch` mm apart, one of them in the middle; what lies between them is hardly touched."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    n, fine = noise(w, h, 90), noise(w, h, 7, 3)
    d = np.hypot((x - w * 0.52) / (w * 0.46), (y - h / 2) / (h * 0.46)) + (n - 0.5) * 0.75
    rib = np.abs((x - w / 2 + pitch * dots / 2) % (pitch * dots) - pitch * dots / 2) / dots  # mm from the nearest rib's middle
    top = np.clip((4.4 - rib + (fine - 0.5) * 1.6) / 1.2, 0, 1)
    gone = np.clip((0.88 - d) * 2.6, 0, 1)
    on = np.clip(gone * 1.6 * top + np.clip(gone - 0.70, 0, 1) * 1.6 + (fine - 0.55) * 0.5 * (gone > 0), 0, 1) * np.clip(gone * 4, 0, 1)
    steel = np.clip((0.26 - d + (fine - 0.5) * 0.16) * 12, 0, 1) * top
    weave = 0.86 + 0.14 * np.sin(x * 0.9) * np.sin(y * 0.9)
    img = np.array((92, 80, 58))[None, None] * (weave * (0.72 + 0.4 * fine))[..., None] * (1 - steel[..., None]) + np.array((112, 110, 106))[None, None] * steel[..., None]
    edge = np.clip(np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 20, 0, 1)
    return Image.fromarray(np.dstack([img, np.clip(np.maximum(on, steel) * edge, 0, 0.94) * 255]).clip(0, 255).astype(np.uint8))


def rimed(seed, w=700, h=180):
    """Rime on a cold neck: thick at the upper edge, thinning down into single feathers."""
    y = np.linspace(0, 1, h)[:, None]
    n, fine = noise(w, h, 60), noise(w, h, 5, 2)
    on = np.clip((1.05 - y * 1.25 + (n - 0.5) * 0.9 + (fine - 0.5) * 0.9 - 0.25) * 2.2, 0, 1)
    tone = 132 + fine * 34
    return Image.fromarray(np.dstack([tone * 0.96, tone, tone * 1.03, on * 205]).clip(0, 255).astype(np.uint8))


def salted(seed, w=700, h=240):
    """What wet decks do to bare aluminium: white salts, thickest at the lower edge, in rings where drops dried."""
    y = np.linspace(1, 0, h)[:, None]
    n, fine = noise(w, h, 50), noise(w, h, 9, 3)
    on = np.clip((0.75 - y * 1.1 + (n - 0.5) * 1.5) * 1.6, 0, 1) * (0.35 + 0.65 * (fine > 0.5))
    x = np.linspace(0, 1, w)[None]
    on *= np.clip(np.minimum(x, 1 - x) * 9 - n * 0.6, 0, 1)
    tone = 146 + (fine - 0.5) * 30
    img = Image.fromarray(np.dstack([tone, tone, tone * 0.96, on * 150]).clip(0, 255).astype(np.uint8))
    return img.filter(ImageFilter.GaussianBlur(0.8))


def card_name(name, seed):
    """A name on a card slipped into a holder, the ink all but gone and one corner of the card with it."""
    img = printed([(name, 8)], ground=(150, 138, 108), ink=(60, 58, 66), wide=70, high=22, much=0.22)
    q, a = random.Random(seed), np.asarray(img).astype(np.float32).copy()
    h, w = a.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    corner = (w if q.random() < 0.5 else 0, h)
    a[..., 3] *= np.clip((np.hypot(x - corner[0], y - corner[1]) - w * q.uniform(0.18, 0.30) + (noise(w, h, 30) - 0.5) * 60) / 3, 0, 1)
    return Image.fromarray(a.astype(np.uint8))


def carried():
    yield "can_plate", printed([("HYDRIDE 12", 9), ("Tare 11.7 kg", 6), ("Gas 0.27 kg", 6), ("18 MJ out", 6)], ground=TIN, wide=106, high=56, edge=8)
    yield "can_stamp", cut_in(["TF 2288", "04417", "Tested 2289 2290 2291"], tall(6, 10), 7, (120, 118, 110), 0.95)
    yield "can_filled", punched(31)
    yield "can_12", words(["12"], STENCIL, tall(60, 4), TIN, much=-0.35, spread=2)
    yield "relay_name", printed([("PHASE RELAY 3300 V", 12)], ink=TIN, much=-0.35)
    yield "relay_line", printed([("LINE", 8)], ink=TIN, much=-0.35)
    yield "relay_load", printed([("LOAD", 8)], ink=TIN, much=-0.35)
    yield "relay_pen", words(["in 6 mar  J.R."], PEN, 190, (22, 24, 30), much=0.12)
    yield "plug_rate", printed([("63 A", 5), ("900 V", 5)], dots=10, ink=(118, 116, 108), much=-0.35)
    yield "fuse_rate", printed([("900 V  63 A", 6), ("Sand filled", 6), ("Do not refill", 6)], ink=(14, 14, 13), much=-0.35)
    for k in "1234":
        yield f"grip_{k}", printed([(k, 6)], dots=10, ink=(20, 20, 20), much=0.0)
    yield "flask_name", printed([("NITROGEN SLUSH  63 K", 10), ("Loose plug. Never seal.", 5)], ink=INK, much=-0.2)
    yield "gyre_name", printed([("Never open while turning", 8)], ink=TIN, much=-0.3)
    yield "crate_name", words(["S-4"], STENCIL, tall(60, 4), TIN, much=0.05, spread=2)
    yield "crate_load", words(["Tare 38", "Max 160 kg"], STENCIL, tall(30, 4), TIN, much=0.0, spread=2, gap=1.05)
    yield "bin_name", words(["OFFCUTS"], STENCIL, tall(100, 3), TIN, much=0.4, spread=3)
    for k, name in enumerate(("Marsh", "Anders", "Pell")):
        yield f"card_{name}", card_name(name, k + 3)
    yield "drum_name", words(["RESIN 200 L"], STENCIL, tall(45, 4), INK, much=0.2, spread=2)
    yield "case_name", words(["MED 2"], STENCIL, tall(60, 4), INK, much=0.2, spread=2)
    yield "motor_plate", printed([("11 kW   900 V", 6), ("1480 rpm   IP 55", 4), ("Tay Forge  2286", 4)], ground=TIN, wide=90, high=36, edge=6)
    yield "box_name", words(["WEIGH 3"], STENCIL, tall(40, 4), TIN, much=0.15, spread=2)
    for k in range(3):
        yield f"bare{k}", rubbed_bare(40 + k)
    yield "bare_dark", rubbed_bare(47, tone=(80, 78, 74), under=(20, 19, 18))
    yield "bare_long", rubbed_bare(52, 900, 170)
    yield "chip", chipped(8)
    yield "worn_pad", worn_pad(7)
    yield "gyre_side", printed([("180 kJ", 14), ("16 000 rpm", 14)], dots=6, ink=TIN, much=-0.1)
    yield "fan_plate", printed([("Axial 690", 6), ("1.1 kW  900 V", 4), ("Tay Forge  2286", 4)], dots=6, ground=TIN, wide=64, high=30, edge=5)
    yield "seized", words(["seized 4 may"], PEN, 120, (150, 148, 138), much=0.1)
    yield "rime", rimed(5)
    yield "bloom", salted(6)
    yield "scrapes", slid_over(9, 700, 170)
    yield "scuffs", smeared(5)
    yield "scuffs2", smeared(11, 420, 330, 0.16, 9)
    yield "grease", handled(12, 260, 260)
    yield "wept", wept(31, 200, 360)


def pitted(seed, n=46, size=640):
    """What grit did to a tank in a hundred years: small holes with a bright lip and a dark ring of blown paint, most of them hardly there."""
    q, big = random.Random(seed), 2
    img = Image.new("RGBA", (size * big, size * big), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for _ in range(n):
        x, y = q.gauss(0.5, 0.21) * size * big, q.gauss(0.5, 0.21) * size * big
        r = (1.2 + 6.5 * q.random() ** 5) * big
        if not (r * 4 < x < size * big - r * 4 and r * 4 < y < size * big - r * 4):
            continue
        for k in range(9):  # paint came off round it in petals
            a = k * math.tau / 9 + q.uniform(-0.3, 0.3)
            u, w = x + r * 1.5 * math.cos(a), y + r * 1.5 * math.sin(a)
            e = r * q.uniform(0.4, 1.0)
            d.ellipse((u - e, w - e, u + e, w + e), fill=(96, 97, 96, 215))
        d.ellipse((x - r * 1.15, y - r * 1.15, x + r * 1.15, y + r * 1.15), fill=(196, 197, 194, 255))
        d.ellipse((x - r * 0.80, y - r * 0.80, x + r * 0.70, y + r * 0.70), fill=(10, 10, 11, 255))
    return img.resize((size, size), Image.LANCZOS)


def blown(seed=5, size=1150):
    """Where a tank blew: what came out went off along the skin every way at once and took the paint with it, in rays, down to a paler coat and here and
    there to the plate; at the middle the hole, no wider than a hand, with a plug somebody drove into it afterwards."""
    q, c = np.random.default_rng(seed), size / 2
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    dx, dy = (x - c) / c, (y - c) / c
    r, a = np.hypot(dx, dy), np.arctan2(dy, dx)
    ray = np.zeros_like(r)
    for k in range(150):
        t, w, far = q.uniform(-np.pi, np.pi), q.uniform(0.008, 0.055), 0.30 + 0.66 * q.random() ** 1.5
        far *= 0.72 + 0.28 * np.cos(t - 0.6)
        off = np.abs((a - t + np.pi) % (2 * np.pi) - np.pi)
        ray = np.maximum(ray, np.clip(1.4 - off / w, 0, 1) * np.clip((far - r) / 0.22, 0, 1) * q.uniform(0.35, 1.0))
    n = noise(size, size, 60) * 0.6 + noise(size, size, 9, 2) * 0.4
    pale = np.clip(ray * 1.1 + np.clip((0.26 - r) / 0.10, 0, 1) + (n - 0.5) * 0.9 * (r < 0.8), 0, 1) * np.clip((0.97 - r) / 0.2, 0, 1)
    bare = np.clip((np.clip((0.20 - r) / 0.12, 0, 1) + ray * 0.35 + (n - 0.62) * 2.2) * 3 - 1.1, 0, 1) * (r < 0.62)
    col = np.array([146, 147, 143], np.float32) * (1 - bare[..., None]) + np.array([104, 107, 109], np.float32) * bare[..., None]
    col *= (0.86 + 0.28 * n)[..., None]
    hole = np.clip((0.036 + 0.006 * np.sin(a * 5) - r) * 120, 0, 1)[..., None]
    col = col * (1 - hole) + np.array([14, 14, 15], np.float32) * hole
    alpha = np.clip(np.maximum(pale * 0.80, bare), 0, 1) * 255
    alpha = np.maximum(alpha, hole[..., 0] * 255)
    return Image.fromarray(np.dstack([np.clip(col, 0, 255), alpha]).astype(np.uint8))


def scaled_strip(w=150, h=900):
    """What stands beside a gauge: ten strokes and their halves, FULL at the top and at the foot the mark below which nobody went."""
    img = Image.new("RGBA", (w, h), (*WHITE, 255))
    d, f = ImageDraw.Draw(img), font(BOLD, 52)
    for k in range(21):
        y = 40 + k * (h - 80) / 20
        d.line([(0, y), (62 if k % 2 == 0 else 34, y)], fill=(*BLACK, 255), width=6)
        if k % 4 == 0:
            d.text((74, y - 32), str(10 - k // 2), font=f, fill=(*BLACK, 255))
    d.rectangle((0, h - 78, 22, h - 6), fill=(*RED, 255))
    return worn(img, 0.30, 120)


def chafed(seed, w=620, h=460):
    """Where cloth was leaned on, crawled over and knelt against by whoever worked out there: grey, along its creases more than between them, no edge to it."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    q = np.random.default_rng(seed)
    d = np.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2)) + (noise(w, h, 150, 4) - 0.5) * 0.9
    soft = np.clip((0.86 - d) * 1.5, 0, 1) ** 1.4
    lines = Image.new("L", (w, h), 0)
    pen = ImageDraw.Draw(lines)
    for _ in range(70):
        a, b, t, long = q.uniform(0, w), q.uniform(0, h), q.normal(0.5, 0.5), q.uniform(30, 190)
        pen.line([(a, b), (a + long * np.cos(t), b + long * np.sin(t))], fill=int(q.uniform(60, 190)), width=int(q.integers(1, 4)))
    lines = np.asarray(lines.filter(ImageFilter.GaussianBlur(1.6)), np.float32) / 255
    img = np.dstack([np.full((h, w), v, np.float32) for v in (58, 55, 50)] + [np.clip(soft * (0.10 + 0.34 * noise(w, h, 40) + 0.40 * lines), 0, 0.6) * 255 * np.clip(np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 20, 0, 1)])
    return Image.fromarray(img.astype(np.uint8))


def kettle_out():
    """The Kettle, from outside: what somebody in thick gloves and a lamp had to be told, and what grit, sun and a burst tank wrote there since."""
    dark, paper = (44, 48, 52), (150, 146, 130)  # a hundred years of sun on the paper too
    for k in range(1, 5):
        yield f"n{k}", words([str(k)], STENCIL, 420, dark, much=0.40, spread=3)
    for k in (1, 2, 3):
        yield f"pits{k}", pitted(k * 7)
    for k in (5, 6):
        yield f"n{k}", words([str(k)], STENCIL, 420, dark, much=0.44, spread=3)
    yield "scar", blown()
    yield "name", words(["KETTLE"], STENCIL, 330, (52, 56, 60), much=0.62, spread=3)
    yield "kettle", words(["KETTLE"], STENCIL, 190, dark, much=0.36, spread=2)
    yield "line", words(["LINE ON BEFORE YOU LET GO"], STENCIL, 74, dark, much=0.38, spread=2)
    yield "asleep", words(["BEDS BEHIND HERE", "NO HAMMERS"], STENCIL, 100, dark, much=0.44, spread=2)
    yield "lock1", plate(["Lines, 4", "Lamps, 2", "Put it back wound"], paper, BLACK, 52, "LOCKER 1", much=0.26)
    yield "lock2", plate(["Patches, cord, needles", "For the wrapping only"], paper, BLACK, 52, "LOCKER 2", much=0.34)
    for k in (1, 2):
        yield f"palm{k}", chafed(300 + k)
    yield "rubbed", chafed(311, 760, 380)
    yield "hatch_h1", plate(["Dish cable", "Pull 11, 12"], paper, BLACK, 52, "HEAD 1", much=0.24)
    yield "hatch_h2", plate(["Mess drain"], paper, BLACK, 52, "HEAD 2", much=0.3)
    yield "hatch_w", plate(["Plant, cold side", "Two hands. It kicks."], paper, BLACK, 52, "WAIST 4", much=0.3)
    yield "hatch_b", plate(["Leaf gear", "By hand first, then"], paper, BLACK, 52, "HOLD", much=0.3)
    yield "scale", scaled_strip()
    yield "fill", plate(["WATER ONLY", "Shut by hand. Cap on."], paper, BLACK, 44, much=0.30)
    yield "hatch3", plate(["Heater 2", "Splice B"], paper, BLACK, 52, "LONG WAY 3", much=0.24)
    yield "hatch8", plate(["Heater 5", "Drain, tanks 3 and 4"], paper, BLACK, 52, "LONG WAY 8", much=0.36)
def split_open(seed, w=760, h=300):
    """A crack in thick plate, found with dye: the red drawn back out of it, a hole drilled at each end to stop it, and chalk round about."""
    q = random.Random(seed)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pts, y = [], h * 0.5
    for k in range(30):
        y += q.uniform(-7, 7) + (h * 0.5 - y) * 0.06
        pts.append((w * 0.12 + w * 0.76 * k / 29, y))
    stain = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(stain).line(pts, fill=(96, 40, 34, 150), width=17)
    img.alpha_composite(stain.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(img)
    d.line(pts, fill=(12, 11, 10, 255), width=4)
    for x, y in (pts[0], pts[-1]):
        d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(120, 118, 112, 255))
        d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=(10, 10, 9, 255))
    chalk = Image.new("L", (w, h), 0)
    c = ImageDraw.Draw(chalk)
    c.ellipse((w * 0.02, h * 0.10, w * 0.98, h * 0.92), outline=190, width=6)
    grain = 0.35 + 0.8 * noise(w, h, 5, 2)
    ring = Image.new("RGBA", (w, h), (208, 206, 196, 255))
    ring.putalpha(Image.fromarray(np.clip(np.asarray(chalk.filter(ImageFilter.GaussianBlur(1.0)), np.float32) * grain, 0, 255).astype(np.uint8)))
    img.alpha_composite(ring)
    return img


def oiled(seed, w=300, h=900, many=4):
    """What ran down from a bearing for a hundred years, out of a joint: each run by itself, wide where it starts, thinner and
    thinner and at last nothing, with the pale brown rim oil leaves in paint."""
    q = np.random.default_rng(seed)
    much, pale, y, x = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32), *np.mgrid[0:h, 0:w].astype(np.float32)
    for k in range(many):
        at, wide, long = (0.14 + 0.72 * (k + q.uniform(0.1, 0.9)) / many) * w, q.uniform(4, 13), q.uniform(0.30, 1.0) * h * 0.97
        top = 2.0
        way = at + 5 * np.sin(y / q.uniform(90, 200) + q.uniform(0, 6)) + 2 * np.sin(y / q.uniform(22, 45))
        t = np.clip((y - top) / max(long - top, 1), 0, 1)
        half = wide * (1.25 - 1.0 * t ** 0.7) + 1.6
        on = (y > top) * np.clip((y - top) / 7, 0, 1)
        fade = on * np.clip((1 - t) * 2.2, 0, 1) ** 0.8 * q.uniform(0.55, 0.95)
        much = np.maximum(much, np.exp(-np.abs((x - way) / half) ** 3) * fade)
        pale = np.maximum(pale, np.exp(-np.abs((x - way) / (half * 3.4 + 9)) ** 2) * fade * 0.42)
    broken = np.clip(0.55 + 0.75 * noise(w, h, 22, 3), 0, 1)
    much, pale = much * broken, pale * (0.4 + 0.9 * noise(w, h, 60, 3))
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = np.array((62, 48, 31)) + (np.array((19, 15, 11)) - np.array((62, 48, 31))) * np.clip(much * 1.5 - 0.1, 0, 1)[..., None]
    img[..., 3] = np.clip(np.maximum(much, pale), 0, 1) * np.clip(np.minimum(x, w - 1 - x) / 20, 0, 1) * 235
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def bumped_by(seed, w=900, h=300):
    """The height a hauler's bed is: long level scores, bright, one over another, and the paint off in flakes along the worst of them."""
    q = np.random.default_rng(seed)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    flakes = np.asarray(gone(seed, w, h, bare=0.24, grease=0.15, along=0.0, many=60, tone=(112, 110, 104), ragged=1.25)).copy()
    img.alpha_composite(Image.fromarray(flakes))
    for k in range(4):
        part = int(w * q.uniform(0.35, 0.95))
        img.alpha_composite(dragged(seed * 10 + k, part), (int(q.uniform(0, w - part)), int(np.clip(q.normal(h * 0.44, h * 0.16), 0, h - 52))))
    return img


def crusted(seed, w=1100, h=200):
    """Grey dust stuck to where it was once wet: thick along the bottom edge, thin fingers above."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    up = 1 - y / h
    reach = 0.20 + 0.85 * noise(w, 2, 120, 5)[0] ** 1.4
    a = np.clip((reach[None] - up) * 2.6, 0, 1) * (0.45 + 0.8 * noise(w, h, 40, 5)) * np.clip(np.minimum(x, w - 1 - x) / 60, 0, 1)
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = np.array((70, 66, 59)) * (0.80 + 0.4 * noise(w, h, 60, 5))[..., None]
    img[..., 3] = np.clip(a, 0, 0.9) * 255
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def seats():
    """On what the mills stand in: what the oiler had to know, what he counted, and what a hundred years of oil and dust left there."""
    for k in range(1, 5):
        yield f"oiled{k}", oiled(60 + k, 300, 860, (2, 4, 3, 5)[k - 1])
    for k in range(1, 3):
        yield f"crust{k}", crusted(70 + k)
    for k in range(1, 4):
        yield f"bump{k}", bumped_by(80 + k)
    yield "split", split_open(5)
    yield "burnt", scorched()
    yield "splitby", words(["crack 9 aug", "holed both ends", "rib on 11 aug   J.R."], HAND, 66, (196, 194, 184), much=0.12)
    yield "jack", words(["JACK HERE", "100 t"], STENCIL, 120, CREAM, much=0.4, spread=3)
    for k in range(1, 5):
        yield f"pad{k}", plate(["Oil on before it turns", "Stop at 65 C"], (150, 152, 150), BLACK, 40, f"PAD {k}", much=0.16)
    yield "bars", plate(["Bars come down hot", "Stand clear of the chute"], YELLOW, BLACK, 48, "HOT", much=0.22)
    yield "coldline", arrow("COLD LINE", (150, 152, 146), BLACK, 60)
    for k, n in ((1, 23), (2, 31), (3, 17)):
        yield f"tally{k}", fives(n, 1000 if n > 23 else 780)
    yield "notray", words(["tray gone to No 1", "empty this"], HAND, 78, (200, 198, 188), much=0.10)
    yield "stay", words(["jacks stay in", "till pad comes"], HAND, 86, (200, 198, 188), much=0.10)
    yield "newpad", words(["new 3 jun", "set 0.30"], HAND, 80, (44, 44, 42), much=0.08)
    yield "heat", words(["58  60  58", "61  63  70  stop"], HAND, 70, (196, 194, 184), much=0.10)
    for k in range(1, 3):
        yield f"hand{k}", gone(90 + k, 260, 420, bare=0.42, grease=0.6, along=1.5, many=20, tone=(120, 118, 112), ragged=0.6)


def chalk_ticks(cols, rows, w=0.88, h=1.46, dots=420, seed=3):
    """One stroke of chalk by each bolt of a plate, w by h metres of it: whoever pulled them up went along with the spanner in one hand."""
    q = random.Random(seed)
    img = Image.new("L", (round(w * dots), round(h * dots)), 0)
    d = ImageDraw.Draw(img)
    for x in cols:
        for y in rows:
            a, long = q.gauss(-0.7, 0.35), q.uniform(0.030, 0.060)
            cx, cy = (w / 2 + x + q.gauss(0.030, 0.006)) * dots, (h / 2 - y - q.gauss(0.030, 0.008)) * dots
            dx, dy = np.cos(a) * long * dots / 2, np.sin(a) * long * dots / 2
            d.line([(cx - dx, cy - dy), (cx + dx + q.uniform(-2, 2), cy + dy)], fill=q.randint(120, 230), width=q.randint(4, 7))
    a = np.asarray(img.filter(ImageFilter.GaussianBlur(0.8)), np.float32) * np.clip(noise(*img.size, 6, 2) * 2.1 - 0.35, 0, 1)
    out = Image.new("RGBA", img.size, (186, 184, 174, 255))
    out.putalpha(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    return out


def roster(w=900, h=560):
    """Who was on, and how many hours the hall had run: chalk on slate, wiped with a sleeve and written over, and not since."""
    q = random.Random(17)
    img = Image.new("L", (w, h), 0)
    d, big, small = ImageDraw.Draw(img), font(HAND, 40), font(PEN, 62)
    d.text((30, 14), "HALL 4", font=big, fill=235)
    d.text((330, 14), "ON", font=big, fill=200)
    d.text((520, 14), "HOURS", font=big, fill=200)
    d.text((720, 14), "OFF", font=big, fill=200)
    d.line([(24, 74), (w - 24, 70)], fill=190, width=4)
    for x in (300, 495, 695):
        d.line([(x, 20), (x + q.uniform(-4, 4), h - 40)], fill=120, width=3)
    for k, (who, on, hours, off) in enumerate((("J. Ruiz", "6", "412", "18"), ("Quist", "6", "390", "18"), ("Adaeze", "18", "388", "6"), ("B. Moll", "18", "401", ""), ("Petrov", "18", "97", ""), ("relief", "", "", ""))):
        y = 84 + k * 68
        for x, t in ((34, who), (345, on), (535, hours), (735, off)):
            d.text((x + q.uniform(-5, 5), y + q.uniform(-5, 5)), t, font=small, fill=q.randint(170, 240))
    d.line([(30, 84 + 4 * 68 + 40), (270, 84 + 4 * 68 + 30)], fill=220, width=5)
    a = np.asarray(img.filter(ImageFilter.GaussianBlur(0.8)), np.float32) * np.clip(noise(w, h, 6, 2) * 2.0 - 0.25, 0, 1)
    wiped = np.clip(noise(w, h, 150, 3) - 0.42, 0, 1) * 90 * np.clip(noise(w, 1, 9, 2)[0] * 1.4, 0, 1)[None]
    out = Image.new("RGBA", (w, h), (186, 184, 174, 255))
    out.putalpha(Image.fromarray(np.clip(np.maximum(a, wiped), 0, 255).astype(np.uint8)))
    return out


def overhead():
    """Over Mill Hall 4 and at its far end: what a thing holds and when that was tried, what was chalked up by whoever was sent up there, and where
    haulers went by."""
    chalk = (188, 186, 176)
    yield "ticks", chalk_ticks((-0.33, -0.12, 0.12, 0.33), [-0.60 + 0.2 * k for k in range(7)])
    yield "rail8t", words(["8 T"], STENCIL, 330, CREAM, much=0.30, spread=4)
    yield "tried", words(["tried 10 t", "14 jun  J.R."], HAND, 86, chalk, much=0.14)
    yield "renewed", words(["renewed 2 sep", "held 3 hours   J.R."], HAND, 92, chalk, much=0.14)
    yield "lifts20", worn(words(["20 TONNES"], BOLD, 300, (178, 170, 148), much=0.05, spread=3), 0.42)
    yield "crane4", worn(words(["CRANE 4"], BOLD, 300, (178, 170, 148), much=0.05, spread=3), 0.42)
    yield "hours", roster()
    yield "doorgear", plate(["Great door 4", "Dogs off before it runs"], CREAM, BLACK, 40, "DOOR GEAR", much=0.12)
    yield "deck1", words(["DECK 1", "MILL HALL 4"], STENCIL, 190, CREAM, much=0.35, spread=4)
    yield "wicket", plate(["One at a time"], CREAM, BLACK, 48, "MIND THE SILL", much=0.2)
    yield "weldedup", words(["welded 9 nov", "go round"], HAND, 86, chalk, much=0.10)
    yield "ride", words(["DO NOT RIDE", "THE DOOR"], STENCIL, 150, CREAM, much=0.42, spread=3)
    for k in range(1, 4):
        yield f"rub{k}", bumped_by(130 + k, 900, 300 if k < 3 else 200)
    yield "halfout", words(["half out", "for mill 2", "clamp stays"], HAND, 86, chalk, much=0.12)


def struck_out(seed, w=300, h=130):
    """A number crossed through by whoever gave that sheet another."""
    q, img = random.Random(seed), Image.new("RGBA", (w, h), (0, 0, 0, 0))
    a = words([str(q.randrange(11, 99))], STENCIL, 96, (58, 54, 47), much=0.55, spread=3)
    img.alpha_composite(a, ((w - a.width) // 2, (h - a.height) // 2))
    d = ImageDraw.Draw(img)
    for k in range(2):
        d.line([(18 + q.randrange(12), h * 0.62 - k * 22 + q.randrange(-6, 6)), (w - 20 - q.randrange(14), h * 0.42 - k * 18 + q.randrange(-6, 6))], fill=(34, 32, 29, 220), width=7)
    return img


def arrow_back(text, ground=GREEN, ink=WHITE, size=54, much=0.08):
    """As arrow(), for a thing that is to the left."""
    f = font(BOLD, size)
    w, h = f.getbbox(text)[2] + size * 3, int(size * 1.5)
    img = Image.new("RGBA", (w, h), (*ground, 255))
    d = ImageDraw.Draw(img)
    d.text((size * 2.5, size * 0.02), text, font=f, fill=(*ink, 255))
    x = size * 2
    d.polygon([(x, h * 0.36), (x - size * 0.9, h * 0.36), (x - size * 0.9, h * 0.12), (x - size * 1.7, h * 0.5), (x - size * 0.9, h * 0.88), (x - size * 0.9, h * 0.64), (x, h * 0.64)], fill=(*ink, 255))
    return worn(img, much)


def soles(seed, w=620, h=440):
    """Boots in dry grit: each sole pressed down, darker for its shadow, with a rim pushed up round it."""
    q, dark, pale = np.random.default_rng(seed), Image.new("L", (w, h), 0), Image.new("L", (w, h), 0)
    for k in range(5):
        cx, cy, turn = 80 + k * 112 + q.normal(0, 8), h / 2 + (62 if k % 2 else -62) + q.normal(0, 12), q.normal(0, 7)
        one, rim = Image.new("L", (200, 200), 0), Image.new("L", (200, 200), 0)
        for img, grow, v in ((rim, 7, 190), (one, 0, 235)):
            d = ImageDraw.Draw(img)
            d.rounded_rectangle((38 - grow, 66 - grow, 122 + grow, 124 + grow), 27 + grow, fill=v), d.rounded_rectangle((116 - grow, 72 - grow, 166 + grow, 120 + grow), 18 + grow, fill=v)
        d = ImageDraw.Draw(one)
        for i in range(8):  # cleats
            d.rectangle((44 + i * 10, 68, 47 + i * 10, 122), fill=120)
        dark.paste(255, (int(cx - 100), int(cy - 100)), one.rotate(turn, Image.BICUBIC)), pale.paste(255, (int(cx - 100), int(cy - 100)), rim.rotate(turn, Image.BICUBIC))
    a, b = (np.asarray(i.filter(ImageFilter.GaussianBlur(2.2)), np.float32) / 255 for i in (dark, pale))
    ragged = np.clip((noise(w, h, 26, 4) - 0.30) * 4, 0, 1)
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = np.where(a[..., None] > 0.35, np.array([62, 57, 49]), np.array([150, 142, 126]))
    img[..., 3] = np.maximum(a * 0.85, np.clip(b - a, 0, 1) * 0.22) * ragged * 255
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def keep_back(seed, w=1240, h=40):
    """Four metres of a painted line on a floor that is walked over."""
    img = Image.new("RGBA", (w, h), (*YELLOW, 255))
    a = np.asarray(img).astype(np.float32)
    n = noise(w, h, 70, 5) * 0.6 + noise(w, h, 9, 2) * 0.4 + np.linspace(0, 1, h)[:, None] * 0.0
    gone = np.clip((np.roll(noise(w, h, 260, 2), seed * 97, 1) - 0.45) * 2.4, 0, 0.5)
    a[..., 3] *= np.clip((n - 0.36 - gone) * 7, 0, 1) * 0.86
    a[..., :3] *= (0.55 + 0.35 * noise(w, h, 60))[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def casting():
    """What is written on the walls, the slips and the floor of the Pour: numbers, days, what to keep back from, and who hung what."""
    ink, chalk = (48, 45, 40), (188, 186, 176)
    for k in range(1, 97):
        yield f"n{k}", words([str(k)], STENCIL, 96, ink, much=0.28 + 0.03 * (k % 9), spread=3)
    for k in (1, 2):
        yield f"struck{k}", struck_out(k + 5)
    for k, n in ((1, 9), (2, 5), (3, 7)):
        a = np.asarray(tally(n)).copy()
        a[..., :3] = chalk
        yield f"tally{k}", Image.fromarray(a).crop((0, 0, 60 + n * 66, 220))
    yield "cooling", words(["2268 HOT till 14:00", "2269 leave it"], HAND, 74, chalk, much=-0.4)
    yield "off", words(["pipe behind here", "back Thurs. or ask Ro"], HAND, 74, chalk, much=-0.4)
    yield "frame", words(["LT 14-3 P"], STENCIL, 90, CREAM, much=0.45, spread=3)
    yield "winchman", plate(["Look down the shaft before you wind", "Two rings: stop. One: up. Three: down"], CREAM, BLACK, 40, "HOIST", much=0.07)
    yield "spares", words(["beaten + clean", "4 new ones, then no more"], HAND, 74, chalk, much=-0.4)
    yield "wayout", arrow_back("LADDER TO THE WALK", GREEN, WHITE, 52)
    yield "dross", plate(["Knock spoons off HERE", "Not on the floor"], CREAM, BLACK, 42, None, much=0.08)
    yield "rank", plate(["100 heats, then in the pot", "Chalk it when you put it back"], CREAM, BLACK, 42, "TROUGHS", much=0.06)
    yield "trench", words(["TRENCH  LEADS UNDER"], STENCIL, 84, BLACK, much=0.4, spread=3)
    yield "openpit", words(["OPEN PIT"], STENCIL, 150, BLACK, much=0.45, spread=4)
    yield "standoff", words(["KEEP BACK", "WHILE IT RUNS"], STENCIL, 120, YELLOW, gap=1.05, much=0.55, spread=4)
    yield "walkload", plate(["3 persons and 2 slips. No more"], CREAM, BLACK, 44, None, much=0.07)
    yield "cross", words(["X"], HAND, 260, chalk, much=-0.4)
    yield "runout", words(["run-out 3 may", "Ade's boot"], HAND, 84, chalk, much=-0.4)
    for k, t in enumerate(("IIII IIII II  62", "88 last", "new apr", "41")):
        yield f"cast{k + 1}", words([t], HAND, 80, chalk, much=-0.4)
    for k in (1, 2, 3):
        yield f"line{k}", keep_back(k)
    for k in (1, 2):
        yield f"feet{k}", scuffed().resize((400, 296), Image.LANCZOS)
    for k in (1, 2):
        yield f"trod{k}", soles(k + 60)


def cases():
    """What is in a supply case, sprayed on through a stencil: one of these for each, see halls/case_names.gd. Three dots to the millimetre."""
    for name, high in (("MED 2", 58), ("GALLEY 4", 50), ("FILTERS", 50), ("LAMPS 24 V", 44), ("BUNKS 3-6", 46), ("PUMP SEALS", 42), ("LINERS", 54), ("CUTTER TIPS", 40), ("RATIONS 11", 42), ("WIRE", 58), ("GASKETS", 48), ("LAUNDRY", 50)):
        yield name.lower().replace(" ", "_"), words([name], STENCIL, tall(high, 3), INK, much=0.25, spread=2)


# --- the watch: nine days at the mill cabin's window, see docs/superpowers/specs/2027-01-01-the-watch.md -------------------------

PENCIL = (44, 45, 50)
WATCH = [  # turns, load, bearing, wheels, and what K. wrote under them
    (1, 9.4, 31, 66, 96, "Great plant is out. All 41 of us asked the ship to stop the mill. It said no. I said I would keep watch."),
    (2, 9.4, 31, 66, 85, "All well. The hauler goes by at 6, 14 and 22 and looks up. I wave."),
    (3, 9.4, 30, 66, 75, "All well. Dropped a spoon under the mill to see who would fetch it. It is still there."),
    (4, 9.4, 31, 67, 64, "All well. The garden is on half light, to save the wheels. The mill is not."),
    (5, 9.4, 31, 66, 53, "All well. Went down to look at the cold window. Four screws in the grip. Counted twice."),
    (6, 9.4, 30, 66, 43, "All well. N. will sit up with the forty. I offered. She says I have done my share."),
    (7, 9.4, 31, 67, 32, "All well. The hauler waves back now. It always turns on one plate, under the crane. I wish I had not seen that."),
    (8, 9.4, 31, 66, 21, "All well. Borrowed a breathing set off the landing. It has not been missed."),
    (9, 9.4, 31, 66, 11, "All well. Left a boot by the first mouth at 14. Nothing came for it. Have reported it lost. Going down now, in socks. Somebody say sorry to the hauler.   K."),
]


def by_hand(img, text, x, y, size, q, tint=PENCIL, name=PEN, heavy=2, wide=None, step=None, press=235):
    """Words in pencil from `x`, standing on `y`: no letter twice alike, a line that climbs a little and then is put right, and lead that catches in the
    grain of the paper. Broken where the next word would not go in `wide`. Gives back where the last line stood."""
    f, big = font(name, size * 2), 2
    lines, row = [], ""
    for w in text.split(" "):
        if wide and row and f.getlength(row + " " + w) / big > wide:
            lines.append(row)
            row = w
        else:
            row = f"{row} {w}" if row else w
    lines.append(row)
    on = Image.new("L", (img.width * big, img.height * big), 0)
    for k, line in enumerate(lines):
        pen, base, climbs = (x + q.gauss(0, 4) + (0 if k == 0 else q.uniform(-3, 5))) * big, (y + k * (step or size)) * big, q.gauss(-0.006, 0.006)
        for c in line:
            wide_ = f.getlength(c)
            if c != " ":
                pad = size
                one = Image.new("L", (int(wide_) + pad * 2, size * 4), 0)
                ImageDraw.Draw(one).text((pad, size * 3), c, font=f, fill=int(min(255, q.gauss(press, 14))), stroke_width=heavy, anchor="ls")
                one = one.rotate(q.gauss(0, 1.9), Image.BICUBIC, center=(pad + wide_ / 2, size * 3))
                spot = (int(pen) - pad, int(base + climbs * (pen - x * big) + q.gauss(0, 1.1) * big) - size * 3)
                on.paste(255, spot, one)
            pen += wide_ * (1 + q.gauss(0, 0.03))
    a = np.asarray(on.resize(img.size, Image.LANCZOS), np.float32) / 255
    grain = noise(img.width, img.height, 2.4, 2)
    a = np.clip(a * 1.25 - np.clip(grain - 0.56, 0, 1) * 1.1 * (a < 0.98), 0, 1) * (0.84 + 0.16 * noise(img.width, img.height, 120, 2))
    lead = Image.new("RGBA", img.size, (*tint, 0))
    lead.putalpha(Image.fromarray((a * 255).astype(np.uint8)))
    img.alpha_composite(lead)
    return y + (len(lines) - 1) * (step or size)


def old_paper(w, h, seed, ground=(196, 187, 160), thumbed=()):
    """A sheet gone brown from its edges in, with a grey bloom wherever a thumb turned it."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    rim = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 90
    rng_ = np.random.default_rng(seed)
    dark = 0.17 * np.exp(-rim) + 0.10 * (noise(w, h, 260) - 0.5) + 0.035 * (rng_.random((h, w)).astype(np.float32) - 0.5)
    for cx, cy, r in thumbed:
        dark += 0.16 * np.exp(-(((x - cx) / r) ** 2 + ((y - cy) / (r * 1.35)) ** 2)) * (0.6 + 0.8 * noise(w, h, 40))
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = np.array(ground, np.float32) * (1 - dark[..., None] * np.array((0.85, 1.0, 1.25), np.float32))
    img[..., 3] = 255
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def slip(text, seed, w=560, h=74):
    """What the ship prints: one line, on a strip, torn off along a bar."""
    img = old_paper(w, h, seed, (206, 202, 186))
    d = ImageDraw.Draw(img)
    d.text((w / 2, h / 2), text, font=font(BOLD, 44), fill=(34, 34, 36, 235), anchor="mm")
    q, a = random.Random(seed), img.getchannel("A")
    cut = ImageDraw.Draw(a)
    for x0, s in ((0, 1), (w, -1)):
        for k in range(0, h, 6):
            cut.polygon([(x0, k), (x0 + s * q.uniform(1, 6), k + 3), (x0, k + 6)], fill=0)
    img.putalpha(a)
    return img


def log_page(days, slips, seed, w=1012, h=1480, left=True):
    """One side of a leaf: a printed form, and what was written on it."""
    q = random.Random(seed)
    corner = (60, h - 90) if left else (w - 60, h - 90)
    img = old_paper(w, h, seed, thumbed=((*corner, 120), (corner[0], h * 0.42, 70)))
    form_ = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(form_)
    x0 = 74 if left else 96
    form = (112, 116, 112, 150)
    d.text((x0, 26), "MILL HALL 4   CABIN LOG", font=font(BOLD, 40), fill=(70, 74, 72, 220))
    d.text((w - 74, 26), str(seed % 90 + 1), font=font(BOLD, 40), fill=(70, 74, 72, 220), anchor="ra")
    y, step = 80, 80
    for k in range(17):  # feint rules
        d.line([(40, 150 + k * step), (w - 40, 150 + k * step)], fill=(128, 138, 140, 56), width=2)
    img.alpha_composite(form_)
    for day, turns, load, bearing, wheels, said in days:
        form_ = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(form_)
        d.rectangle((44, y, w - 44, y + 56), fill=(112, 118, 108, 46))
        d.line([(44, y), (w - 44, y)], fill=form, width=3)
        for name, x in (("DAY", 56), ("TURNS", 196), ("LOAD", 400), ("BEARING", 566), ("WHEELS", 790)):
            d.text((x, y + 15), name, font=font(TEXT, 31), fill=(66, 70, 68, 230))
        img.alpha_composite(form_)
        for v, x in ((day, 120), (turns, 294), (load, 480), (bearing, 688), (wheels, 904)):
            by_hand(img, str(v), x, y + 45, 74, q, heavy=2)
        y = by_hand(img, said, x0 - 20, y + 122, 97, q, heavy=3, wide=w - x0 - 40, step=step) + 44
        if day in slips:
            s = slip("CABIN LOG SEEN.  DILIGENT.", 40 + day).rotate(q.uniform(-2.6, 2.6), Image.BICUBIC, expand=True)
            shade = Image.new("RGBA", s.size, (30, 26, 20, 0))
            shade.putalpha(s.getchannel("A").filter(ImageFilter.GaussianBlur(4)).point(lambda v: v // 3))
            at_ = (int(w / 2 - s.width / 2 + q.uniform(-60, 90)), int(y - 4))
            img.alpha_composite(shade, (at_[0] + 3, at_[1] + 6))
            img.alpha_composite(s, at_)
            y += s.height + 6
        y += 12
    print("  log page", seed, "ends at", int(y), "of", h)
    a = np.asarray(img).copy().astype(np.float32)  # it goes into the dark where the leaves are sewn
    near = np.abs(np.arange(w, dtype=np.float32) - (w if left else 0)) / 90
    a[..., :3] *= (1 - 0.55 * np.exp(-near * 1.3))[None, :, None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def the_sheet(w=900, h=1230):
    """Forty-one names, in forty-one hands, and the ship's answer across the foot."""
    q = random.Random(41)
    img = old_paper(w, h, 7, (200, 192, 168))
    ImageDraw.Draw(img).text((50, 34), "REQUEST TO THE SHIP", font=font(BOLD, 46), fill=(66, 70, 68, 230))
    by_hand(img, "Please stop the mill.", 54, 180, 104, q, heavy=4)
    names = [n.capitalize() for n in FORTY] + ["N."]
    q.shuffle(names)
    for k, n in enumerate(names):
        col, row = divmod(k, 14)
        size, face = q.randint(66, 96), q.random()
        if face < 0.3:
            n, size = n.upper() if q.random() < 0.5 else n, int(size * 0.55)
        tint = q.choice((PENCIL, PENCIL, (38, 46, 88), (60, 44, 38), (30, 30, 32)))
        by_hand(img, n, 56 + col * 276 + q.uniform(-8, 16), 292 + row * 60 + q.uniform(-7, 7), size, q, tint, HAND if face < 0.3 else PEN, q.choice((1, 2, 3, 4)) if face >= 0.3 else 0)
    foot = Image.new("RGBA", (w - 60, 76), (0, 0, 0, 0))
    ImageDraw.Draw(foot).text((8, 4), "SEEN.  STANDING ORDER 1:  THE WORKS COME FIRST.", font=font(BOLD, 42), fill=(32, 32, 34, 240))
    img.alpha_composite(foot, (40, h - 90))
    return img


def the_rota(w=760, h=540):
    """Where the hauler is and when, as the ship printed it; and a pencil that had gone over it."""
    q, img = random.Random(4), old_paper(760, 540, 9, (200, 194, 174))
    d = ImageDraw.Draw(img)
    d.text((36, 22), "HAULER H-4   ROUND", font=font(BOLD, 50), fill=(50, 54, 52, 240))
    for k, (place, *at_) in enumerate((("", "6", "14", "22"), ("Landing", "00", "00", "00"), ("Mill 1", "09", "09", "09"), ("Crane, turns", "16", "16", "16"), ("First mouth", "21", "21", "21"), ("Great door", "34", "34", "34"))):
        y = 96 + k * 66
        d.line([(30, y + 56), (w - 30, y + 56)], fill=(158, 154, 136), width=2)
        d.text((40, y), place, font=font(TEXT, 44), fill=(50, 54, 52, 240))
        for j, t in enumerate(at_):
            d.text((400 + j * 116, y), t, font=font(BOLD if k == 0 else TEXT, 44), fill=(50, 54, 52, 240))
    c = Chalked(w, h, 3)
    for j in range(3):
        c.line([(392 + j * 116, 158 + q.uniform(-4, 4)), (446 + j * 116, 154 + q.uniform(-4, 4))], 1.1, 4)
        c.line([(394 + j * 116, 168 + q.uniform(-4, 4)), (440 + j * 116, 165 + q.uniform(-4, 4))], 0.8, 3.4)
    c.line([(200 + 196 * math.cos(t) * (1 + 0.02 * math.sin(3 * t)), 322 + 40 * math.sin(t)) for t in np.linspace(0.5, 7.4, 60)], 1.1, 4.4)
    a = np.asarray(c.done(0.02)).copy()
    a[..., :3], a[..., 3] = PENCIL, np.minimum(235, a[..., 3].astype(np.float32) * 1.9)
    img.alpha_composite(Image.fromarray(a))
    return img


def the_list(w=430, h=640):
    """Who has the chair. It was to have gone round."""
    q, img = random.Random(6), old_paper(430, 640, 11, (202, 196, 172))
    d = ImageDraw.Draw(img)
    d.text((30, 20), "CABIN WATCH", font=font(BOLD, 48), fill=(50, 54, 52, 240))
    d.text((34, 82), "DAY", font=font(TEXT, 34), fill=(60, 64, 62, 230)), d.text((170, 82), "WHO", font=font(TEXT, 34), fill=(60, 64, 62, 230))
    for k in range(9):
        y = 128 + k * 54
        d.line([(24, y + 48), (w - 24, y + 48)], fill=(158, 154, 136), width=2)
        d.text((44, y + 2), str(k + 1), font=font(TEXT, 42), fill=(50, 54, 52, 240))
        by_hand(img, "K.", 190 + q.uniform(-8, 8), y + 42, 66, q, heavy=3)
    return img


def the_plan(w=900, h=620):
    """The hall from above, by somebody who had looked down on it for a week. Hatched: where nothing ever comes."""
    q = random.Random(12)

    def draw(c):
        L = lambda *p, hard=0.9, thick=3.6: c.line(list(p), hard, thick)
        box = lambda x0, y0, x1, y1, **k: (L((x0, y0), (x1, y0 + 2), **k), L((x1, y0 - 2), (x1 + 1, y1), **k), L((x1 + 2, y1), (x0, y1 + 1), **k), L((x0 - 1, y1 + 3), (x0, y0 - 2), **k))
        box(40, 60, 860, 560, hard=1.1, thick=4.6)
        for k in range(3):
            x = 250 + k * 190
            box(x, 250, x + 120, 420)
            c.write(str(k + 1), x + 48, 352, "Adaeze")
        box(40, 110, 92, 200), box(40, 410, 92, 500)  # the mouths
        L((200, 60), (200, 560), hard=0.5, thick=2.6), L((218, 60), (218, 560), hard=0.5, thick=2.6)  # the crane, across
        way = [(66, 76), (120, 120), (150, 220), (208, 300), (160, 400), (110, 456), (150, 520), (420, 530), (700, 526), (838, 470), (836, 200), (700, 90), (420, 92), (120, 84)]
        pts = eased(way, 14)
        for k in range(0, len(pts) - 3, 6):
            L(*pts[k:k + 4], hard=0.9, thick=3.2)
        c.line([(208 + 30 * math.cos(t), 300 + 26 * math.sin(t)) for t in np.linspace(0, 7.0, 40)], 1.2, 4.6)
        for x0, y0, x1, y1 in ((262, 372, 364, 414), (452, 372, 554, 414), (642, 372, 744, 414), (762, 66, 852, 130)):
            for k in range(13):
                x = x0 + (x1 - x0) * k / 13
                L((x + q.uniform(-2, 2), y1 + q.uniform(-3, 3)), (x + 22, y0 + q.uniform(-3, 3)), hard=0.8, thick=2.8)
        c.write("6  14  22", 560, 510, "Adaeze")
    img = old_paper(w, h, 13, (198, 190, 166))
    img.alpha_composite(pencil(w, h, 5, draw, PENCIL, 0.02, 1.9))
    return img


def the_hauler(w=620, h=480):
    """By the one who was thirteen. It has a hand up, and so has somebody very small in a box."""
    def draw(c):
        L = lambda pts, hard=1.0, thick=5.0: c.line(pts, hard, thick)
        L(eased([(210, 250), (214, 170), (330, 160), (344, 250), (336, 330), (216, 334), (210, 250)]), 1.1, 6)
        L(eased([(238, 168), (236, 116), (310, 112), (318, 162)])), L([(250, 138), (302, 136)], 1.2, 7)
        for x in (232, 322):
            L(eased([(x, 332), (x - 10, 384), (x + 4, 436)]), 1.1, 6), L([(x - 30, 440), (x + 40, 438)], 1.1, 6)
        L(eased([(344, 200), (410, 172), (432, 92), (436, 60)]), 1.1, 6)
        for a in (-26, 0, 24):
            L([(436, 60), (436 + a, 22 + abs(a) * 0.4)], 1.0, 5)
        L(eased([(210, 200), (150, 236), (142, 310)]), 1.1, 6), L([(128, 312), (142, 346), (160, 314)], 1.0, 5)
        for k in range(2):
            L(eased([(466 + k * 24, 96 - k * 6), (482 + k * 26, 62), (470 + k * 26, 26 + k * 4)]), 0.7, 4)
        L([(470, 250), (590, 246), (592, 334), (472, 338), (470, 250)], 0.9, 4.4)  # the cabin, and who is in it
        L([(531 + 11 * math.cos(t), 282 + 12 * math.sin(t)) for t in np.linspace(0, 6.6, 24)], 0.9, 4), L([(531, 294), (530, 334)], 0.9, 4), L([(531, 306), (556, 268)], 0.9, 4), L([(531, 306), (510, 322)], 0.9, 4)
        L([(40, 446), (600, 442)], 0.7, 4)
        c.write("H4", 52, 92, "Ilse")
    img = old_paper(w, h, 15, (204, 198, 180))
    img.alpha_composite(pencil(w, h, 8, draw, (52, 60, 96), 0.03, 1.8))
    return img


def hazed(seed, w, h, wiped=None, palm=None):
    """A hundred years of dust on the inside of a pane: thick along its foot and in its corners, run down it where the damp was. `wiped`: where a sleeve went
    over it, (x, y, how wide, how high), and the last turns of that sleeve still to be seen. `palm`: a hand that was laid on it, and held there."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = x / w, y / h
    near = np.minimum(np.minimum(u, 1 - u) * w / h, np.minimum(v, 1 - v))
    runs = noise(w, 4, 9, 3)[:1] * 0.6 + noise(w, 4, 34, 2)[:1] * 0.4
    a = 0.10 + 0.34 * np.exp(-near / 0.075) + 0.20 * np.clip((v - 0.62) / 0.38, 0, 1) ** 1.6 + 0.16 * (noise(w, h, 120) - 0.5) + 0.10 * np.clip(runs - 0.52, 0, 1) * 4 * np.clip(v * 1.4, 0, 1)
    a *= 0.72 + 0.56 * noise(w, h, 5, 2)
    if wiped:
        cx, cy, rx, ry = wiped
        d = np.hypot((u - cx) / rx, (v - cy) / ry) + (noise(w, h, 70) - 0.5) * 0.22
        ang = np.arctan2((v - cy) / ry, (u - cx) / rx)
        swirl = (0.5 + 0.5 * np.sin(np.hypot(d, 0.5 * np.sin(ang - 0.6)) * 74 + 7 * noise(w, h, 150))) * np.clip((noise(w, h, 90) - 0.50) * 7, 0, 1) * np.clip(d * 2 - 0.5, 0, 1)
        clear = np.clip((1.0 - d) / 0.16, 0, 1)
        a = a * (1 - 0.86 * clear) + clear * 0.085 * swirl ** 3 + 0.16 * np.exp(-((d - 1.03) / 0.035) ** 2) * (0.4 + 0.6 * noise(w, h, 24))
    if palm:
        px, py, s, tilt = palm
        one = Image.new("L", (w, h), 0)
        d, on = ImageDraw.Draw(one), lambda a_, b_: (px * w + s * (a_ * math.cos(tilt) - b_ * math.sin(tilt)), py * h + s * (a_ * math.sin(tilt) + b_ * math.cos(tilt)))
        d.polygon([on(*p) for p in ((-0.40, 0.42), (-0.46, 0.05), (-0.40, -0.20), (0.02, -0.28), (0.36, -0.18), (0.40, 0.12), (0.26, 0.46), (-0.10, 0.54))], fill=255)
        for x0, y0, x1, y1, t in ((-0.36, -0.30, -0.50, -0.78, 0.15), (-0.12, -0.38, -0.16, -0.98, 0.16), (0.12, -0.36, 0.17, -0.94, 0.16), (0.32, -0.26, 0.48, -0.70, 0.13), (-0.48, 0.16, -0.86, -0.16, 0.17)):
            (ax, ay), (bx, by), r = on(x0, y0), on(x1, y1), s * t / 2
            d.line([(ax, ay), (bx, by)], fill=255, width=round(r * 2))
            for c in ((ax, ay), (bx, by)):
                d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=255)
        hand = np.asarray(one.filter(ImageFilter.GaussianBlur(s * 0.022)), np.float32) / 255
        a = a * (1 - 0.5 * hand) + hand * (0.20 + 0.34 * (noise(w, h, 6, 2) - 0.3))  # grease: dust lay on it ever since
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = np.array((164, 156, 138)) * (0.9 + 0.2 * noise(w, h, 60))[..., None]
    img[..., 3] = np.clip(a, 0, 0.62) * 255
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def faint(img, much):
    """The same mark, less of it."""
    a = np.asarray(img).astype(np.float32)
    a[..., 3] *= much
    return Image.fromarray(a.astype(np.uint8))


def watch():
    """The mill cabin: the log, what hangs on its board, and the little the ship itself had to say there."""
    yield "log1", log_page(WATCH[0:2], (2,), 22, left=True)
    yield "log2", log_page(WATCH[2:5], (4,), 23, left=False)
    yield "log3", log_page(WATCH[5:7], (7,), 24, left=True)
    yield "log4", log_page(WATCH[7:9], (), 25, left=False)
    yield "sheet", the_sheet()
    yield "rota", the_rota()
    yield "list", the_list()
    yield "plan", the_plan()
    yield "drawn", the_hauler()
    yield "slip", slip("CABIN LOG SEEN.  DILIGENT.", 50)
    for name in ("TURNS", "FEED", "LOAD", "STOP", "LAMP"):
        yield name.lower(), words([name], BOLD, 76, (178, 172, 152), much=0.06)
    yield "asks", plate(["Asks the ship", "Once is enough"], CREAM, BLACK, 42, "STOP", much=-0.12)
    yield "m1", words(["MILL 1"], BOLD, 76, (178, 172, 152), much=-0.05)
    yield "m2", words(["THE REST"], BOLD, 76, (178, 172, 152), much=-0.05)
    yield "told", words(["told"], BOLD, 50, (178, 172, 152), much=-0.05)
    yield "tag_day", plate(["pulled it, day 1.  K."], (186, 176, 142), PENCIL, 54, rim=False, much=-0.12)
    yield "cabin", words(["CABIN 4"], STENCIL, 150, (74, 82, 87), much=0.30, spread=2)
    yield "meals", plate(["Meals"], CREAM, BLACK, 48, much=-0.12)
    yield "beds", plate(["Blankets, 2"], CREAM, BLACK, 48, much=-0.12)
    yield "papers", plate(["Logs, full"], CREAM, BLACK, 48, much=-0.12)
    yield "air", plate(["Cabin air", "Brush it monthly"], CREAM, BLACK, 40, "CA-4", much=-0.12)
    for k in (1, 2):
        yield f"elbows{k}", leaned_on(210 + k, 620, 330)
    for k in range(1, 4):
        yield f"cup{k}", cup_ring(230 + k, 420)
        yield f"hand{k}", bloomed(240 + k)
    for k in (1, 2):
        yield f"feet{k}", scuffed().resize((600, 380), Image.LANCZOS)
    yield "way", faint(trodden(250, 820, 620), 0.34)
    yield "haze1", hazed(260, 634, 516, (0.47, 0.50, 0.36, 0.30), (0.80, 0.34, 58, 0.16))  # the one before the chair
    yield "haze2", hazed(261, 634, 516)
    yield "haze3", hazed(262, 484, 516, (0.55, 0.47, 0.30, 0.20))


SHEETS = {
    "cases": (cases, 2048, 2048),
    "casting": (casting, 4096, 1408),
    "over": (overhead, 4096, 2048),
    "decks": (decks, 2048, 1024),
    "landing": (landing, 2048, 2048),
    "sides": (sides, 2048, 2048),
    "mills": (mills, 2048, 2048),
    "seats": (seats, 4096, 2048),
    "repair": (repair, 2048, 2048),
    "hauler": (hauler, 2048, 2048),
    "climb": (climb, 2048, 2048),
    "plant": (plant, 4096, 2048),
    "shaft": (shaft, 2048, 2048),
    "melt": (melt, 4096, 2048),
    "dray": (dray, 4096, 2048),
    "mess": (mess, 4096, 4096),
    "aft": (aft, 4096, 4096),
    "berths": (berths, 4096, 4096),
    "quarters": (quarters, 4096, 4096),
    "garden": (garden, 2048, 1024),
    "vault": (vault, 2048, 2048),
    "commons_deck": (commons_floor, 1024, 1536),
    "airlock": (airlock, 2048, 3072),
    "ward": (ward, 2048, 2048),
    "sitter": (sitter, 1024, 512),
    "parasol_deck": (parasol_deck, 4096, 4096),
    "ward_shell": (ward_shell, 4096, 3072),
    "parasol_left": (parasol_left, 4096, 1024),
    "ring": (ring_yard, 4096, 2048),
    "kettle_out": (kettle_out, 4096, 3072),
    "weigh_house": (weigh_house, 4096, 4096),
    "forty_room": (forty_room, 4096, 3072),
    "sock": (sock, 2048, 2048),
    "boards": (boards, 4096, 2048),
    "fronts": (fronts, 4096, 3072),
    "sled": (sled, 2048, 512),
    "carried": (carried, 4096, 2048),
    "watch": (watch, 4096, 4096),
}


def weigh():
    """What is painted over the weigh house's door once more, as high as a floor of it, for ships: rolled on by hand, far enough apart to be told from afar."""
    f, wide, high, apart = font(BOLD, 330), 768, 256, 26
    there = Image.new("L", (wide * 2, high * 2), 0)
    d, x = ImageDraw.Draw(there), 0
    for c in "WEIGH":
        l, t, r, b = f.getbbox(c, stroke_width=5)
        d.text((x - l, 8 - t), c, font=f, fill=255, stroke_width=5)
        x += r - l + apart
    there = there.crop(there.getbbox()).resize((wide - 16, high - 16), Image.LANCZOS)
    word = Image.new("RGBA", (wide, high), (40, 44, 46, 0))
    word.putalpha(ImageOps.expand(there, 8, 0))
    word = worn(word, 0.10)
    ink = Image.new("RGBA", word.size, (40, 44, 46, 0))
    ink.putalpha(word.getchannel("A"))
    ink.save(OUT / "weigh.png", optimize=True)


def main(name="marks"):
    if name == "weigh":
        return weigh()
    global SIZE
    if name != "marks":
        SIZE = SHEETS[name][1]
    high = SHEETS[name][2] if name in SHEETS else SIZE
    lots = [SHEETS[name][0]()] if name in SHEETS else [list(marks()), list(later())]
    made = [m for lot in lots for m in [*sorted(lot, key=lambda m: -m[1].height), ("", None)]][:-1]
    sheet, spots, x, y, row, gap = Image.new("RGBA", (SIZE, high), (128, 126, 120, 0)), {}, 0, 0, 0, 12
    for mark, img in made:
        if img is None:  # what was drawn later starts a row of its own
            x, y, row = 0, y + row + gap, 0
            continue
        if x + img.width > SIZE:
            x, y, row = 0, y + row + gap, 0
        if y + img.height > high:
            raise SystemExit("the sheet is full")
        sheet.paste(img, (x, y))
        spots[mark] = [x / SIZE, 1 - (y + img.height) / high, (x + img.width) / SIZE, 1 - y / high, img.width / img.height]
        x, row = x + img.width + gap, max(row, img.height)
    # What is under nothing takes the colour of what is beside it, or every edge would show grey from far off.
    a = np.asarray(sheet).copy()
    blur = np.asarray(Image.fromarray(np.dstack([a[..., :3] * (a[..., 3:] > 8), (a[..., 3] > 8) * 255]).astype(np.uint8)).resize((SIZE // 16, high // 16), Image.BOX).resize((SIZE, high), Image.BILINEAR), np.float32)
    full = np.maximum(blur[..., 3:], 1) / 255
    a[..., :3] = np.where(a[..., 3:] > 0, a[..., :3], np.clip(blur[..., :3] / full, 0, 255))
    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray(a).save(OUT / f"{name}.png", optimize=True)
    (OUT / f"{name}.json").write_text(json.dumps(spots, indent=0))
    print(f"{len(spots)} marks, {(y + row) * 100 // high}% of the sheet")


if __name__ == "__main__":
    main(*sys.argv[2:3])
