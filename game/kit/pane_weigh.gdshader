shader_type spatial;
render_mode depth_draw_never, cull_back;
#define OWN_AIR
#include "res://kit/air.gdshaderinc"
// The weigh house's glass, seen from inside. Nobody washed it but whoever sat before it, and that with a sleeve; what lies on the rest takes the light of the
// lamp from the side. And as it is dark behind it, it shows the room: the ray is followed back into that plain box, and what it meets is lit by the air there.
uniform sampler2D age : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D marks : repeat_disable, filter_linear_mipmap_anisotropic;
uniform bool by_air = false; // as in pane.gdshader, which this takes the place of
uniform float across = 24.0;
uniform float dusty = 1.0;
varying vec3 in_house;
varying vec3 eye_there;

const float WIDE = 7.0; const float DECK = 5.0; const float BARS = 2.0; const float BACK = -8.0; // as in tools/blender/weigh_house.py

void vertex() { in_house = VERTEX; eye_there = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz; }

// How clean a sleeve left it that went to and fro about an elbow at `c`: 0 to 1, with the streaks it drew.
float wiped(vec2 p, vec2 c, float reach, float lean) {
	vec2 d = p - c; float r = length(d); float turn = atan(d.x, d.y) - lean; float streaks = texture(age, vec2(r * 2.6, turn * 0.05 + c.x)).b;
	return smoothstep(0.16, 0.26, r) * (1.0 - smoothstep(reach - 0.07, reach, r + (streaks - 0.4) * 0.12)) * (1.0 - smoothstep(0.75, 1.0, abs(turn) + (streaks - 0.4) * 0.25)) * (0.80 + 0.35 * smoothstep(0.55, 0.25, streaks));
}

// How near a ray comes to a tube that burns, as light.
float tube(vec3 o, vec3 d, vec3 a, vec3 b, float soft) {
	vec3 u = b - a; vec3 w = o - a; float uu = dot(u, u); float ud = dot(u, d); float t = clamp((dot(u, w) - ud * dot(d, w)) / max(uu - ud * ud, 0.0001), 0.0, 1.0);
	vec3 q = a + u * t - o; float along_ = dot(q, d); float off = length(q - d * along_); float wide = 0.035 + soft * along_;
	return along_ > 0.0 ? exp(-off * off / (wide * wide)) * 0.035 / wide : 0.0;
}

// What the lamps themselves give a place that looks along n: the air holds only what comes off the walls.
vec3 from_lamps(vec3 p, vec3 n) {
	vec3 sum = vec3(0.0); vec3 l = vec3(-2.3, 6.98, -2.7) - p; sum += vec3(1.0, 0.89, 0.73) * 6.6 * max(dot(n, l), 0.0) / pow(dot(l, l) + 0.3, 1.5) * smoothstep(-0.2, 0.5, l.y);
	l = vec3(6.8, 6.0, -3.9) - p; sum += vec3(1.0, 0.87, 0.70) * 4.4 * max(dot(n, l), 0.0) / pow(dot(l, l) + 0.3, 1.5) * smoothstep(-0.2, 0.5, l.y);
	l = vec3(0.0, 6.0, -7.8) - p; sum += vec3(0.93, 0.95, 0.90) * 3.2 * max(dot(n, l), 0.0) / pow(dot(l, l) + 0.3, 1.5) * smoothstep(-0.2, 0.5, l.y);
	l = vec3(1.2, 8.98, 7.76) - p; sum += vec3(1.0, 0.88, 0.71) * 2.4 * max(dot(n, l), 0.0) / pow(dot(l, l) + 0.3, 1.5) * smoothstep(-0.2, 0.5, l.y); return sum;
}

