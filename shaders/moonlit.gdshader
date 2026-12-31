shader_type canvas_item;
// The backdrop of the inventory: a big pale moon over misty hills at night.

uniform vec2 size = vec2(1920.0, 1080.0);
uniform vec2 moon = vec2(310.0, 430.0);
uniform float moon_radius = 235.0;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float ridge(float x, float seed) {
	return sin(x * 1.7 + seed) * 0.5 + sin(x * 3.9 + seed * 2.3) * 0.28 + abs(sin(x * 7.3 + seed * 4.1)) * 0.2;
}

void fragment() {
	vec2 at = UV * size;
	vec3 sky = mix(vec3(0.055, 0.075, 0.14), vec3(0.3, 0.36, 0.48), smoothstep(0.0, 0.85, UV.y));
	float far = length(at - moon);
	sky += vec3(0.5, 0.47, 0.38) * 0.55 * exp(-max(far - moon_radius, 0.0) / 130.0) * step(moon_radius, far);
	vec3 disc = mix(vec3(0.86, 0.83, 0.73), vec3(0.62, 0.63, 0.63), smoothstep(-0.6, 1.0, (at.y - moon.y) / moon_radius));
	sky = mix(disc, sky, smoothstep(moon_radius - 1.5, moon_radius + 1.5, far));
	vec2 cell = floor(at / 46.0);
	vec2 star = (cell + 0.2 + 0.6 * vec2(hash(cell), hash(cell + 7.0))) * 46.0;
	sky += step(0.72, hash(cell + 3.0)) * (1.0 - smoothstep(0.6, 1.8, length(at - star))) * 0.5 * (1.0 - UV.y * 1.6) * step(moon_radius, far);
	for (int i = 0; i < 3; i++) {
		float depth = float(i);
		float top = size.y * (0.6 + depth * 0.1) - ridge(at.x / (330.0 - depth * 40.0), depth * 5.0 + 1.0) * (90.0 - depth * 18.0);
		vec3 hill = mix(vec3(0.33, 0.39, 0.5), vec3(0.1, 0.13, 0.21), depth / 2.0);
		// Mist lies at the foot of each row of hills.
		hill = mix(hill, vec3(0.42, 0.47, 0.57), smoothstep(0.0, 200.0, at.y - top) * (0.55 - depth * 0.2));
		sky = mix(sky, hill, smoothstep(-1.0, 1.0, at.y - top));
	}
	COLOR = vec4(sky, 1.0);
}
