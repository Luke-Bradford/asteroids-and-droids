"""Fetch the public-domain (CC0) models and textures the game uses from Poly Haven.

Run from anywhere: python game/tools/fetch_assets.py
Files already present are kept. Only the standard library is needed.
"""

import hashlib
import json
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

API = "https://api.polyhaven.com/files/"
HEADERS = {"User-Agent": "asset-fetch/1.0"}
ASSETS = Path(__file__).resolve().parent.parent / "assets"

MODELS = """
modular_industrial_pipes_01 modular_airduct_circular_01 modular_airduct_rectangular_01
modular_electric_cables modular_pipes security_camera_01 security_camera_02 power_box_01
utility_box_01 utility_box_02 metal_tool_chest tool_cart industrial_storage_cart
vintage_spacecraft_instrument industrial_caged_sconce caged_hanging_light
mounted_fluorescent_lights barrel_03 propane_tank fire_alarm korean_fire_extinguisher_01
old_military_compressor portable_generator steel_frame_shelves_01 vintage_radio_transceiver
overhead_crane ladder_sectioned_01 exterior_aircon_unit metal_toolbox plastic_crate_03
old_military_crate ammo_box flood_lights BarberShopChair_01 retro_multimeter
industrial_microscope old_gas_mask Drill_01 crowbar_01
moon_rock_01 moon_rock_02 moon_rock_03 moon_rock_04 moon_rock_05 moon_rock_06 moon_rock_07
""".split()

TEXTURES = """
metal_plate metal_plate_02 blue_metal_plate green_metal_rust rusty_painted_metal rusty_metal_02
metal_grate_rusty rubber_tiles rusty_metal_grid box_profile_metal_sheet moon_meteor_01
moon_meteor_02 rock_boulder_cracked concrete_floor_painted fabric_leather_02
""".split()
MAPS = {"Diffuse": "diff", "nor_gl": "nor", "arm": "arm"}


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
        if (item := files.get(key, {}).get("1k", {}).get("jpg"))
    ]


def main() -> int:
    wanted = [("model", n) for n in MODELS] + [("texture", n) for n in TEXTURES]
    failed = []
    with ThreadPoolExecutor(12) as pool:
        plans = [(n, pool.submit(jobs_for, k, n)) for k, n in wanted]
        saves = []
        for name, plan in plans:
            try:
                saves += [(name, pool.submit(save, *job)) for job in plan.result()]
            except Exception as error:  # noqa: BLE001 - report every failure, then exit 1
                failed.append(f"{name}: {error!r}")
        total = 0
        for name, item in saves:
            try:
                total += item.result()
            except Exception as error:  # noqa: BLE001
                failed.append(f"{name}: {error!r}")
    print(f"{len(saves)} files, {total / 1e6:.0f} MB downloaded")
    print("\n".join(failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
