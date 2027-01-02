shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled, cull_disabled;
// The dark along the foot of a cable. No lamp here draws it, and without it the cable looks pasted on the floor. A flat strip on what each point of the cable
// lies on: UV.y links along, UV.x across; `under` is where, and how dark (none where the cable hangs free), `faces` the way that surface faces.
const int MOST = 128;
uniform vec4 under[MOST];
uniform vec3 faces[MOST];
uniform int count = 6;
uniform float half_ = 0.072;
uniform float deep = 0.70;
varying float dark;
void vertex() {
	int i = clamp(int(UV.y), 0, count - 2); float t = UV.y - float(i); float u = 1.0 - t;
	vec4 b = under[i]; vec4 c = under[i + 1]; vec4 a = i > 0 ? under[i - 1] : b * 2.0 - c; vec4 d = i + 2 < count ? under[i + 2] : c * 2.0 - b;
	// The same curve as the cable's own, kit/cable.gdshader.
	vec3 mid = (a.xyz * u * u * u + b.xyz * (3.0 * t * t * t - 6.0 * t * t + 4.0) + c.xyz * (3.0 * u * u * u - 6.0 * u * u + 4.0) + d.xyz * t * t * t) / 6.0;
	vec3 way = -a.xyz * u * u + b.xyz * (3.0 * t * t - 4.0 * t) + c.xyz * (4.0 * u - 3.0 * u * u) + d.xyz * t * t; way = length(way) > 1e-5 ? normalize(way) : vec3(1.0, 0.0, 0.0);
	vec3 up = mix(faces[i], faces[i + 1], t); up = length(up) > 1e-3 ? normalize(up) : vec3(0.0, 1.0, 0.0); vec3 side = cross(way, up); side = length(side) > 1e-3 ? normalize(side) : vec3(0.0);
	VERTEX = mid + up * 0.0025 + side * (UV.x * 2.0 - 1.0) * half_; NORMAL = up; dark = mix(b.w, c.w, t);
	// A hair nearer to the eye, or far off it and the floor take turns.
	float off = length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz); VERTEX += normalize((inverse(MODELVIEW_MATRIX) * vec4(0.0, 0.0, 0.0, 1.0)).xyz - VERTEX) * off * 0.0016; dark *= 1.0 - smoothstep(9.0, 16.0, off);
}
void fragment() { float x = abs(UV.x * 2.0 - 1.0); float foot = 1.0 - smoothstep(0.20, 1.0, x); ALBEDO = vec3(0.0); ALPHA = deep * dark * pow(foot, 1.5); }
