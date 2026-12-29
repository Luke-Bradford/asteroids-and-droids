"""Pack what a hundred years did to everything into one texture, four masks to a dot, so that a skin need look only once.

python game/tools/age.py        after fetch_assets.py. Writes assets/marks/age.png
Red: where paint has been knocked off. Green: hairlines. Blue: blotches. Alpha: hands, breath and wiping.
"""
from pathlib import Path

from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent.parent / "assets"
MASKS = ("PaintedMetal004", "Scratches003", "SurfaceImperfections001", "SurfaceImperfections003")


def mask(name):
    return ImageOps.autocontrast(Image.open(HERE / "textures" / name / "alpha.jpg").convert("L").resize((2048, 2048)), cutoff=(0, 0.3))


if __name__ == "__main__":
    Image.merge("RGBA", [mask(name) for name in MASKS]).save(HERE / "marks" / "age.png")
