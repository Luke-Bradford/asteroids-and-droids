shader_type spatial;
// Asteroid rock, in metres: nearly as black as coal, with metal where a vein comes to the
// surface and a cut that glows until it cools. A camera that sees layer 12 sees heat instead.
uniform sampler2D diff : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D nor : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D arm : repeat_enable, filter_linear_mipmap_anisotropic;
uniform float metres = 9.0;
uniform float size = 1.0;                // what one unit of the mesh is, in metres
uniform vec4 whole = vec4(0.0);          // with w set: how much of each ore, in place of the mesh's own marks
uniform vec4 hot[12];                    // where it was cut, in metres, and how hot still
uniform vec3 sun = vec3(0.0, 1.0, 0.0);  // which way the sun is, in the rock's own space
uniform vec3 noon = vec3(0.0, 1.0, 0.0); // and where it was a while ago: rock warms slowly
varying vec3 pos; varying vec3 nrm;
void vertex() { pos = VERTEX * size; nrm = NORMAL; }
vec3 tri(sampler2D t, vec3 p, vec3 w) { return texture(t, p.zy).rgb * w.x + texture(t, p.xz).rgb * w.y + texture(t, p.xy).rgb * w.z; }
vec3 tri_n(sampler2D t, vec3 p, vec3 w) { return texture(t, p.zy).rgb * w.x + texture(t, p.xz).rgb * w.y + texture(t, p.xy).rgb * w.z; }
vec3 tri_a(sampler2D t, vec3 p, vec3 w) { return texture(t, p.zy).rgb * w.x + texture(t, p.xz).rgb * w.y + texture(t, p.xy).rgb * w.z; }
vec3 ember(float t) { return vec3(1.0, 0.16, 0.02) * smoothstep(0.02, 0.4, t) * 1.6 + vec3(1.0, 0.5, 0.12) * smoothstep(0.3, 0.75, t) * 5.0 + vec3(1.0, 0.92, 0.8) * smoothstep(0.7, 1.0, t) * 16.0; }
void fragment() {
	vec3 w = pow(abs(normalize(nrm)), vec3(5.0)); w /= w.x + w.y + w.z;
	vec3 p = pos / metres; vec3 q = pos.yzx / (metres * 5.3);
	vec3 a = tri_a(arm, p, w); vec3 base = tri(diff, p, w) * 0.6 + tri(diff, q, w) * 0.4;
	vec3 n = tri_n(nor, p, w) * 2.0 - 1.0; vec3 big = tri_n(nor, q, w) * 2.0 - 1.0; vec3 bump = vec3(n.xy + big.xy * 1.1, 0.0);
	vec3 local = normalize(nrm + (w.x * bump.zyx + w.y * bump.xzy + w.z * bump.xyz) * 0.8);
	float grey = dot(base, vec3(0.33)) * mix(0.55, 1.45, tri(diff, pos.zxy / (metres * 0.21), w).g);
	float patches = sin(pos.x * 9.0 + 2.0 * sin(pos.y * 7.0 + 1.0)) * sin(pos.z * 8.0 + 2.0 * sin(pos.x * 6.0)) * 0.34 * whole.w;
	vec3 vein = smoothstep(vec3(0.38), vec3(0.66), mix(COLOR.rgb, whole.rgb, whole.w) + patches + (grey - 0.35) * 0.9);
	float glow = 0.0; float soot = 0.0;
	for (int k = 0; k < 12; k++) { if (hot[k].w <= 0.0) continue; float d = distance(pos, hot[k].xyz); glow = max(glow, hot[k].w * exp(-d * d * 0.16)); soot = max(soot, exp(-d * d * 0.03)); }
	if ((CAMERA_VISIBLE_LAYERS & 2048u) != 0u) {
		float day = max(dot(normalize(nrm), noon), 0.0); float metal = max(vein.r, vein.g);
		float t = mix(0.10 + 0.46 * pow(day, 0.7), 0.36, metal * 0.75) + (grey - 0.35) * 0.05 + glow * 0.9;
		ALBEDO = vec3(0.0); SPECULAR = 0.0; ROUGHNESS = 1.0; EMISSION = vec3(pow(clamp(t, 0.0, 1.0), 2.2)); // the camera gives it its colours
	} else {
		vec3 col = vec3(pow(grey, 1.5) * 0.30) * vec3(1.0, 0.95, 0.88);
		col = mix(col, vec3(0.46, 0.27, 0.17) * (0.35 + grey), vein.r * 0.9);
		col = mix(col, vec3(0.44, 0.47, 0.36) * (0.45 + grey), vein.g * 0.9);
		col = mix(col, vec3(0.42, 0.55, 0.80) * (0.4 + grey), vein.b * 0.9);
		float metal = max(vein.r * 0.75, vein.g * 0.9);
		ALBEDO = col * (1.0 - soot * 0.6); AO = a.r; METALLIC = metal; ROUGHNESS = mix(mix(a.g, 0.42, metal), 0.18, vein.b); EMISSION = ember(glow);
		NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(local, 0.0)).xyz);
	}
}
