shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never, blend_mix;
// The dark under somebody's feet, and a little of it under the whole of them: what keeps them on the floor where no lamp throws a shadow.
#include "res://kit/folk.gdshaderinc"
uniform vec4 left; uniform vec4 right; // the middle of each sole, and how far out it points
varying float much;

void vertex() {
	other_way = 1.0; vec4 now_ = when(MODEL_MATRIX, walks); int k = int(UV2.x + 0.5);
	if (k == 2) { much = 0.34 * (1.0 - then.w); VERTEX = vec3(VERTEX.x * 0.62, 0.007, VERTEX.z * 0.55); }
	else {
		vec4 s = k == 0 ? left : right; mat4 b = bone(7 + k, now_); vec3 p = (b * vec4(s.xyz, 1.0)).xyz; vec3 q = (b * vec4(s.xyz + vec3(-sin(s.w), 0.0, -cos(s.w)) * 0.1, 1.0)).xyz;
		vec2 on = normalize(q.xz - p.xz + vec2(0.0, -0.0001)); much = 0.65 * smoothstep(0.075, 0.0, max(p.y, 0.0)); vec2 v = -on * VERTEX.z * 0.215 + vec2(-on.y, on.x) * VERTEX.x * 0.115; VERTEX = vec3(p.x + v.x, 0.008, p.z + v.y);
	}
}

void fragment() { float d = length(UV * 2.0 - 1.0); float a = smoothstep(1.0, 0.25, d); ALBEDO = vec3(0.0); ALPHA = a * a * much; }
