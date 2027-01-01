extends CanvasLayer
## Sound — autoload singleton. Sound effects, music and ambience, and the
## volume window of the start screen (saved in user://settings.cfg; in the game
## the sliders are in the settings, see NavBar). The music follows what is
## going on: start screen and town, forest, caves, coast, boss fight, boss defeated.
## Files are in audio/, see docs/assets.md. Silent on the server.

const SETTINGS := "user://settings.cfg"
## Sounds with several takes, <name>_1.ogg and up: one is picked at random.
const TAKES := {"hit": 3, "swing": 3, "step": 4}
## Files all peak at the same level; these are the ones that should be quieter.
const VOLUMES := {"step": -20.0, "swing": -8.0, "dodge": -8.0, "hit": -4.0, "coins": -10.0, "blast": -6.0, "blast_great": -1.0, "ui_click": -8.0, "ui_open": -6.0, "ui_close": -6.0, "chat": -8.0}
## The same sound again within this time is dropped: a skill that hits five
## monsters at once is one blow, not five times as loud.
const REPEAT_MS := 50
## Sounds in the world further from the hero than this are not heard.
const HEARING := 28.0
const BOSS_RANGE := 25.0
const FADE := 1.5
## What to play where: [music, ambience].
const TRACKS := {
	"title": ["town", ""],
	"town": ["town", ""],
	"forest": ["forest", "forest"],
	"caves": ["caves", "caves"],
	"coast": ["coast", "coast"],
	"desert": ["coast", "coast"],
	"boss": ["boss", ""],
	"victory": ["victory", ""],
}
const VICTORY_SECONDS := 11.5

var _streams := {}  # path -> AudioStream
var _last_played := {}  # sound -> ms
var _players := {}  # "music" / "ambience" -> AudioStreamPlayer
var _tracks := {"music": "", "ambience": ""}
var _victory_until := 0
var _window: PanelContainer


func _ready() -> void:
	layer = 30
	if Net.is_server:
		return
	for bus in ["Music", "Effects"]:
		AudioServer.add_bus()
		AudioServer.set_bus_name(AudioServer.bus_count - 1, bus)
	AudioServer.add_bus_effect(0, AudioEffectHardLimiter.new())
	_build_window()
	GameManager.player_changed.connect(func(result: Dictionary) -> void: play(result.get("sound", "")))
	get_tree().node_added.connect(_on_node_added)
	var timer := Timer.new()
	timer.timeout.connect(_follow)
	add_child(timer)
	timer.start(0.5)


# --- Effects ---

## The same everywhere: menus and what happens to the hero.
func play(sound: String) -> void:
	var stream := _pick(sound)
	if stream:
		var player := AudioStreamPlayer.new()
		player.volume_db = VOLUMES.get(sound, 0.0)
		_start(player, stream)


## At a place in the world: fades with distance from the hero.
func play_at(sound: String, at: Vector3) -> void:
	var listener := get_viewport().get_audio_listener_3d()
	if not listener or listener.global_position.distance_to(at) > HEARING:
		return
	var stream := _pick(sound)
	if stream:
		var player := AudioStreamPlayer3D.new()
		player.position = at
		player.volume_db = VOLUMES.get(sound, 0.0)
		player.max_distance = HEARING
		player.pitch_scale = randf_range(0.93, 1.07)
		_start(player, stream)


func _start(player: Node, stream: AudioStream) -> void:
	player.stream = stream
	player.bus = "Effects"
	player.autoplay = true
	player.finished.connect(player.queue_free)
	add_child(player)


## The file to play, or null if there is nothing to play right now.
func _pick(sound: String) -> AudioStream:
	var now := Time.get_ticks_msec()
	if sound == "" or Net.is_server or now - _last_played.get(sound, -REPEAT_MS) < REPEAT_MS:
		return null
	_last_played[sound] = now
	return _stream("sfx/%s_%d" % [sound, randi_range(1, TAKES[sound])] if TAKES.has(sound) else "sfx/" + sound)


func _stream(file: String) -> AudioStream:
	if not _streams.has(file):
		_streams[file] = load("res://audio/%s.ogg" % file)
	return _streams[file]


