extends SceneTree
## Nothing in the Works may be walked through: every piece of wreckage and machine must be
## solid, and no body's own routes may pass through anything solid. Loose litter is left out:
## it is there to be knocked aside.
## Run: godot --headless --path game -s tests/solid.gd

func _initialize() -> void:
	await process_frame
	var view := WorksView.new(); root.add_child(view); view.build(); await physics_frame; await physics_frame
	var space := root.world_3d.direct_space_state; var bad := 0; var checks := 0
	var probe := func(at: Vector3, r: float, high: float) -> Array:
		var q := PhysicsShapeQueryParameters3D.new(); var s := CylinderShape3D.new(); s.radius = r; s.height = high; q.shape = s; q.transform.origin = at + Vector3(0, high / 2 + 0.06, 0); q.collision_mask = ~WorksView.LOOSE; return space.intersect_shape(q, 4)
	for k in WorksMap.scrap().size():
		checks += 1
		if (probe.call(WorksMap.scrap()[k].at, 0.12, 0.3) as Array).is_empty(): bad += 1; print("not solid: wreckage %d, %s" % [k, WorksMap.scrap()[k].model])
	for id: String in WorksMap.THINGS:
		var s: Dictionary = WorksMap.THINGS[id]
		if not s.has("at") or s.kind in ["door", "fix"]: continue
		checks += 1
		if (probe.call(s.at, 0.6, 0.8) as Array).is_empty(): bad += 1; print("not solid: ", s.name)
	# Walk every link with every body that may use it, doors and obstructions out of the way.
	for id: String in WorksMap.THINGS:
		if view.has_method("stop_of") and view.call("stop_of", id) != null: (view.call("stop_of", id) as CollisionShape3D).disabled = true
	for w in view.wrecks:
		if WorksPieces.BLOCKS.has(w.model):
			for b in w.bodies: (b.get_child(0) as CollisionShape3D).disabled = true
	for n in view.find_children("Stop", "StaticBody3D", true, false):
		for c in n.get_children(): (c as CollisionShape3D).disabled = true
	await physics_frame; await physics_frame
	for l in WorksMap.LINKS:
		for kind: String in WorksMap.KINDS:
			var spec: Dictionary = WorksMap.KINDS[kind]
			if not (spec.ways as Array).has(l[2]) or l[2] in ["climb", "air"]: continue
			if kind == "canary": continue
			checks += 1; var a: Vector3 = WorksMap.NODES[l[0]]; var b: Vector3 = WorksMap.NODES[l[1]]; var steps := maxi(2, int(a.distance_to(b) / 0.25))
			for t in steps + 1:
				var at := a.lerp(b, t / float(steps))
				var hits: Array = probe.call(at, spec.radius * 0.95, 0.8)
				if hits.is_empty(): continue
				var what := hits[0].collider as CollisionObject3D; var c := what.shape_owner_get_owner(what.shape_find_owner(hits[0].shape)) as CollisionShape3D
				bad += 1; print("the %s passes through something between %s and %s, at %s: a %s block at %s in %s" % [kind, l[0], l[1], at.snappedf(0.1), (c.shape as BoxShape3D).size.snappedf(0.01) if c.shape is BoxShape3D else c.shape, c.global_position.snappedf(0.01), what.get_parent().name]); break
	print("SOLID %d checks, %d wrong" % [checks, bad]); quit(1 if bad else 0)
