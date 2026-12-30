// What the bare coil of the twelfth has round it stands in the sun: the walk, the rails, the bar, the looms, and at either end the white of the length next to
// it. All of that throws some of it back, into whatever shade lies on the coil. `along`: how far from the coil's middle, in metres; `faces`: how far the
// surface looks toward the walk, 1 to -1; `upto`: how far along the blind is out, and behind the blind most of it is cut off. It is put at six to twelve times
// what the sums give (some 0.1 of full sun by the ends and 0.03 in the middle), as the rest of the shade here is.
const vec3 ROUND_ABOUT = vec3(0.340, 0.343, 0.334);
vec3 bounced(float along, float faces, float upto) {
	return ROUND_ABOUT * (0.55 + 0.45 * faces) * (1.0 + 1.1 * exp((abs(along) - 37.4) / 7.0)) * mix(1.0, 0.25, smoothstep(-6.0, 6.0, upto - along));
}