func _on_node_added(node: Node) -> void:
	if node is BaseButton and not node.pressed.is_connected(_on_button):
		node.pressed.connect(_on_button)


func _on_button() -> void:
	play("ui_click")


# --- Music and ambience ---

## The boss near the hero has fallen.
func victory() -> void:
	_victory_until = Time.get_ticks_msec() + int(VICTORY_SECONDS * 1000)
	_follow()


func _follow() -> void:
	if get_tree().current_scene == null:  # between two scenes
		return
	var wanted: Array = TRACKS[_situation()]
	_switch("music", wanted[0])
	_switch("ambience", wanted[1])


func _situation() -> String:
	var hero: Player = get_tree().get_first_node_in_group("player")
	if not hero:
		return "title"
	if Time.get_ticks_msec() < _victory_until:
		return "victory"
	for monster: Monster in get_tree().get_nodes_in_group("monster"):
		if monster.boss and monster.hp < monster.data.max_hp and monster.global_position.distance_to(hero.global_position) < BOSS_RANGE:
			return "boss"
	if Zones.is_inside(GameManager.zone):
		return "town"
	if GameManager.zone != "ravenfall":
		return GameManager.zone
	return "town" if hero.in_town() else "forest"


## Fades from what is playing to `track` ("" = nothing).
func _switch(kind: String, track: String) -> void:
	if _tracks[kind] == track:
		return
	_tracks[kind] = track
	if _players.has(kind):
		var old: AudioStreamPlayer = _players[kind]
		_players.erase(kind)
		var fade_out := create_tween()
		fade_out.tween_property(old, "volume_linear", 0.0, FADE)
		fade_out.tween_callback(old.queue_free)
	if track == "":
		return
	var player := AudioStreamPlayer.new()
	player.stream = _stream("%s/%s" % [kind, track])
	player.bus = "Music"
	player.autoplay = true
	player.volume_linear = 0.0
	add_child(player)
	_players[kind] = player
	create_tween().tween_property(player, "volume_linear", 1.0, FADE)


# --- Volume window ---

func toggle_window() -> void:
	_window.visible = not _window.visible
	play("ui_open" if _window.visible else "ui_close")


func _build_window() -> void:
	_window = PanelContainer.new()
	_window.set_anchors_preset(Control.PRESET_CENTER)
	_window.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_window.grow_vertical = Control.GROW_DIRECTION_BOTH
	_window.hide()
	add_child(_window)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 12)
	_window.add_child(box)
	add_volumes(box)
	var close := Button.new()
	close.text = "Close"
	close.focus_mode = Control.FOCUS_NONE
	close.pressed.connect(toggle_window)
	box.add_child(close)


## A slider each for the music and the effects.
func add_volumes(box: VBoxContainer) -> void:
	var settings := ConfigFile.new()
	settings.load(SETTINGS)  # not there until a volume is changed
	for spec in [["Music", 0.5], ["Effects", 0.7]]:
		var bus: String = spec[0]
		var row := HBoxContainer.new()
		box.add_child(row)
		var label := Label.new()
		label.text = bus
		label.custom_minimum_size.x = 110
		row.add_child(label)
		var slider := HSlider.new()
		slider.max_value = 1.0
		slider.step = 0.05
		slider.custom_minimum_size = Vector2(300, 36)
		slider.focus_mode = Control.FOCUS_NONE
		slider.scrollable = false
		slider.visibility_changed.connect(func() -> void: slider.set_value_no_signal(AudioServer.get_bus_volume_linear(AudioServer.get_bus_index(bus))))
		slider.value = settings.get_value("volume", bus, spec[1])
		_set_volume(bus, slider.value)
		slider.value_changed.connect(func(value: float) -> void: _set_volume(bus, value))
		slider.drag_ended.connect(func(_changed: bool) -> void:
			save_setting("volume", bus, slider.value)
			if bus == "Effects":
				play("hit"))
		row.add_child(slider)


func _set_volume(bus: String, value: float) -> void:
	AudioServer.set_bus_volume_linear(AudioServer.get_bus_index(bus), value)


func save_setting(section: String, key: String, value: Variant) -> void:
	var settings := ConfigFile.new()
	settings.load(SETTINGS)
	settings.set_value(section, key, value)
	settings.save(SETTINGS)
