"""Make the game's sounds from scratch, so there is nothing to license.

Run: python game/tools/make_sounds.py
"""

import math
import random
import struct
import sys
import wave
from pathlib import Path

RATE = 22050
OUT = Path(__file__).resolve().parent.parent / "assets" / "sounds"
random.seed(4)


def save(name, samples, loud=0.8):
    top = max(1e-6, max(abs(s) for s in samples))
    data = b"".join(struct.pack("<h", int(max(-1, min(1, s / top * loud)) * 32767)) for s in samples)
    with wave.open(str(OUT / f"{name}.wav"), "wb") as f:
        f.setnchannels(1), f.setsampwidth(2), f.setframerate(RATE)
        f.writeframes(data)


def noise(n, low):
    """Noise with the top taken off: `low` near 0 is a deep rumble, near 1 is a hiss."""
    out, y = [], 0.0
    for _ in range(n):
        y += (random.uniform(-1, 1) - y) * low
        out.append(y)
    return out


def loop(samples, fade):
    """Blend the end into the start so it repeats without a click."""
    n = len(samples) - fade
    return [samples[i] * (i / fade) + samples[n + i] * (1 - i / fade) if i < fade else samples[i] for i in range(n)]


def tone(f, t):
    return math.sin(2 * math.pi * f * t)


def ring(partials, seconds, sec, wander=0.0):
    """Struck or stressed metal: partials are (frequency, loudness, decay)."""
    n, out, phases = sec(seconds), [], [random.random() * 6 for _ in partials]
    for i in range(n):
        t = i / RATE
        bend = 1 + wander * math.sin(t * 1.7) * math.sin(t * 0.61 + 1)
        v = 0.0
        for k, (f, a, d) in enumerate(partials):
            phases[k] += 2 * math.pi * f * bend / RATE
            v += a * math.sin(phases[k]) * math.exp(-t * d)
        out.append(v)
    return out


