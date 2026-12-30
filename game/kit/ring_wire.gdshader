shader_type spatial;
render_mode depth_draw_never, cull_back, skip_vertex_transform;
// A wire stretched where it is seen from a stride off and from three hundred metres. Each dot of the screen gets as much of it as the wire covers there, so
// from afar it is a faint whole line and does not come to pieces. The mesh is a tube one metre thick along y; its length is the instance's.
uniform float thick = 0.006;
uniform vec3 colour = vec3(0.11, 0.11, 0.106);
varying float half_;  // how thick it is from its middle, in dots
varying float drawn_; // and the tube that it is drawn on, which has a dot more round it
varying float aside;
void vertex() {
	vec4 on = MODELVIEW_MATRIX * vec4(0.0, VERTEX.y, 0.0, 1.0); vec3 out_ = normalize(mat3(MODELVIEW_MATRIX) * vec3(NORMAL.x, 0.0, NORMAL.z)); vec3 along = normalize(mat3(MODELVIEW_MATRIX) * vec3(0.0, 1.0, 0.0));
	float px = max(-on.z, 0.05) * 2.0 / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y); half_ = thick / px; drawn_ = (half_ + 0.75) * 1.16; aside = dot(out_, normalize(cross(along, on.xyz)));
	NORMAL = out_; VERTEX = on.xyz + out_ * drawn_ * px;
}
void fragment() { ALBEDO = colour; ALPHA = clamp(half_ + 0.5 - abs(aside) * drawn_, 0.0, min(1.0, 2.0 * half_)); ROUGHNESS = 0.45; METALLIC = 0.0; SPECULAR = 0.5; IRRADIANCE = vec4(0.018, 0.018, 0.017, 1.0); }
