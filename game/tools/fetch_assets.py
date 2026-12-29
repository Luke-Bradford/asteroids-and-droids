"""Fetch the public-domain (CC0) models and textures the game uses from Poly Haven and ambientCG.

Run from anywhere: python game/tools/fetch_assets.py
Files already present are kept. Only the standard library is needed, but install Pillow
(pip install pillow) for the whole library: without it the ambientCG sets keep separate
ao/rough/metal files instead of one arm.jpg, and the masks made from other maps are left out.

Each set is a folder in assets/textures: diff (colour), nor (OpenGL normal), arm (occlusion,
roughness, metalness in red, green, blue), and disp and alpha where there is one.
"""

import hashlib
import io
import json
import sys
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    Image = None

API = "https://api.polyhaven.com/files/"
HEADERS = {"User-Agent": "asset-fetch/1.0"}
ASSETS = Path(__file__).resolve().parent.parent / "assets"

MODELS = """
moon_rock_02 moon_rock_03 moon_rock_05 moon_rock_07
""".split()

TEXTURES = """
metal_plate metal_plate_02 blue_metal_plate green_metal_rust rusty_metal_02
rubber_tiles moon_meteor_01
rock_boulder_cracked concrete_floor_painted fabric_leather_02 dark_rock rock_ground
""".split()
# Seen from arm's length, over whole cliffs.
SHARP = {"dark_rock", "rock_ground"}
MAPS = {"Diffuse": "diff", "nor_gl": "nor", "arm": "arm"}

# The ship's surfaces, at 2K and with their heights.
SURFACES = """
concrete_floor_worn_001 hangar_concrete_floor
rusty_metal_sheet rusty_metal_03 rusty_metal_04 rust_coarse_01
cracked_concrete
""".split()
# Its heights show a brick wall behind the steel.
NO_HEIGHT = {"rusty_metal_sheet"}

