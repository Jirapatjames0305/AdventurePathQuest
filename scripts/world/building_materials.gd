class_name BuildingMaterials
extends RefCounted
## Shared detailed surface materials for town buildings (see
## shaders/building_surface.gdshader). Cached per mode + colour so every
## building with the same colour shares one material.

const SHADER := preload("res://shaders/building_surface.gdshader")

enum Mode { PLASTER, STONE, ROOF, TIMBER, PLANKS, CLOTH }

static var _cache := {}


static func plaster(color: Color) -> ShaderMaterial:
	return _cached(Mode.PLASTER, color)


static func stone(color: Color) -> ShaderMaterial:
	return _cached(Mode.STONE, color)


static func roof(color: Color) -> ShaderMaterial:
	return _cached(Mode.ROOF, color)


## For cones: the rows of tiles run round the object's own axis.
static func round_roof(color: Color) -> ShaderMaterial:
	return _cached(Mode.ROOF, color, 40.0)


static func timber(color: Color) -> ShaderMaterial:
	return _cached(Mode.TIMBER, color)


static func planks(color: Color) -> ShaderMaterial:
	return _cached(Mode.PLANKS, color)


static func cloth(color: Color) -> ShaderMaterial:
	return _cached(Mode.CLOTH, color)


static func _cached(mode: Mode, color: Color, round_tiles := 0.0) -> ShaderMaterial:
	var key := "%d:%s:%d" % [mode, color.to_html(), round_tiles]
	if not _cache.has(key):
		var material := ShaderMaterial.new()
		material.shader = SHADER
		material.set_shader_parameter("mode", mode)
		material.set_shader_parameter("base_color", color)
		material.set_shader_parameter("round_tiles", round_tiles)
		_cache[key] = material
	return _cache[key]