def ship_sounds(sec):
    """The Works: a hull that moves, machines that turn, and small things in the dark."""
    # Hull groans: slow, inharmonic, swelling and letting go.
    for k, base in enumerate((41, 55, 33, 68)):
        parts = [(base * r, a, 0.0) for r, a in ((1, 1), (1.52, 0.6), (2.31, 0.5), (3.77, 0.22), (5.13, 0.12))]
        body, grit = ring(parts, 4.5, sec, 0.10 + 0.03 * k), noise(sec(4.5), 0.05)
        n = len(body)
        save(f"groan{k + 1}", [(body[i] + grit[i] * 2.2 * abs(math.sin(i / RATE * (9 + k)))) * math.sin(math.pi * i / n) ** 2.2 for i in range(n)], 0.75)
    for k in range(3):
        f = 180 + 95 * k
        hit, dust = ring([(f, 1, 5), (f * 2.76, 0.7, 8), (f * 5.4, 0.4, 13), (f * 8.9, 0.2, 20)], 1.3, sec), noise(sec(1.3), 0.4)
        save(f"clank{k + 1}", [hit[i] + dust[i] * math.exp(-i / RATE * 40) for i in range(len(hit))], 0.6)
    n = sec(0.5)
    save("drip", [math.sin(2 * math.pi * (900 + 1500 * (i / n) ** 0.5) * i / RATE) * math.exp(-i / RATE * 26) for i in range(n)], 0.4)
    n = sec(0.45)
    save("spark", [random.uniform(-1, 1) * (random.random() > 0.55) * math.exp(-i / RATE * 9) * (1 if int(i / RATE * 61) % 3 else 0.1) for i in range(n)], 0.5)
    n = sec(2.4)
    hiss = noise(n, 0.75)
    save("steam", loop(hiss, sec(0.4)), 0.35)
    n = sec(2.0)
    save("buzz", loop([sum((1 / h) * tone(100 * h, i / RATE) for h in (1, 2, 3, 5, 7, 9)) * (0.85 + 0.15 * tone(1.5, i / RATE)) for i in range(n)], sec(0.5)), 0.4)
    # The sound of a very large, very empty place.
    n = sec(9)
    low, mid = noise(n, 0.006), noise(n, 0.05)
    save("void", loop([low[i] * 9 + mid[i] * 0.9 * (0.5 + 0.5 * math.sin(i / RATE * 0.9)) + 0.10 * tone(36.7, i / RATE) * (0.6 + 0.4 * tone(0.21, i / RATE)) + 0.05 * tone(55.2, i / RATE) for i in range(n)], sec(1.5)), 0.65)
    n = sec(2.0)
    rough = noise(n, 0.09)
    save("motor", loop([0.5 * tone(48, i / RATE) + 0.3 * tone(96.5, i / RATE) + 0.2 * tone(191, i / RATE) + rough[i] * 1.6 * (0.6 + 0.4 * tone(24, i / RATE)) for i in range(n)], sec(0.4)), 0.6)
    n = sec(2.0)
    wet = noise(n, 0.16)
    save("pump", loop([(0.7 * tone(62, i / RATE) + wet[i] * 1.8) * (0.55 + 0.45 * tone(3, i / RATE)) for i in range(n)], sec(0.35)), 0.55)
    n = sec(4)
    low = noise(n, 0.02)
    save("crush", loop([low[i] * 7 * (0.5 + 0.5 * abs(tone(0.75, i / RATE))) + (random.uniform(-1, 1) * 0.8 if (i / RATE * 1.5) % 1 < 0.12 and random.random() > 0.6 else 0) + 0.4 * tone(27, i / RATE) for i in range(n)], sec(0.7)), 0.85)
    n = sec(0.5)
    save("servo", [(0.6 * tone(230 + 170 * math.sin(math.pi * i / n), i / RATE) + 0.3 * tone(690 + 510 * math.sin(math.pi * i / n), i / RATE)) * math.sin(math.pi * i / n) ** 0.6 for i in range(n)], 0.28)
    n = sec(0.35)
    save("grab", [(tone(320, i / RATE) + 0.6 * tone(871, i / RATE)) * math.exp(-i / RATE * 34) + (0.6 * tone(190, i / RATE) * math.exp(-(i / RATE - 0.09) * 40) if i / RATE > 0.09 else 0) for i in range(n)], 0.5)
    n = sec(0.7)
    thump = noise(n, 0.1)
    save("breaker", [(1.2 * tone(58, i / RATE) + thump[i] * 3) * math.exp(-i / RATE * 15) + 0.4 * tone(1240, i / RATE) * math.exp(-i / RATE * 60) for i in range(n)], 0.85)
    n = sec(1.5)
    torn = noise(n, 0.6)
    save("cutting", loop([torn[i] * (0.6 + 0.4 * random.random()) + 0.35 * (1 if tone(174, i / RATE) > 0 else -1) * (0.7 + 0.3 * tone(31, i / RATE)) for i in range(n)], sec(0.25)), 0.4)
    n = sec(0.6)
    save("strike", [((1 if tone(120, i / RATE) > 0 else -1) * 0.4 * (random.random() > 0.3) if i / RATE < 0.25 else 0.0) + 0.9 * tone(2100, i / RATE) * math.exp(-i / RATE * 45) + 0.5 * tone(95, i / RATE) * math.exp(-i / RATE * 12) for i in range(n)], 0.5)
    n = sec(5)
    roll = noise(n, 0.03)
    save("slide", [(roll[i] * 5 + 0.3 * tone(44, i / RATE) + 0.18 * tone(131 + 6 * tone(2.2, i / RATE), i / RATE)) * min(1, i / RATE * 3) * (1 if i < n * 0.55 else max(0.0, 1 - (i - n * 0.55) / (n * 0.1))) + (2.2 * tone(39, i / RATE) * math.exp(-(i / RATE - 2.8) * 5) if i / RATE > 2.8 else 0) for i in range(n)], 0.85)
    for k in range(4):
        n, f = sec(0.3), 118 + 23 * k
        tap = noise(n, 0.35)
        save(f"tread{k + 1}", [(0.8 * tone(f, i / RATE) + 0.4 * tone(f * 3.9, i / RATE)) * math.exp(-i / RATE * 30) + tap[i] * math.exp(-i / RATE * 55) for i in range(n)], 0.45)


