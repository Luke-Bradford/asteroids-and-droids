shader_type spatial;
render_mode depth_draw_never, cull_back;
// The three panes of a window of the commons, tools/blender/commons_deck.py: the hand pane, leant on and wiped; the one that holds the air in; and the
// outermost, which grit has been hitting for a hundred years. What one sees of clean glass is what it shows of the room: here that is worked out, lamp by
// lamp, from where they hang, once on each of the inner two, and so everything bright stands there twice, a finger apart.
#define OWN_AIR
#include "res://kit/air.gdshaderinc"
#include "res://kit/commons_shows.gdshaderinc"
uniform sampler2D age : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D prints : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D trod : repeat_disable, filter_linear_mipmap;     // tools/commons_plan.py: in its last place, where the sun lies on the floor
uniform float kind = 0.0;                                            // 0 the hand pane, 1 the one behind it, 2 the outermost
uniform bool by_air = true;
instance uniform float which = 0.0;                                // the bay it stands in
varying vec3 pos;
varying float dust_;                                               // how much lies on it, for the sun behind it
varying float pit_;
varying float film_;                                               // and how thick what a cloth smeared over it
const vec3 DUST = vec3(0.21, 0.195, 0.17);
const float HALF = 1.965;                                          // half as wide as a pane
const vec3 LEANS[3] = vec3[3](vec3(-22.65, -36.13, -51.77), vec3(-5.80, -12.17, -21.75), vec3(-0.09, -1.55, -5.42)); // which way each looks, degrees up from level, at its foot, its middle and its head
const float TALL[3] = float[3](4.10, 4.10, 4.50);                  // the top one, the middle one, the lowest

void vertex() { pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz - vec3(stands.x, 0.0, stands.y); }

