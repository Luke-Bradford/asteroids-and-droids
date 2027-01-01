#!/bin/bash
# by_eye.sh <folder> "<go>" : one go in a game that dev/by_eye.gd has standing still. Says which pictures to look at and what was heard.
# With two playing, a go waits for the other's: if it says so, ask again with "" in place of a go.
cd "$1" || exit 1; last=$(ls [0-9][0-9][0-9].txt | tail -1); n=$(printf '%03d' $((10#${last%.txt} + 1)))
[ -n "$2" ] && printf '%s' "$2" > ask.new && mv ask.new ask.txt
for k in $(seq ${WAITS:-480}); do [ -f "$n.txt" ] && break; sleep 0.25; done
[ -f "$n.txt" ] || { echo "no answer yet: the game may have stopped, or the other player is still thinking"; exit 1; }
here=$(pwd -W 2>/dev/null || pwd); [ -f "$n-way.png" ] && echo "on the way: $here/$n-way.png"; echo "now:        $here/$n.png"; echo "heard:"; sed 's/^/  /' "$n.txt"; echo
