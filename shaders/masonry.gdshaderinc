// Shared by the town's stone, brick, tile and wood surfaces.

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

// Soft blotches, about one to a unit (assets/source/make_noise.py).
global uniform sampler2D blotches : repeat_enable, filter_linear_mipmap;

float noise(vec2 p) {
	return texture(blotches, p / 64.0).r;
}

// The same with finer blotches laid over it.
float fbm(vec2 p) {
	return texture(blotches, p / 64.0).g;
}

// How a block's rounded edges lean outwards. `f` is the place on the block
// (0..1 both ways), `size` its size and `edge` the width of the rounding, in metres.
vec2 rounded(vec2 f, vec2 size, float edge) {
	vec2 at = f * size;
	return smoothstep(size - edge, size, at) - (1.0 - smoothstep(vec2(0.0), vec2(edge), at));
}

// 1 in the joints round a block, 0 on it.
float joint(vec2 f, vec2 size, float gap) {
	vec2 at = min(f, 1.0 - f) * size;
	return 1.0 - smoothstep(gap * 0.5, gap * 0.5 + 0.025, min(at.x, at.y));
}

// Moss and dirt settle in the joints and here and there on the paving.
vec3 weathered(vec3 color, vec2 p, float in_joint) {
	float patches = smoothstep(0.52, 0.72, fbm(p * 0.35));
	color *= 0.86 + 0.24 * fbm(p * 0.6 + 40.0); // trodden and clean areas
	color *= 0.94 + 0.12 * noise(p * 14.0); // grain
	return mix(color, vec3(0.12, 0.17, 0.05), patches * (0.12 + 0.6 * in_joint));
}
