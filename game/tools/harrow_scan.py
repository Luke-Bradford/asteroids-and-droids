"""Mix three CC0 scans of worn paint into the one that lies over the outside of the *Harrow*: red how pale, green how rough, both about a half.

python game/tools/harrow_scan.py <folder with PaintedMetal012, PaintedMetal002 and Paint004 of ambientcg.com, each unpacked in a folder of its own>
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

FROM, OUT, SIZE = Path(sys.argv[1]), Path(__file__).resolve().parent.parent / "assets/textures/harrow/scan.jpg", 1024


def scan(name, kind):
    """What is fine in it; what is broad is taken out, for it would show each time it came round again."""
    img = Image.open(next((FROM / name).glob(f"*_{kind}.jpg"))).convert("L").resize((SIZE, SIZE), Image.LANCZOS)
    a = np.asarray(img, np.float32) / 255
    broad = Image.fromarray(np.tile((a * 255).astype(np.uint8), (3, 3))).filter(ImageFilter.GaussianBlur(90))
    d = a - np.asarray(broad, np.float32)[SIZE:2 * SIZE, SIZE:2 * SIZE] / 255
    return np.clip(0.5 + d / (d.std() * 6), 0, 1)


pale = scan("PaintedMetal012", "Color") * 0.5 + scan("PaintedMetal002", "Color") * 0.3 + scan("Paint004", "Roughness") * 0.2
rough = scan("PaintedMetal012", "Roughness") * 0.4 + scan("Paint004", "Roughness") * 0.6
both = np.stack([np.clip((pale - 0.5) * 1.5 + 0.5, 0, 1), np.clip((rough - 0.5) * 1.3 + 0.5, 0, 1), np.full_like(pale, 0.5)], -1)
Image.fromarray((both * 255).astype(np.uint8)).save(OUT, quality=92)
print("wrote", OUT)
