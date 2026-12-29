shader_type canvas_item;
render_mode unshaded;
// What a droid sees by: an old industrial camera, a good one. The picture goes through it in the order it does in a real one. The lens bends it,
// parts its colours toward the corners and darkens them; the sensor adds its own noise, most where there is least light; what
// works out the picture sharpens it, lets the colour drag a little, gives up on the last of the highlights, and never gets its black quite black.
// The dust on the front glass, and the glow round what is too bright, are done before this: see MillEye.
uniform sampler2D seen : hint_screen_texture, repeat_disable, filter_linear;
uniform float much : hint_range(0.0, 1.0) = 1.0;
uniform bool fine = true;
// How far the picture bulges, how far red and blue part in the corners, how much is lost there, and how loud the noise is.
uniform float bulge = 0.05;
uniform float parts = 0.0011;
uniform float dims = 0.24;
uniform float noise = 0.020;
uniform vec3 black = vec3(0.014, 0.021, 0.024);
uniform float edge = 0.55;
uniform int beat = 0;

const vec3 EYE = vec3(0.2126, 0.7152, 0.0722);

uvec3 pick(uvec3 v) {  // pcg3d: Jarzynski and Olano, 2020
	v = v * 1664525u + 1013904223u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; v ^= v >> 16u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; return v;
}

// What is white in the picture spills into what is beside it, along the line further than across. The engine's glow goes by how much light there
// is, and leaves a thin lamp that is only just white with an edge like cut paper.
vec3 spill(vec2 at, vec2 s) { return max(textureLod(seen, at + s, 0.0).rgb - 0.62, 0.0) + max(textureLod(seen, at - s, 0.0).rgb - 0.62, 0.0); }

void fragment() {
	vec2 px = SCREEN_PIXEL_SIZE; vec2 a = vec2(px.y / px.x, 1.0); vec2 d = UV - 0.5; vec2 p = d * 2.0 * a / length(a); float r2 = dot(p, p);
	// The corners stay the corners: the middle is what comes nearer, so there is never an edge to be seen.
	float k = bulge * much; float f = parts * much; float bend = (1.0 + k * r2) / ((1.0 + k) * (1.0 + f)); f *= r2 * r2; vec2 at = 0.5 + d * bend;
	vec3 c = textureLod(seen, at, 0.0).rgb; c.r = textureLod(seen, 0.5 + d * (bend + f), 0.0).r; c.b = textureLod(seen, 0.5 + d * (bend - f), 0.0).b;
	float l = dot(c, EYE); float size = max(1.0, 1.0 / (px.y * 1080.0));
	if (fine) {
		vec2 s = px * size * 1.2; vec3 last = textureLod(seen, at - vec2(s.x, 0.0), 0.0).rgb; float around = dot(last + textureLod(seen, at + vec2(s.x, 0.0), 0.0).rgb + textureLod(seen, at + vec2(0.0, s.y), 0.0).rgb + textureLod(seen, at - vec2(0.0, s.y), 0.0).rgb, EYE) * 0.25;
		c += clamp((l - around) * edge * much, -0.05, 0.06) * (1.0 - smoothstep(0.45, 0.80, max(l, around)));  // a lamp has no edge to find
		c += (last - dot(last, EYE) - (c - dot(c, EYE))) * 0.5 * much;  // colour comes a little late along the line
		l = mix(l, around, 0.8); s = px * size;
		vec3 w = spill(at, s * vec2(1.5, 0.0)) * 0.24 + spill(at, s * vec2(0.0, 1.5)) * 0.24 + spill(at, s * vec2(4.5, 1.0)) * 0.13 + spill(at, s * vec2(-1.0, 4.0)) * 0.10 + spill(at, s * vec2(9.0, -2.0)) * 0.06 + spill(at, s * vec2(3.0, 7.5)) * 0.045;
		c += w * 1.7 * (1.0 - clamp(c, 0.0, 1.0)) * much;
	}
	c = max(c, 0.0); float falls = 1.0 + dims * much * r2; c /= falls;  // the root of what the light itself does: this is a picture, not light
	vec3 t = max(c - 0.6, 0.0); c -= t * t * 0.30 * much;
	uvec3 h = pick(uvec3(uvec2(FRAGCOORD.xy / size), uint(beat))); vec3 n = vec3(h >> 8u) / 16777216.0;
	float loud = noise * much * (0.22 + 0.78 * exp(-l * 7.0)) / falls;
	c += ((n.x + n.y - 1.0) * vec3(1.0) + (n.z - 0.5) * vec3(0.55, -0.12, -0.75)) * loud * 1.7;
	COLOR = vec4(black * much + c * (1.0 - black * much), 1.0);
}
