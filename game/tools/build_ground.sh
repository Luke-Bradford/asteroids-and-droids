#!/bin/bash
# The ground of the Parasol: quilt over a grit shield, and a steel road. BLENDER=<path to blender> if it is not on the path.
#     tools/build_ground.sh <folder with the fonts> [cloth|quilt|plan|shapes]
# cloth: four panels are sewn down and left to settle (ten minutes each); quilt: their pages; plan: what a hundred years did; shapes: all of it laid.
# With nothing named, all four, one after another. What is worked out on the way stays in TMPDIR/ground. tools/build_skins.sh has no part in it.
set -e
cd "$(dirname "$0")/.."
here="$(pwd -W 2>/dev/null || pwd)"; out="$here/assets/models/parasol_ground"; fonts="$1"; what="${2:-cloth quilt plan shapes}"
work="${TMPDIR:-/tmp}/ground"; mkdir -p "$work" "$out"; work="$(cd "$work" && (pwd -W 2>/dev/null || pwd))"
blend() { "${BLENDER:-blender}" --background --factory-startup --python-exit-code 1 --python "$@" 2>&1 | grep -i "wrote\|error\|triangles" || true; }
for w in $what; do case $w in
	cloth) for k in A B C D; do blend tools/blender/parasol_cloth.py -- "$work" $k; done;;
	quilt) python tools/parasol_quilt.py "$work" "$out";;
	plan) python tools/parasol_plan.py "$out" "$fonts";;
	shapes) blend tools/blender/parasol_ground.py -- "$work/ground.blend"; blend tools/blender/bake.py -- "$work/ground.blend" - glb "$out";;
esac; done