def ring_note(sec):
    """What a ring of current sounds like through whatever is made fast to it: one note, whole turns of it to the loop, so that it has no seam."""
    n = sec(4)
    save("note", [tone(74, i / RATE) + 0.42 * tone(148, i / RATE) + 0.20 * tone(222, i / RATE) + 0.07 * tone(370, i / RATE) for i in range(n)], 0.6)


def people_sounds(sec, only=random):
    """People, heard and never quite: somebody asleep in a cold room, and talk in the next one."""
    rnd = only.Random(41)
    n, y, z, out = sec(6.4), 0.0, 0.0, []
    for i in range(n):  # in through the nose, a stop, and out again longer
        t = i / RATE
        inward = math.sin(math.pi * min(1, t / 2.1)) ** 1.6 if t < 2.1 else 0.0
        outward = math.sin(math.pi * min(1, (t - 2.6) / 3.2)) ** 1.3 if 2.6 < t < 5.8 else 0.0
        y += (rnd.uniform(-1, 1) - y) * (0.20 * inward + 0.075 * outward + 0.01)
        z += (y - z) * 0.4
        out.append(z * (0.7 * inward + 1.0 * outward))
    save("breath", out, 0.5)
    # Two of them, turn and turn about, through a wall: the tune of it and none of the words.
    n = sec(11)
    out = [0.0] * n
    for who, (base, at) in enumerate(((104, 0.2), (171, 3.1), (112, 5.4), (165, 8.0))):
        t, end = at, at + (2.7, 1.9, 2.3, 2.4)[who]
        while t < end:
            long, f0 = rnd.uniform(0.11, 0.26), base * rnd.uniform(0.90, 1.16) * (1.08 - 0.20 * (t - at) / (end - at))
            f1, f2, phase = rnd.uniform(300, 700), rnd.uniform(850, 1700), 0.0
            for i in range(int(long * RATE)):
                j = int(t * RATE) + i
                if j >= n:
                    break
                u = i / (long * RATE)
                phase += 2 * math.pi * f0 * (1 + 0.05 * math.sin(3 * u)) / RATE
                v = sum(math.sin(phase * h) * (math.exp(-((f0 * h - f1) / 130) ** 2) + 0.45 * math.exp(-((f0 * h - f2) / 200) ** 2) + 0.35 / h) for h in range(1, 13))
                out[j] += v * math.sin(math.pi * u) ** 0.7
            t += long + (rnd.uniform(0.01, 0.05) if rnd.random() < 0.82 else rnd.uniform(0.18, 0.4))
    a = b = 0.0
    for i in range(n):  # the wall
        a += (out[i] - a) * 0.13
        b += (a - b) * 0.13
        out[i] = b
    save("talk", out, 0.6)


def laser_sounds(sec):
    """The mining lasers as heard from inside: through the frame, never through the air."""
    n = sec(0.75)
    save("charge", [(0.6 * math.sin(2 * math.pi * (70 * (i / RATE) + 230 * (i / RATE) ** 2)) + 0.22 * math.sin(2 * math.pi * (420 * (i / RATE) + 1500 * (i / RATE) ** 2)) + 0.12 * tone(100, i / RATE)) * (i / n) ** 1.4 * min(1, (n - i) / (n * 0.04)) for i in range(n)], 0.55)
    n = sec(1.3)
    body = noise(n, 0.03)
    save("thump", [(1.5 * math.sin(2 * math.pi * (58 * (i / RATE) - 14 * (i / RATE) ** 2)) + body[i] * 7) * math.exp(-i / RATE * 6.5) + 0.35 * tone(311, i / RATE) * math.exp(-i / RATE * 16) + 0.16 * tone(807, i / RATE) * math.exp(-i / RATE * 26) for i in range(n)], 0.95)
    n = sec(4)
    low, rough = noise(n, 0.02), noise(n, 0.14)
    save("lase", loop([0.55 * tone(43, i / RATE) + 0.45 * tone(43.7, i / RATE) + 0.24 * tone(86.3, i / RATE) + 0.10 * tone(172, i / RATE) * (0.6 + 0.4 * tone(5.5, i / RATE)) + low[i] * 5 + rough[i] * 0.9 * (0.35 + 0.65 * abs(tone(9.2, i / RATE))) for i in range(n)], sec(0.6)), 0.8)
    n = sec(2.4)
    wet = noise(n, 0.09)
    save("pumps", loop([(0.55 * tone(74, i / RATE) + 0.22 * tone(149, i / RATE) + wet[i] * 1.6) * (0.5 + 0.5 * tone(5, i / RATE)) + 0.10 * tone(596, i / RATE) for i in range(n)], sec(0.4)), 0.5)
    for k, f in enumerate((1450, 2100, 2900)):
        n = sec(0.16)
        tick = noise(n, 0.5)
        save(f"grit{k + 1}", [(0.5 * tone(f, i / RATE) + 0.3 * tone(f * 1.52, i / RATE) + tick[i]) * math.exp(-i / RATE * (70 + 22 * k)) + 0.35 * tone(240 + 60 * k, i / RATE) * math.exp(-i / RATE * 48) for i in range(n)], 0.5)


