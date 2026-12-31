#!/bin/bash
# What a hundred years did to every hand's breadth of the mill hall's deck: tools/deck_plan.py, from the hall as it stands. Three minutes, no graphics card.
# Again whenever something that stands on that deck has moved or has another foot, or a heap has (tools/blender/heaps.py).
# GODOT and BLENDER = where they are, if they are not on the path. Then: godot --headless --path . --import
set -e
cd "$(dirname "$0")/.."
work="${TMPDIR:-/tmp}/skins"
mkdir -p "$work"
work="$(cd "$work" && (pwd -W 2>/dev/null || pwd))"
AAD_SANDBOX=1 PLACE=mill INTO="$work/mill.json" "${GODOT:-godot}" --headless --path . -s dev/tell.gd | grep pieces
"${BLENDER:-blender}" --background --factory-startup --python-exit-code 1 --python tools/blender/deck_feet.py -- "$work/mill.json" "$work/feet.npy" 2>&1 | grep -i "^wrote\|error" || true
python tools/deck_plan.py "$work/mill.json" "$work/feet.npy" assets/models/decks
