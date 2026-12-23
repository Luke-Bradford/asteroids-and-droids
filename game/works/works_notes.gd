class_name WorksNotes
extends RefCounted
## What the crew left. None of it says what killed them.

const NOTES: Array[Dictionary] = [
	{"at": Vector3(-8.6, 0, 23.3), "name": "dock tally", "text": "DOCK 7, CHALKED ON THE WALL\n\nM-1  M-2  M-3  M-4\n\nThree of the names are crossed out. Beside yours somebody has written, in a careful hand:\n\n\"Leave this one. It asked me if I was all right.\""},
	{"at": Vector3(-3.7, 0, 34), "name": "bench carving", "text": "SCRATCHED INTO THE BENCH\n\nDay 2,190. Ines says we have never once been further than nine hundred metres from each other in six years, and that it is the loneliest she has ever been.\n\nI said look up. She said there is no up, it's a ceiling."},
	{"at": Vector3(28.4, 0, 85), "name": "mess noticeboard", "text": "MESS, DECK CREW\n\nPLACES: 14\n\nUnderneath, in different pens:\n\nWho laid fifteen?\nNot me.\nNot me.\nSomebody lays it every night. It is always warm when we clear it."},
	{"at": Vector3(16.8, 0, 91), "name": "workshop ledger", "text": "WORKSHOP, OKAFOR\n\nPulled every fuse on Main Street myself. Cut the feed to the annex. Broke the catwalk with the crane, and God forgive me it took three goes.\n\nIf you are reading this and you are a person: put it back how you found it. Leave the crusher off.\n\nIf you are not a person, then I suppose you will do as you were built to."},
	{"at": Vector3(-12.6, 0, 153), "name": "gallery log", "text": "CRUSHER HALL, LAST SHIFT\n\nSlab 4471 in the jaws. Stopped at first bite. Load cell says the rock is hollow, or was.\n\nInes went down on the line to look. She was gone nine minutes. She came up and would not say, and asked for the lights off."},
]
const JAWS := "IN THE JAWS\n\nThe plates close, open, close. A face of slab 4471 the size of a house shears away.\n\nThere is hull metal inside it. It has been in there longer than the rock has been rock: folded, fused, threaded with ore like a fossil. Paint has survived in the creases.\n\nYou can read most of a name.\n\nHARROW\n\nBelow it is a dock number, seven, and a row of four small marks. Three are crossed out.\n\nThe fourth says M-1."


static func near(p: Vector3) -> int:
	for k in NOTES.size():
		if (NOTES[k].at as Vector3).distance_to(p) < 1.9: return k
	return -1