void fragment() {
	vec3 in_ = in_house; vec3 d = normalize(in_ - eye_there); vec2 at = in_.xy;
	float side = 1.75 - abs(mod(at.x + WIDE, 3.5) - 1.75); float low = at.y - 5.53; float high = 9.13 - at.y; float rim = min(side, min(low, high));
	vec4 a = texture(age, at * 0.23 + 0.31); vec4 b = texture(age, at * 1.3); vec4 smear = texture(age, at * vec2(0.62, 0.41) + 0.7); // nothing ran down it, for nothing was ever wet
	float dirt = 0.20 + 0.34 * exp(-max(rim, 0.0) / 0.16) + 0.30 * exp(-max(low, 0.0) / 0.55) + (a.a - 0.35) * 0.45 + (smear.b - 0.4) * 0.14 + (b.b - 0.4) * 0.12;
	float clean = max(max(wiped(at, vec2(-0.62, 5.74), 0.86, 0.10), wiped(at, vec2(0.50, 5.70), 0.80, 0.05)), wiped(at, vec2(-1.02, 5.92), 0.62, -0.35) * 0.7);
	dirt = clamp(dirt * (1.0 - 0.88 * clamp(clean, 0.0, 1.0)), 0.0, 1.0) * dusty;
	vec3 here = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz; vec3 house = here - in_;
	// The room in it.
	vec3 r = vec3(d.x, d.y, -abs(d.z)); vec3 inv = 1.0 / (abs(r) + 0.0001);
	float tx = (WIDE - in_.x * sign(r.x)) * inv.x; float tz = (in_.z - BACK) * inv.z; float ty = r.y > 0.0 ? 60.0 : (in_.y - DECK) * inv.y; float bars_ = (in_.z - BARS) * inv.z;
	if (r.y < 0.0 && ty > bars_) ty = in_.y * inv.y; // past the gallery's edge one looks down on the floor
	if (r.y > 0.0) { ty = (14.0 - in_.y) * inv.y; float slope = 3.0 / 11.0; float tr = (11.0 + (in_.z - BACK) * slope - in_.y) / (r.y - r.z * slope); if (tr > 0.0 && in_.z + r.z * tr < 3.0) ty = min(ty, tr); }
	float t = min(tx, min(ty, tz)); vec3 hit = in_ + r * t; vec3 n; float ribs; vec3 paint = vec3(0.10, 0.10, 0.088);
	if (t == tx) { n = vec3(-sign(r.x), 0.0, 0.0); ribs = hit.z; } else if (t == tz) { n = vec3(0.0, 0.0, 1.0); ribs = hit.x + 1.0; } else { n = vec3(0.0, -sign(r.y), 0.0); ribs = hit.x; }
	float blur = 0.03 + t * 0.012; float rib = 1.0 - smoothstep(0.07, 0.07 + blur, abs(mod(ribs + 1.0, 2.0) - 1.0));
	if (n.y > 0.5) paint = vec3(0.13, 0.12, 0.10); else { paint *= mix(1.0, 0.5, rib); if (n.y == 0.0) paint *= mix(1.0, 0.45, smoothstep(2.6 - blur, 2.6 + blur, hit.y) ); }
	vec3 room = paint * (air_at(house + hit + n * 0.1, n).rgb + from_lamps(hit, n) * lamps_on * 3.0);
	float rail_ = in_.y + r.y * bars_; room *= 1.0 - 0.7 * (1.0 - smoothstep(0.03, 0.05 + 0.01 * bars_, abs(rail_ - 5.88))); // the rail stands before it
	float soft = 0.002 + 0.012 * dirt; vec3 warm = vec3(1.0, 0.88, 0.70);
	vec3 lamps_ = warm * (tube(in_, r, vec3(-3.1, 6.98, -2.7), vec3(-1.5, 6.98, -2.7), soft) + 0.8 * tube(in_, r, vec3(6.8, 6.0, -4.5), vec3(6.8, 6.0, -3.3), soft)) + vec3(0.93, 0.95, 0.9) * 0.6 * tube(in_, r, vec3(-0.6, 6.0, -7.8), vec3(0.6, 6.0, -7.8), soft);
	float face = clamp(abs(d.z), 0.0, 1.0); float back = 0.19 + 0.76 * pow(1.0 - face, 4.0); // four leaves of it, and each gives its share
	vec3 mirrored = (room + lamps_ * 1.8 * lamps_on) * back * (1.0 - 0.75 * dirt);
	// What lies on it is lit from any side.
	vec3 lies = vec3(0.150, 0.142, 0.126) * air_at(here - vec3(0.0, 0.0, 0.10), normalize(vec3(0.0, 0.75, -0.66))).rgb * dirt; lies += vec3(0.150, 0.142, 0.126) * from_lamps(in_ - vec3(0.0, 0.0, 0.05), normalize(vec3(0.0, 0.75, -0.66))) * lamps_on * dirt * 1.6;
	ALPHA = clamp(0.10 + dirt * 0.62 + pow(1.0 - face, 3.0) * 0.35, 0.0, 0.94);
	ALBEDO = vec3(0.0); ROUGHNESS = 1.0; SPECULAR = 0.0; METALLIC = 0.0; IRRADIANCE = vec4(0.0, 0.0, 0.0, 1.0); RADIANCE = vec4(0.0, 0.0, 0.0, 1.0);
	EMISSION = (mirrored + lies) / ALPHA;
}
