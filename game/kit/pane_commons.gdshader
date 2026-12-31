shader_type spatial;
render_mode depth_draw_never, cull_back;
// The three panes of a window of the commons, tools/blender/commons_deck.py: the hand pane, leant on and wiped; the one that holds the air in; and the
// outermost, which grit has been hitting for a hundred years. What one sees of clean glass is what it shows of the room: here that is worked out, lamp by
// lamp, from where they hang, once on each of the inner two, and so everything bright stands there twice, a finger apart.
#define OWN_AIR
#include "res://kit/air.gdshaderinc"
uniform sampler2D age : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D prints : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D trod : repeat_disable, filter_linear_mipmap;     // tools/commons_plan.py: in its last place, where the sun lies on the floor
uniform float kind = 0.0;                                            // 0 the hand pane, 1 the one behind it, 2 the outermost
uniform vec3 burns = vec3(1.0);                                    // how brightly the room's lamps burn: Commons
uniform float strip = 9.0;                                         // and how bright their glass is then
uniform vec2 stands = vec2(0.0, 108.0);                            // the room's nought in the world: MillView.CREW
uniform bool by_air = true;
instance uniform float which = 0.0;                                // the bay it stands in
varying vec3 pos;
varying float dust_;                                               // how much lies on it, for the sun behind it
varying float pit_;
const vec3 DUST = vec3(0.21, 0.195, 0.17);
const float HALF = 1.965;                                          // half as wide as a pane
const float TALL[3] = float[3](4.10, 4.10, 4.50);                  // the top one, the middle one, the lowest
const float POWER = 1.0 / 0.62;                                        // the line of the vault: tools/blender/commons.py, curve
const float SETS = 0.172;                                           // how far in from it the strips on its ribs are
const vec3 WARM = vec3(1.0, 0.90, 0.775);

void vertex() { pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz - vec3(stands.x, 0.0, stands.y); }

float dice(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float cloud(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(dice(i), dice(i + vec2(1.0, 0.0)), f.x), mix(dice(i + vec2(0.0, 1.0)), dice(i + vec2(1.0, 1.0)), f.x), f.y);
}
float stripe(float d, float w, float px) { float h = max(px, 1e-5) * 0.5; return clamp(min(d + h, w) - max(d - h, -w), 0.0, 2.0 * h) / (2.0 * h); }

float past(vec3 q) { return pow(abs(q.x) / (14.0 - SETS), POWER) + pow(abs(max(q.y, 0.0)) / (15.0 - SETS), POWER) - 1.0; }

// What the room shows along `r` from `p`, seen from `far` metres before that. `one`: how wide a dot is, a metre off.
vec3 room(vec3 p, vec3 r, float far, float one) {
	vec3 sum = vec3(0.0);
	// Up to the vault: from a pane there is one place where the way leaves it.
	float a = 0.6; float b = 60.0; if (past(p + r * a) < 0.0) {
		for (int k = 0; k < 9; k++) { float m = (a + b) * 0.5; if (past(p + r * m) < 0.0) a = m; else b = m; }
		float t = (a + b) * 0.5; for (int k = 0; k < 2; k++) { float g = past(p + r * t); float s = (past(p + r * (t + 0.02)) - g) / 0.02; t = clamp(t - g / (abs(s) > 1e-4 ? s : 1e-4), a - 0.3, b + 0.3); }
		vec3 q = p + r * t; float rib = round(q.z / 5.0); float dz = q.z - rib * 5.0; float px = one * (far + t) * 1.15;
		if (q.y > 0.7 && rib > -0.5 && rib < 10.5) {
			float lit = (rib == 1.0 || rib == 4.0 || rib == 5.0 || rib == 8.0 || rib == 9.0) ? 1.0 : 0.0;
			float up = q.x < 0.0 ? 1.0 : smoothstep(5.0, 5.4, q.y); // on the right they begin over the gallery
			float run = atan(q.y / 15.0, q.x / 14.0) / PI * 18.0; float gap = 1.0 - stripe(abs(fract(run) - 0.5) - 0.5, 0.022, px / 1.7); float gone = step(0.14, dice(vec2(floor(run) + (dz > 0.0 ? 40.0 : 3.0), rib)));
			sum += WARM * strip * lit * up * gap * gone * stripe(abs(dz) - 0.2125, 0.0325, px);
		}
	}
	// The strip under the gallery's lip.
	if (r.x > 0.02) { float t = (10.68 - p.x) / r.x; vec3 q = p + r * t; float bay = floor(q.z / 5.0); float ends = abs(q.z - (bay + 0.5) * 5.0);
		if (bay >= 0.0 && bay < 10.0 && bay != 5.0 && bay != 7.0) sum += WARM * strip * 0.8 * stripe(q.y - 4.52, 0.030, one * (far + t)) * smoothstep(2.32, 2.28, ends); }
	// The two rings over the garden, which one sees from below.
	if (r.y > 0.02) for (int k = 0; k < 2; k++) { float t = ((k == 0 ? 10.35 : 9.05) - p.y) / r.y; vec3 q = p + r * t; float d = length(q.xz - vec2(0.0, 27.0)) - (k == 0 ? 4.6 : 3.1); float turn = atan(q.z - 27.0, q.x) / TAU * 12.0; float n = mod(floor(turn) + 12.0, 12.0);
		if (t < 40.0 && n != (k == 0 ? 4.0 : 9.0)) sum += WARM * strip * stripe(d, 0.078, one * (far + t) / max(r.y, 0.15)) * smoothstep(0.49, 0.47, abs(fract(turn) - 0.5)); }
	sum *= burns;
	// The sun on the floor.
	if (r.y < -0.01) { float t = -p.y / r.y; vec3 q = p + r * t; vec2 on = vec2(q.x / 28.0 + 0.5, q.z / 50.0); if (abs(on.x - 0.5) < 0.5 && abs(on.y - 0.5) < 0.5) sum += vec3(0.074, 0.077, 0.080) * smoothstep(0.80, 0.95, textureLod(trod, on, clamp(log2(one * (far + t) * 73.0), 0.0, 6.0)).a); }
	return sum + air_at(p + r * 5.0, -r).rgb * 0.16;
}

