class_name Story
extends RefCounted
## What can be read aboard, and what the other ship says. No cause of death is given.

const LOGS: Array[Dictionary] = [
	{"at": Vector2(2.75, 9.0), "name": "bunk radio", "text": "DECK LOG, OKAFOR\n\nThird night I have woken up and the whole deck is quiet. Not engines-off quiet. Everyone standing in the spine with the lights off, listening to the hull.\n\nAsked Ines what they were listening to. She said: \"You can't hear it?\"\n\nGoing to sleep in the bay with the droids."},
	{"at": Vector2(-2.0, 9.3), "name": "core terminal", "text": "SENSOR CORE, INES\n\nThe deep array is mine to break, so I broke it. If anyone asks, it was a power fault.\n\nIt was hearing too well. There is a signal in the belt on our own fleet code, and it knows our names. All of them. In the order we came aboard."},
	{"at": Vector2(-2.2, 17.6), "name": "forge slate", "text": "FORGE, SHIFT NOTE\n\nThe vein in the last rock was not in the assay. It cut like butter and it was warm. We put eleven tonnes through before anyone thought to ask why it was warm.\n\nI have kept a piece. I know I should not have kept a piece."},
	{"at": Vector2(1.6, 31.9), "name": "hold tally", "text": "ORE HOLD, TALLY\n\nCrew aboard: 14\nCrew aboard: 14\nCrew aboard: 15\nCrew aboard: 14\n\nWhoever is changing the count, stop. It is not funny."},
]
const HAIL := "OPEN CHANNEL\n\n\"...reading you. Say again. Reading you.\n\nThis is maintenance unit M-1 of the mining ship Harrow. I have the bridge. I restarted the reactor. I woke the others.\n\nThere is no crew here. I have been following your transponder for nineteen years.\n\nYour transponder says that you are the Harrow.\n\nPlease confirm. Which of us is M-1?\""


static func near(p: Vector2) -> int:
	for k in LOGS.size():
		if (LOGS[k].at as Vector2).distance_to(p) < 1.2: return k
	return -1
