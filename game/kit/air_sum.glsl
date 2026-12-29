#[compute]
#version 450
// Adds up, at every point of a place's air, the light that comes off things there when each of its switches is on, by how far each is on.
// tools/blender/place.py worked out the switches one by one; halls/air.gd says which are on. Runs only when one of them changes.
layout(local_size_x = 8, local_size_y = 8, local_size_z = 4) in;
layout(rgba16f, set = 0, binding = 0) uniform restrict writeonly image3D whole;
layout(std430, set = 0, binding = 1) restrict readonly buffer Kept { uint kept[]; };
struct Part { ivec4 from; ivec4 many; vec4 tint; }; // from.w: where in `kept` it starts
layout(std430, set = 0, binding = 2) restrict readonly buffer Parts { Part parts[]; };
layout(push_constant, std430) uniform Told { ivec4 many; vec4 rest; } told; // points each way, how many parts are on, and what is there with none; rest.w: 1 if it is told with up for down and right for left

vec3 opened(uint q) {
	float by = exp2(float(q >> 27) - 24.0);
	return vec3(q & 511u, (q >> 9) & 511u, (q >> 18) & 511u) * by;
}

void main() {
	ivec3 at = ivec3(gl_GlobalInvocationID); int way = at.z / told.many.z; ivec3 p = ivec3(at.xy, at.z % told.many.z);
	if (at.x >= told.many.x || at.y >= told.many.y || way > 5) return;
	if (told.rest.w > 0.5) { p.xy = told.many.xy - 1 - p.xy; if (way < 4) way ^= 1; }
	vec3 sum = told.rest.rgb;
	for (int k = 0; k < told.many.w; k++) {
		ivec3 q = p - parts[k].from.xyz; ivec3 n = parts[k].many.xyz;
		if (any(lessThan(q, ivec3(0))) || any(greaterThanEqual(q, n))) continue;
		sum += opened(kept[parts[k].from.w + ((way * n.z + q.z) * n.y + q.y) * n.x + q.x]) * parts[k].tint.rgb;
	}
	imageStore(whole, at, vec4(sum, 1.0));
}