void fragment() {
	// The way out of Blender turns the second one over.
	float up = 1.0 - UV.y; int pane = int(floor(up / 10.0 + 0.01)); vec2 at = vec2(UV.x, up - float(pane) * 10.0); float tall = TALL[pane]; float lot = which * 3.0 + float(pane);
	vec2 dx = dFdx(UV); vec2 dy = dFdy(UV); float px = max(length(dx), length(dy)); vec2 off = fract(sin(vec2(lot * 127.1 + 3.7, lot * 311.7 + 9.2)) * 43758.5453);
	vec4 near = textureGrad(age, UV * 1.3 + off.yx, dx * 1.3, dy * 1.3); float patchy = cloud(at * 1.7 + off * 31.0) * 0.55 + cloud(at * 4.3 + off * 57.0) * 0.30 + near.b * 0.35;
	vec3 way = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec3 eye = CAMERA_POSITION_WORLD - vec3(stands.x, 0.0, stands.y); vec3 look = pos - eye; float dist = length(look); look /= dist;
	float edge = clamp(dot(way, -look), 0.0, 1.0); float turned = 0.04 + 0.96 * pow(1.0 - edge, 5.0); turned = 2.0 * turned / (1.0 + turned);
	float side = HALF - abs(at.x);
	float dust = 0.0; vec3 shown = vec3(0.0); float grease = 0.0; pit_ = 0.0;
	if (kind < 1.5) {
		// Rolled glass is never quite flat: what it shows leans a little, and every pane its own way.
		vec2 w = vec2(cloud(at * 1.3 + off * 40.0) - cloud(at * 1.3 + off * 40.0 + vec2(0.6, 0.0)), cloud(at * 0.9 + off * 70.0) - cloud(at * 0.9 + off * 70.0 + vec2(0.0, 0.6))) * 0.0030 + (fract(off * (kind < 0.5 ? 1.0 : 7.3)) - 0.5) * 0.0090;
		vec3 up_ = normalize(vec3(way.y, -way.x, 0.0)); vec3 n = normalize(way + up_ * w.y + vec3(0.0, 0.0, 1.0) * w.x);
		shown = room(pos, reflect(look, n), dist, px / max(dist, 0.05) * edge + 0.00003) * turned * (kind < 0.5 ? 1.0 : 0.55); // the one behind has a coat against it
	}
	if (kind < 0.5) {
		// Dust settles out of the air and slides down: thick along the lower rim and up its corners, thin by the shoulder, next to nothing over the head.
		float low = exp(-at.y / 0.050) * 0.60 + exp(-length(vec2(side, at.y) * vec2(1.0, 0.62)) / 0.13) * 0.55 + exp(-at.y / 0.7) * 0.045 + exp(-side / 0.035) * exp(-at.y / 1.2) * 0.25;
		dust = clamp(low * (0.45 + 1.0 * patchy) + 0.006 + 0.012 * patchy, 0.0, 0.70);
		dust += 0.05 * smoothstep(0.2, 0.7, textureGrad(age, UV * 2.1 + off, dx * 2.1, dy * 2.1).g) * smoothstep(2.4, 1.0, at.y); // what buttons, cups and cleaning left in it, no higher than an arm
		if (pane == 2 && which == 3.0) { // The best one. Somebody wiped it, round and round, and leant on it, and it was so on the last day.
			vec2 c = at - vec2(0.12, 0.98); float round_ = length(c * vec2(0.72, 1.0)); float wiped = smoothstep(0.62, 0.40, round_ + (cloud(at * 5.0) - 0.5) * 0.16); dust *= 1.0 - 0.86 * wiped;
			for (int k = 0; k < 3; k++) { vec2 e = c + vec2(0.30 - 0.27 * float(k), 0.22 - 0.31 * float(k * k % 3)); float turn = atan(e.y, e.x); grease += wiped * 0.020 * smoothstep(0.45, 0.75, cloud(vec2(length(e * vec2(0.8, 1.0)) * 210.0, turn * 2.5 + float(k) * 9.0))) * smoothstep(0.3, 0.6, cloud(vec2(turn * 1.7 + float(k) * 5.0, length(e) * 7.0))) * smoothstep(0.0035, 0.0012, px); } // the way of the cloth
			vec3 brow[4] = vec3[4](vec3(-0.28, 0.92, 1.0), vec3(0.20, 1.02, 0.85), vec3(0.62, 0.78, 0.7), vec3(0.26, 0.99, 0.6)); // foreheads: of forty, a few came again and again
			for (int k = 0; k < 4; k++) { vec2 e = (at - brow[k].xy) / vec2(0.062, 0.036); float d = length(e) + (near.b - 0.35) * 0.7; grease += 0.085 * brow[k].z * smoothstep(1.25, 0.55, d) * (0.6 + 0.8 * textureGrad(prints, at * 3.0, dx * 3.0, dy * 3.0).r); }
			vec2 g = vec2(at.x, at.y); float hands = smoothstep(0.50, 0.15, abs(g.x - 0.55)) * smoothstep(0.30, 0.10, abs(g.y - 0.62)) + smoothstep(0.40, 0.1, abs(g.x + 0.62)) * smoothstep(0.24, 0.08, abs(g.y - 0.70));
			grease += 0.11 * hands * textureGrad(prints, vec2(at.x * 0.94 - at.y * 0.34, at.x * 0.34 + at.y * 0.94) * 7.5, dx * 7.5, dy * 7.5).r;
		}
		if (pane == 1 && which == 6.0) { // Water came down inside here once, from over the frame: it took the dust with it and left its edges.
			for (int k = 0; k < 5; k++) { float seed = float(k) * 7.7; float x0 = -0.95 + 0.33 * float(k) + 0.16 * dice(vec2(seed, 1.0)); float ends_ = k == 1 || k == 3 ? 0.0 : 1.6 * dice(vec2(seed, 5.0)); float x = x0 + (cloud(vec2(at.y * 2.1, seed)) - 0.5) * 0.10 + (cloud(vec2(at.y * 9.0, seed)) - 0.5) * 0.022;
				float w = 0.0045 + 0.006 * cloud(vec2(at.y * 3.0, seed + 3.0)); float d = abs(at.x - x); float on_ = smoothstep(ends_, ends_ + 0.10, at.y); dust += (0.20 * stripe(d - w, 0.0012, px) - 0.02 * stripe(d, w, px)) * on_; }
			dust = max(dust, 0.0);
		}
	} else if (kind < 1.5) { dust = 0.004 + 0.16 * exp(-at.y / 0.03) + 0.05 * exp(-length(vec2(side, at.y)) / 0.12); } else {
		// Pitted. Every grain that hit it left a crater with a crushed white lip; one sees the large ones, and the small as a haze.
		float haze = 0.004 + 0.010 * patchy + 0.03 * exp(-side / 0.05) + 0.03 * exp(-at.y / 0.06);
		for (int k = 0; k < 2; k++) { float cell = k == 0 ? 0.055 : 0.017; vec2 g = at / cell + off * 91.0; vec2 c = floor(g); float much = dice(c + float(k) * 9.0); float r = cell * (0.012 + 0.085 * pow(much, 7.0)); vec2 m = c + 0.2 + 0.6 * vec2(dice(c + 1.7), dice(c + 9.1)); float d = length(g - m) * cell; float soft = max(px, 0.0002);
			pit_ += clamp(0.5 - (d - r) / soft, 0.0, 1.0) * min(1.0, r * r * 3.0 / (soft * soft)) * step(0.35, much) * (0.5 + 1.0 * dice(c + 5.5)); }
		dust = haze + clamp(pit_, 0.0, 1.0) * 0.10;
	}
	float cover = clamp(dust + grease + 0.012 + (kind < 1.5 ? turned * 0.5 : 0.0), 0.02, 0.95); float lies = clamp(dust + grease * 0.8, 0.0, 0.95); dust_ = lies / cover;
	ALBEDO = DUST * lies / cover; ALPHA = cover; EMISSION = shown / cover;
	ROUGHNESS = 0.95; SPECULAR = 0.0; METALLIC = 0.0;
	vec4 off_ = air_at(pos + vec3(stands.x, 0.0, stands.y), way); IRRADIANCE = vec4(off_.rgb, off_.a);
}

// The sun stands behind it. Dust lets it through, most of it straight on; a pit throws it every way, and is a spark.
void light() {
	if (LIGHT_IS_DIRECTIONAL) { float on = clamp(dot(VIEW, -LIGHT), 0.0, 1.0); DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * (0.05 + 0.50 * pow(on, 8.0) + pit_ * (25.0 * pow(on, 16.0) + 420.0 * pow(on, 70.0))) / PI; }
	else DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * clamp(dot(NORMAL, LIGHT), 0.0, 1.0) / PI;
}
