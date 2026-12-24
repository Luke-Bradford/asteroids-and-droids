shader_type spatial;
// An asteroid, in metres: black broken stone where it stands,
// gravel where it lies flat, and metal where a vein comes to the surface.
uniform sampler2D diff : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D nor : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D arm : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D low_diff : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D low_nor : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D low_arm : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D cracks : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float metres = 3.4;
uniform vec4 hot[12];
varying vec3 pos; varying vec3 nrm;
void vertex() { pos = VERTEX; nrm = NORMAL; }
// Each plane of the three reads the two axes that lie in it, whatever the scale or the shift. `turn` lays
// a second reading across the first, so that no patch comes round again beside itself.
vec2 lay(vec2 p, float turn) { return vec2(p.x * cos(turn) - p.y * sin(turn), p.x * sin(turn) + p.y * cos(turn)); }
vec3 three(sampler2D t, vec3 p, vec3 w, float turn) { return texture(t, lay(p.zy, turn)).rgb * w.x + texture(t, lay(p.xz, turn)).rgb * w.y + texture(t, lay(p.xy, turn)).rgb * w.z; }
vec3 lean(sampler2D t, vec3 p, vec3 w, float turn) {
	vec2 a = lay(texture(t, lay(p.zy, turn)).xy * 2.0 - 1.0, -turn); vec2 b = lay(texture(t, lay(p.xz, turn)).xy * 2.0 - 1.0, -turn); vec2 c = lay(texture(t, lay(p.xy, turn)).xy * 2.0 - 1.0, -turn);
	return vec3(0.0, a.y, a.x) * w.x + vec3(b.x, 0.0, b.y) * w.y + vec3(c.xy, 0.0) * w.z;
}
vec3 ember(float t) { return vec3(1.0, 0.16, 0.02) * smoothstep(0.02, 0.4, t) * 1.2 + vec3(1.0, 0.5, 0.12) * smoothstep(0.3, 0.75, t) * 3.0 + vec3(1.0, 0.92, 0.8) * smoothstep(0.7, 1.0, t) * 8.0; }
void fragment() {
	vec3 flat_n = normalize(nrm); vec3 face = abs(normalize(cross(dFdx(pos), dFdy(pos))));
	// The smoothed normal picks the planes, but one that a cut face stands edge-on to would smear, so it is left out.
	vec3 w = pow(abs(flat_n), vec3(6.0)) * smoothstep(vec3(0.12), vec3(0.42), face) + face * face * 0.002; w /= w.x + w.y + w.z; vec3 p = pos / metres; vec3 q = pos / (metres * 3.7) + 0.37;
	vec3 a = three(arm, p, w, 0.0); vec3 near = three(diff, p, w, 0.0); vec3 far = three(diff, q, w, 0.9);
	vec3 bump = lean(nor, p, w, 0.0) + lean(nor, q, w, 0.9) * 0.9 + lean(cracks, pos / 0.9, w, 0.4) * 0.35; vec3 local = normalize(flat_n + bump * 0.85);
	// What lies flat is buried in its own crumbs, deeper in the hollows.
	float low = smoothstep(0.50, 0.82, flat_n.y + (0.5 - a.r) * 0.35 + (dot(far, vec3(0.33)) - 0.12) * 0.8);
	vec3 gravel = three(low_diff, pos / 2.3, w, 0.3); vec3 heap = normalize(flat_n + lean(low_nor, pos / 2.3, w, 0.3) * 0.9);
	float grey = dot(near, vec3(0.33)) * mix(0.75, 1.35, smoothstep(0.03, 0.16, dot(far, vec3(0.33))));
	vec3 col = mix(grey * vec3(1.05, 1.0, 0.95) * 1.9 + 0.016, dot(gravel, vec3(0.33)) * vec3(0.62, 0.58, 0.53), low); float tone = dot(three(diff, pos / 41.0 + 0.13, w, 0.5), vec3(0.33)); col *= 0.62 * mix(0.55, 1.45, smoothstep(0.04, 0.17, tone)); local = normalize(mix(local, heap, low)); vec3 rough = mix(a, three(low_arm, pos / 2.3, w, 0.3), low);
	// Ore is not paint: it sits in the stone in grains and threads, thickest in the middle of the vein.
	float grain = dot(three(diff, pos / 0.85, w, 1.7), vec3(0.33)) * 5.0 + dot(bump, vec3(0.5)) * 0.5; vec3 vein = smoothstep(vec3(0.42), vec3(0.85), COLOR.rgb * 0.85 + vec3(grain - 0.42) * COLOR.rgb * 1.3); vein *= mix(1.0, 0.45, low);
	float glow = 0.0; for (int k = 0; k < 12; k++) { if (hot[k].w <= 0.0) continue; float d = distance(pos, hot[k].xyz); glow = max(glow, hot[k].w * exp(-d * d * 1.5)); }
	col = mix(col, col * vec3(1.35, 0.95, 0.75), smoothstep(0.1, 0.7, COLOR.r)); col = mix(col, col * vec3(0.72, 1.02, 0.92) + vec3(0.0, 0.004, 0.003), smoothstep(0.1, 0.7, COLOR.g)); col = mix(col, col * 1.2 + vec3(0.01, 0.016, 0.022), smoothstep(0.1, 0.7, COLOR.b));
	col = mix(col, vec3(0.36, 0.31, 0.28), vein.r); col = mix(col, vec3(0.62, 0.30, 0.16), vein.g); col = mix(col, vec3(0.30, 0.40, 0.47), vein.b);
	float metal = max(vein.r * 0.85, vein.g * 0.95);
	ALBEDO = col; AO = rough.r * 0.30; AO_LIGHT_AFFECT = 0.0; METALLIC = metal; ROUGHNESS = mix(mix(clamp(rough.g * 1.05, 0.55, 1.0), 0.34, metal), 0.10, vein.b); SPECULAR = mix(0.35, 0.6, max(metal, vein.b)); EMISSION = ember(glow);
	NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(local, 0.0)).xyz);
}
