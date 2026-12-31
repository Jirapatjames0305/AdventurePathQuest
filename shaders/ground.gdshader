shader_type spatial;
// Ground from a photo texture, in the game's own colours: the texture only adds
// detail to `color_a`..`color_b`, which drift slowly across the world so large
// areas don't look flat or tiled. Laid in world space, so pieces match up.

uniform vec3 color_a : source_color = vec3(0.3);
uniform vec3 color_b : source_color = vec3(0.4);
uniform sampler2D detail : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normals : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D roughness : hint_roughness_g, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float metres = 5.0; // covered by one repeat of the texture
uniform float detail_strength : hint_range(0.0, 1.0) = 0.55;
uniform float bump = 0.8;
// For round pieces (trails, clearings) of this mesh radius: the edge is eaten
// away by up to `ragged` metres, or they would look like cut-out circles.
uniform float disc_radius = 0.0;
uniform float ragged = 0.9;
// For land by the sea: metres from the sea at each place, over `land_area` (x, z,
// width, depth). Nothing is drawn nearer than about `land_edge`.
uniform float land_edge = 0.0;
uniform sampler2D land_map : filter_linear, repeat_disable;
uniform vec4 land_area = vec4(0.0, 0.0, 1.0, 1.0);

varying vec3 world_pos;
varying float to_edge;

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
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	to_edge = (disc_radius - length(VERTEX.xz)) * length(MODEL_MATRIX[0].xyz);
	TANGENT = vec3(1.0, 0.0, 0.0);
	BINORMAL = vec3(0.0, 0.0, -1.0);
}

void fragment() {
	vec2 p = world_pos.xz;
	if (disc_radius > 0.0 && to_edge < ragged * (noise(p * 1.1) * 0.7 + noise(p * 4.0) * 0.3)) {
		discard;
	}
	if (land_edge > 0.0 && texture(land_map, (p - land_area.xy) / land_area.zw).r < land_edge * (0.6 + 0.8 * noise(p * 0.35)) + 0.7 * noise(p * 3.0)) {
		discard;
	}
	vec2 uv = p / metres;
	float drift = noise(p * 0.07) * 0.65 + noise(p * 0.35) * 0.35;
	vec3 grain = texture(detail, uv).rgb / textureLod(detail, uv, 20.0).rgb;
	ALBEDO = mix(color_a, color_b, drift) * mix(vec3(1.0), grain, detail_strength);
	ROUGHNESS = texture(roughness, uv).g;
	SPECULAR = 0.3;
	NORMAL_MAP = texture(normals, uv).rgb;
	NORMAL_MAP_DEPTH = bump;
}
