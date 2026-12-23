shader_type spatial;
// A scanned surface with a history: grime climbing from the floor, streaks run down from
// above, dust settled on ledges, oil trodden in. Nothing aboard is ever quite clean.
uniform sampler2D diff : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D nor : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D arm : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D grime : repeat_enable, filter_linear_mipmap;
uniform float metres = 1.5;
uniform float metal = 0.5;
uniform float rough = 1.0;
uniform float bump = 1.0;
uniform float dirt = 1.0;
uniform float flatten = 0.5;    // how far the scan's own colours give way to the paint
uniform bool in_world = true;
varying vec3 pos; varying vec3 nrm;
void vertex() {
	pos = in_world ? (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz : VERTEX;
	nrm = in_world ? normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz) : NORMAL;
}
vec3 tri_c(vec3 p, vec3 w) { return texture(diff, p.zy).rgb * w.x + texture(diff, p.xz).rgb * w.y + texture(diff, p.xy).rgb * w.z; }
vec3 tri_a(vec3 p, vec3 w) { return texture(arm, p.zy).rgb * w.x + texture(arm, p.xz).rgb * w.y + texture(arm, p.xy).rgb * w.z; }
float tri_g(vec3 p, vec3 w) { return texture(grime, p.zy).r * w.x + texture(grime, p.xz).r * w.y + texture(grime, p.xy).r * w.z; }
void fragment() {
	vec3 n = normalize(nrm); vec3 w = pow(abs(n), vec3(6.0)); w /= w.x + w.y + w.z;
	vec3 p = pos / metres;
	vec3 scan = tri_c(p, w); float grey = dot(scan, vec3(0.33));
	vec3 col = mix(scan * 1.9, vec3(grey * 1.9), flatten) * COLOR.rgb;
	vec3 a = tri_a(p, w);
	vec2 bx = texture(nor, p.zy).xy * 2.0 - 1.0; vec2 by = texture(nor, p.xz).xy * 2.0 - 1.0; vec2 bz = texture(nor, p.xy).xy * 2.0 - 1.0;
	vec3 bent = normalize(n + (vec3(0.0, bx.y, bx.x) * w.x + vec3(by.x, 0.0, by.y) * w.y + vec3(bz.x, bz.y, 0.0) * w.z) * bump);
	NORMAL = normalize((VIEW_MATRIX * (in_world ? vec4(bent, 0.0) : MODEL_MATRIX * vec4(bent, 0.0))).xyz);
	float r = a.g * rough; float m = metal;
	float broad = tri_g(pos * 0.13, w); float fine = tri_g(pos * 0.9 + 3.7, w);
	float upright = 1.0 - smoothstep(0.3, 0.75, abs(n.y)); float ledge = smoothstep(0.6, 0.95, n.y);
	// Grime climbing the foot of every wall, and lying in broad patches higher up.
	float foot = in_world ? smoothstep(1.3, 0.0, pos.y + (fine - 0.5) * 1.3) * step(-0.3, pos.y) : 0.35;
	float patch = smoothstep(0.38, 0.95, broad * 0.6 + fine * 0.5);
	float soil = clamp(foot * 0.75 + patch * 0.7, 0.0, 1.0) * dirt;
	// Streaks: narrow, long, running down.
	float across = mix(pos.x, pos.z, step(abs(n.z), abs(n.x)));
	float run = texture(grime, vec2(across * 1.7, pos.y * 0.055 + 0.3)).r; float run2 = texture(grime, vec2(across * 0.43 + 0.5, pos.y * 0.03)).r;
	float streak = smoothstep(0.60, 0.80, run * 0.7 + run2 * 0.42) * upright * dirt;
	col = mix(col, col * vec3(0.30, 0.25, 0.20) + vec3(0.012, 0.009, 0.006), soil * 0.85);
	col = mix(col, vec3(0.16, 0.075, 0.03) * (0.5 + grey), streak * 0.6);
	r = mix(r, 0.95, soil * 0.6 + streak * 0.5); m = mix(m, 0.05, clamp(soil * 0.7 + streak, 0.0, 1.0));
	// Dust on anything facing up; on floors it is walked away and oil takes its place.
	float deck = in_world ? 1.0 - smoothstep(0.02, 0.2, abs(pos.y)) : 0.0;
	float dust = ledge * smoothstep(0.15, 0.95, broad * 0.7 + fine * 0.3) * dirt;
	col = mix(col, vec3(0.115, 0.10, 0.085), dust * mix(0.55, 0.30, deck)); r = mix(r, 1.0, dust * mix(0.8, 0.35, deck)); m *= 1.0 - dust * 0.7;
	float oil = ledge * smoothstep(0.66, 0.80, broad * 0.75 + fine * 0.3) * dirt * (in_world ? 1.0 : 0.0);
	col = mix(col, vec3(0.012, 0.010, 0.009), oil * 0.75); r = mix(r, 0.09, oil); m = mix(m, 0.0, oil);
	NORMAL = normalize(mix(NORMAL, (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz, oil * 0.85));
	ALBEDO = col; AO = a.r; AO_LIGHT_AFFECT = 0.4; ROUGHNESS = clamp(r, 0.05, 1.0); METALLIC = m;
}
