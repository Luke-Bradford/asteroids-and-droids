"""What goes into a build: writes the list of raw scans the game itself never names into export_presets.cfg, so that they stay out of it.

They are only there for the painting tools (tools/age.py, tools/blender/). Run it from game/ after a texture is taken into use or out of it:
    python tools/pack_list.py
Two presets are kept alike: "Windows" is what a player gets, "Proof" is the same with the tests and dev/ in it, to play the scenes out of the pack itself:
    godot --headless --path . --export-pack Proof <file.pck>
    godot --headless --main-pack <file.pck> -s res://tests/<name>.gd
"""
import os
import re

PRESETS = "export_presets.cfg"
SCANS = "assets/textures"
NOT_THE_GAME = ("/.godot", "/tests", "/dev", "/tools", "/build", "/assets")
ALWAYS = {"Windows": ["tests/*", "dev/*", "tools/*", "build/*"], "Proof": ["tools/*", "build/*"]}


def told() -> str:
    """Everything the game says, in which a scan it uses is named."""
    said = []
    for at, _, names in os.walk("."):
        if any(part in at.replace("\\", "/") for part in NOT_THE_GAME):
            continue
        for name in names:
            if name.endswith((".gd", ".gdshader", ".gdshaderinc", ".json", ".tscn", ".tres")):
                with open(os.path.join(at, name), encoding="utf-8", errors="ignore") as f:
                    said.append(f.read())
    return "\n".join(said)


def main() -> None:
    said = told()
    spare = [n for n in sorted(os.listdir(SCANS)) if os.path.isdir(f"{SCANS}/{n}") and not re.search(rf"(?<!\w){re.escape(n)}(?!\w)", said)]
    with open(PRESETS, encoding="utf-8", newline="") as f:
        text = f.read()
    for preset, always in ALWAYS.items():
        line = ", ".join(always + [f"{SCANS}/{n}/*" for n in spare])
        text, done = re.subn(rf'(name="{preset}"\r?\n(?:(?!\[).*\r?\n)*?exclude_filter=)"[^"]*"', lambda m, to=line: f'{m[1]}"{to}"', text, count=1)
        if not done:
            raise SystemExit(f"no preset {preset}")
    with open(PRESETS, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    print(f"{len(spare)} scans stay out: {' '.join(spare)}")


if __name__ == "__main__":
    main()
