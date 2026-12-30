extends "res://tests/mill_play.gd"
## Somebody who will not keep still, in the real game and at any point of the story.
## It needs no window, so a dozen can run side by side. With KEEP=folder tests/whole.gd leaves a game there for each thing the ship asks for.
## AAD_SANDBOX=1 AAD_QUALITY=0 AAD_SAVE=folder/20.save SEED=1 godot --headless --fixed-fps 30 --path game -s tests/restless_play.gd

const Hands := preload("res://tests/restless_hands.gd")
const Rules := preload("res://tests/restless.gd")
const DEEDS := 220
var hands: Hands


func _initialize() -> void:
	OS.add_logger(_errors); await process_frame; g = (load("res://mill/mill.tscn") as PackedScene).instantiate(); root.add_child(g); current_scene = g
	while not g.ready_to_play: await process_frame
	hands = Hands.new(self, int(OS.get_environment("SEED"))); await frames(20); if not g.playing: g._resume()
	print("starts at: ", g.sim.aim())
	for k in DEEDS:
		await hands.deed()
		if not _is_well(k): break
	print("looked at %s" % [hands.looked.keys()]); print("was offered %s" % [hands.offered.keys()])
	check(_errors.count == 0, "no script or shader errors"); print("RESTLESS PLAYED, %d failed, ends at: %s" % [_failed, g.sim.aim()]); quit(1 if _failed or _errors.count else 0)


## In one piece, somewhere, with something to do; and all of it can be put away and taken up.
func _is_well(k: int) -> bool:
	var fine := g.body.position.is_finite() and g.camera.global_transform.is_finite() and _errors.count == 0 and g.sim.aim().size() == 2
	if k % 20 == 19: g.keep(); var d: Variant = JSON.parse_string(JSON.stringify(g.sim.save())); if not MillSim.new().restore(d): fine = false; print("  it cannot be taken up again, for %s" % [Rules._spoils(d)])
	if not fine: check(false, "after %s" % [" | ".join(hands.did.slice(-24))])
	return fine
