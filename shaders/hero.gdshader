shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap;
// Heroes: vertex colours, with what each surface is made of in their alpha
// (sixteenths, see CODES in assets/source/heroes/tailor.py). Adds weave, grain
// and strands, and tints skin, hair and eyes to the player's choice.

instance uniform vec3 skin_tint = vec3(1.0);
instance uniform vec3 hair_tint = vec3(1.0);
instance uniform vec3 eyes_tint = vec3(1.0);

const int CLOTH = 1;
const int SKIN = 2;
const int HAIR = 3;
const int EYE = 4;
const int LEATHER = 5;
const int FUR = 6;
const int WOOD = 7;
const int METAL = 8;
const int GLOW = 9;

varying flat int made_of;
varying vec3 rest;  // where the point is before any movement, in metres

void vertex() {
	made_of = int(round(COLOR.a * 16.0));
	rest = vec3(UV, UV2.x);
}

float hash(vec3 p) {
	p = fract(p * vec3(0.1031, 0.1030, 0.0973));
	p += dot(p, p.yxz + 33.33);
	return fract((p.x + p.y) * p.z);
}

float noise(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(
		mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

void fragment() {
	vec3 paint = COLOR.rgb;
	float rough = 0.75;
	float shine = 0.0;
	float grain = 0.0;  // -1 to 1
	float strength = 0.0;
	float size = length(fwidth(rest));  // of a pixel: patterns fade before they flicker
	float fine = 1.0 - smoothstep(0.002, 0.007, size);
	float coarse = 1.0 - smoothstep(0.006, 0.020, size);
	if (made_of == CLOTH) {
		vec3 thread = sin(rest * 700.0);
		grain = (thread.x * thread.y + thread.y * thread.z) * 0.5 * fine + (noise(rest * 22.0) - 0.5) * coarse;
		strength = 0.05;
		rough = 0.95;
	} else if (made_of == SKIN) {
		paint *= skin_tint;
		grain = noise(rest * 14.0) - 0.5;
		strength = 0.02;
		rough = 0.85;
	} else if (made_of == HAIR) {
		paint *= hair_tint;
		NORMAL = FRONT_FACING ? NORMAL : -NORMAL;  // as drawn: both sides of a lock are lit alike
		grain = (noise(rest * vec3(130.0, 8.0, 130.0)) - 0.5) * 2.0 * coarse;
		strength = 0.03;
		rough = 0.72;
	} else if (made_of == EYE) {
		paint *= eyes_tint;
		rough = 0.2;
	} else if (made_of == LEATHER) {
		grain = (noise(rest * 190.0) - 0.5) * fine + (noise(rest * 34.0) - 0.5) * coarse;
		strength = 0.12;
		rough = 0.72 - grain * 0.1;
	} else if (made_of == FUR) {
		grain = (noise(rest * vec3(160.0, 30.0, 160.0)) - 0.5) * 2.0 * coarse;
		strength = 0.18;
		rough = 0.95;
	} else if (made_of == WOOD) {
		grain = (noise(rest * vec3(24.0, 120.0, 120.0)) - 0.5) * 2.0 * coarse;
		strength = 0.13;
		rough = 0.65;
	} else if (made_of == METAL) {
		grain = (noise(rest * vec3(40.0, 40.0, 210.0)) - 0.5) * coarse;
		strength = 0.06;
		rough = 0.5 + grain * 0.06;
		shine = 0.4;
	}
	paint = clamp(paint * (1.0 + grain * strength), 0.0, 1.0);
	ALBEDO = pow(paint, vec3(2.2));
	ROUGHNESS = rough;
	METALLIC = shine;
	if (made_of == GLOW) {
		EMISSION = ALBEDO * 0.9;
	} else {
		// A soft light round the outline keeps heroes clear of the ground.
		float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
		EMISSION = ALBEDO * rim * 0.35;
	}
}
