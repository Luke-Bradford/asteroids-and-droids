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


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sec = lambda s: int(RATE * s)
    n = sec(5)
    rumble, air = noise(n, 0.012), noise(n, 0.25)
    save("hum", loop([rumble[i] * 5 + 0.16 * tone(50, i / RATE) + 0.08 * tone(100.4, i / RATE) + 0.05 * tone(151, i / RATE) + air[i] * 0.05 for i in range(n)], sec(0.8)), 0.6)
    n = sec(3)
    rumble = noise(n, 0.03)
    save("engine", loop([rumble[i] * 4 * (1 + 0.3 * tone(3, i / RATE)) + 0.3 * tone(38, i / RATE) for i in range(n)], sec(0.5)), 0.7)
    n = sec(2)
    hiss = noise(n, 0.5)
    save("laser", loop([(tone(110, i / RATE) + 0.6 * tone(221, i / RATE) + 0.4 * tone(443 + 6 * tone(7, i / RATE), i / RATE)) * (0.8 + 0.2 * tone(23, i / RATE)) * 0.4 + hiss[i] * 0.25 for i in range(n)], sec(0.3)), 0.6)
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
    print(f"{len(list(OUT.glob('*.wav')))} sounds")


if __name__ == "__main__":
    main()
