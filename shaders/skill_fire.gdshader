shader_type spatial;
// A lump of fire, a particle of an explosion: white hot, then flames, then
// smoke that noise eats away. See SkillVfx.
render_mode unshaded, shadows_disabled, fog_disabled;

uniform vec3 hot : source_color = vec3(1.0, 0.9, 0.5);
uniform vec3 mid : source_color = vec3(1.0, 0.35, 0.05);
uniform vec3 low : source_color = vec3(0.25, 0.05, 0.03);
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;

varying flat float age;
varying flat float other;

void vertex() {
	age = INSTANCE_CUSTOM.y;
	other = fract(float(INSTANCE_ID) * 0.381);
	float n = textureLod(noise, UV * vec2(2.0, 1.0) + vec2(other, other * 3.0 - age * 0.3), 3.0).r;
	VERTEX *= 0.75 + 0.6 * n;
}

void fragment() {
	vec3 clouds = texture(noise, UV * vec2(2.0, 1.0) + vec2(other, other * 3.0 - age * 0.3)).rgb;
	float n = mix(clouds.r, clouds.b, 0.5);
	if (n < smoothstep(0.3, 1.0, age) * 1.05) {
		discard;
	}
	float heat = 0.95 - age * 1.1 + (n - 0.5) * 1.3 + (dot(NORMAL, VIEW) - 0.7) * 0.9;
	vec3 flame = mix(low, mid, smoothstep(-0.1, 0.25, heat));
	flame = mix(flame, hot * 1.15, smoothstep(0.5, 0.85, heat));
	ALBEDO = mix(flame, vec3(1.5), smoothstep(1.05, 1.35, heat));
}
