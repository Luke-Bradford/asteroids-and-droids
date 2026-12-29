shader_type spatial;
render_mode cull_disabled;
// The lips of the tear, and of every hole somebody cut: film gone brown and brittle, that the sun has pushed back until it curls in under the dark
// side. UV.x is how far round the edge, UV.y how far out along the curl. They follow what is torn and laced and cut, as kit/shade.gdshader does.
#include "res://kit/shade_form.gdshaderinc"
uniform float layer = 0.0;
uniform bool cut = false; // the edge of a hole, of which there are as many as have been cut, and not of the tear
varying vec2 at;
varying float curl;
varying float torn;
varying vec3 top;

// Round the tear: a place on its edge, and which way lies the open.
vec4 edge(float s) {
	float a = mix(in_, out_, laced); float w1 = out_ - a; float w2 = 2.0 * wide * out_; float w3 = 2.0 * wide * a; float all = 2.0 * w1 + w2 + w3; float d = fract(s) * all;
	if (d < w1) { float r = a + d; vec2 o = vec2(cos(wide), sin(wide)); return vec4(o * r, o.y, -o.x); }
	d -= w1; if (d < w2) { float t = wide - d / out_; vec2 o = vec2(cos(t), sin(t)); return vec4(o * out_, -o); }
	d -= w2; if (d < w1) { float r = out_ - d; vec2 o = vec2(cos(wide), -sin(wide)); return vec4(o * r, -o.y, o.x); }
	d -= w1; float t = -wide + d / max(a, 0.1); vec2 o = vec2(cos(t), sin(t)); return vec4(o * a, o);
}

void vertex() {
	vec4 e; float size = 1.0;
	if (cut) { float t = UV.x * TAU; vec2 o = vec2(cos(t), sin(t)); vec2 c = INSTANCE_ID < many ? holes[INSTANCE_ID] : vec2(0.0); e = vec4(c + o * hole, -o); size = INSTANCE_ID < many ? 0.42 : 0.0; } else { e = edge(UV.x); size = laced < 0.999 ? 1.0 : 0.0; }
	vec2 p = e.xy; float n1 = swell(p * 0.55 + layer * 9.0).z; float n2 = swell(p * 2.3 + layer * 4.0).z; float n3 = swell(p * 9.0).z;
	float reach = (0.10 + 0.55 * n1 * n1 + 0.22 * (n2 - 0.4)) * size; reach = max(reach, 0.05 * size) * (1.0 + (n3 - 0.5) * 0.8 * UV.y);
	float round_ = mix(0.05, 0.17, n2) * mix(1.0, 0.6, float(cut)); float go = reach * UV.y; float t = go / round_; float most = 3.6; float over_ = max(0.0, t - most); t = min(t, most);
	float open_ = round_ * sin(t) + over_ * round_ * cos(most); float down = round_ * (1.0 - cos(t)) + over_ * round_ * sin(most);
	p += e.zw * (open_ - 0.004);
	VERTEX = vec3(p.x, -down + (n3 - 0.5) * 0.02 * UV.y, p.y) + vec3(e.z, 0.0, e.w) * (layer * 0.055 + waved(e.xy + layer * 7.3) * (0.6 + 0.25 * layer));
	top = vec3(e.z * sin(t), cos(t), e.w * sin(t)); NORMAL = top; TANGENT = vec3(-e.w, 0.0, e.z); BINORMAL = cross(TANGENT, NORMAL); at = e.xy; curl = t; torn = UV.y;
	if (size == 0.0) VERTEX = vec3(0.0);
}

void fragment() {
	vec2 u = vec2(dot(at, vec2(0.7, 0.71)), dot(at, vec2(-0.71, 0.7)) + torn); vec3 c2 = crumpled(u * 4.0); vec3 c3 = crumpled(u * 15.0); float px = fwidth(u.x) + fwidth(u.y); float f2 = 1.0 - smoothstep(0.08, 0.3, px); float f3 = 1.0 - smoothstep(0.03, 0.10, px);
	if (torn > 0.30 + 0.75 * swell(at * 1.9 + layer * 5.0).z + 0.30 * swell(at * 8.0 + layer).z + 0.10 * (swell(u * 41.0).z - 0.5)) discard;
	vec3 t = normalize(top); vec3 n = normalize(t + vec3(c2.x * 0.42 * f2 + c3.x * 0.26 * f3, 0.0, c2.y * 0.42 * f2 + c3.y * 0.26 * f3)); vec3 view_ = normalize((inverse(MODEL_MATRIX) * vec4(normalize((INV_VIEW_MATRIX * vec4(-VIEW, 0.0)).xyz), 0.0)).xyz);
	bool front = dot(t, view_) < 0.0; // the side that has faced the sun
	vec3 brown = mix(BURNT, vec3(0.30, 0.20, 0.115), swell(u * 1.7).z) * (0.75 + 0.5 * swell(u * 6.0).z);
	vec3 nv = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(front ? n : -n, 0.0)).xyz); NORMAL = nv; ALBEDO = front ? brown : mix(vec3(0.50, 0.44, 0.36), brown, 0.45); METALLIC = front ? 0.0 : 0.5; ROUGHNESS = front ? 0.6 : 0.35; SPECULAR = 0.4;
	float on = max(0.0, n.y) * smoothstep(1.75, 1.35, curl); vec3 sent = SUN * bright;
	// Straight sun on what still faces it; a little of it comes through; and what is curled under has the light of the deck.
	EMISSION = front ? brown * sent * on * 0.55 : brown * sent * on * 0.10;
	EMISSION += ALBEDO * vec3(0.05, 0.048, 0.043) * (1.0 - 0.5 * n.y);
	IRRADIANCE = vec4(vec3(0.004), 1.0); RADIANCE = vec4(vec3(0.0), 1.0);
}
