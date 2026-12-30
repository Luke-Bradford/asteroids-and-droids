extends "res://tests/net_play.gd"
## Two who will not keep still, aboard one ship: whatever they do to it and to each other, it stays one ship. PART=wild; the rest as in net_play.gd,
## and AAD_SAVE=<a saved game> for the first, SEED=n. It needs no window.

const Hands := preload("res://tests/restless_hands.gd")
const ROUNDS := 4
const DEEDS := 24


func _host_wild() -> void: print("starts at: ", g.sim.aim()); await _open(); await _wild(1); await hear("off"); check(g.sim.aim().size() == 2, "there is still something to do")
func _guest_wild() -> void: await _aboard(true, false); await _wild(2); tell("off")


func _wild(who: int) -> void:
	var hands := Hands.new(self, int(OS.get_environment("SEED")) * 10 + who)
	for n in ROUNDS:
		for k in DEEDS: await hands.deed()
		for k in 8:
			if g.dream.lying() or g.sleeves.inside() or g.sighting: await tap(KEY_E); await idle(1.0)
		var me := "host" if _host else "guest"; var other := "guest" if _host else "host"; tell("%s rests %d" % [me, n]); await hear("%s rests %d" % [other, n], 120.0)
		var was := _failed; await _same("round %d" % n); if _failed > was: print("  did: ", " | ".join(hands.did.slice(-60)))
	print("was offered %s" % [hands.offered.keys()])
