shader_type spatial;
render_mode ambient_light_disabled;
// Her windows, with a room behind each: a far wall, a floor, lamps hung in a row, and what grows in there against the light. There is no room.
uniform float home = 1.0;
uniform vec3 glow = vec3(1.0, 0.68, 0.38);
uniform sampler2D grime : repeat_enable, filter_linear_mipmap;
varying vec3 spot; varying vec3 looks; varying vec3 eye;
void vertex() { spot = VERTEX; looks = NORMAL; eye = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz; }
void fragment() {
	vec3 d = normalize(spot - eye); float in_ = sign(-looks.x); float lit = 0.0; vec3 col = vec3(0.0);
	float deep = 9.0; float go = deep / max(abs(d.x), 0.08); vec3 end = spot + d * go; float floor_ = 9.6; float roof = 27.5;
	float to = 1e4; if (d.y < -0.001) to = (floor_ - spot.y) / d.y; if (d.y > 0.001) to = min(to, (roof - spot.y) / d.y); float hit = min(go, to); vec3 p = spot + d * hit;
	// Two rows of lamps under the roof, and the light of them falling off down the wall and along the floor.
	float along = 0.0; for (int k = 0; k < 2; k++) { vec3 l = vec3(spot.x + in_ * (3.0 + 4.0 * float(k)), 25.4, (floor(p.z / 6.0) + 0.5) * 6.0); vec3 off = p - l; along += 5.5 / (3.0 + dot(off, off)); }
	float wall = step(go, to); col = glow * along * mix(0.55, 0.9, wall) * (0.75 + 0.5 * texture(grime, p.zy * 0.05).r);
	// A lamp itself, where one looks straight at it.
	for (int k = 0; k < 2; k++) { float x = 3.0 + 4.0 * float(k); float s = x / max(abs(d.x), 0.08); vec3 q = spot + d * s; vec2 w = vec2(abs(fract(q.z / 6.0) - 0.5) * 6.0, q.y - 25.4); col += vec3(1.0, 0.86, 0.66) * 7.0 * smoothstep(1.15, 0.95, w.x) * smoothstep(0.16, 0.10, abs(w.y)) * step(s, to); }
	// Leaves and stalks at three depths, black, thick at the foot.
	for (int k = 0; k < 3; k++) { float s = (0.9 + 1.9 * float(k)) / max(abs(d.x), 0.08); vec3 q = spot + d * s; float h = (q.y - 10.0) / 13.0; float n = texture(grime, q.zy * vec2(0.055, 0.035) + float(k) * 0.37).r * 0.62 + texture(grime, q.zy * vec2(0.31, 0.17) + float(k) * 0.11).r * 0.38; float leaf = smoothstep(0.0, 0.05, n - 0.40 - h * 0.42 + float(k) * 0.03); col = mix(col, col * 0.10 + glow * vec3(0.10, 0.16, 0.05) * 0.10, leaf * step(s, to) * (0.9 - 0.2 * float(k))); }
	float round_ = step(20.0, UV.x); if (round_ > 0.5) { col = glow * (1.6 - 1.1 * length(UV - vec2(20.5, 0.5))); }
	float film = texture(grime, spot.zy * 0.13).r; col *= mix(0.55, 1.0, film);
	ALBEDO = vec3(0.012); ROUGHNESS = 0.16; EMISSION = col * 2.3 * home + vec3(0.0012);
}
