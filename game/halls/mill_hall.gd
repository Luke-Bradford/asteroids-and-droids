class_name MillHall
extends Hall
## The mill hall: 40 metres wide, 96 long, 32 high. Modelled in Blender by
## tools/blender/mill_hall.py, put together and lit here.

const BAY := 8.0
const BAYS := 12
const LEVEL := 8.0
const MILLS: Array[float] = [30.0, 54.0, 78.0]
const MILL_X := 3.0
var banks: Array[Array] = []
var drums: Array[Node3D] = []
func build(with_power := true) -> void:
	powered = with_power; filth = 1.0; _load("res://assets/models/mill_hall/mill_hall.glb"); _shell(); _walks(); _machines(); _lights()


func _shell() -> void:
	for k in BAYS + 1: put("Frame", Vector3(0, 0, k * BAY))
	for k in BAYS:
		var z := (k + 0.5) * BAY
		put("Deck", Vector3(0, 0, z)); put("Crown", Vector3(0, 0, z))
		for s: float in [-1.0, 1.0]:
			put("WallLower%d" % ((k + int(s > 0)) % 3), Vector3(s * 19.9, 0, z), -90 * s); put("WallUpper%d" % ((k * 2 + int(s > 0)) % 3), Vector3(s * 19.9, 0, z), -90 * s)
			var open := s < 0 and k in [1, 2, 4, 5, 7, 8, 10]
			var slope := put("ShoulderWindow" if open else "ShoulderSolid", Vector3(s * 20.0, 19.0, z))
			# Up the slope, facing in and down.
			var up := Vector3(-s * 8.0, 11.0, 0).normalized(); var along := Vector3(0, 0, s); slope.basis = Basis(along, up, along.cross(up))
	put("EndWall", Vector3(0, 0, BAYS * BAY - 0.4), 180); put("EndWall", Vector3(0, 0, 0.4), 0)


func _walks() -> void:
	for k in 5: put("Platform", Vector3(-16 + k * 8, LEVEL, 3.4))
	for k in 10:
		if k != 1: put("Railing", Vector3(-18 + k * 4, LEVEL, 5.8))
	put("Stairs", Vector3(-14.0, LEVEL, 5.9))
	for s: float in [-1.0, 1.0]:
		for k in 22: put("Catwalk", Vector3(s * 18.45, LEVEL, 7.9 + k * 4), -90 * s)
	# Bridges across, between the mills.
	for z: float in [43.0, 67.0]:
		for k in 8: put("Catwalk", Vector3(-14.8 + k * 4.0 + 0.8, LEVEL + 6.0, z)); put("Railing", Vector3(-14.8 + k * 4.0 + 0.8, LEVEL + 6.0, z + 0.05))


func _machines() -> void:
	for z in MILLS:
		put("MillBase", Vector3(MILL_X, 1.2, z)); drums.append(put("MillDrum", Vector3(MILL_X, 7.4, z), 0, true)); drums[-1].rotation.x = z; put("Stator", Vector3(MILL_X, 7.4, z))
		if powered: _small(Vector3(MILL_X + 2.4, 12.6, z - 5.0), Color(0.3, 0.85, 1.0), 2.5, 7.0); _small(Vector3(MILL_X - 1.4, 3.0, z - 6.4), Color(0.3, 0.85, 1.0), 2.5, 7.0)
	for k in BAYS: put("Belt", Vector3(MILL_X - 10.4, 14.0, (k + 0.5) * BAY))
	put("Crane", Vector3(0, 24.0, 44)); put("Hook", Vector3(-4, 23.4, 44))
	put("Cabin", Vector3(18.4, LEVEL, 38), -90)
	put("Grinder", Vector3(-13.6, 0, 21.0), 180)
	for k in 2: var r := put("Roller", Vector3(-13.6, 1.95, 21.0 + (k - 0.5) * 0.84), 0, true); r.rotation.x = k * 0.5
	put("Flood", Vector3(-9.8, 0.0, 18.2), 215); put("Flood", Vector3(-16.6, 0.0, 17.6), 150)
	if powered: _small(Vector3(-10.4, 1.4, 18.6), Color(1.0, 0.88, 0.72), 4.0, 8.0); _small(Vector3(-15.8, 1.2, 17.8), Color(1.0, 0.88, 0.72), 2.5, 7.0)
	for k in 3: put("Bin", Vector3(-15.2 + k * 1.6, 0, 23.4), k * 7 - 6)
	for d: Array in [[Vector3(-9, LEVEL, 0.95), 0], [Vector3(9, LEVEL, 0.95), 0], [Vector3(19.6, 0, 20), -90], [Vector3(-19.6, 0, 36), 90], [Vector3(19.6, 0, 68), -90], [Vector3(-19.6, LEVEL, 60), 90]]: put("Door", d[0], d[1])
	for c: Array in [[Vector3(15.5, 0, 15), 8], [Vector3(16.6, 0, 16.6), 80], [Vector3(15.4, 0.98, 15.1), 20], [Vector3(-16.5, 0, 44), 4], [Vector3(-16.3, 0, 45.4), -8], [Vector3(14.6, 0, 58), 30]]: put("Crate", c[0], c[1])
	put("Lockers", Vector3(12.8, LEVEL, 1.3))
	# A century of spillage: under every chute, along the walls, wherever nobody swept.
	for z in MILLS:
		put("Heap0", Vector3(MILL_X - 9.6, 0, z + 2.6), z); put("Spill", Vector3(MILL_X - 11.5, 0, z - 2.4), z * 2); put("Spill", Vector3(MILL_X + 1.5, 0, z - 6.8), z); put("Heap1", Vector3(MILL_X + 6.4, 0, z - 6.4), z * 3)
	for k in BAYS:
		for s: float in [-1.0, 1.0]:
			put("Drift", Vector3(s * 17.0, 0, (k + 0.5) * BAY + s), 90 + (k * 37) % 24 - 12)
			if k % 3 == int(s > 0): put("Heap1", Vector3(s * 16.2, 0, (k + 0.2) * BAY), k * 50)
			if k % 4 == 2: put("Spill", Vector3(s * 13.0, 0, (k + 0.6) * BAY), k * 70)
	for k in BAYS: put("Swag%d" % (k % 3), Vector3(0, 28.6 - (k % 2), (k + 0.5) * BAY), 180 * (k % 2))
	for k in 3: _painted("%d" % (k + 1), Vector3(MILL_X - 5.0, 2.6 + 0.0, MILLS[k] - 4.45), 180, 1.7)
	_painted("MILL HALL", Vector3(0, 13.0, 0.62), 0, 1.4); _painted("4", Vector3(-4.0, 9.6, BAYS * BAY - 0.95), 180, 6.0); _painted("ORE", Vector3(4.2, 9.6, BAYS * BAY - 0.95), 180, 3.0)
	for k in 4: _painted("F%d" % (k * 3 + 1), Vector3(-19.62, 6.8, 4 + k * 24), 90, 0.9)


