// The bloom in the Pour (tools/blender/casting.py): how much iron has settled on a place, and what its floor went through.
uniform sampler2D bloom : repeat_disable, filter_linear_mipmap_anisotropic; // tools/blender/bloom.py worked it out with everything in its way: the root of it
uniform bool told = false;                   // is there such a page? If not it is reckoned here, as if nothing stood between
uniform float caught = 1.0;                  // how much of it, for a sheet that was hung late or rubbed clean
uniform sampler2D plan : repeat_disable, filter_linear_mipmap_anisotropic, hint_default_black; // tools/pour_plan.py: worn, dust, burnt
uniform float floored = 0.0;                 // it is floor, and the plan counts for it
uniform float raked = 0.0;                   // it is grit, and somebody drew a rake over it
uniform float seared = 0.0;                  // it stood by the pot, and has the crust of it
uniform float drawn = 0.0;                   // a bar that was pulled down out of the mould a hand at a time
uniform float carried = 0.0;                 // it is lifted and thrown: what is on it goes with it, and is reckoned from where it stood
uniform float taped = 0.0;                   // the coil: tape wound on it by hand, each turn half over the last, and varnished
uniform float leaved = 0.0;                  // a stack of thin sheets, seen from their edges
varying vec3 mine;                           // where on itself
const vec3 SEAT = vec3(2.35, 0.10, 0.0);
const float TURN_ = 0.098;                   // from one turn of the coil to the next (COIL in tools/blender/melt.py), and where the lowest begins
const float LOWEST = -0.600;
const vec3 HALL = vec3(3000.0, -122.0, 0.0);
const vec3 MELT = vec3(2.35, 0.82, 0.0);

float settled(vec3 here, vec3 looks) {
	vec3 to = here - MELT; float r2 = max(dot(to, to), 1.0); if (r2 > 900.0) return 0.0; // the same pot stands in the ship's hall too, and never boiled there
	vec3 way = to / sqrt(r2); float rim = smoothstep(0.17, 0.42, way.y); // the pot's own rim is in the way of what goes out flat
	return clamp(rim * way.y * max(dot(-way, looks), 0.0) / r2 * 340.0, 0.0, 1.6);
}

// How high grit stands where a rake went: in one way along each side of the pit, and trodden out wherever there was a reason to go.
float furrow(vec2 p, float loose) {
	vec2 off = p - vec2(2.35, 0.0); bool side = abs(off.x) > abs(off.y); float gone_ = side ? off.x : off.y; float went_ = side ? off.y : off.x;
	gone_ += 0.030 * sin(went_ * 0.9 + gone_ * 0.8) + loose * 0.010; float t = fract(gone_ / 0.062); return smoothstep(0.0, 0.42, 1.0 - abs(t * 2.0 - 1.0));
}
