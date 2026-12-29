shader_type spatial;
render_mode cull_back, diffuse_lambert_wrap, specular_disabled;
// Rime where something cold runs into the ice: a ragged cuff round it, grown in needles from the steel outwards.

uniform sampler3D lumps : filter_linear_mipmap, repeat_enable;
varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; VERTEX *= 0.72 + 0.75 * texture(lumps, world * 2.3).r * (0.5 + texture(lumps, world * 7.0).r);
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float pins = texture(lumps, world.zxy * 9.3).r * 0.5 + texture(lumps, world.yzx * 23.0).r * 0.5; if (clamp(dot(NORMAL, VIEW), 0.0, 1.0) < (pins - 0.25) * 1.1) { discard; }
	vec3 w = world * 6.0; float c = texture(lumps, w).r; vec3 fine = vec3(texture(lumps, w + vec3(0.03, 0, 0)).r, texture(lumps, w + vec3(0, 0.03, 0)).r, texture(lumps, w + vec3(0, 0, 0.03)).r) - c;
	NORMAL = normalize(NORMAL - (VIEW_MATRIX * vec4(fine, 0.0)).xyz * 2.2); ALBEDO = vec3(0.56, 0.60, 0.63) * (0.55 + 0.55 * smoothstep(0.30, 0.70, pins)); ROUGHNESS = 0.7;
}
