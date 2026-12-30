class_name Controls
extends RefCounted
## Which key or button does what. The player can change any of it, and everything that names a
## key on screen asks here. A binding is a key's place on the keyboard, or minus a mouse button.

## id: [what it does, in a word or two, and what it starts as]
const ACTIONS := {
	"forward": ["Forward", [KEY_W]], "back": ["Back", [KEY_S]], "left": ["Left", [KEY_A]], "right": ["Right", [KEY_D]], "hurry": ["Hurry", [KEY_SHIFT]], "hop": ["Hop, throw", [KEY_SPACE]],
	"hands": ["Take, drop", [-MOUSE_BUTTON_LEFT]], "cut": ["Cut", [-MOUSE_BUTTON_RIGHT, KEY_Q]], "use": ["Use", [KEY_E]], "stow": ["Stow", [KEY_F]], "lamp": ["Lamp", [KEY_L]], "listen": ["Listen", [KEY_R]], "knock": ["Knock", [KEY_T]], "aim": ["What next", [KEY_TAB]],
}
const MOUSE := {MOUSE_BUTTON_LEFT: "LMB", MOUSE_BUTTON_RIGHT: "RMB", MOUSE_BUTTON_MIDDLE: "MMB", MOUSE_BUTTON_XBUTTON1: "M4", MOUSE_BUTTON_XBUTTON2: "M5"}
## These keep their meaning whatever else is changed.
const FIXED: Array[int] = [KEY_ESCAPE, KEY_1, KEY_2, KEY_3, KEY_4, KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT]
var binds := {}


func _init() -> void: reset()
func reset() -> void: for id: String in ACTIONS: binds[id] = (ACTIONS[id][1] as Array).duplicate()


## The binding an event is, or 0.
static func code_of(e: InputEvent) -> int:
	if e is InputEventKey: return e.physical_keycode
	if e is InputEventMouseButton and MOUSE.has(e.button_index): return -e.button_index
	return 0


func is_for(e: InputEvent, id: String) -> bool: var c := code_of(e); return c != 0 and c in binds[id]


func down(id: String) -> bool:
	for c: int in binds[id]: if (Input.is_physical_key_pressed(c) if c > 0 else Input.is_mouse_button_pressed(-c)): return true
	return false


## Give an action a new key. Whatever had that key takes the old one in exchange.
func bind(id: String, code: int) -> bool:
	if code == 0 or code in FIXED or not ACTIONS.has(id): return false
	var old: Array = binds[id]
	for other: String in binds:
		if other == id or code not in binds[other]: continue
		(binds[other] as Array).erase(code); if (binds[other] as Array).is_empty(): binds[other] = [old[0]]
	binds[id] = [code]; return true


## What is printed on that key, on this keyboard.
static func key_name(code: int) -> String:
	if code < 0: return MOUSE.get(-code, "?")
	var there := DisplayServer.keyboard_get_label_from_physical(code) if DisplayServer.get_name() != "headless" else KEY_NONE
	return OS.get_keycode_string(there if there != KEY_NONE else code)


func named(id: String) -> String: return key_name(binds[id][0])


func store(f: ConfigFile) -> void: for id: String in binds: f.set_value("keys", id, binds[id])


## A settings file can be edited by hand: anything odd in it leaves that key as it was, and if two
## actions end up on one key they all go back to how they started.
func restore(f: ConfigFile) -> void:
	for id: String in ACTIONS:
		var v: Variant = f.get_value("keys", id, null)
		if v is Array and v.size() in [1, 2] and v.all(func(c: Variant) -> bool: return c is int and c != 0 and c not in FIXED and (c > 0 or MOUSE.has(-c))): binds[id] = v.duplicate()
	var seen := {}
	for id: String in binds:
		for c: int in binds[id]:
			if seen.has(c): reset(); return
			seen[c] = true