func _lights() -> void:
	for k in BAYS:
		var bank: Array = []; var z := (k + 0.5) * BAY
		for s: float in [-1.0, 1.0]:
			put("LightBar", Vector3(s * 9.0, 26.0, z))
			if (k + int(s > 0)) % 2 == 0: continue
			var l := SpotLight3D.new(); l.position = Vector3(s * 9.0, 25.8, z); l.rotation_degrees.x = -90; l.spot_angle = 47; l.spot_range = 34; l.spot_attenuation = 0.7; l.spot_angle_attenuation = 1.4; l.light_color = Color(1.0, 0.90, 0.76); l.light_energy = 34.0; l.light_volumetric_fog_energy = 0.7; l.shadow_enabled = true; l.light_size = 0.3; l.visible = powered; add_child(l); bank.append(l)
		banks.append(bank)
		# Bulkhead lamps under the walkways: warm, small, one to a frame.
		if k % 2 == 0 or not powered: continue
		for s: float in [-1.0, 1.0]:
			_small(Vector3(s * 18.0, LEVEL - 0.6, z), Color(1.0, 0.74, 0.48), 3.0, 9.0)
	for d: Vector3 in [Vector3(-9, LEVEL + 2.6, 1.6), Vector3(9, LEVEL + 2.6, 1.6), Vector3(19.0, 2.6, 20), Vector3(-19.0, 2.6, 36), Vector3(19.0, 2.6, 68), Vector3(-19, LEVEL + 2.6, 60)]: _small(d, Color(1.0, 0.68, 0.40), 3.0, 7.0)
	if powered: _small(Vector3(16.6, LEVEL + 2.2, 38), Color(1.0, 0.70, 0.42), 5.0, 9.0)
	# Work lights clamped to the rails, one to each end of each mill, thrown across the machine.
	for z in MILLS:
		for s: float in [-1.0, 1.0]:
			for side: float in [-1.0, 1.0]:
				var at := Vector3(s * 16.85, LEVEL + 1.05, z + side * 6.0); var f := put("Flood", at); f.look_at_from_position(at, Vector3(MILL_X + s * 5.0, at.y, z), Vector3.UP, true)
				if not powered: continue
				var l := SpotLight3D.new(); l.position = at + Vector3(-s * 0.2, 0.35, 0); l.spot_angle = 42; l.spot_range = 26; l.spot_attenuation = 0.8; l.light_color = Color(1.0, 0.86, 0.68); l.light_energy = 13.0; l.light_volumetric_fog_energy = 0.3; l.shadow_enabled = side > 0; add_child(l); l.look_at(Vector3(MILL_X + s * 4.0, 5.0, z))
	for z in MILLS: _small(Vector3(MILL_X + 1.0, 2.6, z + 10.5), Color(0.72, 0.88, 1.0), 6.0 if powered else 0.0, 10.0)


func probes() -> void:
	for k in 3:
		var p := ReflectionProbe.new(); p.position = Vector3(-6, 11, 16 + k * 32); p.size = Vector3(40, 34, 34); p.origin_offset = Vector3(0, 0, 0); p.box_projection = true; p.interior = true; p.max_distance = 80; p.intensity = 1.0; p.update_mode = ReflectionProbe.UPDATE_ONCE; p.enable_shadows = true; p.ambient_mode = ReflectionProbe.AMBIENT_DISABLED; add_child(p)


