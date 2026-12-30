extends RefCounted
## The hands of somebody who will not keep still: goes up to anything, looks at it, and leans on every key.
## Lent to whichever play wants them: tests/restless_play.gd alone, tests/restless_pair.gd two aboard one ship.

const KEYS: Array[String] = ["forward", "back", "left", "right", "hurry", "hop", "cut", "stow", "lamp", "listen", "knock", "aim"]
var luck := RandomNumberGenerator.new()
var did: Array[String] = []
var looked := {}
var offered := {}
## The play whose keys, eyes and feet these are. It may walk into another hall in between, so it is always asked which.
var p: SceneTree


func _init(play: SceneTree, chance: int) -> void: p = play; luck.seed = chance
## SAY=1 tells each deed before it is done: the last one told is what the game never came back from.
func _does(what: String) -> void: did.append(what); if OS.has_environment("SAY"): printerr("  %.1f %s" % [p.g.sim.time, what])
func any(a: Array) -> Variant: return a[luck.randi() % a.size()]


func deed() -> void:
	await _goes_up_to_something(); looked[p.g.look.get("what", "")] = true; for w: Array in p.g.hud.keys: offered[w[1]] = true
	for j in luck.randi_range(1, 4): await _leans()


## Beside a thing, a machine, or wherever it was, a little way off, and looking at it.
func _goes_up_to_something() -> void:
	var g: MillGame = p.g; if g.dream.lying() or g.sleeves.inside() or g.sighting: return
	var at := g.body.position + Vector3(luck.randf_range(-3, 3), 1.0, luck.randf_range(-3, 3)); var what := "about"
	match luck.randi() % 4:
		0, 1: if not g.things.is_empty(): var n: int = any(g.things.keys()); at = (g.things[n] as Node3D).global_position; what = "%s %d" % [g.sim.items[n].kind, n]
		2: var m: String = any(MillMap.MACHINES.keys()); at = MillMap.place(m, Vector3(luck.randf_range(-1, 1), luck.randf_range(0.6, 1.6), 0.0)); what = m
	_does("to " + what)
	if what != "about": var off := Vector3.FORWARD.rotated(Vector3.UP, luck.randf() * TAU) * luck.randf_range(0.8, 1.8); await p.put(at + off + Vector3(0, -0.4 if luck.randf() < 0.5 else 0.2, 0))
	await p.face(at)


## One thing done with the hands, the feet or the keys, for as long as it takes or not long enough.
func _leans() -> void:
	var g: MillGame = p.g; var long: float = any([0.05, 0.05, 0.3, 1.0, 3.0]) as float
	match luck.randi() % 7:
		0: _does("click"); await p.click()
		1: _does("hold %.2f" % long); p.button(true); await p.idle(long); if luck.randf() < 0.5: g.yaw += luck.randf_range(-0.4, 0.4); g.pitch = clampf(g.pitch + luck.randf_range(-0.3, 0.3), -1.4, 1.4); await p.idle(0.4)
		2, 3: await _taps("use")
		4: await _taps(any(KEYS) as String, long)
		5: var c: Key = any([KEY_1, KEY_2, KEY_3, KEY_4, KEY_TAB, KEY_UP, KEY_DOWN, KEY_ENTER, KEY_ESCAPE]); _does(OS.get_keycode_string(c)); await p.tap(c)
		6: _does("walks"); g.yaw = luck.randf() * TAU; p.key(KEY_W, true); await p.idle(long); p.key(KEY_W, false)
	p.button(false); if not g.playing: g._resume(); await p.frames(3)


func _taps(name: String, long := 0.05) -> void: var c: Key = Controls.ACTIONS[name][1].back(); _does("%s %.2f" % [name, long]); p.key(c, true); await p.idle(long); p.key(c, false); await p.frames(3)
