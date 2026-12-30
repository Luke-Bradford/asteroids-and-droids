shader_type spatial;
render_mode cull_disabled;
// The strips of the same cloth in the way out: lit by the lock's own air on the one side and by the passage's lamps on the other.
#define FOLDS
#define SEWN
#define STRIPS
#include "res://kit/skin.gdshaderinc"
