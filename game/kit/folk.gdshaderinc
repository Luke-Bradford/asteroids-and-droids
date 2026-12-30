// People: where somebody is in what they do, and what they have on. Their clothes were worked out as real cloth, picture by picture, and a page says
// where each corner of them is in each; heads, hands and shoes hang from a few bones. Nothing is worked out by the processor but which picture it is.
#include "res://kit/air.gdshaderinc"
uniform sampler2D bones : repeat_disable, filter_nearest;
uniform float walks = 20.0; // the first picture of somebody walking
uniform float paced = 20.0; // and how many there are of it
instance uniform vec4 now : instance_index(0);     // two pictures, how far from the one to the other, and how much of the next line there is
instance uniform vec4 then : instance_index(1);    // the same for what they were doing before; and how far they sit
instance uniform vec4 turned : instance_index(2);  // shoulders, head, which of them it is, and whether they have a blanket
instance uniform vec4 on_top : instance_index(3);  // colours, and which weave
instance uniform vec4 on_legs : instance_index(4);
instance uniform vec4 on_back : instance_index(5);
instance uniform vec4 of_skin : instance_index(6); // and how red
instance uniform vec4 of_hair : instance_index(7); // and how grey
instance uniform vec4 of_cap : instance_index(8);  // and for shoes and socks, how dark
instance uniform vec4 paces : instance_index(9);   // walking: where they are, and how many pictures go to a metre; and how far the head is bowed

// Of ten bodies some stand there turned left for right, and the engine then takes the outside of them for the inside.
varying flat float other_way;
float turned_over(mat4 m) { return sign(determinant(mat3(m))); }

vec3 bowed(vec3 v, float a) { float c = cos(a); float s = sin(a); return vec3(v.x, c * v.y + s * v.z, c * v.z - s * v.y); }
vec3 spun(vec3 v, float a) { float c = cos(a); float s = sin(a); return vec3(c * v.x + s * v.z, v.y, c * v.z - s * v.x); }

mat4 _bone(int j, float picture) {
	vec4 a = texelFetch(bones, ivec2(j * 3, int(picture)), 0); vec4 b = texelFetch(bones, ivec2(j * 3 + 1, int(picture)), 0); vec4 c = texelFetch(bones, ivec2(j * 3 + 2, int(picture)), 0);
	return mat4(vec4(a.x, b.x, c.x, 0.0), vec4(a.y, b.y, c.y, 0.0), vec4(a.z, b.z, c.z, 0.0), vec4(a.w, b.w, c.w, 1.0));
}
// The engine asks twice where each corner is: now, and where it was a picture ago, and tells the one from the other only by where the whole of somebody stood.
// A foot that is put down does not go with them. So whoever was that much further back was that much earlier in their step; without it feet
// melt. And whoever is far off and only told of every third time takes the steps between by themselves.
vec4 when(mat4 m, float first) {
	if (paces.z <= 0.0) return now;
	float on = dot(m[3].xz - paces.xy, normalize(-m[2].xz)); if (abs(on) < 0.0001 || abs(on) > 0.4) return now;
	float at = mod(now.x - first + now.z + on * paces.z, paced); float i = floor(at); return vec4(first + i, first + mod(i + 1.0, paced), at - i, now.w);
}

mat4 bone(int j, vec4 now_) { mat4 m = _bone(j, now_.x) * (1.0 - now_.z) + _bone(j, now_.y) * now_.z; if (now_.w > 0.001) { mat4 q = _bone(j, then.x) * (1.0 - then.z) + _bone(j, then.y) * then.z; m = m * (1.0 - now_.w) + q * now_.w; } return m; }

// Looking away: the shoulders go some of the way about the hips, and the head the rest of it about the neck, and down. The feet stay where they are.
void turn_away(inout vec3 p, inout vec3 n, vec2 goes, vec4 now_) {
	vec3 neck = bone(12, now_)[3].xyz; float head = turned.y * goes.y; float down = paces.w * goes.y; if (abs(head) + abs(down) > 0.0001) { p = neck + spun(bowed(p - neck, down), head); n = spun(bowed(n, down), head); }
	float body = turned.x * goes.x; p = spun(p, body); n = spun(n, body);
}

float dice(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float mist(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(dice(i), dice(i + vec2(1, 0)), f.x), mix(dice(i + vec2(0, 1)), dice(i + vec2(1, 1)), f.x), f.y); }

// A surface leaning as its picture says, told from how the picture lies on it.
vec3 leans(vec3 n, vec3 p, vec2 uv, vec2 lean) {
	vec3 px = dFdx(p); vec3 py = dFdy(p); vec2 ux = dFdx(uv); vec2 uy = dFdy(uv); vec3 a = cross(py, n); vec3 b = cross(n, px);
	vec3 t = a * ux.x + b * uy.x; vec3 s = a * ux.y + b * uy.y; float k = inversesqrt(max(max(dot(t, t), dot(s, s)), 1e-20)); return normalize(n + (t * lean.x + s * lean.y) * k);
}

vec4 room_light(vec3 at, vec3 way, float open) { vec4 off = air_at(at, way); return vec4(off.rgb * mix(1.0, open, 0.5) / open, off.a); }
