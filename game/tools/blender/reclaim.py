"""Stand-in for the reclaim bay: plain blocks of the agreed sizes."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from shapes import Piece, at, export, start  # noqa: E402

start()
p = Piece("Shredder")
for s in (-1, 1):
    p.box("liner", at(s * 1.8, 2.1, 0), (0.6, 4.2, 4.6))
p.box("liner", at(0, 3.35, 0), (3.0, 1.7, 4.6))
p.box("liner", at(0, 1.2, 1.95), (3.0, 2.4, 0.7))
p.box("screen", at(2.11, 1.55, 1.45), (0.02, 0.32, 0.5))
p.done()
p = Piece("Rotor")
p.lathe("steel", at(0, 0, 0, 0, 0, 90), [(0, -1.38), (0.42, -1.38), (0.42, 1.38), (0, 1.38)], 8)
p.done()
p = Piece("ReclaimBelt")
p.box("frame", at(0, 0.15, -4.8), (2.7, 0.3, 5.2))
p.box("steel", at(0, 0.17, -7.9, 0, -19.3), (2.6, 0.04, 1.06))
p.box("line", at(-1.38, 0.6, -4.8), (0.12, 0.5, 5.2))
p.box("line", at(1.38, 0.41, -4.8), (0.12, 0.12, 5.2))
p.done()
p = Piece("BeltTop")
for k in range(29):
    p.box("rubber", at(0, 0.33, -7.6 + k * 0.2), (2.6, 0.04, 0.18))
p.done()
p = Piece("Flap")
p.box("rubber", at(0, -1.02, 0), (0.47, 2.05, 0.02))
p.done()
p = Piece("Silos")
for z in (-1.65, -0.55, 0.55, 1.65):
    p.lathe("liner", at(0, 0.5, z), [(0, 0), (0.5, 0.3), (0.5, 2.4), (0, 2.8)], 24)
p.done()
p = Piece("SiloFill")
p.box("lamp", at(0, 0.5, 0), (0.03, 1.0, 0.1), 0)
p.done()
for n, a, b in (("FeedPipe", (-1.3, 3.0, 7.5), (0.2, 0.2, 0.2)), ("WallPipe", (-3.4, 3.5, 2.6), (3.8, 0.3, 0.3))):
    p = Piece(n)
    p.box("pipe", at(*a), b)
    p.done()
p = Piece("Printer")
p.box("liner", at(0, 0.45, 0), (2.2, 0.9, 1.3))
p.box("liner", at(0, 1.6, -0.5), (2.2, 1.6, 0.3))
p.box("liner", at(0, 2.5, 0), (2.2, 0.2, 1.3))
p.done()
export(sys.argv[sys.argv.index("--") + 1])
