extends Control
## The launcher's window: installs the game on the first visit, updates it on
## every later one, then starts it.

@onready var patcher: Patcher = $Patcher
@onready var _status: Label = $Bar/Status
@onready var _version: Label = $Bar/Version
@onready var _progress: ProgressBar = $Bar/Progress
@onready var _button: Button = $Bar/Button

var _action := Callable()


func _ready() -> void:
	patcher.url = ProjectSettings.get_setting("frontier/release_url")
	patcher.progressed.connect(_on_progressed)
	_button.pressed.connect(func() -> void: _action.call())
	_check()


func _check() -> void:
	_wait("Checking for updates…")
	var reached := await patcher.check()
	var game := patcher.installed()
	_version.text = "Version %s" % game.version if not game.is_empty() else ""
	if not reached:
		# The server itself turns away a version that is too old.
		if game.is_empty():
			_offer(patcher.problem, "Try again", _check)
		else:
			_offer(patcher.problem + ". You can still play", "Play", _play)
	elif patcher.is_newest():
		_offer("The game is up to date", "Play", _play)
	elif game.is_empty():
		_offer("The game isn't installed yet (%s)" % String.humanize_size(patcher.full_size()), "Install", _update)
	else:
		_update()


func _update() -> void:
	_wait("Looking at the files…")
	var done := await patcher.update()
	_progress.hide()
	if done:
		_version.text = "Version %s" % patcher.latest.version
		_offer("Ready", "Play", _play)
	else:
		_offer(patcher.problem, "Try again", _check)


func _play() -> void:
	if patcher.start():
		get_tree().quit()
	else:
		_offer("The game could not be started", "Try again", _check)


func _on_progressed(done: int, total: int) -> void:
	_progress.show()
	_progress.value = 100.0 * done / total if total > 0 else 100.0
	_status.text = "Downloading version %s: %s of %s" % [patcher.latest.version, String.humanize_size(done), String.humanize_size(total)] if done < total else "Installing…"


func _wait(text: String) -> void:
	_status.text = text
	_button.disabled = true


func _offer(text: String, button: String, action: Callable) -> void:
	_status.text = text
	_button.text = button
	_button.disabled = false
	_action = action
	_button.grab_focus()
