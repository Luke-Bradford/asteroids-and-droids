shader_type spatial;
// Asteroid rock: scanned meteorite surface, veins of ore, and the glow of a fresh cut.
uniform sampler2D diff : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D nor : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D arm : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D veins : repeat_enable, filter_linear_mipmap;
uniform vec4 seams[6];           // direction, angular size (0 when worked out)
uniform vec3 seam_cols[6] : source_color;
uniform float lit = 0.0;         // how strongly scanned seams show
uniform vec3 stretch = vec3(1.0);
uniform vec4 cut = vec4(0.0);    // where the laser is (unit rock space), and heat
uniform float scale = 5.0;
varying vec3 pos; varying vec3 nrm;
void vertex() { pos = VERTEX; nrm = NORMAL; }
vec3 tri(sampler2D t, vec3 p, vec3 w) { return texture(t, p.zy).rgb * w.x + texture(t, p.xz).rgb * w.y + texture(t, p.xy).rgb * w.z; }
vec3 tri_n(sampler2D t, vec3 p, vec3 w) { return texture(t, p.zy).rgb * w.x + texture(t, p.xz).rgb * w.y + texture(t, p.xy).rgb * w.z; }
vec3 tri_d(sampler2D t, vec3 p, vec3 w) { return texture(t, p.zy).rgb * w.x + texture(t, p.xz).rgb * w.y + texture(t, p.xy).rgb * w.z; }
vec3 tri_v(sampler2D t, vec3 p, vec3 w) { return texture(t, p.zy).rgb * w.x + texture(t, p.xz).rgb * w.y + texture(t, p.xy).rgb * w.z; }
void fragment() {
	vec3 w = pow(abs(normalize(nrm)), vec3(5.0)); w /= w.x + w.y + w.z;
	vec3 p = pos * scale;
	vec3 base = tri(diff, p, w) * 0.65 + tri(diff, p * 0.21, w) * 0.35;
	vec3 a = tri_d(arm, p, w);
	vec3 n = tri_n(nor, p, w) * 2.0 - 1.0; vec3 big = tri_n(nor, p * 0.21, w) * 2.0 - 1.0;
	vec3 bump = vec3(n.xy + big.xy * 1.2, 0.0);
	vec3 local = normalize(nrm + (w.x * bump.zyx + w.y * bump.xzy + w.z * bump.xyz) * 0.75);
	NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(local, 0.0)).xyz);
	vec3 dir = normalize(pos / stretch);
	vec3 col = base * COLOR.rgb * 0.95; vec3 shine = vec3(0.0); float metal = 0.0; float rough = a.g;
	float grain = tri_v(veins, pos * 1.7, w).r;
	for (int k = 0; k < 6; k++) {
		if (seams[k].w <= 0.0) continue;
		float gap = acos(clamp(dot(dir, normalize(seams[k].xyz)), -1.0, 1.0)) / seams[k].w;
		if (gap > 1.25) continue;
		float vein = smoothstep(0.16, 0.03, abs(grain - 0.5) + max(gap - 0.55, 0.0) * 0.35);
		float body = smoothstep(1.1, 0.5, gap) * 0.55;
		shine += seam_cols[k] * smoothstep(1.05, 0.4, gap) * lit * 0.22;
		float m = clamp(vein + body, 0.0, 1.0);
		col = mix(col, seam_cols[k] * (0.35 + base * 0.8), m * 0.85);
		metal = max(metal, vein * 0.8); rough = mix(rough, 0.32, vein);
		shine += seam_cols[k] * vein * (0.15 + 2.6 * lit) * (0.75 + 0.25 * sin(TIME * 2.0 + float(k)));
		shine += seam_cols[k] * smoothstep(0.06, 0.0, abs(gap - 1.05)) * lit * 0.9;
	}
	if (cut.w > 0.0) {
		float d = distance(pos, cut.xyz);
		float hot = exp(-d * d * 260.0) * cut.w; float char_mark = exp(-d * d * 60.0) * cut.w;
		col *= 1.0 - char_mark * 0.7;
		shine += vec3(1.0, 0.55, 0.2) * hot * 14.0 + vec3(1.0, 0.2, 0.04) * exp(-d * d * 90.0) * cut.w * 2.0;
	}
	ALBEDO = col; AO = a.r; ROUGHNESS = rough; METALLIC = metal; EMISSION = shine;
}
