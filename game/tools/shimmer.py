"""What shimmers as one drifts closer? python game/tools/shimmer.py <folder of name-00.png, name-01.png ...> [name]

From one picture to the next almost nothing should change. A point that goes up and then down again by a good step is a rail or an edge
that is there in one picture and gone in the next. Prints how many of the lit points do, and draws them in <name>-shimmer.png."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

folder = Path(sys.argv[1])
names = sys.argv[2:] or sorted({p.stem.rsplit("-", 1)[0] for p in folder.glob("*-00.png")})
for name in names:
    a = np.stack([np.asarray(Image.open(p).convert("L"), np.float32) for p in sorted(folder.glob(f"{name}-[0-9][0-9].png"))])
    d = np.diff(a, axis=0)
    # Up and down again within two pictures: a slow brightening as one comes nearer is no fault.
    back = np.minimum(np.abs(d[:-1]), np.abs(d[1:])) * (d[:-1] * d[1:] < 0)
    worst, lit = back.max(0), a.max(0) > 14
    print(f"{name:10s} of {lit.sum():7d} lit points: {(worst > 12)[lit].mean() * 100:5.2f}% waver by 12 of 255, {(worst > 30)[lit].mean() * 100:5.2f}% by 30, {(worst > 60)[lit].mean() * 100:5.2f}% by 60; mean {back.mean(0)[lit].mean():.3f}")
    Image.fromarray(np.clip(np.stack([a[0] * 0.4 + worst * 4, a[0] * 0.4, a[0] * 0.4], -1), 0, 255).astype(np.uint8)).save(folder / f"{name}-shimmer.png")
