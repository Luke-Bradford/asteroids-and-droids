extends SceneTree
## A cable dragged about among solid things. godot --headless --path game -s tests/rope.gd
var good := 0
var wrong := 0
var place := Node3D.new()
func ok(yes: bool, what: String) -> void:
	if yes: good += 1
	else: wrong += 1; print("FAIL ", what)

func _solid(size: Vector3, at: Vector3) -> void:
	MillSolid.box(place, size, at)

## Drag the far end along a path at a walk. Returns the worst it was stretched.
func _drag(r: MillRope, path: Array[Vector3], pace := 3.3) -> float:
	var worst := 0.0; var space := root.world_3d.direct_space_state; var here := (r.held[1] as Transform3D).origin
	for p in path:
		while here.distance_to(p) > 0.01:
			here = here.move_toward(p, pace / 60.0); r.hold(1, Transform3D(Basis.IDENTITY, here)); r.step(1.0 / 60.0, space); worst = maxf(worst, r.strain())
			for q in r.at: if q.y < -0.05: ok(false, "through the floor at %s" % q); return 9.0
	return worst

func _rope(long: float, a: Vector3, b: Vector3) -> MillRope:
	var r := MillRope.new(); root.add_child(r); r.setup(long, a, b); r.hold(0, Transform3D(Basis.IDENTITY, a)); r.hold(1, Transform3D(Basis.IDENTITY, b))
	for k in 90: r.step(1.0 / 60.0, root.world_3d.direct_space_state)
	return r

func _initialize() -> void:
	root.add_child(place); await process_frame
	_solid(Vector3(60, 1, 60), Vector3(0, -0.5, 0))
	# A bin with thin sides, right where the cable must be pulled across.
	for s: float in [-1.0, 1.0]: _solid(Vector3(1.6, 1.0, 0.05), Vector3(0, 0.5, 2.4 + s * 0.6)); _solid(Vector3(0.05, 1.0, 1.25), Vector3(s * 0.8, 0.5, 2.4))
	_solid(Vector3(1.8, 0.05, 0.08), Vector3(0, 0.98, 1.76))
	await physics_frame; await physics_frame
	var r := _rope(15.0, Vector3(0, 0.55, 0), Vector3(0.6, 1.1, 0.6)); var bad := _drag(r, [Vector3(0.1, 1.15, 3.6), Vector3(0.1, 1.15, 9.0)] as Array[Vector3]); ok(bad < 1.03, "slack comes over a bin: stretched to %.3f" % bad); r.free()
	r = _rope(15.0, Vector3(6, 0.55, 0), Vector3(6.6, 1.1, 0.6)); bad = _drag(r, [Vector3(6, 1.15, 12.0)] as Array[Vector3]); ok(bad < 1.03, "and across open floor: %.3f" % bad); bad = _drag(r, [Vector3(6, 1.15, 16.5)] as Array[Vector3]); ok(bad > 1.03, "but it does end: %.3f" % bad); r.free()
	print("ROPE %d good, %d wrong" % [good, wrong]); quit(1 if wrong else 0)
