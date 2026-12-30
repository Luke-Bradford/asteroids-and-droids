shader_type spatial;
render_mode depth_draw_never, cull_back;
// A wire stretched where it is seen from a stride off and from three hundred metres: it is never drawn thinner than a dot of the screen, and
// is let through instead, by as much as it ought to have been thinner. The mesh is a tube one metre thick along y; its length is the instance's.
uniform float thick = 0.006;
uniform vec3 colour = vec3(0.11, 0.11, 0.106);
varying float share;
void vertex() {
	vec4 on = MODELVIEW_MATRIX * vec4(0.0, VERTEX.y, 0.0, 1.0); vec3 out_ = normalize(mat3(MODELVIEW_MATRIX) * vec3(NORMAL.x, 0.0, NORMAL.z));
	float px = max(-on.z, 0.05) * 2.0 / (PROJECTION_MATRIX[1][1] * VIEWPORT_SIZE.y); float r = max(thick, px * 0.62); share = thick / r;
	NORMAL = out_; POSITION = PROJECTION_MATRIX * vec4(on.xyz + out_ * r, 1.0);
}
void fragment() { ALBEDO = colour; ALPHA = share; ROUGHNESS = 0.45; METALLIC = 0.0; SPECULAR = 0.5; IRRADIANCE = vec4(0.018, 0.018, 0.017, 1.0); }
