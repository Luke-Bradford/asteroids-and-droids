"""What shuts the three machine bays of the mill hall from above, behind the printer and the two grinders: seen from the walk that runs by eight metres up.
Sheet laid over angles, a cover to lift for whoever has to get at the back of the machine, and what has come down on it in a hundred years.

    blender --background --python tools/blender/lids.py -- lids.blend

FIXED: origin and size are the bays' own (fronts.py): x along the hull, z out from it into the hall, 0 on the deck. The walk above begins at z 0.85 or so,
nothing of this may come higher than 7.35: mill_hall.gd puts it where Give and Maw stand.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import fronts  # noqa: E402
from boards import M12  # noqa: E402
from fit import Raw  # noqa: E402
from fronts import HIGH, bead, flat, grab_bar, head, hinge, quarter, sheet, wall  # noqa: E402
from landing import finish  # noqa: E402
from shapes import at, start  # noqa: E402

PAGES = {
    "lid": (1024, ["BayLid"]),
}
AIR = ""  # no light of its own: tools/build_dressed.sh works out the whole hall's
STANDS = {"BayLid": [(-19.9, 0, 28, 90), (-19.9, 0, 36, 90), (-19.9, 0, 76, 90)]}
SIDE, BACK, NEAR = 3.86, -0.06, 1.90  # half as wide as the bay between the ring frames, the hull's plate, just behind the fronts' own top
TOP = HIGH + 0.012
UP = -90.0


def lid():
    p = Raw("BayLid")
    p.coat = {"hull": "fr_sand_low", "iron": "fr_frame"}
    # The hull behind it, up to the shelf that the walk's own wall stands on, and the ends against the ring frames.
    wall(p, "fr_frame", [(-SIDE, HIGH - 0.4, BACK), (SIDE, HIGH - 0.4, BACK), (SIDE, 8.02, BACK), (-SIDE, 8.02, BACK)], (0, 0, 1))
    wall(p, "fr_frame", [(-SIDE - 0.02, HIGH - 0.02, BACK), (SIDE + 0.02, HIGH - 0.02, BACK), (SIDE + 0.02, HIGH - 0.02, NEAR), (-SIDE - 0.02, HIGH - 0.02, NEAR)], (0, 1, 0))
    # Four sheets side by side, each folded down at its edges and held on the angles between them.
    edges = (-SIDE, -1.96, -0.02, 1.90, SIDE)
    for k, (a, b) in enumerate(zip(edges, edges[1:])):
        sheet(p, "fr_sand" if k == 2 else "fr_sand_low", a + 0.004, b - 0.004, -NEAR, -BACK - 0.03, 0, 0.018, 0.005, dents=((a + 0.8, -0.55, 0.30, 0.012),) if k in (1, 3) else (), step=0.24, seed=40 + k, where=at(0, TOP, 0, 0, UP))
    for x in edges[1:-1]:
        for z in (0.06, 0.34, 0.62, 0.90, 1.18, 1.46):
            for s in (-1, 1):
                head(p, at(x + s * 0.035, TOP, z), M12, "fr_bolt", 0.12)
    # Up the hull behind: stiffeners on it, welded, down to the lid.
    for x in (-3.0, -1.0, 1.0, 3.0):
        flat(p, "fr_frame", [(BACK, TOP + 0.002), (BACK + 0.16, TOP + 0.002), (BACK + 0.05, 7.98), (BACK, 7.98)], x, 0.010)
        bead(p, (x + 0.007, TOP + 0.002, BACK + 0.004), (x + 0.007, TOP + 0.002, BACK + 0.15), 0.0045, seed=round(x * 5) + 50)
    # The cover: a sheet on two hinges, two quarter-turns on its near side and a handle each side of the middle.
    sheet(p, "fr_sand_low", 0.36, 1.50, -0.80, -0.14, 0, 0.012, 0.002, step=0.2, seed=61, where=at(0, TOP + 0.016, 0, 0, UP))
    for x in (0.60, 1.26):
        hinge(p, at(x, TOP + 0.020, 0.135, 0, UP) @ at(0, 0, 0, 0, 0, 90))
        quarter(p, at(x, TOP + 0.017, 0.76, 0, UP), 40.0 if x > 1 else 0.0)
    grab_bar(p, at(0.93, TOP + 0.017, 0.66, 0, UP) @ at(0, 0, 0, 0, 0, 90), 0.24)
    return p.done()


def eyes():
    """Along the walk over them, looking down past its inner edge; and from the walk across the hall."""
    out = [(-19.9 + z, y, mz + d) for mz in (28, 36, 76) for z in (0.3, 0.8, 1.2, 1.7, 2.1) for y in (8.5, 9.2, 9.8) for d in (-3.6, -2.4, -1.2, 0, 1.2, 2.4, 3.6)]
    return [(x, -z, y) for x, y, z in out]


def main(out):
    start(soft=0.0015)
    fronts.marks_of("fronts")
    lid()
    finish(out, STANDS, ("BayLid",), PAGES, eyes(), {})


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
