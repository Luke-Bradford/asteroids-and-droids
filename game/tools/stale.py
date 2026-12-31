"""Pages painted for another drawing of the same room: after a redraw every page has to be baked again, and one that was not shows as hard dark shapes
on walls that nothing throws. In a page that fits, hardly a face reads a spot nothing was painted on: only a few big ones, shut in where nobody
looks, are as black as bare page. So faces are counted, not metres.
    python tools/stale.py [assets/models/<set> ...]     every set by default; prints set, page, % of its faces that read bare page; ends 1 if any is stale"""
import json, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
MOST = 2.0  # per cent of the faces
LEAST = 6.0  # dots: smaller faces than this may be missed by any page
KINDS = {5126: "<f4", 5123: "<u2", 5125: "<u4", 5121: "u1", 5122: "<i2", 5120: "i1"}


def meshes(path):
    f = path.read_bytes()
    n = struct.unpack("<I", f[12:16])[0]
    g, b = json.loads(f[20:20 + n]), f[28 + n:]
    def acc(i):
        a = g["accessors"][i]
        v = g["bufferViews"][a["bufferView"]]
        c = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        return np.frombuffer(b, KINDS[a["componentType"]], a["count"] * c, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, c)
    for m in g.get("meshes", []):
        for p in m["primitives"]:
            at = p["attributes"]
            name = g["materials"][p["material"]]["name"] if "material" in p else ""
            if "TEXCOORD_1" in at and "indices" in p and not name.startswith("mark"):
                i = acc(p["indices"]).reshape(-1, 3)
                yield m["name"], acc(at["TEXCOORD_1"]).astype("f8")[i]


bad = False
for folder in [Path(a) for a in sys.argv[1:]] or sorted(Path("assets/models").iterdir()):
    told = folder / f"{folder.name}.json"
    glb = folder / f"{folder.name}.glb"
    if not told.exists() or not glb.exists():
        continue
    on = {k: v[0] for k, v in json.loads(told.read_text()).get("pieces", {}).items()}
    lost, whole = {}, {}
    pages = {}
    for name, uv in meshes(glb):
        page = on.get(name) or on.get(name.split(".")[0])
        file = folder / f"{page}_marks.png"
        if not page or not file.exists():
            continue
        if page not in pages:
            pages[page] = np.asarray(Image.open(file).convert("RGB")).max(2)
        px = pages[page]
        q = np.clip((uv.mean(1) * px.shape[0]).astype(int), 0, px.shape[0] - 1)
        a, b = (uv[:, 1] - uv[:, 0]) * px.shape[0], (uv[:, 2] - uv[:, 0]) * px.shape[0]
        big = np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) / 2 > LEAST
        lost[page] = lost.get(page, 0) + int((px[q[:, 1], q[:, 0]][big] == 0).sum())
        whole[page] = whole.get(page, 0) + int(big.sum())
    for page in lost:
        share = 100 * lost[page] / max(whole[page], 1)
        bad |= share > MOST
        print(f"{'STALE' if share > MOST else 'fits '} {folder.name:14} {page:12} {share:6.2f} %", flush=True)
sys.exit(bad)
