class_name AutoTune
extends RefCounted
## On first run, steps the graphics down until the machine keeps up. It goes by the work
## each frame takes, not the frame rate: a display or a remote session may simply be slow.

const TOO_SLOW_MS := 22.0
var _time := 0.0
var _cost := 0.0
var _frames := 0


func watch(delta: float, view: Viewport, settings: Settings, lowered: Callable) -> void:
	if settings.quality_chosen or settings.quality == 0: return
	var id := view.get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(id, true)
	_time += delta; _frames += 1; _cost += maxf(RenderingServer.viewport_get_measured_render_time_gpu(id), RenderingServer.viewport_get_measured_render_time_cpu(id))
	if _time < 5.0: return
	var cost := _cost / _frames; _time = 0.0; _cost = 0.0; _frames = 0
	if cost > TOO_SLOW_MS: settings.quality -= 1; settings.store(); lowered.call()
