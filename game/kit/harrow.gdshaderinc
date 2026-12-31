// The outside of the *Harrow*. Her plating is drawn from metres on the plate, so it never repeats and is as sharp as it is near; what lies
// on it, and what light her own lamps throw, comes from two pages worked out once for the whole of her (tools/harrow_skin.py), or, on SMALL
// pieces, from their corners. Everything thin is as wide as a pixel at the least, and fades instead: nothing on her may shimmer.
uniform sampler2D page : repeat_disable, filter_linear_mipmap_anisotropic;    // worn, dirt, open to the sky, paint gone or another's
uniform sampler2D lamplight : repeat_disable, filter_linear_mipmap_anisotropic;   // floodlights, windows, beacons, sun
uniform sampler2D scan : repeat_enable, filter_linear_mipmap_anisotropic;     // scuffs of real painted steel, and how it shines
uniform sampler2D nor : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D grime : repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec3 paint : source_color = vec3(0.3);
uniform vec3 other : source_color = vec3(0.10, 0.17, 0.155);
uniform vec3 under : source_color = vec3(0.115, 0.050, 0.040);   // primer
uniform float peels = 1.0;                  // 0: it is not painted
uniform float rubs = 1.0;                   // 0: nor is there bright metal under what it is coated with
uniform float gloss = 0.45;
uniform float metal = 0.0;
uniform vec2 plate = vec2(12.0, 3.2);       // how long a plate is and how wide a strake
uniform float seam = 0.055;                 // the weld, and the shade beside it
uniform vec2 cell = vec2(0.75, 3.2);        // from frame to frame, that the plate is dished between
uniform float frames = 0.30;                // how plainly the frames behind it show through the paint
uniform float bow = 0.105;                  // how steep the dish is
uniform float crumple = 0.9;                // and how far it wanders from flat over some metres
uniform float uneven = 0.6;                 // how unlike each other two plates are
uniform float aged = 0.0;                   // 1: the sun has yellowed it where it could get at it
uniform float tilt = 0.05;                  // how far out of true each plate was set, and how unlike its neighbours it shines
uniform float dusty = 0.0;                  // how unevenly dust lies on what is walked on
uniform float ribs = 0.0;                   // tubes laid side by side, this far apart
uniform float torn = 0.0;                   // 1: what is under the page's fourth number is not another paint but bare drum and frost
uniform float blotch = 0.07;                // how uneven its colour is; the rest of the scan goes into how it shines
uniform float close = 0.0;                  // 1: what a hand could feel of it is drawn too, for who comes that near: the brush, the pits, the grit under the paint
uniform float metres = 3.4;                 // of scan
uniform vec3 through : source_color = vec3(0.0);  // what sun comes through it from behind
// Her lamps, and what lies about her: set for all her skins at once by mill/harrow.gd.
uniform float power = 1.0; uniform float home = 1.0; uniform float red = 1.0;
uniform vec3 flood_light = vec3(1.0, 0.80, 0.56); uniform vec3 window_light = vec3(1.0, 0.66, 0.36); uniform vec3 red_light = vec3(1.0, 0.055, 0.02);
uniform float flood_most = 5.0; uniform float window_most = 2.0; uniform float red_most = 0.3;
// The sun as a camera set for her shade and her sunny side both would take it.
uniform float sun_held = 0.355;
// Where somebody stands at her side there are finer things in her place, and she makes room for them: from here to there along her, where her
// side is, how high what hangs on it is taken away, and how high its plate.
uniform vec2 room_z = vec2(0.0); uniform vec2 room_y = vec2(0.0); uniform float room_top = 0.0; uniform float room_x = 0.0; uniform float room_much = 0.0;
varying vec3 spot; varying vec3 looks; varying float sunny;

// The one takes over from the other point by point of the screen, so that neither is ever half there: plate_outside.gdshader has the rest.
#include "res://kit/harrow_near.gdshaderinc"
bool gone_from(vec3 p, vec2 at) { return room_x > 0.0 && p.x > room_x - 0.5 && p.z > room_z.x && p.z < room_z.y && p.y > room_y.x && p.y < (p.x > room_x + 0.12 ? room_top : room_y.y) && by_points(at) < room_much; }
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
// A line as wide as it is, or as wide as a pixel and so much the fainter.
float line(float off, float wide, float px) { float w = max(wide, px * 1.2); return (1.0 - smoothstep(w * 0.25, w, off)) * wide / w; }
float roots(float x) { return x * x; }

// What the sun and any lamp carried near her do: paint, and a shine as rough as it is. Her own shadow was worked out beforehand.
vec3 shine(vec3 n, vec3 l, vec3 v, float rough, vec3 f0) {
	vec3 h = normalize(l + v); float a = rough * rough; float a2 = a * a; float nh = max(dot(n, h), 0.0); float nl = max(dot(n, l), 0.0); float nv = max(dot(n, v), 0.02); float lh = max(dot(l, h), 0.0);
	float d = nh * nh * (a2 - 1.0) + 1.0; float k = a * 0.5 + 0.0001; float g = 0.25 / ((nl * (1.0 - k) + k) * (nv * (1.0 - k) + k));
	return (f0 + (1.0 - f0) * pow(1.0 - lh, 5.0)) * a2 / (3.14159 * d * d + 0.00001) * g * nl;
}
