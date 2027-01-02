shader_type spatial;
render_mode blend_add, unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// Air held in a round opening by nothing that can be touched, lying in x and y about its middle. It is not seen: only the damp that has
// frozen on at its rim is, a thread of light where it is held, and where a thing goes through one faint ripple, torn, and gone in half a second.
uniform float radius = 1.5;
uniform float power = 1.0;
uniform vec3 through = vec3(0.0); // who is in it: where, and how much
uniform vec4 hits[8]; // what has gone through: where, how long ago in seconds, how hard
varying vec2 at;
float odd(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float soft(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(odd(i), odd(i + vec2(1.0, 0.0)), f.x), mix(odd(i + vec2(0.0, 1.0)), odd(i + vec2(1.0, 1.0)), f.x), f.y); }
void vertex() { at = VERTEX.xy; }
void fragment() {
	float side = length(at) / radius; if (side > 1.02) discard; float turn = atan(at.y, at.x); float weave = soft(vec2(turn * 6.0, TIME * 0.5));
	// Held hardest at the edge, and that is all of it there is to see.
	float rim = smoothstep(0.93, 1.02, side) * (0.5 + weave);
	float d = distance(at, through.xy); float ring = exp(-d * 2.6) * (0.25 + 0.75 * soft(at * 5.0 + vec2(0.0, TIME * 1.7))) * through.z * 0.5;
	for (int k = 0; k < 8; k++) {
		vec4 h = hits[k]; if (h.w <= 0.0 || h.z > 0.7) continue;
		vec2 off = at - h.xy; float far = length(off); float wide = 0.05 + h.z * 0.28; float edge = (far - h.z * 2.6 + (soft(off * 3.0 + h.xy * 9.0) - 0.5) * 0.30) / wide;
		ring += h.w * exp(-edge * edge) * exp(-h.z * 7.0) * smoothstep(0.25, 0.75, soft(off * 4.0 - h.xy * 7.0)) * 0.55;
	}
	float seen = 1.0 - abs(dot(NORMAL, VIEW));
	// Frost: it creeps in from the rim in drifts, further in some places than others, thins as it goes and ends in crumbs. Told by where a place is and never by
	// its angle alone, or every finger of it is a straight tooth.
	vec2 round_ = at / max(length(at), 0.001); float reach = 0.045 + 0.085 * soft(round_ * 2.6 + 7.0) * soft(round_ * 1.1 + 3.0) * 2.0; vec2 bent = at + 0.10 * vec2(soft(at * 5.0), soft(at * 5.0 + 9.0));
	float drift = soft(bent * 4.0 + 2.0) * 0.5 + soft(bent * 11.0) * 0.3 + soft(bent * 31.0) * 0.2; float in_ = (side - 1.0 + reach) / reach; float frost = smoothstep(0.0, 0.55, in_ - (1.0 - drift) * 0.75) * (0.35 + 0.65 * soft(bent * 47.0)) * smoothstep(1.02, 0.99, side);
	ALBEDO = (vec3(0.28, 0.72, 1.0) * (rim * 0.05 + seen * 0.012 + ring * 0.25) + vec3(0.62, 0.78, 0.90) * frost * 0.22) * power;
}
