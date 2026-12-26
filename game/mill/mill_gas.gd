class_name MillGas
extends Node3D
## A droid's gas as it is seen and heard: a puff from either hip, away from where it is going. How much there is, is MillJets' business.

const HIPS := 0.24

var game: MillGame
var _puffs: Array[GPUParticles3D] = []
## What the beam draws in along with whoever is in it.
var _grains: GPUParticles3D
var _quiet := 0.0
var _fills := 0.0


func setup(g: MillGame) -> void:
	game = g
	for f: Array in MillJets.FILLERS: var m := g.view.hall.put("Filler", f[0], f[1], false, true); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.reparent(self, false); MillSolid.like(m); if f[1] == 180.0: m.layers = MillRock.SHADE
	for k in 2:
		var p := g.rock._dust.duplicate() as GPUParticles3D; var m := (p.process_material as ParticleProcessMaterial).duplicate() as ParticleProcessMaterial; m.spread = 9.0; m.initial_velocity_min = 2.6; m.initial_velocity_max = 5.0; m.scale_min = 0.15; m.scale_max = 0.7; m.color = Color(0.80, 0.86, 0.92, 0.30)
		p.process_material = m; p.one_shot = false; p.amount = 26; p.lifetime = 0.55; p.local_coords = true; p.emitting = false; add_child(p); _puffs.append(p)
	_grains = GPUParticles3D.new(); var w := ParticleProcessMaterial.new(); w.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; w.emission_box_extents = Vector3.ONE * 5.0; w.spread = 2.0; w.gravity = Vector3.ZERO; w.initial_velocity_min = 5.0; w.initial_velocity_max = 9.0; w.scale_min = 0.4; w.scale_max = 1.3
	var q := QuadMesh.new(); q.size = Vector2(0.005, 0.20); var s := StandardMaterial3D.new(); s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; s.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; s.albedo_color = Color(1.0, 0.66, 0.36, 0.38); s.disable_fog = true; s.cull_mode = BaseMaterial3D.CULL_DISABLED; q.material = s
	_grains.process_material = w; _grains.draw_pass_1 = q; _grains.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Z_BILLBOARD_Y_TO_VELOCITY; _grains.amount = 260; _grains.lifetime = 1.4; _grains.local_coords = true; _grains.visibility_aabb = AABB(Vector3.ONE * -20, Vector3.ONE * 40); _grains.emitting = false; add_child(_grains)


func step(dt: float) -> void:
	var j := game.floats.jets; var blows := j.hiss > 0.15; _quiet -= dt
	for k in 2:
		var p := _puffs[k]; p.emitting = blows; if not blows: continue
		var side := game.camera.global_basis.x * (HIPS if k == 0 else -HIPS); p.position = game.floats.middle() + side - j.way * 0.25; (p.process_material as ParticleProcessMaterial).direction = -j.way
	if blows and _quiet <= 0.0: _quiet = 0.16; game.air.at("steam", game.floats.middle(), 0.10 + 0.10 * j.hiss, 2.1, 3.0)
	var going := game.body.velocity; _grains.emitting = j.brought == MillJets.BEAM and going.length() > 1.0
	if _grains.emitting: _grains.position = game.camera.position - going.normalized() * 4.0; (_grains.process_material as ParticleProcessMaterial).direction = going.normalized()
	# Gas taken on is heard until it is full.
	if j.gas > _fills and j.gas < MillJets.FULL and _quiet <= 0.0: _quiet = 0.5; game.air.at("steam", game.floats.middle(), 0.12, 1.4 + j.gas / MillJets.FULL * 0.5, 4.0)
	_fills = j.gas