# ambientCG publishes no checksums, so these were taken from the archives that were looked at.
AMBIENTCG_URL = "https://ambientcg.com/get?file={}_2K-JPG.zip"
AMBIENTCG = {
    # Paint
    "Plastic018B": "189085f3e072c07ad615c98ef41dbe3ff5d711ae805c6715ce578439dad967d4",
    "Paint004": "939e16b5a1ac58ea869691b3d6fc8ecf8ef92c36ab8349af5a9afbf09e00c6f8",
    "PaintedMetal012": "e52b3753c4739e225d14dd5ec8d8875d2c6c28bbffad372764c18d83210c9761",
    # Bare, cast, galvanised and first-rusted metal; tarnished and green copper
    "Metal055A": "f3d4d3e7b5fbe47ee311f760b22d81fbd677a824f04c2c93a9d9aaa57fc4614f",
    "Metal009": "6f79f53d5073e65707c5765316fa9257f4604e1790093be5a51ed8226761a7f0",
    "Metal038": "9c4cd701a53ea208decbc160bcae71e204f6d518e442f6dfcf9d4c9e2af712bf",
    "Metal037": "b25c8aba8e5524418416b1f12d7b9ff56e3ca1721347faf84db008860f362905",
    "Metal046B": "b10bffa3d74ce925ee12b9425b077609a1775e1aeebdc2dab2a750c55b882521",
    "Metal024": "eebb0dc8f80e66841a95542017be841ce9d7776513e7c573a5da68b10fc589d2",
    "Metal047B": "f0a7f7df3f6c647cba6f285c4339c5ab14e0837569b5ad849cbfa5ea6afac492",
    "Metal058C": "1ecd289f86c758d92e243c2f29a9b15eb704fea108728e8acd3d260d3ece3f46",
    # Tread plate, perforated plate
    "DiamondPlate009": "3fa38a3fec40043c5112ac03168a55deb8374f8be80921f9ad20b4a33bf8c3bc",
    "DiamondPlate008C": "0c7afb58ec80b3d46af307099451e1bc71c643c7b2ba2d45c7d69663d8d3f909",
    "MetalWalkway014": "9dc3d2cb2a57ddc2e994a4fea7fa3d0a51ba6da8a331ae9acfb744d2894110bd",
    # Rubber, webbing, quilted blanket, felt lagging, fibre winding
    "Rubber004": "dc1566f645f6ef7853bb3a3e7a15ef450edbb90cbd471c6097d44cd04521bea0",
    "Fabric063": "3b8287ca8e4e9029f84edb189a5ff6d66bda1639ec2eb05257b6141e0c9b070c",
    "Fabric048": "01ab981cdcc096cfcd506bbbff39410a37c7e788ee9480d691429f13aa64873a",
    "Fabric043": "38082b84cb59c563e51626a7c30b25dd244ee549f80f48ba35162a1a0233ed8a",
    "Fabric004": "3ffdf20e88d13efd41bcee85ec3fa0fb9b2efee9a39849320c296e427a9234b2",
    # Decals: leaks and runs
    "Leaking004": "a6e50453f1a4f1b2df0836d83870bd94be160bdcfe6fc8389a7b6c9f62f2c97b",
    "Leaking006": "7ffeb85ae39da98f4f03a9255d0f36da456ff9b31664a88c6fcff62f6da95258",
    "Leaking010B": "1c937b5cbb64bbc42b37df787c9808e77afa7e9f09746a95326edc52f0fae693",
    "Leaking010C": "4743676a06955f743ae2bd4282006fca166c2dc0fd00c172584341123231c59d",
    "Leaking011C": "495bfc1e7076871e7fc04cd77e1d85a8c9f74af081d74ce106081733f201bf6b",
    "SurfaceImperfections010": "7f8b549f749f99fb53f4cbd5d85aab8f7036fa208ad37f9051e4ea1be25aee4a",
    # Decals: rust, chipped paint, broken floor coat
    "Metal053B": "4e80b36de7159e6fdd61648289faef3c7e015bb2025a9211f7864fb1650042ab",
    "Metal055B": "35c5b3127907da6c2f41acf23769ee3605ab2de3c4f1c4f71936d7db9e8ba4dd",
    "Metal041B": "5930fb7ed48e2e0ba4bd3749b689d966d0c7dc09a833e0f434a74d2acc92b024",
    "Metal056B": "1f8f89c5f87022d9e0f1a52cfb52226690dadfd4140f34e01d3dd6956cc4dad8",
    "Rust001": "371ec310cab90799005b97803c0c80a43d65be6a45f1a83f403234a9e6aa7d1c",
    "PaintedMetal010": "9b37a09c20e7874635bccdfd2cb51aa7aa49d513297e31357bcf7ad15d1b2e12",
    "AsphaltDamageSet001": "92f4a778897924dfbd560347cd5b7d4e14fa1e7448d9816273ed41fae015d031",
    # Decals: people, tape, floor paint, screw heads
    "Fingerprints004": "c4c1a53397c4d37c51eecbd3c1dff370ffbf65b63e30a799c22941af53f370c3",
    "SurfaceImperfections004": "45408cc2ab1b476a9433da43e63e2dcb011e003eb802a46b5d6cb749274cd268",
    "Smear001": "363660e2144a6355adbbbcd115623ad691ae2cc365fbe71b3319d3d3d9993538",
    "Smear005": "62022e57cb92b6ceb528ac5d8b057facb8e73fc437a4d191e2ebe1a90ec3d084",
    "Tape001": "045fd7c82a8059293604a57a0f1ea7e7bf3afdd336a9b4e51568b7aee495c0a1",
    "Tape006": "3c7a7ba817029932aaac30fbb7ab5790f0e581f043ce905ef6acfc288733f73b",
    "RoadLines004": "eb64e72b75769d1e439fd443fd50ba830100cc3b4f5af909307b82a199727eb8",
    "RoadLines022C": "1c94ea82db3a9f0f04300e660db912ab21410baf55303f3845e30c05fd33e1e7",
    "RoadLines029C": "d9088cf0df27a2644f61c42b80faecfcf67187dc2a56fcf94f8e107a9dc204b7",
    "ScrewSet001": "5db3b13f7b9c2c49d5247b9844f1027a89f552c845292a5a010f2140969d6d39",
}
# Of these only the mask and the normal are wanted: they are laid over the surfaces above.
AMBIENTCG_MASKS = {
    # Scratches, wipes, grease
    "Scratches003": "66aef696840f67016a8d67cc3a0c7a346783d326d4d1aa53fed0d81f42fdd86d",
    "Scratches004": "25af29f67a54526c3b646fcec55467dcdcf5283c4a992d617f2557082968f8b8",
    "Smear007": "22fdbe0919195f0bc377cf73676f38ed9c795f8bbe0cb1ce95db5561a9e39295",
    "Smear002": "13693db964caf6fd47b89871809e297963d5788cbfab7feeabffb05cb3f72376",
    # Finger marks, water, grime, dust
    "Fingerprints007": "4215d9d3d995aaa7a4b45715f474a36d214f7f9527f995628dc057e4d9bc1090",
    "Fingerprints009": "da8ba866fd6a2d9cbcb4b7acffd242b2e9ee9d6225de8d30c3c34f12f6db2c83",
    "SurfaceImperfections001": "8fe9edfcd99c8d3d3e0a04c4246c0c69f36aa17b03982d808aa79b6da0bc8bd2",
    "SurfaceImperfections003": "11675d43dcc2ae0c2c886ae1c67ae5bd29fa704ab81a45cfb8918133745835c0",
    "SurfaceImperfections008": "e9cfc89f919a2e6b4a58935fb286b1ce58ddc16a8b7ec05ce55097fc96b3ba5c",
    "SurfaceImperfections012": "047ca20836fdedcca638142c6a9a7aaeb18a3d5bf34e3ddc3b46fbaec65dbcd3",
    "SurfaceImperfections014": "01f4d0d863ad6219b7ff2cd3d1aaf75819b05d340f02c43655caa6218cc140e4",
    # Paint worn to the metal
    "PaintedMetal002": "c95fc5a065582deded194e7bc4d9592706b58aa0259110989931ec8f8ad1a9a0",
    "PaintedMetal004": "2ebc9feab92e00aa026d538b5ad068d573258eb4509245efb67eb29583d574fa",
}
AMBIENTCG_MAPS = {
    "Color": "diff",
    "NormalGL": "nor",
    "AmbientOcclusion": "ao",
    "Roughness": "rough",
    "Metalness": "metal",
    "Displacement": "disp",
    "Opacity": "alpha",
}
# Masks made out of another map: the value that is clear, then the value that is solid.
ALPHA_FROM = {
    # Rust is where the metal is not.
    "Metal053B": ("metal", 0.75, 0.15),
    "Metal055B": ("metal", 0.75, 0.15),
    "Metal041B": ("metal", 0.85, 0.2),
    "Metal056B": ("metal", 0.75, 0.15),
    # Rust in the chips, and dirt in the cracks, is rougher than what is round it.
    "PaintedMetal010": ("rough", 0.55, 0.7),
    "cracked_concrete": ("rough", 0.8, 0.95),
    "Smear001": ("rough", 0.0, 0.9),
    "Smear002": ("rough", 0.0, 0.9),
}
LARGEST_MAP = 64_000_000


