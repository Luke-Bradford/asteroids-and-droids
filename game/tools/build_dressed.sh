#!/bin/bash
# Give an older hall's pieces skins of their own, and work out the light in its air. Three to six minutes on an RTX 2080 Ti.
#   tools/build_dressed.sh [mill|commons|homes|shaft|melt] [skins|light]
# The shaft and the Pour (melt) have skins already (tools/build_skins.sh): only their light is worked out here.
# After skins, import before light: the last three are told from the game itself, which has to be able to load them.
# GODOT and BLENDER = where they are, if they are not on the path. Then: godot --headless --path . --import
set -e
cd "$(dirname "$0")/.."
here="$(pwd -W 2>/dev/null || pwd)"
place="${1:-mill}"
work="${TMPDIR:-/tmp}/skins"
mkdir -p "$work"
work="$(cd "$work" && (pwd -W 2>/dev/null || pwd))"
# What is seen of the homes names its own skins (tools/blender/berths.py, by tools/build_skins.sh): only their light is worked out here.
if [ "$place" = homes ]; then set -- homes light; fi
blend() { "${BLENDER:-blender}" --background --factory-startup --python-exit-code 1 --python "$@" 2>&1 | grep -i "^wrote\|error:\|page of\|mean" || true; }
AAD_SANDBOX=1 PLACE="$place" INTO="$work/$place.json" "${GODOT:-godot}" --headless --path . -s dev/tell.gd | grep pieces
read -r air sets < <(python - "$place" <<'P' | tr -d '\r'
import json, sys
p = json.load(open("halls/dress.json", encoding="utf8"))["halls"][sys.argv[1]]
print(p["air"].replace(" ", "|"), " ".join(p["sets"]))
P
)
if [ "$2" != light ]; then
	for name in $sets; do
		into="$here/assets/models/${name}_skins"
		mkdir -p "$into"
		pages="$(blend tools/blender/dress.py -- "assets/models/$name/$name.glb" "$work/$place.json" "$work/$name.blend" "$place" | tee /dev/stderr | sed -n 's/^wrote .*\.blend //p' | tr -d '\r')"
		blend tools/blender/bake.py -- "$work/$name.blend" - glb "$into"
		for page in $pages; do blend tools/blender/bake.py -- "$work/$name.blend" "$page" marks "$into"; done
	done
fi
if [ "$2" != skins ]; then blend tools/blender/place.py -- "$work/$place.json" "$here/assets/models/${sets%% *}_skins" ${air//|/ }; fi
