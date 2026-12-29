shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;
// Her lamps, seen from far off. Each is a point, drawn a few pixels wide whatever the distance, and as bright as it would be: brightest to
// whoever stands in its beam. The nearer one is, the smaller the point is beside the lamp itself, and it goes out.
uniform vec3 colour = vec3(1.0, 0.82, 0.6);
uniform float strong = 1.0;
varying vec2 at; varying float seen;
void vertex() {
	vec3 way = normalize((MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); vec4 middle = MODELVIEW_MATRIX * vec4(VERTEX, 1.0); vec3 to = normalize(-middle.xyz); float far = length(middle.xyz);
	float faces = abs(NORMAL.y) > 0.99 && UV2.x > 0.25 && UV2.x < 0.35 ? 1.0 : smoothstep(-0.25, 0.9, dot(way, to)); float pixel = 2.0 * far / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y);
	float lens = UV2.x * 0.5; float wide = max(lens * 1.4, pixel * mix(2.0, 5.0, faces)); at = UV; middle.xyz += to * (UV2.x + wide * 0.4); middle.xy += UV * wide; POSITION = PROJECTION_MATRIX * middle;
	seen = (0.05 + faces) * min(1.0, sqrt(UV2.y)) * smoothstep(6.0, 40.0, far) * clamp(420.0 / far, 0.25, 1.4);
}
void fragment() { float r = length(at); float core = exp(-r * r * 14.0) * 2.6; float halo = max(0.0, 1.0 - r) * max(0.0, 1.0 - r) * 0.22; ALBEDO = (core + halo) * colour * seen * strong; }
