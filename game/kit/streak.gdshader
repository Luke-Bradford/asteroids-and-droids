shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, skip_vertex_transform, fog_disabled;
// One spark as an eye sees it: smeared along its way, white while it is fresh, then orange, then a dull red. Never thinner than
// a dot of the screen, or it would flicker; fainter instead.
uniform float size = 0.004;
uniform float smear = 0.030;      // seconds of its flight seen at once
uniform float bright = 1.0;
uniform vec3 tint : source_color = vec3(1.0);
uniform float cools = 1.0;        // 0: it keeps its colour, and only fades
varying float heat;
varying float faint;
varying float round_;

void vertex() {
	vec3 p = MODEL_MATRIX[3].xyz; vec3 v = MODEL_MATRIX[1].xyz * smear; vec3 to = CAMERA_POSITION_WORLD - p; float far = length(to); float own = size * mix(1.0, 2.4, INSTANCE_CUSTOM.x) * mix(0.7, 1.3, INSTANCE_CUSTOM.z);
	float width = max(own, far * 0.0015); round_ = 1.0 - smoothstep(width * 1.0, width * 3.0, length(v)); vec3 look = to / max(far, 1e-4);
	vec3 along = length(v) > 1e-5 ? normalize(v) : vec3(0.0, 1.0, 0.0); vec3 side = cross(along, look); side = length(side) > 1e-3 ? normalize(side) : normalize(cross(look, vec3(0.31, 0.95, 0.0)));
	vec3 other = mix(along, cross(look, side), round_); float long_ = max(length(v), width * 2.0);
	heat = INSTANCE_CUSTOM.w; faint = own / width * smoothstep(0.30, 1.1, far);
	VERTEX = (VIEW_MATRIX * vec4(p - other * long_ * (0.5 - VERTEX.y) + side * width * 2.0 * VERTEX.x, 1.0)).xyz; NORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	vec2 q = UV * 2.0 - 1.0; float line = pow(max(0.0, 1.0 - abs(q.x)), 1.6) * smoothstep(1.0, 0.0, UV.y) * smoothstep(0.0, 0.12, UV.y); float dot_ = pow(max(0.0, 1.0 - length(q)), 1.6);
	vec3 hot = mix(vec3(0.55, 0.05, 0.008) * 1.4, vec3(1.0, 0.36, 0.07) * 6.0, smoothstep(0.05, 0.45, heat)); hot = mix(hot, vec3(1.0, 0.62, 0.24) * 13.0, smoothstep(0.45, 0.80, heat)); hot = mix(hot, vec3(1.0, 0.86, 0.62) * 22.0, smoothstep(0.86, 1.0, heat));
	ALBEDO = mix(vec3(6.0) * smoothstep(0.0, 0.3, heat) * smoothstep(1.0, 0.9, heat), hot, cools) * tint * bright * mix(line, dot_, round_) * faint * smoothstep(0.0, 0.10, heat);
}
