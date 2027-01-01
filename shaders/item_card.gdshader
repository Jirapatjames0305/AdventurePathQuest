shader_type canvas_item;
// The coloured card behind an item: a slanted gradient with a soft glow in the
// middle, a faint ring and round corners.

uniform vec4 colour : source_color = vec4(0.8, 0.6, 0.3, 1.0);
uniform vec2 size = vec2(132.0, 150.0);
uniform float radius = 10.0;
uniform vec2 glow = vec2(0.5, 0.42);

void fragment() {
	vec2 at = UV * size;
	vec3 shade = mix(colour.rgb * 1.12, colour.rgb * 0.42, smoothstep(0.0, 1.0, UV.x * 0.35 + UV.y * 0.75));
	float away = length(at - glow * size) / size.y;
	shade += colour.rgb * 0.45 * exp(-away * away * 14.0);
	shade += vec3(1.0, 0.95, 0.85) * 0.09 * (1.0 - smoothstep(0.0, 1.6 / size.y, abs(away - 0.44)));
	vec2 corner = abs(at - size * 0.5) - size * 0.5 + radius;
	float edge = length(max(corner, 0.0)) - radius;
	COLOR = vec4(shade, 1.0 - smoothstep(-1.0, 0.5, edge));
}
