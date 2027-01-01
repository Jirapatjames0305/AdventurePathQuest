shader_type spatial;
// The sea off Saltmere Coast: clear over the sand and turquoise, then blue
// further out, with a net of light, a line of foam that comes and goes, and wet
// sand where it has been. The shore is SaltmereCoast.shore(), or where `land_map`
// (metres from the sea, over `land_area`: x, z, width, depth) says.

uniform vec3 deep_color : source_color = vec3(0.02, 0.32, 0.5);
uniform vec3 shallow_color : source_color = vec3(0.1, 0.6, 0.64);
uniform bool mapped = false;
uniform sampler2D land_map : filter_linear, repeat_disable;
uniform vec4 land_area = vec4(0.0, 0.0, 1.0, 1.0);
uniform vec3 wet_sand : source_color = vec3(0.42, 0.31, 0.19);

varying vec3 world_pos;

float shore(float x) {
	return -62.0 + 3.5 * sin(x * 0.075) + 2.0 * sin(x * 0.19 + 1.0) + 26.0 * exp(-pow((x - 2200.0) / 20.0, 2.0));
}

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

float net_of_light(vec2 p) {
	float a = abs(noise(p + vec2(TIME * 0.25, 0.0)) - 0.5);
	float b = abs(noise(p * 1.3 + vec2(4.0, -TIME * 0.2)) - 0.5);
	return pow(1.0 - min(1.0, (a + b) * 2.2), 4.0);
}

float waves(vec2 p) {
	return noise(p * 0.9 + TIME * 0.35) + 0.5 * noise(p * 2.3 - TIME * 0.5);
}

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 p = world_pos.xz - vec2(mapped ? land_area.x : 2000.0, 0.0); // small numbers, for the noise
	float reach = 0.7 * sin(TIME * 0.55 + p.x * 0.05) + 0.9 * noise(p * 0.4);
	float shore_away = mapped ? -texture(land_map, (world_pos.xz - land_area.xy) / land_area.zw).r : shore(world_pos.x) - world_pos.z;
	float slope_of_land = 1.0; // metres of shore_away per metre
	if (mapped) {
		vec2 at = (world_pos.xz - land_area.xy) / land_area.zw;
		vec2 step_x = vec2(3.0 / land_area.z, 0.0);
		vec2 step_z = vec2(0.0, 3.0 / land_area.w);
		slope_of_land = length(vec2(texture(land_map, at + step_x).r - texture(land_map, at - step_x).r, texture(land_map, at + step_z).r - texture(land_map, at - step_z).r)) / 6.0;
	}
	float out_to_sea = shore_away + reach;
	if (out_to_sea < -2.0) {
		discard;
	}
	float far = mapped ? out_to_sea * 2.2 : out_to_sea; // narrow channels: the colour comes sooner
	float depth = smoothstep(0.0, 26.0, far);
	vec3 col = mix(shallow_color, deep_color, depth);
	col += vec3(0.25, 0.34, 0.28) * net_of_light(p * 0.8) * (1.0 - depth * 0.7);
	float lace = noise(p * 2.4 + TIME * 0.3);
	float foam = smoothstep(1.3, 0.2, out_to_sea) * smoothstep(0.25, 0.6, lace + 0.35);
	if (mapped) { // where the shore is very flat the line would become a white field
		foam *= mix(0.25, 1.0, smoothstep(0.3, 0.9, slope_of_land));
	}
	float crest = smoothstep(0.93, 1.0, sin(out_to_sea * 0.9 + TIME * 0.7 + 7.0 * noise(p * 0.12))) * smoothstep(0.45, 0.7, lace) * smoothstep(2.0, 5.0, out_to_sea) * smoothstep(34.0, 14.0, out_to_sea);
	foam = max(foam, crest * 0.5);
	float here = waves(p);
	vec2 slope = vec2(waves(p + vec2(0.08, 0.0)) - here, waves(p + vec2(0.0, 0.08)) - here) * 1.2;
	NORMAL = normalize((VIEW_MATRIX * vec4(-slope.x, 1.0, -slope.y, 0.0)).xyz);
	SPECULAR = 0.6;
	if (out_to_sea < 0.0) { // sand the last wave has left
		ALBEDO = wet_sand;
		ALPHA = 0.55 * smoothstep(-2.0, -0.6, out_to_sea);
		ROUGHNESS = 0.35;
	} else {
		ALBEDO = mix(col, vec3(0.86, 0.94, 0.96), foam);
		ALPHA = max(mix(mapped ? 0.6 : 0.45, 0.97, smoothstep(0.0, 14.0, far)), foam);
		ROUGHNESS = mix(0.1, 0.7, foam);
	}
}
