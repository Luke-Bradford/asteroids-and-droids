extends SceneTree
## Ice that walks, by itself: it goes from warm to cold, no more and no less of it than there was, as fast as it does in the world.

var good := 0
var bad := 0


func ok(is_so: bool, what: String) -> void:
	if is_so: good += 1
	else: bad += 1; print("FAIL ", what)


func run(m: MillIce, time: float, dt: float) -> void: for n in roundi(time / dt): m.step(dt)
func same(m: MillIce, kg: float, what: String) -> void: ok(absf(m.total() - kg) < kg * 1.0e-6 + 1.0e-9, "%s: none made and none lost, %.6f of %.6f" % [what, m.total(), kg])


func _init() -> void:
	rates(); walks(); behind_you(); steers(); shut_in(); grows_shut(); long_step(); by_hand(); quick()
	print("ICE %d checks, %d failed" % [good + bad, bad]); quit(mini(bad, 1))


## A bare face held at one warmth, open to the dark.
func rates() -> void:
	ok(absf(MillIce.pressure(273.16) - 611.0) < 12.0, "it presses as it should where it melts: %.1f" % MillIce.pressure(273.16)); ok(absf(MillIce.pressure(220.0) - 2.65) < 0.15, "and at 220: %.2f" % MillIce.pressure(220.0))
	for e: Array in [[150.0, 3.0e-4 / 3.156e7], [180.0, 0.26 / 3.156e7], [220.0, 0.013 / 3600.0]]:
		var m := MillIce.new(); var r := m.room(10.0); m.way(r, MillIce.OUTSIDE, 1.0e4); var f := m.face(r, 1.0, e[0], 5000.0); f.leaks = 1.0e9; f.behind = e[0]; var had := f.thick(); run(m, 100.0, 10.0)
		var got := (had - f.thick()) / 100.0; ok(absf(got / float(e[1]) - 1.0) < 0.25, "at %d it goes at %.3f of what it should" % [e[0], got / float(e[1])])
	var c := MillIce.new(); var q := c.room(10.0); c.way(q, MillIce.OUTSIDE, 1.0); var g := c.face(q, 1.0, 125.0, 10.0); run(c, 3.156e9, 3.156e8); ok(g.ice > 9.99, "what nobody warms is there in a hundred years: %.4f" % g.ice)


## A great heat drives it on to everything that is cold. A little, and the coldest has it all.
func walks() -> void:
	var share: Array[float] = []
	for e: Array in [[20000.0, 300.0, 0.5], [90.0, 72000.0, 120.0]]:
		var m := MillIce.new(); var r := m.room(30.0); var hot := m.face(r, 1.0, 180.0, 4.0); var cold := m.face(r, 1.0, 170.0); var mild := m.face(r, 1.0, 190.0); hot.holds = 2.0e4; hot.heat = e[0]; cold.leaks = 400.0; mild.leaks = 400.0
		run(m, e[1], e[2]); ok(hot.ice < 2.7 and hot.ice > 1.2, "%d W drives off some two kilograms: %.2f left of 4" % [e[0], hot.ice]); ok(hot.wet == 0.0, "nothing is wet"); same(m, 4.0, "warm to cold"); share.append(cold.ice / (cold.ice + mild.ice))
	ok(share[0] < 0.65, "in a hurry it goes everywhere: %.2f of it to the coldest" % share[0]); ok(share[1] > 0.9, "and gently, to the coldest: %.2f" % share[1])


## The hatch one came in by.
func behind_you() -> void:
	var m := MillIce.new(); var a := m.room(30.0); var b := m.room(30.0); var hatch := m.face(a, 2.0, 125.0); m.way(a, b, 1.2); var wall := m.face(b, 2.0, 125.0, 20.0); wall.holds = 3.0e4; wall.heat = 60000.0
	run(m, 240.0, 0.5); ok(hatch.ice > 2.0, "the way in has grown white: %.2f kg" % hatch.ice); ok(hatch.white > 0.9, "for it came fast"); same(m, 20.0, "through a door")
	var s := MillIce.new(); a = s.room(30.0); b = s.room(30.0); hatch = s.face(a, 2.0, 125.0); s.way(a, b, 1.2, 0.0); wall = s.face(b, 2.0, 125.0, 20.0); wall.holds = 3.0e4; wall.heat = 60000.0; run(s, 240.0, 0.5); ok(hatch.ice == 0.0, "a shut door stops it")


