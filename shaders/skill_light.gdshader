shader_type spatial;
// The light of the skills: what lies on the ground (shock ring, magic circle,
// cracks), the arc of a blade, a pillar of light and a whirlwind. `age` runs
// from 0 to 1. See SkillVfx.
render_mode unshaded, blend_premul_alpha, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

const int RING = 0;
const int CIRCLE = 1;
const int CRACKS = 2;
const int SLASH = 3;
const int PILLAR = 4;
const int TWISTER = 5;

uniform int shape = 0;
uniform vec3 hot : source_color = vec3(1.0, 0.9, 0.5);
uniform vec3 mid : source_color = vec3(1.0, 0.35, 0.05);
uniform float age = 0.0;
// SLASH: how much of the circle the blade passes, the middle of it is ahead.
uniform float arc = 0.5;
// Metres from the middle to the edge.
uniform float radius = 3.0;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;

varying float high;

void vertex() {
	high = VERTEX.y + 0.5;
}

// How near `r` is to a line at `at`.
float line(float r, float at, float width) {
	return 1.0 - smoothstep(width * 0.5, width, abs(r - at));
}

// A star of `n` straight sides inside a circle of 1.
float star(vec2 q, float n, float turn) {
	float a = atan(q.y, q.x) + turn;
	float part = TAU / n;
	return line(cos(floor(0.5 + a / part) * part - a) * length(q), cos(part * 0.5), 0.02);
}

void fragment() {
	vec2 q = UV * 2.0 - 1.0;
	float r = length(q);
	float turn = atan(q.y, q.x) / TAU + 0.5;
	vec3 light = vec3(0.0);
	float cover = 0.0;
	if (shape == RING) {
		float front = 1.0 - pow(1.0 - age, 3.0);
		float n = texture(noise, vec2(turn * 6.0, r * 0.8 - age)).r;
		float width = mix(0.55, 0.16, age) * front;
		float band = smoothstep(front - width, front, r) * (1.0 - smoothstep(front, front + 0.02, r)) * step(r, 1.0);
		band *= smoothstep(age * 1.1 - 0.15, age * 1.1 + 0.1, n * 0.7 + 0.45 * band);
		band *= 1.0 - smoothstep(0.45, 0.95, age);
		light = mix(mid, hot, band * band * 0.8) * band * 1.25;
		cover = band * 0.5;
	} else if (shape == CIRCLE) {
		float drawn = smoothstep(turn - 0.1, turn, age * 4.0);
		float spin = age * 1.6;
		float ink = line(r, 0.96, 0.022) + line(r, 0.80, 0.012) + line(r, 0.42, 0.014);
		float tick = abs(fract(turn * 24.0 + spin * 2.0) - 0.5);
		ink += smoothstep(0.34, 0.42, tick) * step(0.84, r) * step(r, 0.92);
		ink += star(q / 0.80, 3.0, spin) + star(q / 0.80, 3.0, spin + PI) + star(q / 0.42, 4.0, -spin * 2.0);
		float fade = drawn * (1.0 - smoothstep(0.85, 1.0, age));
		float haze = (0.25 + 0.5 * texture(noise, q * 0.5 + age * 0.3).r) * (1.0 - smoothstep(0.6, 0.98, r)) * 0.5;
		ink = min(ink, 1.0);
		light = (mix(mid, hot, 0.6) * ink * 1.2 + mid * haze) * fade;
		cover = (ink * 0.6 + haze * 0.5) * fade;
	} else if (shape == CRACKS) {
		vec2 at = q * radius * 0.16 + 0.37;
		float n = texture(noise, at * 1.7).r;
		float edge = texture(noise, at + (n - 0.5) * 0.06).g;
		float in_reach = 1.0 - smoothstep(0.45, 0.95, r + (n - 0.5) * 0.7 + 1.0 - min(age * 9.0, 1.0));
		float heat = pow(1.0 - age, 1.6);
		float left = 1.0 - smoothstep(0.6, 1.0, age);
		light = mix(mid, hot, heat * edge) * edge * in_reach * heat * 1.9 + mid * in_reach * heat * heat * 0.35;
		cover = in_reach * left * max(edge * 0.85, 0.38);
	} else if (shape == SLASH) {
		float along = (turn - 0.5) / arc + 0.5;
		float head = 1.25 * (1.0 - pow(1.0 - age, 2.5));
		float tail = smoothstep(head - 0.75, head, along) * step(along, head) * step(0.0, along) * step(along, 1.0);
		float n = texture(noise, vec2(r * 2.5, along * 0.35 - age * 0.3)).r;
		float width = 0.5 * tail * (1.0 - smoothstep(0.85, 1.0, along));
		float blade = smoothstep(0.95 - width, 0.96, r) * (1.0 - smoothstep(0.96, 0.99, r));
		float fade = 1.0 - smoothstep(0.55, 1.0, age + (0.5 - n) * 0.5);
		blade *= tail * (0.45 + 0.9 * n) * fade;
		light = mix(mid * 1.3, hot * 1.3, smoothstep(0.45, 1.0, blade)) * blade;
		cover = blade * 0.55;
	} else {
		float round = abs(dot(NORMAL, VIEW));
		float fade = smoothstep(0.0, 0.08, age) * (1.0 - smoothstep(0.45, 1.0, age));
		if (shape == PILLAR) {
			float n = texture(noise, vec2(UV.x * 4.0, high * 0.35 + age * 1.5)).r;
			float beam = pow(round, 1.6) * pow(clamp(1.0 - high, 0.0, 1.0), 0.8) * (0.4 + 1.1 * n) * fade;
			light = mix(mid, hot, beam * 0.5) * beam * 0.9;
			cover = beam * 0.45;
		} else {
			float n = texture(noise, vec2(UV.x * 2.0 + age * 3.0 - high * 1.2, high * 1.4 - age * 0.5)).r;
			float wind = smoothstep(0.50, 0.66, n) * fade * smoothstep(0.0, 0.1, high) * (1.0 - smoothstep(0.7, 1.0, high));
			light = mix(mid, hot, n) * wind * 0.7;
			cover = wind * 0.5;
		}
	}
	ALBEDO = light;
	ALPHA = clamp(cover, 0.0, 1.0);
}
