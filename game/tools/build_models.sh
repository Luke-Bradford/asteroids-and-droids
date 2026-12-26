#!/bin/bash
# Build the halls and droids with Blender 5.3. BLENDER=<path to blender> if it is not on the path.
set -e
cd "$(dirname "$0")/.."
for m in mill_hall mill_props commons droids maw litter climber stalker rock_side intake throat sled stations wheels fire yards pour; do
	mkdir -p "assets/models/$m"
	"${BLENDER:-blender}" --background --factory-startup --python-exit-code 1 --python "tools/blender/$m.py" -- "$(pwd -W 2>/dev/null || pwd)/assets/models/$m/$m.glb" | grep -i "wrote\|error"
done