def mill_sounds(sec):
    """The mill hall: big machines a long way off, and a small one moving among them."""
    random.seed(11)
    # A droid walking is a motor under load, not a footstep: a soft two-note whine with a flutter.
    n = sec(2.0)
    air = noise(n, 0.2)
    save("motion", loop([0.42 * tone(118, i / RATE) + 0.20 * tone(236.5, i / RATE) + 0.10 * tone(355, i / RATE) * (0.6 + 0.4 * tone(7, i / RATE)) + 0.05 * tone(947, i / RATE) + air[i] * 0.5 for i in range(n)], sec(0.4)), 0.4)
    for k in range(3):
        n = sec(0.16)
        soft = noise(n, 0.09)
        save(f"pad{k + 1}", [(soft[i] * 3.0 + 0.35 * tone(74 + 9 * k, i / RATE)) * min(1, i / RATE * 260) * math.exp(-i / RATE * 42) for i in range(n)], 0.5)
    for k in range(3):
        f = 150 + 60 * k
        body, grit = ring([(f, 1, 16), (f * 2.3, 0.4, 26), (f * 4.1, 0.16, 38)], 0.5, sec), noise(sec(0.5), 0.2)
        save(f"bump{k + 1}", [body[i] + grit[i] * 2 * math.exp(-i / RATE * 60) for i in range(len(body))], 0.6)
    n = sec(0.6)
    save("plugin", [(0.9 * tone(140, i / RATE) + 0.5 * tone(1720, i / RATE)) * math.exp(-i / RATE * 48) + (0.8 * tone(96, i / RATE) * math.exp(-(i / RATE - 0.08) * 26) + 0.12 * sum(tone(100 * h, i / RATE) / h for h in (1, 2, 3, 5)) * math.exp(-(i / RATE - 0.08) * 7) if i / RATE > 0.08 else 0) for i in range(n)], 0.6)
    # A bank of lamps the size of a bus: contactor, the hall's answer, then the hum coming up.
    n = sec(2.6)
    hit, back = noise(n, 0.12), ring([(61, 1, 2.2), (92, 0.6, 2.8), (147, 0.35, 3.6), (231, 0.18, 5)], 2.6, sec)
    save("bank", [hit[i] * 5 * math.exp(-i / RATE * 22) + back[i] * 0.9 + 0.10 * sum(tone(100 * h, i / RATE) / h for h in (1, 2, 3)) * min(1, i / RATE * 3) * math.exp(-i / RATE * 1.6) for i in range(n)], 0.85)
    n = sec(2.5)
    low = noise(n, 0.05)
    save("grind", loop([0.5 * tone(37, i / RATE) + 0.3 * tone(74.4, i / RATE) + 0.16 * tone(222, i / RATE) * (0.5 + 0.5 * tone(6, i / RATE)) + low[i] * 2.2 * (0.6 + 0.4 * tone(3, i / RATE)) for i in range(n)], sec(0.4)), 0.7)
    n = sec(2.4)
    rough, bite, out = noise(n, 0.35), 0.0, []
    for i in range(n):
        if random.random() < 0.0016:
            bite = random.uniform(0.5, 1.0)
        bite *= 0.9993
        out.append(rough[i] * bite * 2.2 + bite * 0.5 * (1 if tone(83, i / RATE) > 0 else -1) * (random.random() > 0.25) + 0.25 * bite * tone(1130, i / RATE))
    save("chew", loop(out, sec(0.3)), 0.8)
    n = sec(3)
    roar, hiss = noise(n, 0.06), noise(n, 0.5)
    save("burn", loop([roar[i] * 2.6 * (0.8 + 0.2 * tone(11, i / RATE)) + hiss[i] * 0.14 + 0.22 * tone(64, i / RATE) + 0.10 * tone(410, i / RATE) for i in range(n)], sec(0.5)), 0.6)
    n = sec(0.7)
    save("valve", [(0.5 * tone(640 + 90 * tone(5, i / RATE), i / RATE) + 0.3 * tone(1290 + 160 * tone(5, i / RATE), i / RATE) + random.uniform(-0.12, 0.12)) * math.sin(math.pi * i / n) ** 1.5 * (0.6 + 0.4 * (random.random() > 0.3)) for i in range(n)], 0.3)
    n = sec(2.4)
    save("print", loop([(0.4 * tone([330, 392, 262, 440][int(i / RATE * 5) % 4], i / RATE) + 0.2 * tone([660, 784, 524, 880][int(i / RATE * 5) % 4], i / RATE)) * (0.5 + 0.5 * (1 if (i / RATE * 40) % 1 < 0.5 else 0)) + 0.16 * tone(100, i / RATE) for i in range(n)], sec(0.2)), 0.3)
    # Eleven metres of drum with a century of ore in it, falling over itself.
    n = sec(6)
    deep, tumble, falls = noise(n, 0.010), noise(n, 0.10), 0.0
    out = []
    for i in range(n):
        if random.random() < 0.0009:
            falls = random.uniform(0.4, 1.0)
        falls *= 0.99965
        out.append(deep[i] * 6 * (0.75 + 0.25 * tone(0.5, i / RATE)) + tumble[i] * 1.6 * (0.35 + falls) + 0.26 * tone(29, i / RATE) + 0.14 * tone(58.3, i / RATE) + 0.05 * tone(696, i / RATE) * (0.6 + 0.4 * tone(4, i / RATE)))
    save("mill", loop(out, sec(1.0)), 0.9)


