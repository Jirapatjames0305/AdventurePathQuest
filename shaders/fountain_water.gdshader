shader_type spatial;
// Fountain and pond water: deep in the middle and light at the edge, a net of
// light on the bottom, small waves that catch the sky, and foam along the rim.

uniform vec3 deep_color : source_color = vec3(0.07, 0.30, 0.48);
uniform vec3 shallow_color : source_color = vec3(0.24, 0.60, 0.74);
uniform float radius = 2.6;
uniform float ripple_speed = 1.2; // 0 = a still pond
uniform float ripple_density = 5.0;

varying vec3 local_pos;
varying vec3 world_pos;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void vertex() {
	local_pos = VERTEX;
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

// Bright lines where the waves gather the light.
float net_of_light(vec2 p) {
	float a = abs(noise(p + vec2(TIME * 0.25, 0.0)) - 0.5);
	float b = abs(noise(p * 1.3 + vec2(4.0, -TIME * 0.2)) - 0.5);
	return pow(1.0 - min(1.0, (a + b) * 2.2), 4.0);
}

float waves(vec2 p) {
	return noise(p * 2.2 + TIME * 0.35) + 0.5 * noise(p * 5.0 - TIME * 0.5);
}

void fragment() {
	vec2 p = world_pos.xz;
	float r = length(local_pos.xz);
	float t = clamp(r / radius, 0.0, 1.0);
	float ripple = sin(r * ripple_density * TAU / radius - TIME * ripple_speed * TAU) * step(0.001, ripple_speed);
	vec3 col = mix(deep_color, shallow_color, t * t * 0.75 + 0.1);
	col += vec3(0.22, 0.34, 0.32) * (ripple_speed > 0.0 ? net_of_light(p * 1.8) : 0.45 * net_of_light(p * 0.8));
	float foam = smoothstep(0.90, 1.0, t + 0.07 * (noise(p * 6.0 + TIME * 0.4) - 0.5)) * 0.55;
	ALBEDO = mix(col, vec3(0.86, 0.95, 0.97), foam);
	vec2 dir = r > 0.001 ? local_pos.xz / r : vec2(0.0);
	float here = waves(p);
	float swell = ripple_speed > 0.0 ? 1.6 : 0.5;
	vec2 slope = vec2(waves(p + vec2(0.05, 0.0)) - here, waves(p + vec2(0.0, 0.05)) - here) * swell + dir * ripple * 0.07;
	NORMAL = normalize((VIEW_MATRIX * vec4(-slope.x, 1.0, -slope.y, 0.0)).xyz);
	ROUGHNESS = mix(0.06, 0.6, foam);
	SPECULAR = 0.7;
}
