"""Draws mill/frost.png, the frost on the cold windows: python tools/frost.py <out.png>, from game/. Needs Pillow.

Frost feathers grow up the glass from many seeds, all at once. Each puts out barbs, and barbs of their own, and stops where it meets
another, as real ones do. White is thick ice, black is bare glass.
"""
import math
import random
import sys

from PIL import Image

W, H, MANY, STEP = 384, 1216, 120, 5
r = random.Random(3)
ice, owner = bytearray(W * H), [0] * (W * H)


def dot(x, y, v, who):
    """Lays ice, unless another feather is there already. Says whether the way is still free."""
    i, j = int(x), int(y)
    if not (0 <= i < W and 0 <= j < H):
        return True
    k = j * W + i
    if owner[k] not in (0, who):
        return False
    owner[k] = who
    ice[k] = max(ice[k], v)
    return True


def line(x, y, a, long, v, who):
    for k in range(int(long)):
        if not dot(x, y, int(v * (1 - 0.55 * k / long)), who):
            return
        x, y = x + math.cos(a), y - math.sin(a)


class Feather:
    def __init__(self, who, x, y):
        self.who, self.x, self.y = who, x, y
        self.a, self.bend = math.pi / 2 + r.uniform(-0.6, 0.6), r.uniform(-0.0022, 0.0022)
        self.long, self.v = r.uniform(120, 330), r.randint(165, 255)
        self.full, self.k, self.stopped = self.long * r.uniform(0.26, 0.42), 0, False

    def barb(self, s):
        part = min(1.0, self.k / self.long)
        reach = self.full * (1 - part) ** 0.8 * min(1.0, 0.35 + part * 5) * r.uniform(0.75, 1.1)
        b, x, y = self.a + s * r.uniform(0.85, 1.0), self.x, self.y
        for m in range(int(reach)):
            if not dot(x, y, int(self.v * (0.85 - 0.45 * m / reach)), self.who):
                return
            if m % 4 == 2:
                line(x, y, b - s * 0.75, (reach - m) * 0.30, self.v * 0.55, self.who)
                line(x, y, b + s * 0.75, (reach - m) * 0.18, self.v * 0.45, self.who)
            x, y, b = x + math.cos(b), y - math.sin(b), b - s * 0.004

    def grow(self):
        for _ in range(STEP):
            free = dot(self.x, self.y, self.v, self.who) and dot(self.x + 1, self.y, self.v, self.who)
            if not free or self.k >= self.long:
                self.stopped = True
                return
            self.x, self.y, self.a, self.k = self.x + math.cos(self.a), self.y - math.sin(self.a), self.a + self.bend, self.k + 1
        self.barb(-1)
        self.barb(1)


feathers = [Feather(k + 1, r.uniform(0, W), H * (1.05 - k / MANY * 1.03) + r.uniform(-20, 20)) for k in range(MANY)]
while not all(f.stopped for f in feathers):
    for f in feathers:
        if not f.stopped:
            f.grow()
Image.frombytes("L", (W, H), bytes(ice)).save(sys.argv[1], optimize=True)
