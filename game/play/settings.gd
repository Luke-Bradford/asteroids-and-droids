class_name Settings
extends RefCounted
## The player's choices, kept between sessions.

const PATH := "user://settings.cfg"
const QUALITY: Array[String] = ["Low", "Medium", "High"]
var quality := 2
var quality_chosen := false
var fullscreen := true
var sensitivity := 1.0
var volume := 0.8
var damage := 1.0
## How much of a machine's camera there is in what the player sees, 0 to 1.
var eye := 1.0
## Show which keys work on what is being looked at.
var hints := 1
## Has the key that brings the aim back been found? Until then it is named beside every new aim.
var asked := false
## Has the key that knocks been found? Until then it is named to whoever has company out of sight.
var knocked := false
var controls := Controls.new()


static func load_or_new() -> Settings:
	var s := Settings.new(); var f := ConfigFile.new()
	if f.load(PATH) == OK: s.read(f)
	else: s.quality = first(RenderingServer.get_video_adapter_type())
	return s


## What to begin with where nobody has chosen. High wants four and a half gigabytes of a graphics card, and graphics that are part of the processor have
## no memory of their own. AutoTune steps down from there.
static func first(kind: RenderingDevice.DeviceType) -> int: return 0 if kind in [RenderingDevice.DEVICE_TYPE_INTEGRATED_GPU, RenderingDevice.DEVICE_TYPE_VIRTUAL_GPU, RenderingDevice.DEVICE_TYPE_CPU] else 2


## What was kept, as far as it makes sense.
func read(f: ConfigFile) -> void:
	quality = clampi(int(f.get_value("video", "quality", 2)), 0, 2); quality_chosen = bool(f.get_value("video", "chosen", false))
	fullscreen = bool(f.get_value("video", "fullscreen", true)); sensitivity = clampf(float(f.get_value("input", "sensitivity", 1.0)), 0.2, 3.0)
	volume = clampf(float(f.get_value("audio", "volume", 0.8)), 0.0, 1.0); damage = clampf(float(f.get_value("video", "damage", 1.0)), 0.0, 1.0)
	eye = clampf(float(f.get_value("video", "eye", 1.0)), 0.0, 1.0)
	hints = clampi(int(f.get_value("play", "hints", 1)), 0, 1); asked = bool(f.get_value("play", "asked", false)); knocked = bool(f.get_value("play", "knocked", false)); controls.restore(f)


## Is this a game under test? Then nothing the player has is written to or thrown away.
static func testing() -> bool: return OS.has_environment("AAD_SANDBOX") or Engine.get_main_loop().get_script() != null


func store() -> void:
	if testing(): return
	var f := ConfigFile.new()
	f.set_value("video", "quality", quality); f.set_value("video", "chosen", quality_chosen); f.set_value("video", "fullscreen", fullscreen); f.set_value("video", "damage", damage); f.set_value("video", "eye", eye)
	f.set_value("input", "sensitivity", sensitivity); f.set_value("audio", "volume", volume); f.set_value("play", "hints", hints); f.set_value("play", "asked", asked); f.set_value("play", "knocked", knocked); controls.store(f)
	f.save(PATH)


func apply(view: Viewport, env: Environment, sun: Light3D) -> void:
	# Built up over several frames, at full size too: it is its own smoothing. The older way, one frame at a time, drew a hard line round
	# every edge, and everything looked like a cartoon of itself. No sharpening either: the eye does that.
	view.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR2; view.fsr_sharpness = 2.0; view.use_taa = false
	# Very large windows are drawn smaller and scaled up.
	var fit := minf(1.0, 1500.0 / maxf(1.0, view.get_visible_rect().size.y))
	view.scaling_3d_scale = [0.6, 0.8, 1.0][quality] * fit
	env.ssil_enabled = quality == 2; env.ssr_enabled = quality == 2; env.ssao_enabled = quality >= 1; env.volumetric_fog_enabled = quality >= 1
	view.positional_shadow_atlas_size = [1024, 2048, 4096][quality]
	sun.shadow_enabled = quality >= 1
	RenderingServer.directional_shadow_atlas_set_size([2048, 4096, 8192][quality], true)
	RenderingServer.directional_soft_shadow_filter_set_quality([RenderingServer.SHADOW_QUALITY_SOFT_LOW, RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM, RenderingServer.SHADOW_QUALITY_SOFT_HIGH][quality])
	# And of lamps.
	RenderingServer.positional_soft_shadow_filter_set_quality([RenderingServer.SHADOW_QUALITY_SOFT_LOW, RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM, RenderingServer.SHADOW_QUALITY_SOFT_HIGH][quality])
	AudioServer.set_bus_volume_db(0, linear_to_db(maxf(0.0001, volume)))
	if DisplayServer.get_name() != "headless":
		var want := DisplayServer.WINDOW_MODE_FULLSCREEN if fullscreen else DisplayServer.WINDOW_MODE_WINDOWED
		if DisplayServer.window_get_mode() != want: DisplayServer.window_set_mode(want)