def get(url: str) -> bytes:
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def save(url: str, md5: str, path: Path) -> int:
    if path.exists() and hashlib.md5(path.read_bytes()).hexdigest() == md5:
        return 0
    data = get(url)
    if hashlib.md5(data).hexdigest() != md5:
        raise ValueError(f"checksum mismatch: {url}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return len(data)


def pack_arm(ao: bytes | None, rough: bytes, metal: bytes | None) -> bytes:
    green = Image.open(io.BytesIO(rough)).convert("L")
    red = Image.open(io.BytesIO(ao)).convert("L") if ao else Image.new("L", green.size, 255)
    blue = Image.open(io.BytesIO(metal)).convert("L") if metal else Image.new("L", green.size, 0)
    return jpeg(Image.merge("RGB", (red, green, blue)))


def make_alpha(name: str, source: "Image.Image") -> bytes:
    _, clear, solid = ALPHA_FROM[name]
    steps = [(value / 255 - clear) / (solid - clear) for value in range(256)]
    return jpeg(source.convert("L").point([round(255 * min(max(s, 0), 1)) for s in steps]))


def jpeg(image: "Image.Image") -> bytes:
    out = io.BytesIO()
    image.save(out, "JPEG", quality=95, subsampling=0)
    return out.getvalue()


def read_maps(name: str, archive: bytes) -> dict[str, bytes]:
    with zipfile.ZipFile(io.BytesIO(archive)) as pack:
        for member in pack.namelist():
            if ".." in member or ":" in member or "\\" in member or member.startswith("/"):
                raise ValueError(f"unexpected path in {name}: {member}")
        maps = {}
        for key, short in AMBIENTCG_MAPS.items():
            member = f"{name}_2K-JPG_{key}.jpg"
            if member in pack.namelist():
                if pack.getinfo(member).file_size > LARGEST_MAP:
                    raise ValueError(f"too large: {member}")
                maps[short] = pack.read(member)
    return maps


def fetch_ambientcg(name: str, sha256: str, mask_only: bool) -> int:
    folder = ASSETS / "textures" / name
    # Says which archive, and with which recipe, the files beside it were made.
    recipe = [sha256, mask_only, bool(Image), ALPHA_FROM.get(name)]
    stamp = folder / ".source.json"
    if stamp.exists():
        made = json.loads(stamp.read_text())
        if made["recipe"] == json.loads(json.dumps(recipe)) and all(
            (folder / file).exists() and (folder / file).stat().st_size == size
            for file, size in made["files"].items()
        ):
            return 0
    archive = get(AMBIENTCG_URL.format(name))
    if hashlib.sha256(archive).hexdigest() != sha256:
        raise ValueError(f"checksum mismatch: {name}; look at the new files before trusting them")
    maps = read_maps(name, archive)
    if Image and name in ALPHA_FROM:
        maps["alpha"] = make_alpha(name, Image.open(io.BytesIO(maps[ALPHA_FROM[name][0]])))
    if mask_only:
        maps = {short: maps[short] for short in ("nor", "alpha") if short in maps}
    elif Image and "rough" in maps:
        maps["arm"] = pack_arm(maps.pop("ao", None), maps.pop("rough"), maps.pop("metal", None))
    folder.mkdir(parents=True, exist_ok=True)
    for short in ("arm", *AMBIENTCG_MAPS.values()):
        if short in maps:
            (folder / f"{short}.jpg").write_bytes(maps[short])
        else:
            (folder / f"{short}.jpg").unlink(missing_ok=True)
    files = {f"{short}.jpg": len(data) for short, data in maps.items()}
    stamp.write_text(json.dumps({"recipe": recipe, "files": files}))
    return len(archive)


def fetch_surface(name: str) -> int:
    files = json.loads(get(API + name))
    folder = ASSETS / "textures" / name
    wanted = MAPS if name in NO_HEIGHT else MAPS | {"Displacement": "disp"}
    total = 0
    for key, short in wanted.items():
        item = files[key]["2k"]["jpg"]
        total += save(item["url"], item["md5"], folder / f"{short}.jpg")
    if Image and name in ALPHA_FROM and (total or not (folder / "alpha.jpg").exists()):
        rough = Image.open(folder / "arm.jpg").getchannel("G")
        (folder / "alpha.jpg").write_bytes(make_alpha(name, rough))
    return total


def jobs_for(kind: str, name: str) -> list[tuple[str, str, Path]]:
    files = json.loads(get(API + name))
    if kind == "model":
        entry = files["gltf"]["1k"]["gltf"]
        root = ASSETS / "models" / name
        jobs = [(entry["url"], entry["md5"], root / f"{name}.gltf")]
        for relative, item in entry["include"].items():
            target = (root / relative).resolve()
            if root.resolve() not in target.parents:
                raise ValueError(f"unexpected path in {name}: {relative}")
            jobs.append((item["url"], item["md5"], target))
        return jobs
    return [
        (item["url"], item["md5"], ASSETS / "textures" / name / f"{short}.jpg")
        for key, short in MAPS.items()
        if (item := files.get(key, {}).get("2k" if name in SHARP else "1k", {}).get("jpg"))
    ]


def main() -> int:
    wanted = [("model", n) for n in MODELS] + [("texture", n) for n in TEXTURES]
    failed = []
    with ThreadPoolExecutor(12) as pool, ThreadPoolExecutor(4) as sets:
        plans = [(n, pool.submit(jobs_for, k, n)) for k, n in wanted]
        saves = []
        for name, plan in plans:
            try:
                saves += [(name, pool.submit(save, *job)) for job in plan.result()]
            except Exception as error:  # noqa: BLE001 - report every failure, then exit 1
                failed.append(f"{name}: {error!r}")
        library = [(n, sets.submit(fetch_surface, n)) for n in SURFACES]
        for table, mask_only in ((AMBIENTCG, False), (AMBIENTCG_MASKS, True)):
            library += [
                (n, sets.submit(fetch_ambientcg, n, digest, mask_only))
                for n, digest in table.items()
            ]
        total = 0
        for name, item in saves + library:
            try:
                total += item.result()
            except Exception as error:  # noqa: BLE001
                failed.append(f"{name}: {error!r}")
    print(f"{len(saves)} files and {len(library)} sets, {total / 1e6:.0f} MB downloaded")
    if not Image:
        print("No Pillow: ao, rough and metal kept apart, and no alpha for " + " ".join(ALPHA_FROM))
    print("\n".join(failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
