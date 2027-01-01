#!/bin/bash
# Build the rooms whose every piece has a skin of its own, and work out their light. About five minutes a room on an RTX 2080 Ti.
# BLENDER=<path to blender> if it is not on the path. For one step only: tools/build_skins.sh <room> <page> <marks|lamps|stair|folds|glb>
set -e
cd "$(dirname "$0")/.."
here="$(pwd -W 2>/dev/null || pwd)"
blend() { "${BLENDER:-blender}" --background --factory-startup --python-exit-code 1 --python "$@" 2>&1 | grep -i "wrote\|error\|page of" || true; }
work="${TMPDIR:-/tmp}/skins"
mkdir -p "$work"
work="$(cd "$work" && (pwd -W 2>/dev/null || pwd))"
if [ -n "$3" ]; then blend tools/blender/bake.py -- "$work/$1.blend" "$2" "$3" "$here/assets/models/$1"; exit; fi
[ -f assets/textures/crew_fleck/diff.jpg ] || python tools/fleck.py
[ -f assets/textures/commons_screed/diff.jpg ] || python tools/screed.py
[ -f assets/textures/kt_rolled/diff.jpg ] || python tools/crease.py
[ -f assets/textures/deck_tread/diff.jpg ] || python tools/rubble.py
for room in ${1:-wheel_room landing loose sides mills decks seats fronts over lids boards carried repair hauler climb plant shaft melt casting dray mess aft kettle_out berths quarters vault commons_deck airlock ward sitter parasol_deck ward_shell parasol_left weigh_house forty_room sock coats watch through lamps}; do
	blend "tools/blender/$room.py" -- "$work/$room.blend"
	blend tools/blender/bake.py -- "$work/$room.blend" - glb "$here/assets/models/$room"
	air="$(sed -n 's/^AIR = "\([^"]*\)".*/\1/p' "tools/blender/$room.py")"
	# What has no air of its own stands in a hall that has: tools/build_dressed.sh mill light.
	light="$(sed -n 's/^LIGHT = "\([^"]*\)".*/\1/p' "tools/blender/$room.py")"; airy="$light"; light="${light:-lamps stair}"
	# What says itself what throws light in it has that in its air, and no pages of it.
	# A line FOLDS = "..." names those of its pages that have cloth on them.
	cloth="$(sed -n 's/^FOLDS = "\([^"]*\)".*/\1/p' "tools/blender/$room.py")"
	kinds="marks"; if [ -n "$air" ] && [ -z "$airy" ]; then kinds="marks $light"; fi
	pages="$(sed -n '/^PAGES.*}/{p;q;};/^PAGES/,/^}/p' "tools/blender/$room.py" | grep -o '"[a-z0-9]*": *[0-9([]' | cut -d'"' -f2)"
	[ -n "$pages" ] || { echo "error: no pages found in $room.py"; exit 1; }
	for page in $pages; do
		for what in $kinds; do blend tools/blender/bake.py -- "$work/$room.blend" "$page" "$what" "$here/assets/models/$room"; done
		case " $cloth " in *" $page "*) blend tools/blender/bake.py -- "$work/$room.blend" "$page" folds "$here/assets/models/$room";; esac
	done
	# A line BLOOM says that iron has settled on it, all of it out of one pot.
	if grep -q '^BLOOM' "tools/blender/$room.py"; then for page in $(sed -n '/^PAGES/,/^}/s/^ *"\([a-z0-9]*\)":.*/\1/p' "tools/blender/$room.py"); do blend tools/blender/bloom.py -- "$work/$room.blend" "$page" "$here/assets/models/$room"; done; fi
	if [ -n "$air" ]; then for what in $light; do blend tools/blender/air.py -- "$work/$room.blend" "$what" "$here/assets/models/$room" $air; done; fi
done
