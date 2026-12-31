// What the commons shows of itself in whatever shines there: its floor (kit/skin_commons.gdshader) and its panes (kit/pane_commons.gdshader).
// Worked out from where things are: the strips on the ribs, the one under the gallery's lip and the two rings, each as wide as it is; the walls,
// as light as the air by them says; and the windows, which are dark. Lengths from tools/blender/commons.py and vault.py. Include air.gdshaderinc first.
uniform vec3 burns = vec3(1.0);          // how brightly the room's lamps burn: Commons
uniform float strip = 9.0;               // and how bright their glass is then
uniform vec2 stands = vec2(0.0, 108.0);  // the room's nought in the world: MillView.CREW
const float POWER = 1.0 / 0.62;          // the line of the vault
const float SETS = 0.172;                // how far in from it the strips on its ribs are
const vec3 WARM = vec3(1.0, 0.90, 0.775);
const vec2 BED = vec2(0.0, 27.0);        // the middle of the garden

float dice(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float cloud(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(dice(i), dice(i + vec2(1.0, 0.0)), f.x), mix(dice(i + vec2(0.0, 1.0)), dice(i + vec2(1.0, 1.0)), f.x), f.y);
}
// How much of a dot `px` wide is covered by a stripe reaching `w` to either side of a line `d` away. True however far off it is, so that nothing glitters.
float stripe(float d, float w, float px) { float h = max(px, 1e-5) * 0.5; return clamp(min(d + h, w) - max(d - h, -w), 0.0, 2.0 * h) / (2.0 * h); }

// The same, but thinning out towards its edges, for what lies blurred in a dull floor: a flat blur would have an edge of its own.
float soft(float d, float w, float px) { float h = max(px, 1e-5) * 0.75; return smoothstep(-h, h, d + w) - smoothstep(-h, h, d - w); }

// Which of a row of lamp lengths still burn, `run` lengths along it, for a dot `w` lengths wide; and the gaps between them.
float burning(float run, float row, float w) {
	float f = fract(run) - 0.5; float here = step(0.14, dice(vec2(floor(run), row))); float next = step(0.14, dice(vec2(floor(run) + sign(f), row)));
	float on = mix(here, next, clamp(0.5 + (abs(f) - 0.5) / max(w, 1e-4), 0.0, 0.5)); return mix(on, 0.86, smoothstep(0.5, 1.0, w)) * (1.0 - soft(abs(f) - 0.5, 0.022, w));
}
float over(float d, float px) { float h = max(px, 1e-4) * 0.75; return smoothstep(-h, h, d); }

float past(vec3 q) { return pow(abs(q.x) / (14.0 - SETS), POWER) + pow(abs(max(q.y, 0.0)) / (15.0 - SETS), POWER) - 1.0; }

