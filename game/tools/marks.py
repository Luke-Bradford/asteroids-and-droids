"""Draw the sheet of marks: everything painted, stuck or written on the ship.

python game/tools/marks.py <folder with the fonts> [landing|quarters]
The fonts are free ones from https://github.com/google/fonts (SairaStencilOne, BarlowCondensed-Medium and -SemiBold, ReenieBeanie: Open Font
License; PermanentMarker: Apache). Writes assets/marks/marks.png (colour, and how much of it is there) and marks.json (where each one is).
With a place's name, only that place's own sheet: landing.png and landing.json. A new sheet moves nothing that is on an old one.
A mark says what somebody aboard needed to know. None of it is there to fill a wall.
"""
import json
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

FONTS, OUT, SIZE = Path(sys.argv[1]), Path(__file__).resolve().parent.parent / "assets" / "marks", 4096
STENCIL, TEXT, BOLD, HAND, PEN = "SairaStencilOne-Regular", "BarlowCondensed-Medium", "BarlowCondensed-SemiBold", "PermanentMarker-Regular", "ReenieBeanie"
CREAM, BLACK, YELLOW, RED, WHITE, GREEN = (196, 188, 166), (30, 30, 29), (196, 146, 34), (150, 38, 26), (205, 203, 194), (46, 92, 66)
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


def arrow(text, ground=GREEN, ink=WHITE, size=54):
    """Which way it goes, and what it is: on a pipe."""
    f = font(BOLD, size)
    w, h = f.getbbox(text)[2] + size * 3, int(size * 1.5)
    img = Image.new("RGBA", (w, h), (*ground, 255))
    d = ImageDraw.Draw(img)
    d.text((size * 0.5, size * 0.02), text, font=f, fill=(*ink, 255))
    x = w - size * 2
    d.polygon([(x, h * 0.36), (x + size * 0.9, h * 0.36), (x + size * 0.9, h * 0.12), (x + size * 1.7, h * 0.5), (x + size * 0.9, h * 0.88), (x + size * 0.9, h * 0.64), (x, h * 0.64)], fill=(*ink, 255))
    return worn(img, 0.35)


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


def kicked():
    """Where boots went, year after year: black rubber smeared on, and in the middle of it the paint gone."""
    img = Image.new("RGBA", (760, 460), (0, 0, 0, 0))
    for k in range(70):
        one = Image.new("RGBA", img.size, (0, 0, 0, 0))
        x, y, a = random.gauss(380, 110), random.gauss(230, 55), random.gauss(0.15, 0.35)
        long, wide = random.uniform(30, 150), random.uniform(3, 16)
        tone = (150, 150, 146) if k > 48 else (28, 27, 26)
        ImageDraw.Draw(one).line([(x - long * np.cos(a), y - long * np.sin(a)), (x + long * np.cos(a), y + long * np.sin(a))], fill=(*tone, random.randint(60, 190)), width=int(wide))
        img = Image.alpha_composite(img, one.filter(ImageFilter.GaussianBlur(random.uniform(0.8, 3.5))))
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
        yield f"spilt{k}", spilt(k)


def scaled(seed, w=150, h=420):
    """Clean water that wept from a joint for years and left its lime behind: pale, in thin runs."""
    img = np.asarray(wept(seed, w, h)).copy()
    img[..., :3] = (168, 158, 136)
    img[..., 3] = np.clip(img[..., 3].astype(np.float32) * 0.8, 0, 120)
    return Image.fromarray(img)


def handled(seed, w=300, h=300):
    """Where hands went to the same place for years: a grey bloom, thickest in its middle, and a finger or two dragged off it."""
    q = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.hypot((x - w / 2) / (w * 0.36), (y - h / 2) / (h * 0.30))
    a = np.clip(1.05 - d, 0, 1) ** 1.3 * (0.35 + 0.9 * noise(w, h, 50))
    img = np.zeros((h, w, 4), np.uint8)
    img[..., :3] = (52, 44, 34)
    img[..., 3] = np.clip(a, 0, 0.42) * 255
    out = Image.fromarray(img)
    for _ in range(5):
        one = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        x0, y0 = q.normal(w / 2, 40), q.normal(h / 2, 26)
        ImageDraw.Draw(one).line([(x0, y0), (x0 + q.normal(0, 22), y0 + q.uniform(30, 90))], fill=(52, 44, 34, 60), width=int(q.uniform(9, 15)))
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
    yield "kick", kicked().resize((500, 302), Image.LANCZOS)
    for k in (1, 2, 3):
        yield f"scale{k}", scaled(40 + k)
    for k in (1, 2):
        yield f"hand{k}", handled(60 + k)
        yield f"rings{k}", rings(70 + k)
    yield "splash", splashed(80)
    yield "spilt", spilt(9)


def main(name="marks"):
    global SIZE
    if name != "marks":
        SIZE = 2048 if name == "landing" else 4096
    lots = [{"landing": landing, "quarters": quarters}[name]()] if name != "marks" else [list(marks()), list(later())]
    made = [m for lot in lots for m in [*sorted(lot, key=lambda m: -m[1].height), ("", None)]][:-1]
    sheet, spots, x, y, row, gap = Image.new("RGBA", (SIZE, SIZE), (128, 126, 120, 0)), {}, 0, 0, 0, 12
    for mark, img in made:
        if img is None:  # what was drawn later starts a row of its own
            x, y, row = 0, y + row + gap, 0
            continue
        if x + img.width > SIZE:
            x, y, row = 0, y + row + gap, 0
        if y + img.height > SIZE:
            raise SystemExit("the sheet is full")
        sheet.paste(img, (x, y))
        spots[mark] = [x / SIZE, 1 - (y + img.height) / SIZE, (x + img.width) / SIZE, 1 - y / SIZE, img.width / img.height]
        x, row = x + img.width + gap, max(row, img.height)
    # What is under nothing takes the colour of what is beside it, or every edge would show grey from far off.
    a = np.asarray(sheet).copy()
    blur = np.asarray(Image.fromarray(np.dstack([a[..., :3] * (a[..., 3:] > 8), (a[..., 3] > 8) * 255]).astype(np.uint8)).resize((SIZE // 16, SIZE // 16), Image.BOX).resize((SIZE, SIZE), Image.BILINEAR), np.float32)
    full = np.maximum(blur[..., 3:], 1) / 255
    a[..., :3] = np.where(a[..., 3:] > 8, a[..., :3], np.clip(blur[..., :3] / full, 0, 255))
    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray(a).save(OUT / f"{name}.png", optimize=True)
    (OUT / f"{name}.json").write_text(json.dumps(spots, indent=0))
    print(f"{len(spots)} marks, {(y + row) * 100 // SIZE}% of the sheet")


if __name__ == "__main__":
    main(*sys.argv[2:3])