## What is kept a little warm stays bare, whatever else goes on. And a flask of coolant on a plate drinks its share and more.
func steers() -> void:
	var got: Array[float] = []; var drank := 0.0
	for how in 3:
		var m := MillIce.new(); var r := m.room(40.0); var wall := m.face(r, 1.0, 195.0, 10.0); wall.holds = 2.0e4; wall.heat = 1000.0; var hatch := m.face(r, 1.0, 185.0); hatch.leaks = 10.0; var plate := m.face(r, 1.0, 185.0); plate.leaks = 60.0
		if how == 1: hatch.heat = 400.0; hatch.warm = 215.0
		if how == 2: plate.warm = 80.0; plate.holds = 1.0e6; plate.behind = 80.0; plate.leaks = 200.0; drank = -plate.ice
		run(m, 7200.0, 10.0); got.append(hatch.ice); if how == 2: drank = plate.ice
		same(m, 10.0, "steered")
	ok(got[0] > 0.5, "left alone the hatch grows white: %.2f" % got[0]); ok(got[1] < 0.02, "kept warm by a lamp it does not: %.3f" % got[1]); ok(drank > got[2] * 2.0, "the cold plate drinks %.2f and the hatch %.2f" % [drank, got[2]])


func shut_in() -> void:
	var m := MillIce.new(); var r := m.room(20.0); var out := m.way(r, MillIce.OUTSIDE, 1.0, 0.0); var f := m.face(r, 4.0, 240.0, 60.0); f.holds = 5.0e4; f.heat = 80000.0; var wall := m.face(r, 10.0, 240.0); wall.holds = 2.0e5
	run(m, 400.0, 0.5); ok(f.wet > 1.0, "in a shut room it does melt: %.1f kg" % f.wet); ok(m.rooms[r].presses > 600.0, "and the gauge has climbed: %.0f" % m.rooms[r].presses); same(m, 60.0, "shut in")
	var most := m.rooms[r].presses; f.heat = 0.0; out.open = 1.0; m.step(0.5); ok(out.flows > 0.05, "open it and it all leaves at once: %.2f kg a second" % out.flows); run(m, 20.0, 0.5); ok(m.rooms[r].presses < minf(most * 0.7, 600.0), "and the gauge falls: %.0f from %.0f" % [m.rooms[r].presses, most]); run(m, 200.0, 0.5); ok(f.wet < 0.5, "what was wet has frozen: %.2f" % f.wet); ok(m.lost > 1.0, "and some is gone for good: %.2f" % m.lost); same(m, 60.0, "let out")


## Cold round a narrow way, and vapour coming through it: it closes, and then nothing comes.
func grows_shut() -> void:
	var m := MillIce.new(); var a := m.room(30.0); var b := m.room(30.0); var hold := m.face(a, 20.0, 200.0, 20000.0); hold.leaks = 4000.0; hold.behind = 205.0; var w := m.way(a, b, 0.5); var rim := m.face(b, 1.5, 150.0); rim.leaks = 400.0; rim.behind = 150.0; w.on = rim; w.half = 0.35; var far := m.face(b, 10.0, 190.0); far.leaks = 100.0; far.behind = 190.0
	ok(w.gap() > 0.49, "open to begin with"); run(m, 86400.0 * 400.0, 21600.0); ok(w.gap() < 0.5 * 0.05, "it has all but shut itself: %.4f of 0.5" % w.gap()); same(m, 20000.0, "grown shut")


## A month in long steps comes to what it does in short ones.
func long_step() -> void:
	var ends: Array[float] = []
	for dt: float in [600.0, 21600.0]:
		var m := MillIce.new(); var a := m.room(200.0); var b := m.room(100.0); m.way(a, b, 1.0); var passage := m.face(b, 30.0, 190.0, 900.0); passage.leaks = 300.0; passage.behind = 190.0; var plates := m.face(a, 100.0, 125.0); plates.leaks = 900.0; plates.behind = 125.0
		run(m, 86400.0 * 30.0, dt); ends.append(plates.ice); same(m, 900.0, "a month")
	ok(ends[0] > 80.0, "it walks back while one sleeps: %.0f kg" % ends[0]); ok(absf(ends[0] / ends[1] - 1.0) < 0.05, "however the time is cut up: %.1f and %.1f" % [ends[0], ends[1]])


func by_hand() -> void:
	var m := MillIce.new(); var r := m.room(10.0); var f := m.face(r, 1.0, 125.0, 30.0); ok(m.cut(f, 12.0) == 12.0 and f.ice == 18.0, "a block comes off"); ok(m.cut(f, 50.0) == 18.0 and f.ice == 0.0, "and no more than there is"); ok(m.cut(f, -5.0) == 0.0, "nor less than nothing")


## As big a place as it will be asked for, in the time there is.
func quick() -> void:
	var m := MillIce.new(); for k in 12: m.room(40.0); for j in 5: var f := m.face(k, 6.0, 125.0 + 7.0 * j, 40.0 * float(j % 2)); f.leaks = 60.0; f.behind = f.warm
	for k in 11: m.way(k, k + 1, 1.5)
	m.faces[7].heat = 40000.0; m.faces[31].heat = 30000.0; run(m, 5.0, 0.5); var from := Time.get_ticks_usec(); run(m, 20.0, 0.5); var each := (Time.get_ticks_usec() - from) / 40.0 / 1000.0
	print("  a step of twelve rooms takes %.1f ms" % each); ok(each < 25.0, "it is quick enough: %.1f ms" % each); same(m, 12 * 80.0, "twelve rooms")
