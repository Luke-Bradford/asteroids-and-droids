class_name Menu
extends CanvasLayer
## Start, pause and settings.

signal resumed
signal restarted
signal changed

const CONTROLS := "WALKING   W A S D move    Shift hurry    Mouse look    E use    Tab wireless link\nSEATED    A D or 1-5 choose a station    Click to work it    Wheel lean    F stand\nNO MOUSE LOOK?   Hold the right button and drag, or use the arrow keys"
var settings: Settings
var controls := CONTROLS
var subtitle := "Demo"
## The mill hall has no damaged camera to adjust.
var clear_sight := false
## Another scene that can be opened from here: {label, scene}.
var other := {}
var _panel := PanelContainer.new()
var _box := VBoxContainer.new()
var _started := false
var _sure := false
## Showing the keys, and the one waiting to be pressed.
var _keys := false
var _asking := ""


func _ready() -> void:
	layer = 5
	var shade := ColorRect.new(); shade.color = Color(0, 0, 0, 0.5); shade.set_anchors_preset(Control.PRESET_FULL_RECT); add_child(shade)
	var mid := CenterContainer.new(); mid.set_anchors_preset(Control.PRESET_FULL_RECT); add_child(mid)
	var look := StyleBoxFlat.new(); look.bg_color = Color(0.02, 0.014, 0.008, 0.96); look.border_color = Color(0.62, 0.38, 0.14); look.set_border_width_all(2); look.set_content_margin_all(34)
	_panel.add_theme_stylebox_override("panel", look); mid.add_child(_panel)
	_box.add_theme_constant_override("separation", 10); _box.custom_minimum_size.x = 820; _panel.add_child(_box)


func open(started: bool) -> void:
	_started = started; _sure = false; _keys = false; _asking = ""; visible = true; _fill()


func close() -> void: visible = false


## While a key is being asked for, the next one pressed is it.
func _input(e: InputEvent) -> void:
	if not visible or _asking == "" or not (e is InputEventKey or e is InputEventMouseButton) or not e.pressed: return
	get_viewport().set_input_as_handled(); var id := _asking; _asking = ""
	if not (e is InputEventKey and e.physical_keycode == KEY_ESCAPE) and settings.controls.bind(id, Controls.code_of(e)): settings.store(); changed.emit()
	_fill()


func _key_page() -> void:
	_label("KEYS", 30, true); var grid := GridContainer.new(); grid.columns = 2; grid.add_theme_constant_override("h_separation", 14); grid.add_theme_constant_override("v_separation", 8); _box.add_child(grid)
	for id: String in Controls.ACTIONS:
		var row := HBoxContainer.new(); row.custom_minimum_size.x = 400; grid.add_child(row); var l := Label.new(); l.text = Controls.ACTIONS[id][0]; l.custom_minimum_size.x = 170; _style(l, 17); row.add_child(l)
		_button("press a key" if _asking == id else " / ".join((settings.controls.binds[id] as Array).map(Controls.key_name)), func() -> void: _asking = id; _fill(), 16, _asking == id, row)
	_label("Mouse wheel: nearer or further.   1-4: take from your back.   Esc: this menu.", 14)
	_button("As they were", func() -> void: settings.controls.reset(); settings.store(); changed.emit(); _fill(), 17); _button("Back", func() -> void: _keys = false; _asking = ""; _fill(), 20)


func _fill() -> void:
	for c in _box.get_children(): _box.remove_child(c); c.queue_free()
	if _keys: _key_page(); return
	_label("ASTEROIDS AND DROIDS", 34, true); _label(subtitle, 17)
	_button("Resume" if _started else "Wake up", func() -> void: resumed.emit(), 24)
	if controls != "": _label(controls, 15)
	if clear_sight: _button("Keys", func() -> void: _keys = true; _fill(), 17)
	_choice("Graphics", Settings.QUALITY, settings.quality, func(k: int) -> void: settings.quality = k; settings.quality_chosen = true)
	_choice("Window", ["Windowed", "Full screen"], int(settings.fullscreen), func(k: int) -> void: settings.fullscreen = k == 1)
	_choice("Mouse speed", ["Slow", "Normal", "Fast"], 0 if settings.sensitivity < 0.8 else (2 if settings.sensitivity > 1.3 else 1), func(k: int) -> void: settings.sensitivity = [0.5, 1.0, 1.8][k])
	if not clear_sight: _choice("Camera damage", ["Light", "Medium", "Full"], roundi(settings.damage * 2.0), func(k: int) -> void: settings.damage = k / 2.0)
	if clear_sight: _choice("Button hints", ["Off", "On"], settings.hints, func(k: int) -> void: settings.hints = k)
	_choice("Sound", ["Off", "Half", "Full"], roundi(settings.volume * 2.0 / 0.8), func(k: int) -> void: settings.volume = [0.0, 0.35, 0.8][k])
	if not other.is_empty(): _button(other.label, func() -> void: get_tree().change_scene_to_file(other.scene), 17)
	_button("Start again from the beginning" if not _sure else "Press again to lose this game and start over", func() -> void:
		if _sure: restarted.emit()
		else: _sure = true; _fill(), 17)
	_button("Quit", func() -> void: get_tree().root.propagate_notification(NOTIFICATION_WM_CLOSE_REQUEST), 17)


func _style(c: Control, height: int, bold := false) -> void:
	c.add_theme_font_override("font", MillHud.BOLD if bold else MillHud.FONT); c.add_theme_font_size_override("font_size", height); c.add_theme_color_override("font_color", Color(1, 0.7, 0.34))


func _label(text: String, height: int, bold := false) -> void:
	var l := Label.new(); l.text = text; _style(l, height, bold); _box.add_child(l)


func _flat(on: bool) -> StyleBoxFlat:
	var s := StyleBoxFlat.new(); s.bg_color = Color(0.62, 0.38, 0.14) if on else Color(0.08, 0.05, 0.02); s.border_color = Color(0.62, 0.38, 0.14); s.set_border_width_all(1); s.set_content_margin_all(9)
	return s


func _button(text: String, act: Callable, height: int, on := false, into: Container = _box) -> void:
	var b := Button.new(); b.text = text; _style(b, height)
	b.add_theme_stylebox_override("normal", _flat(on)); b.add_theme_stylebox_override("hover", _flat(true)); b.add_theme_stylebox_override("pressed", _flat(true)); b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	b.add_theme_color_override("font_hover_color", Color(0.05, 0.03, 0.01)); b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if on: b.add_theme_color_override("font_color", Color(0.05, 0.03, 0.01))
	b.pressed.connect(act); into.add_child(b)


func _choice(name: String, options: Array, current: int, pick: Callable) -> void:
	var row := HBoxContainer.new(); row.add_theme_constant_override("separation", 8); _box.add_child(row)
	var l := Label.new(); l.text = name; l.custom_minimum_size.x = 190; _style(l, 17); row.add_child(l)
	for k in options.size(): _button(options[k], func() -> void: pick.call(k); settings.store(); changed.emit(); _fill(), 16, k == current, row)
