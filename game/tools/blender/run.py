"""The line a sled keeps to in Mill Hall 4. numpy and nothing of Blender's: sled.py, track.py and tools/deck_plan.py all go by it.

mill/mill_sleds.gd and kit/run.gdshaderinc have the same numbers."""
import math

import numpy as np

LANE, FROM, BENDS, MEETS, TO = -6.3, 21.0, 80.0, 93.0, 95.3
TURN = 2 * math.atan2(-LANE, MEETS - BENDS)
ROUND = (MEETS - BENDS) / (2 * math.sin(TURN))
ARC = ROUND * TURN
LENGTH = (BENDS - FROM) + 2 * ARC + (TO - MEETS)
HEAD = (0.570, 0.630)  # a rail's, to either side of the middle; its middle is where a sled's shoes come down (sled.py's foot, mill_run.gd's GAP.z)
SLOT = (0.5235, 0.570)  # from the plate's cut edge to the rail


def on_run(s):
    """The place `s` metres along the run, x and z, and which way it goes there."""
    a = BENDS - FROM
    if s <= a:
        return LANE, FROM + s, 0.0
    if s <= a + ARC:
        t = (s - a) / ROUND
        return LANE + ROUND * (1 - math.cos(t)), BENDS + ROUND * math.sin(t), t
    if s <= a + ARC * 2:
        t = TURN - (s - a - ARC) / ROUND
        return -ROUND * (1 - math.cos(t)), MEETS - ROUND * math.sin(t), t
    return 0.0, MEETS + s - a - ARC * 2, 0.0


def near(x, z):
    """The other way about, for whole pictures: how far to one side of the run each place is, and how far along it."""
    a = BENDS - FROM
    one, two = np.hypot(x - LANE - ROUND, z - BENDS), np.hypot(x + ROUND, z - MEETS)
    d1, s1 = ROUND - one, a + ROUND * np.arctan2(z - BENDS, LANE + ROUND - x)
    d2, s2 = two - ROUND, a + ARC + ROUND * (TURN - np.arctan2(MEETS - z, x + ROUND))
    first = (x - LANE / 2) * math.sin(TURN) + (z - (BENDS + MEETS) / 2) * math.cos(TURN) < 0
    d = np.where(z < BENDS, x - LANE, np.where(z > MEETS, x, np.where(first, d1, d2)))
    return d, np.where(z < BENDS, z - FROM, np.where(z > MEETS, a + 2 * ARC + z - MEETS, np.where(first, s1, s2)))
