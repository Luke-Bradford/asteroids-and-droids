#!/bin/bash
# Build the rooms whose every piece has a skin of its own, and work out their light. About five minutes a room on an RTX 2080 Ti.
# BLENDER=<path to blender> if it is not on the path. For one step only: tools/build_skins.sh <room> <page> <marks|lamps|stair|glb>
set -e
cd "$(dirname "$0")/.."
here="$(pwd -W 2>/dev/null || pwd)"
blend() { "${BLENDER:-blender}" --background --factory-startup --python-exit-code 1 --python "$@" 2>&1 | grep -i "wrote\|error\|page of" || true; }
work="${TMPDIR:-/tmp}/skins"
mkdir -p "$work"
work="$(cd "$work" && (pwd -W 2>/dev/null || pwd))"
if [ -n "$3" ]; then blend tools/blender/bake.py -- "$work/$1.blend" "$2" "$3" "$here/assets/models/$1"; exit; fi
for room in ${1:-wheel_room}; do
	blend "tools/blender/$room.py" -- "$work/$room.blend"
	blend tools/blender/bake.py -- "$work/$room.blend" - glb "$here/assets/models/$room"
	for page in $(sed -n '/^PAGES/,/^}/s/^ *"\([a-z]*\)":.*/\1/p' "tools/blender/$room.py"); do
		for what in marks lamps stair; do blend tools/blender/bake.py -- "$work/$room.blend" "$page" "$what" "$here/assets/models/$room"; done
	done
	air="$(sed -n 's/^AIR = "\(.*\)".*/\1/p' "tools/blender/$room.py")"
	for what in lamps stair; do blend tools/blender/air.py -- "$work/$room.blend" "$what" "$here/assets/models/$room" $air; done
done
