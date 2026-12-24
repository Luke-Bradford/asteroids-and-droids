shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;
// The light that reads what hangs in the throat: a thin line that goes round like a hand on a clock, and leaves a little behind it.
varying vec2 at;

void vertex() {
	at = VERTEX.xz;
}

void fragment() {
	float r = length(at) / 3.0;
	float a = fract(atan(at.y, at.x) / TAU - TIME * 0.42);
	float hand = smoothstep(0.985, 1.0, a) + 0.10 * pow(a, 6.0);
	float rim = smoothstep(0.97, 0.995, r) * 0.5;
	float grain = 0.75 + 0.25 * sin(r * 160.0);
	ALBEDO = vec3(0.22, 0.62, 1.0) * (hand * grain * 0.8 + rim * 0.6);
	ALPHA = clamp(hand * 0.55 + rim * 0.4, 0.0, 1.0);
}
