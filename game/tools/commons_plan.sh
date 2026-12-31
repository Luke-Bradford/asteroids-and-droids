#!/bin/bash
# What a hundred years did to every hand's breadth of the commons' floor: tools/commons_plan.py, from the room as it stands. Two minutes, no graphics card.
# Again whenever something that stands on that floor has moved or has another foot.
# GODOT = where it is, if it is not on the path. Then: godot --headless --path . --import
set -e
cd "$(dirname "$0")/.."
work="${TMPDIR:-/tmp}/skins"
mkdir -p "$work"
work="$(cd "$work" && (pwd -W 2>/dev/null || pwd))"
AAD_SANDBOX=1 PLACE=commons INTO="$work/commons.json" "${GODOT:-godot}" --headless --path . -s dev/tell.gd | grep pieces
python tools/commons_plan.py "$work/commons.json" assets/models/commons_deck
