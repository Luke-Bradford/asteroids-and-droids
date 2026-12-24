shader_type spatial;
render_mode unshaded, blend_add, cull_back, depth_draw_never, shadows_disabled;
// A beam of light, on a pipe one metre long: brightest where it is looked at through the middle and nothing at its rim,
// from whatever side, along it too. Beats run down it to the rock.
uniform vec3 tint : source_color = vec3(1.0, 0.55, 0.22);
uniform float strong = 1.0;
uniform float soft = 2.0;
uniform float metres = 90.0;
varying float along; varying vec3 axis_v;
void vertex() { along = VERTEX.y + 0.5; axis_v = (MODELVIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz; }
void fragment() {
	vec3 axis = normalize(axis_v); vec3 across = normalize(VIEW - axis * dot(VIEW, axis)); vec3 rim = normalize(NORMAL - axis * dot(NORMAL, axis));
	float middle = pow(clamp(dot(rim, across), 0.0, 1.0), soft); float d = along * metres; float beat = 0.72 + 0.28 * pow(0.5 + 0.5 * sin(d * 0.55 - TIME * 38.0), 3.0);
	ALBEDO = tint * strong * middle * beat * smoothstep(0.0, 1.2, d);
}