def wheel_sounds(sec):
    """A great weight going round on nothing: one pure low note, its octaves, and two of it that beat against each other. Whole turns in the loop, so it has no seam."""
    n = sec(4)
    air = noise(n, 0.05)
    save("wheel", loop([0.50 * tone(98, i / RATE) + 0.30 * tone(98.5, i / RATE) + 0.22 * tone(196, i / RATE) + 0.10 * tone(294.25, i / RATE) + 0.05 * tone(686, i / RATE) * (0.7 + 0.3 * tone(1.5, i / RATE)) + air[i] * 0.5 for i in range(n)], sec(0.5)), 0.6)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sec = lambda s: int(RATE * s)
    if sys.argv[1:] == ["wheel"]:
        random.seed(9)
        return wheel_sounds(sec)
    wheel_sounds(sec)
    mill_sounds(sec)
    if sys.argv[1:] == ["mill"]:
        return
    random.seed(4)
    n = sec(5)
    rumble, air = noise(n, 0.012), noise(n, 0.25)
    save("hum", loop([rumble[i] * 5 + 0.16 * tone(50, i / RATE) + 0.08 * tone(100.4, i / RATE) + 0.05 * tone(151, i / RATE) + air[i] * 0.05 for i in range(n)], sec(0.8)), 0.6)
    n = sec(3)
    rumble = noise(n, 0.03)
    save("engine", loop([rumble[i] * 4 * (1 + 0.3 * tone(3, i / RATE)) + 0.3 * tone(38, i / RATE) for i in range(n)], sec(0.5)), 0.7)
    n = sec(1.2)
    crack = noise(n, 0.2)
    save("crack", [crack[i] * math.exp(-i / RATE * 7) + 0.7 * tone(62 - 20 * i / n, i / RATE) * math.exp(-i / RATE * 5) for i in range(n)])
    n = sec(0.6)
    save("collect", [(tone(90, i / RATE) + 0.5 * tone(181, i / RATE) + 0.3 * tone(407, i / RATE)) * math.exp(-i / RATE * 11) for i in range(n)], 0.7)
    n = sec(0.06)
    save("click", [(tone(1500, i / RATE) + random.uniform(-0.4, 0.4)) * math.exp(-i / RATE * 90) for i in range(n)], 0.45)
    n = sec(0.75)
    slide = noise(n, 0.12)
    save("door", [slide[i] * 2 * math.sin(math.pi * i / n) ** 0.5 + 0.2 * tone(140 + 90 * i / n, i / RATE) * math.sin(math.pi * i / n) + (0.8 * tone(70, i / RATE) * math.exp(-(i / RATE - 0.6) * 30) if i / RATE > 0.6 else 0) for i in range(n)], 0.6)
    n = sec(0.28)
    grit = noise(n, 0.3)
    save("step", [(0.8 * tone(85, i / RATE) + grit[i] * 0.8 + 0.15 * tone(620 + 300 * i / n, i / RATE)) * math.exp(-i / RATE * 17) for i in range(n)], 0.5)
    n = sec(2.4)
    save("ping", [tone(880, i / RATE) * math.exp(-i / RATE * 2.6) + 0.3 * tone(1320, i / RATE) * math.exp(-i / RATE * 4) for i in range(n)], 0.5)
    n = sec(0.9)
    save("good", [(tone(440, i / RATE) if i < n * 0.3 else tone(660, i / RATE)) * math.exp(-((i % int(n * 0.3)) if i < n * 0.3 else i - n * 0.3) / RATE * 6) for i in range(n)], 0.45)
    n = sec(0.7)
    save("warn", [(1 if tone(330, i / RATE) > 0 else -1) * (0.5 if int(i / RATE * 7) % 2 == 0 else 0.0) for i in range(n)], 0.3)
    n = sec(6)
    rumble = noise(n, 0.02)
    save("reactor", [(rumble[i] * 5 + 0.5 * tone(30 + 26 * (i / n) ** 2, i / RATE) + 0.25 * tone(60 + 180 * (i / n) ** 2, i / RATE)) * min(1, i / n * 2.2) * (1 if i < n * 0.8 else (n - i) / (n * 0.2)) for i in range(n)], 0.85)
    n = sec(1.4)
    static = noise(n, 0.7)
    save("static", loop([static[i] * (0.5 + 0.5 * (random.random() > 0.02)) for i in range(n)], sec(0.2)), 0.35)
    ship_sounds(sec)
    laser_sounds(sec)
    # Something heavy dragged by one end over deck plate: it catches, shudders and slides again.
    n = sec(2.2)
    rasp, deep, grab, out = noise(n, 0.28), noise(n, 0.04), 0.6, []
    for i in range(n):
        if random.random() < 0.0009:
            grab = random.uniform(0.35, 1.0)
        out.append((rasp[i] * 1.6 + deep[i] * 3.0) * (0.45 + grab * (0.55 + 0.45 * tone(23 + 9 * grab, i / RATE))) + 0.10 * grab * tone(310, i / RATE) * (0.5 + 0.5 * tone(41, i / RATE)))
    save("scrape", loop(out, sec(0.3)), 0.6)
    # A knuckle on a thick shut door: the dull give of the plate, and the room behind it answering.
    n = sec(0.9)
    tap = noise(n, 0.35)
    save("knock", [(1.0 * tone(118, i / RATE) + 0.5 * tone(203, i / RATE) + 0.25 * tone(341, i / RATE)) * math.exp(-i / RATE * 16) + tap[i] * 0.8 * math.exp(-i / RATE * 120) + 0.10 * tone(61, i / RATE) * math.exp(-i / RATE * 4) for i in range(n)], 0.7)
    # A cup stood down on a hard floor: a small bright ring, twice, for it rocks once.
    n = sec(0.5)
    ring = lambda t: (tone(1870, t) + 0.6 * tone(3140, t) + 0.35 * tone(4720, t)) * math.exp(-t * 34) if t > 0 else 0.0
    save("cup", [ring(i / RATE) + 0.4 * ring(i / RATE - 0.085) for i in range(n)], 0.5)
    people_sounds(sec)
    ring_note(sec)
    print(f"{len(list(OUT.glob('*.wav')))} sounds")


if __name__ == "__main__":
    main()
