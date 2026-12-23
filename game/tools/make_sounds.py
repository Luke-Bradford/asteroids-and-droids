"""Make the game's sounds from scratch, so there is nothing to license.

Run: python game/tools/make_sounds.py
"""

import math
import random
import struct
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


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sec = lambda s: int(RATE * s)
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
    print(f"{len(list(OUT.glob('*.wav')))} sounds")


if __name__ == "__main__":
    main()
