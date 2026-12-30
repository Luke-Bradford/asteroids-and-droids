shader_type spatial;
#include "res://mill/runs.gdshaderinc"
// A thick laid line a hundred years out. UV.x goes once round it, UV.y is metres along. Its strands are drawn here and not modelled:
// eight of them, each of many yarns laid the other way, bleached on the crowns, black in the grooves, and broken yarns standing up.
uniform vec3 fresh = vec3(0.040, 0.034, 0.026); uniform vec3 bleached = vec3(0.100, 0.088, 0.068); uniform float thrown_at = 0.05; // the last: what the ship's few lamps and the ring throw back at it, in her shadow
const float STRANDS = 8.0; const float LAY = 9.0;
varying vec2 at;
float hash(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); }
float noise(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
void vertex() { at = runs(UV, VERTEX); bends(UV.y, VERTEX, NORMAL, TANGENT); leaves(UV.y, VERTEX, NORMAL, TANGENT); }
void fragment() {
	if (over(at.y)) discard;
	float s = at.x * STRANDS - at.y * LAY; float f = fract(s) - 0.5; float crown = sqrt(max(0.0, 1.0 - 4.0 * f * f));
	// So far off that a strand is less than a pixel, it is one dull colour and not a shimmer.
	float near = 1.0 - smoothstep(0.25, 0.8, fwidth(s)); float y = f * 7.0 + at.y * 46.0; float yarn = abs(fract(y) - 0.5) * 2.0; float fine = 1.0 - smoothstep(0.25, 0.8, fwidth(y));
	float old = noise(vec2(floor(s) * 3.1, at.y * 2.3)) * 0.6 + noise(vec2(at.x * 40.0, at.y * 60.0)) * 0.4; float shade = mix(0.55, mix(0.30, 1.0, smoothstep(0.0, 0.8, crown)) * mix(0.85, 0.65 + 0.35 * yarn, fine), near);
	ALBEDO = mix(fresh, bleached, old * mix(0.5, crown, near)) * shade; ROUGHNESS = 0.96; SPECULAR = 0.12; AO = mix(1.0, 0.45 + 0.55 * smoothstep(0.0, 0.6, crown), near); AO_LIGHT_AFFECT = 0.7;
	EMISSION = ALBEDO * thrown_at;
	vec2 tilt = vec2(f * 1.5, -f * 0.45) * near + vec2(0.0, (fract(y) - 0.5) * 0.5) * fine; NORMAL_MAP = vec3(clamp(tilt * 0.5 + 0.5, 0.0, 1.0), 1.0); NORMAL_MAP_DEPTH = 1.0;
}
