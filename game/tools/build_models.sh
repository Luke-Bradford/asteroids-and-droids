#!/bin/bash
# Build the halls and droids with Blender 5.3. BLENDER=<path to blender> if it is not on the path.
set -e
cd "$(dirname "$0")/.."
# Every script here draws one model, but for the two that hold what the others share.
for m in $(cd tools/blender && ls *.py | sed "s/\.py$//" | grep -vx "parts\|shapes"); do
	mkdir -p "assets/models/$m"
	"${BLENDER:-blender}" --background --factory-startup --python-exit-code 1 --python "tools/blender/$m.py" -- "$(pwd -W 2>/dev/null || pwd)/assets/models/$m/$m.glb" | grep -i "wrote\|error"
done