// What the room shows along `r` from `p`, seen from `far` metres before that. `one`: how wide a dot is, a metre off, or how wide what shines there smears it.
vec3 shows(vec3 p, vec3 r, float far, float one) {
	vec3 sum = vec3(0.0);
	// Up to the vault: from inside there is one place where the way leaves it.
	float a = 0.02; float b = 60.0; for (int k = 0; k < 9; k++) { float m = (a + b) * 0.5; if (past(p + r * m) < 0.0) a = m; else b = m; }
	float t = (a + b) * 0.5; for (int k = 0; k < 2; k++) { float g = past(p + r * t); float s = (past(p + r * (t + 0.02)) - g) / 0.02; t = clamp(t - g / (abs(s) > 1e-4 ? s : 1e-4), a - 0.3, b + 0.3); }
	vec3 q = p + r * t; float rib = round(q.z / 5.0); float dz = q.z - rib * 5.0; float px = one * (far + t); vec3 n = -normalize(vec3(q.x / 196.0, max(q.y, 0.0) / 225.0, 0.0) + vec3(1e-5, 0.0, 0.0)); float pale = mix(0.24, 0.42, soft(dz, 0.40, px + 0.02));
	float ends = r.z > 0.0 ? (50.0 - p.z) / max(r.z, 1e-4) : -p.z / min(r.z, -1e-4);
	float w_ = 0.05 + px * 0.6; float end_ = smoothstep(-w_, w_, t - ends); if (ends < t) q = p + r * ends;
	if (end_ < 0.999) {
		// The strips on five of the ribs, two to a rib, in lengths, some of them out.
		float up_ = q.x < 0.0 ? over(q.y - 0.7, px) : over(q.y - 5.2, max(px, 0.4)); float run = atan(q.y / 15.0, q.x / 14.0) / PI * 18.0; float glow = 0.0; // on the right they begin over the gallery
		for (int k = 0; k < 4; k++) { float one_ = k < 2 ? rib : rib + (dz > 0.0 ? 1.0 : -1.0); if (!(one_ == 1.0 || one_ == 4.0 || one_ == 5.0 || one_ == 8.0 || one_ == 9.0)) continue;
			float side = k % 2 == 0 ? 1.0 : -1.0; float in_ = soft(q.z - one_ * 5.0 - side * 0.2125, 0.0325, min(px * 1.15, 3.2)); if (in_ > 0.0) glow += in_ * burning(run, one_ + side * 40.0, px / 1.7); }
		sum += WARM * strip * burns * up_ * glow * (1.0 - end_);
		// The windows, three panes to a bay, and nothing behind them to speak of.
		if (q.x < 0.0) { float s = q.y + max(q.y - 8.0, 0.0) * max(q.y - 8.0, 0.0) * 0.04; float high = soft(s - 3.07, 2.25, px) + soft(s - 7.53, 2.05, px) + soft(s - 11.79, 2.05, px); pale *= 1.0 - 0.94 * high * soft(abs(dz) - 2.5, 1.965, px) * over(q.z - 10.0, px) * over(40.0 - q.z, px); }
	}
	n = normalize(mix(n, vec3(0.0, 0.0, -sign(r.z)), end_)); pale = mix(pale, 0.30, end_); t = min(t, ends); vec3 wall = air_at(q + vec3(stands.x, 0.0, stands.y) + n * 0.3, n).rgb * pale;
	// The gallery's front, and the strip under its lip.
	if (r.x > 0.02 && p.x < 10.6) { float g = (10.68 - p.x) / r.x; vec3 v = p + r * g; float w = one * (far + g); float there = over(t - g, w) * over(v.z, w) * over(50.0 - v.z, w);
		if (there > 0.004) { float bay = floor(v.z / 5.0); float side = abs(v.z - (bay + 0.5) * 5.0); float front = soft(v.y - 4.95, 0.42, w) * there; wall = mix(wall, air_at(v + vec3(stands.x - 0.3, 0.0, stands.y), vec3(-1.0, 0.0, 0.0)).rgb * 0.42, front); sum *= 1.0 - front;
			if (bay != 5.0 && bay != 7.0) sum += WARM * strip * burns * 0.8 * there * soft(v.y - 4.52, 0.030, w) * soft(side, 2.30, w); } }
	// The two rings over the garden, which one sees from below.
	if (r.y > 0.02) for (int k = 0; k < 2; k++) { float g = ((k == 0 ? 10.35 : 9.05) - p.y) / r.y; vec3 v = p + r * g; float d = length(v.xz - BED) - (k == 0 ? 4.6 : 3.1); float w = one * (far + g) / max(r.y, 0.15); if (g > t || abs(d) > 0.078 + w) continue;
		float turn = atan(v.z - BED.y, v.x) / TAU * 12.0; float wt = w / (k == 0 ? 4.6 : 3.1) * 12.0 / TAU; float out_ = abs(mod(turn - (k == 0 ? 4.5 : 9.5) + 6.0, 12.0) - 6.0); // one length of each is out
		sum += WARM * strip * burns * soft(d, 0.078, w) * (1.0 - 0.98 * soft(out_, 0.5, wt)) * (1.0 - soft(abs(fract(turn) - 0.5) - 0.5, 0.02, wt)); }
	if (r.y < -0.001) { float g = -p.y / r.y; if (g < t) wall = air_at(p + r * g + vec3(stands.x, 0.3, stands.y), vec3(0.0, 1.0, 0.0)).rgb * 0.085; }
	return sum + wall;
}
