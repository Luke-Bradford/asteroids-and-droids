#!/bin/bash
# Build the halls and droids with Blender 5.3. BLENDER=<path to blender> if it is not on the path.
set -e
cd "$(dirname "$0")/.."
# Every script here draws one model, but for those that hold what the others share and the rooms that have skins of their own (build_skins.sh).
for m in $(cd tools/blender && ls *.py | sed "s/\.py$//" | grep -vx "commons_deck\|parts\|shapes\|fit\|seen\|pages\|bake\|wheel_room\|landing\|loose\|sides\|mills\|decks\|heaps\|deck_feet\|seats\|fronts\|over\|lids\|boards\|carried\|repair\|hauler\|climb\|shaft\|melt\|plant\|dray\|mess\|aft\|kettle_out\|kettle_hold\|ends\|air\|place\|dress\|hullkit\|hullbake\|hullnear\|ring_guard\|tom_home\|berths\|quarters\|vault\|airlock"); do
	mkdir -p "assets/models/$m"
	"${BLENDER:-blender}" --background --factory-startup --python-exit-code 1 --python "tools/blender/$m.py" -- "$(pwd -W 2>/dev/null || pwd)/assets/models/$m/$m.glb" | grep -i "wrote\|error"
done