void fragment() {
	// The way out of Blender turns the second one over.
	float up = 1.0 - UV.y; int pane = int(floor(up / 10.0 + 0.01)); vec2 at = vec2(UV.x, up - float(pane) * 10.0); float tall = TALL[pane]; float lot = which * 3.0 + float(pane);
	vec2 dx = dFdx(UV); vec2 dy = dFdy(UV); float px = max(length(dx), length(dy)); vec2 off = fract(sin(vec2(lot * 127.1 + 3.7, lot * 311.7 + 9.2)) * 43758.5453);
	vec4 near = textureGrad(age, UV * 1.3 + off.yx, dx * 1.3, dy * 1.3); float patchy = cloud(at * 1.7 + off * 31.0) * 0.55 + cloud(at * 4.3 + off * 57.0) * 0.30 + near.b * 0.35;
	vec3 q_ = LEANS[pane]; float v_ = at.y / tall; float turn_ = radians(q_.x + (4.0 * q_.y - 3.0 * q_.x - q_.z) * v_ + (2.0 * q_.x + 2.0 * q_.z - 4.0 * q_.y) * v_ * v_); vec3 way = vec3(cos(turn_), sin(turn_), 0.0); vec3 eye = CAMERA_POSITION_WORLD - vec3(stands.x, 0.0, stands.y); vec3 look = pos - eye; float dist = length(look); look /= dist;
	float edge = clamp(dot(way, -look), 0.0, 1.0); float turned = 0.022 + 0.978 * pow(1.0 - edge, 4.6); turned = 2.0 * turned / (1.0 + turned);
	float side = HALF - abs(at.x);
	float dust = 0.0; vec3 shown = vec3(0.0); float grease = 0.0; pit_ = 0.0; film_ = 0.0;
	if (kind < 1.5) {
		// Rolled glass is never quite flat: what it shows leans a little, and every pane its own way.
		vec2 w = vec2(cloud(at * 1.3 + off * 40.0) - cloud(at * 1.3 + off * 40.0 + vec2(0.6, 0.0)), cloud(at * 0.9 + off * 70.0) - cloud(at * 0.9 + off * 70.0 + vec2(0.0, 0.6))) * 0.0009 + (fract(off * (kind < 0.5 ? 1.0 : 7.3)) - 0.5) * vec2(0.013, 0.017);
		vec3 up_ = normalize(vec3(way.y, -way.x, 0.0)); vec3 n = normalize(way + up_ * w.y + vec3(0.0, 0.0, 1.0) * w.x);
		vec3 r = reflect(look, n); float one = px / max(dist, 0.05) * edge + 0.00003; float low_ = 1.0 - edge; shown = shows(pos, r, dist, one, vec2(0.0), vec2(0.0), vec2(0.05 + 0.36 * low_ * low_, 0.0), 2.6); // a lamp is only just seen in it, unless one looks along the glass; what it lights is
		// The sun on the floor.
		if (r.y < -0.01) { float t = -pos.y / r.y; vec3 q = pos + r * t; vec2 on = vec2(q.x / 28.0 + 0.5, q.z / 50.0); if (abs(on.x - 0.5) < 0.5 && abs(on.y - 0.5) < 0.5) shown += vec3(0.33, 0.343, 0.356) * smoothstep(0.80, 0.95, textureLod(trod, on, clamp(log2(one * (dist + t) * 73.0), 0.0, 6.0)).a); }
		shown *= turned * (kind < 0.5 ? 0.26 * mix(0.65, 1.30, fract(off.x * 5.7)) : 0.10 * mix(0.35, 1.45, fract(off.y * 9.1))); // the one behind has the thicker coat against it, and no two coats took alike
	}
	if (kind < 0.5) {
		// Dust settles out of the air and slides down: thick along the lower rim and up its corners, thin by the shoulder, next to nothing over the head.
		// In the lower corners it lies deep, in one more than in the other; along the foot in drifts; over the head there is none.
		vec4 its = fract(vec4(off.x * 3.1, off.y * 5.3, off.x * 11.7, off.y * 13.9)); float left_ = length(vec2(HALF + at.x, at.y * 0.62)); float right_ = length(vec2(HALF - at.x, at.y * 0.62)); float drift = smoothstep(0.38, 0.72, cloud(vec2(at.x * 1.3 + off.x * 50.0, 3.0)) * 0.7 + 0.3 * cloud(vec2(at.x * 5.0, off.y * 20.0)));
		float low = (0.16 + 0.50 * its.x * its.x) * exp(-left_ / mix(0.06, 0.20, its.z)) + (0.16 + 0.50 * its.y * its.y) * exp(-right_ / mix(0.06, 0.20, its.w)) + exp(-at.y / mix(0.020, 0.050, its.x)) * 0.45 * drift + exp(-at.y / 0.8) * 0.030 * drift;
		dust = clamp(low * (0.35 + 1.1 * patchy) + 0.0025 + 0.004 * patchy, 0.0, 0.70);
		dust += 0.05 * smoothstep(0.2, 0.7, textureGrad(age, UV * 2.1 + off, dx * 2.1, dy * 2.1).g) * smoothstep(2.4, 1.0, at.y); // what buttons, cups and cleaning left in it, no higher than an arm
		// Nobody ever got the last of it off: a cloth went round, and what it left shows only before the sun.
		for (int k = 0; k < 3; k++) { vec2 e = at - vec2((fract(off.x * (3.7 + float(k) * 2.9)) - 0.5) * 3.0, tall * (0.15 + 0.35 * float(k) + 0.2 * fract(off.y * (5.1 + float(k))))); float turn = atan(e.y, e.x); film_ += smoothstep(1.5, 0.5, length(e)) * smoothstep(0.42, 0.72, cloud(vec2(length(e * vec2(0.85, 1.0)) * 46.0, turn * 1.6 + float(k) * 9.0))) * (0.4 + 0.6 * cloud(at * 3.0 + off * 11.0)) * smoothstep(0.012, 0.004, px); }
		if (pane == 2 && which == 3.0) { // The best one. Somebody wiped it, round and round, and leant on it, and it was so on the last day.
			vec2 c = at - vec2(0.12, 0.98); float round_ = length(c * vec2(0.72, 1.0)); float wiped = smoothstep(0.62, 0.40, round_ + (cloud(at * 5.0) - 0.5) * 0.16); dust *= 1.0 - 0.86 * wiped;
			for (int k = 0; k < 3; k++) { vec2 e = c + vec2(0.30 - 0.27 * float(k), 0.22 - 0.31 * float(k * k % 3)); float turn = atan(e.y, e.x); grease += wiped * 0.020 * smoothstep(0.45, 0.75, cloud(vec2(length(e * vec2(0.8, 1.0)) * 210.0, turn * 2.5 + float(k) * 9.0))) * smoothstep(0.3, 0.6, cloud(vec2(turn * 1.7 + float(k) * 5.0, length(e) * 7.0))) * smoothstep(0.0035, 0.0012, px); } // the way of the cloth
			vec3 brow[4] = vec3[4](vec3(-0.28, 0.92, 1.0), vec3(0.20, 1.02, 0.85), vec3(0.62, 0.78, 0.7), vec3(0.26, 0.99, 0.6)); // foreheads: of forty, a few came again and again
			for (int k = 0; k < 4; k++) { vec2 e = (at - brow[k].xy) / vec2(0.062, 0.036); float d = length(e) + (near.b - 0.35) * 0.7; grease += 0.026 * brow[k].z * smoothstep(1.25, 0.55, d) * (0.6 + 0.8 * textureGrad(prints, at * 3.0, dx * 3.0, dy * 3.0).r); }
			vec2 g = vec2(at.x, at.y); float hands = smoothstep(0.50, 0.15, abs(g.x - 0.55)) * smoothstep(0.30, 0.10, abs(g.y - 0.62)) + smoothstep(0.40, 0.1, abs(g.x + 0.62)) * smoothstep(0.24, 0.08, abs(g.y - 0.70));
			grease += 0.070 * hands * textureGrad(prints, vec2(at.x * 0.94 - at.y * 0.34, at.x * 0.34 + at.y * 0.94) * 7.5, dx * 7.5, dy * 7.5).r;
		}
		if (pane == 1 && which == 6.0) { // Water came down inside here once, from over the frame: it took the dust with it and left its edges.
			for (int k = 0; k < 5; k++) { if (k == 1 || k == 2) continue; float seed = float(k) * 7.7; float x0 = -1.10 + 0.42 * float(k) + 0.50 * dice(vec2(seed, 1.0)); float ends_ = k == 1 || k == 3 ? 0.0 : 1.6 * dice(vec2(seed, 5.0)); float x = x0 + (cloud(vec2(at.y * 2.1, seed)) - 0.5) * 0.10 + (cloud(vec2(at.y * 9.0, seed)) - 0.5) * 0.022;
				float w = 0.0045 + 0.006 * cloud(vec2(at.y * 3.0, seed + 3.0)); float d = abs(at.x - x); float on_ = smoothstep(ends_, ends_ + 0.10, at.y); dust += (0.20 - 0.035 * float(k)) * (stripe(d - w, 0.0012, px) - 0.1 * stripe(d, w, px)) * on_; }
			dust = max(dust, 0.0);
		}
	} else if (kind < 1.5) { dust = 0.003 + 0.08 * exp(-at.y / 0.022) * smoothstep(0.35, 0.75, cloud(vec2(at.x * 2.1, off.y * 40.0))); } else {
		// Pitted. Every grain that hit it left a crater with a crushed white lip; one sees the large ones, and the small as a haze.
		float haze = 0.0025 + 0.004 * patchy + 0.026 * exp(-at.y / 0.07) * patchy * smoothstep(0.3, 0.8, cloud(vec2(at.x * 0.9, off.x * 30.0)));
		for (int k = 0; k < 2; k++) { float cell = k == 0 ? 0.055 : 0.017; vec2 g = at / cell + off * 91.0; vec2 c = floor(g); float much = dice(c + float(k) * 9.0); float r = cell * (0.012 + 0.085 * pow(much, 7.0)); vec2 m = c + 0.2 + 0.6 * vec2(dice(c + 1.7), dice(c + 9.1)); float d = length(g - m) * cell; float soft = max(px, 0.0002);
			pit_ += clamp(0.5 - (d - r) / soft, 0.0, 1.0) * min(1.0, r * r * 3.0 / (soft * soft)) * step(0.35, much) * (0.5 + 1.0 * dice(c + 5.5)); }
		dust = haze + clamp(pit_, 0.0, 1.0) * 0.035;
	}
	float cover = clamp(dust + grease + 0.012 + (kind < 1.5 ? turned * 0.5 : 0.0), 0.02, 0.95); float lies = clamp(dust + grease * 0.8, 0.0, 0.95); dust_ = lies / cover;
	ALBEDO = DUST * lies / cover; ALPHA = cover; EMISSION = shown / cover;
	ROUGHNESS = 0.95; SPECULAR = 0.0; METALLIC = 0.0;
	vec4 off_ = air_at(pos + vec3(stands.x, 0.0, stands.y), way); IRRADIANCE = vec4(off_.rgb, off_.a);
}

// The sun stands behind it. Dust lets it through, most of it straight on; a pit throws it every way. (It was a bright spark once, and against black every one of them read as a star, before the planet too.)
void light() {
	if (LIGHT_IS_DIRECTIONAL) { float on = clamp(dot(VIEW, -LIGHT), 0.0, 1.0); DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * (0.05 + 0.50 * pow(on, 8.0) + film_ * (0.25 * pow(on, 24.0) + 1.6 * pow(on, 160.0)) + pit_ * (0.25 * pow(on, 16.0) + 2.0 * pow(on, 90.0))) / PI; }
	else DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * clamp(dot(NORMAL, LIGHT), 0.0, 1.0) / PI;
}
