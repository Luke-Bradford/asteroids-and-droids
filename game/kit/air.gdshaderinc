// The light in the air of the place the watcher is in, and of the one next to it, which can be seen into through a doorway:
// tools/blender/air.py and place.py worked it out, halls/air.gd hands it over. At each point of a grid it is known for six ways a surface
// might look, one after another along z: right, left, up, down, aft, fore.
global uniform sampler3D air_lamps : filter_linear, repeat_disable;
global uniform sampler3D air_stair : filter_linear, repeat_disable;
global uniform vec3 air_from;   // where in the world the grid starts
global uniform vec3 air_size;   // and how many metres it is each way
global uniform vec3 air_many;   // and how many points
global uniform vec2 air_shine;  // how brightly each of the two burns now. Both nought: there is no such place here
global uniform sampler3D next_lamps : filter_linear, repeat_disable; // the same for the place next door
global uniform sampler3D next_stair : filter_linear, repeat_disable;
global uniform vec3 next_from;
global uniform vec3 next_size;
global uniform vec3 next_many;
global uniform vec2 next_shine;

#ifdef OWN_AIR
// Or that of the place a thing belongs to, for what is seen from the next one through a door.
uniform bool own_air = false;
uniform sampler3D own_lamps : filter_linear, repeat_disable, hint_default_black;
uniform sampler3D own_stair : filter_linear, repeat_disable, hint_default_black;
uniform vec3 own_from; uniform vec3 own_size = vec3(1.0); uniform vec3 own_many = vec3(1.0);
uniform float lamps_on = 0.0; uniform float stair_on = 0.0;
#endif

vec3 _air(sampler3D t, vec3 u, vec3 n) {
	vec3 k = n * n;
	return texture(t, vec3(u.xy, (u.z + (n.x > 0.0 ? 0.0 : 1.0)) / 6.0)).rgb * k.x + texture(t, vec3(u.xy, (u.z + (n.y > 0.0 ? 2.0 : 3.0)) / 6.0)).rgb * k.y + texture(t, vec3(u.xy, (u.z + (n.z > 0.0 ? 4.0 : 5.0)) / 6.0)).rgb * k.z;
}

// How far a point is to be believed to be in a place: it fades just outside it.
float _sure(vec3 u, vec3 size) { vec3 past = max(-u, u - 1.0) * size; return 1.0 - smoothstep(0.0, 0.8, max(past.x, max(past.y, past.z))); }

// What a white surface at `p` that looks along `n` gets, and in the last place how far that is to be believed.
vec4 air_at(vec3 p, vec3 n) {
#ifdef OWN_AIR
	if (own_air) { vec3 o = clamp((p + n * 0.45 - own_from) / own_size, 0.5 / own_many, 1.0 - 0.5 / own_many); return vec4(_air(own_lamps, o, n) * lamps_on + _air(own_stair, o, n) * stair_on, 1.0); }
#endif
	vec4 sum = vec4(0.0); vec3 q = p + n * 0.25;
	if (air_shine.x + air_shine.y > 0.0) {
		vec3 u = (q - air_from) / air_size; float sure = _sure(u, air_size);
		if (sure > 0.0) { u = clamp(u, 0.5 / air_many, 1.0 - 0.5 / air_many); sum = vec4((_air(air_lamps, u, n) * air_shine.x + _air(air_stair, u, n) * air_shine.y), 1.0) * sure; }
	}
	if (sum.a < 0.999 && next_shine.x + next_shine.y > 0.0) {
		vec3 u = (q - next_from) / next_size; float sure = _sure(u, next_size) * (1.0 - sum.a);
		if (sure > 0.0) { u = clamp(u, 0.5 / next_many, 1.0 - 0.5 / next_many); sum += vec4((_air(next_lamps, u, n) * next_shine.x + _air(next_stair, u, n) * next_shine.y), 1.0) * sure; }
	}
	return sum.a > 0.0 ? vec4(sum.rgb / sum.a, sum.a) : sum;
}
