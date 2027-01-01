class_name GroundMaterial
extends RefCounted
## Materials for shaders/ground.gdshader. `texture` is the first part of the
## file names in assets/materials ("grass", "dirt", "cave_floor", ...).

const SHADER := preload("res://shaders/ground.gdshader")


static func create(texture: String, color_a: Color, color_b: Color, metres := 5.0) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = SHADER
	material.set_shader_parameter("color_a", color_a)
	material.set_shader_parameter("color_b", color_b)
	material.set_shader_parameter("metres", metres)
	if texture == "cave_floor": # a busy photo: softer, so monsters and tags stand out
		material.set_shader_parameter("detail_strength", 0.25)
		material.set_shader_parameter("bump", 0.4)
	for part in [["detail", "albedo"], ["normals", "normal"], ["roughness", "roughness"]]:
		material.set_shader_parameter(part[0], load("res://assets/materials/%s_%s.jpg" % [texture, part[1]]))
	return material


## For round pieces with this mesh radius: gives them an uneven edge.
static func create_disc(texture: String, color: Color, radius: float) -> ShaderMaterial:
	var material := create(texture, color.darkened(0.1), color.lightened(0.06), 4.0)
	material.set_shader_parameter("disc_radius", radius)
	return material
