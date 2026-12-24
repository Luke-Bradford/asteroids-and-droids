extends "res://dev/drum_stills.gd"
## Pictures of the run and the sleds, warm and cold. AAD_SANDBOX=1 SHOTS=<folder> [ONLY=..] godot -s dev/sled_stills.gd

func _initialize() -> void:
	await wake(); var s := g.sim
	await shot("sa1-off", Vector3(-4.0, 0, 22.0), Vector3(-1.0, 0.3, 25.0)); await shot("sa2-door", Vector3(-2.6, 0, 91.0), Vector3(0.0, 0.3, 93.9)); await shot("sa3-aisle", Vector3(-6.3, 0, 20.0), Vector3(-6.0, 0.2, 30.0)); await shot("sa4-bend", Vector3(-7.6, 0, 80.0), Vector3(-2.0, 0.2, 92.0)); await shot("sa5-rack", Vector3(6.4, 0, 22.0), Vector3(4.6, 0.6, 24.8))
	var n := s.add("Flask", Vector3.ZERO); s.pour("car2", n); s.sleds.along = 13.0; await wait(260); await shot("sb1-hangs", Vector3(-8.7, 0, 32.4), Vector3(-6.3, 0.25, 34.0)); await shot("sb2-under", Vector3(-8.2, 0, 34.0), Vector3(-6.4, 0.1, 34.2)); await shot("sb3-long", Vector3(-7.6, 0, 27.4), Vector3(-5.6, 0.8, 36.0)); quit()
