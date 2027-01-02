class_name Patcher
extends Node
## Keeps the installed game equal to the newest release.
##
## A release is a list (<system>.json) of files, each cut into pieces named by
## their SHA-256. The pieces lie one after the other in packs, and only those
## that aren't on this computer yet are downloaded, each as a part of its pack;
## tools/build_release.py makes the lists and the packs. The new version is
## built in a folder of its own beside the old one, so a download that stops
## halfway never leaves a broken game.

signal progressed(done: int, total: int)

## Raise both this and FORMAT in tools/build_release.py when an old launcher
## can no longer read a new release.
const FORMAT := 1
const AT_ONCE := 4
const TRIES := 3
const BUSY_MSEC := 12

var url := ""
var home := "user://"
var system := OS.get_name().to_lower()
var latest := {}
var problem := ""

var _queue: Array = []
var _done := 0
var _total := 0
var _breath := 0


## Reads the newest release's list. False when it can't be had.
func check() -> bool:
	_recover()
	latest = {}
	problem = ""
	if not (url.begins_with("https://") or url.begins_with("http://127.0.0.1:")):
		problem = "The update address isn't safe"
		return false
	var list: Variant = JSON.parse_string((await _get_file(system + ".json")).get_string_from_utf8())
	if not list is Dictionary or not list.has("format"):
		problem = "Could not reach the update server"
	elif int(list.format) > FORMAT:
		problem = "This launcher is too old: please download the new one"
	elif not _is_sound(list):
		problem = "The update server sent a damaged list"
	else:
		latest = list
	return problem == ""


## The list of the installed game; empty when there is none, or part of it is gone.
func installed() -> Dictionary:
	var list: Variant = JSON.parse_string(FileAccess.get_file_as_string(_at("game/release.json"))) if FileAccess.file_exists(_at("game/release.json")) else null
	if not list is Dictionary or not _is_sound(list):
		return {}
	for file: Dictionary in list.files:
		if not FileAccess.file_exists(_at("game/" + file.path)) or FileAccess.get_size(_at("game/" + file.path)) != int(file.size):
			return {}
	return list


func is_newest() -> bool:
	return not latest.is_empty() and installed() == latest


## Bytes to download for a first install.
func full_size() -> int:
	return _pieces(latest).values().reduce(func(sum: int, piece: Dictionary) -> int: return sum + piece.packed, 0)


## Downloads what is missing and swaps the new version in.
func update() -> bool:
	problem = ""
	var old := _old_pieces()
	var pieces := _pieces(latest)
	_queue = []
	_done = 0
	_total = 0
	for id: String in pieces:
		if _load(id, old).is_empty():
			_queue.append(pieces[id])
			_total += pieces[id].packed
		await _breathe()
	var needed := _total
	for file: Dictionary in latest.files:
		needed += int(file.size)
	if DirAccess.open(home).get_space_left() < needed:
		problem = "Not enough free space: %s needed" % String.humanize_size(needed)
		return false
	progressed.emit(0, _total)
	DirAccess.make_dir_recursive_absolute(_at("pieces"))
	var workers := [0]
	for i in AT_ONCE:
		workers[0] += 1
		_download(func() -> void: workers[0] -= 1)
	while workers[0] > 0:
		await get_tree().process_frame
	return problem == "" and await _build(old) and _swap()


func start() -> bool:
	return OS.create_process(ProjectSettings.globalize_path(_at("game/" + installed().get("run", ""))), []) > 0


func _download(finished: Callable) -> void:
	while problem == "" and not _queue.is_empty():
		var piece: Dictionary = _queue.pop_back()
		var data := PackedByteArray()
		for i in TRIES:
			data = (await _get_file(piece.pack, piece.from, piece.packed)).decompress(piece.size, FileAccess.COMPRESSION_GZIP)
			if _id(data) == piece.id:
				break
			data = []
		if data.is_empty():
			problem = "The download stopped. What is already here is kept"
		elif not _save(_at("pieces/" + piece.id), data):
			problem = "Could not write to the disk"
		else:
			_done += piece.packed
			progressed.emit(_done, _total)
		await _breathe()
	finished.call()


func _build(old: Dictionary) -> bool:
	_remove(_at("game.new"))
	for file: Dictionary in latest.files:
		var path := _at("game.new/" + file.path)
		DirAccess.make_dir_recursive_absolute(path.get_base_dir())
		var out := FileAccess.open(path, FileAccess.WRITE)
		for piece: Array in file.pieces:
			var data := _load(piece[0], old)
			if data.is_empty() or not out or not out.store_buffer(data):
				problem = "Could not write to the disk"
				return false
			await _breathe()
		if out:
			out.close()
		if file.runs and system != "windows":
			FileAccess.set_unix_permissions(path, 0x1ed)  # rwxr-xr-x
	# Written last: a folder with this file in it is complete.
	if not _save(_at("game.new/release.json"), JSON.stringify(latest).to_utf8_buffer()):
		problem = "Could not write to the disk"
	return problem == ""


func _swap() -> bool:
	_remove(_at("game.old"))
	if DirAccess.dir_exists_absolute(_at("game")) and DirAccess.rename_absolute(_at("game"), _at("game.old")) != OK:
		problem = "Close the game first, then try again"
		return false
	_recover()
	_remove(_at("game.old"))
	_remove(_at("pieces"))
	if not is_newest():
		problem = "The update could not be put in place"
	return problem == ""


## Also finishes a swap that was cut off in the middle.
func _recover() -> void:
	if DirAccess.dir_exists_absolute(_at("game")):
		return
	if FileAccess.file_exists(_at("game.new/release.json")):
		DirAccess.rename_absolute(_at("game.new"), _at("game"))
	if not DirAccess.dir_exists_absolute(_at("game")) and DirAccess.dir_exists_absolute(_at("game.old")):
		DirAccess.rename_absolute(_at("game.old"), _at("game"))


## A piece from an earlier download or the installed game; empty when neither
## has it whole.
func _load(id: String, old: Dictionary) -> PackedByteArray:
	var data := PackedByteArray()
	if FileAccess.file_exists(_at("pieces/" + id)):
		data = FileAccess.get_file_as_bytes(_at("pieces/" + id))
	elif old.has(id):
		var file := FileAccess.open(_at("game/" + old[id].path), FileAccess.READ)
		if file:
			file.seek(old[id].offset)
			data = file.get_buffer(old[id].size)
	return data if _id(data) == id else PackedByteArray()


## Every different piece of a release: id -> {id, size, packed, pack, from, path, offset}.
func _pieces(list: Dictionary) -> Dictionary:
	var found := {}
	for file: Dictionary in list.get("files", []):
		var offset := 0
		for piece: Array in file.pieces:
			found[piece[0]] = {"id": piece[0], "size": int(piece[1]), "packed": int(piece[2]), "pack": piece[3], "from": int(piece[4]), "path": file.path, "offset": offset}
			offset += int(piece[1])
	return found


## Read even when installed() finds a file missing: the others still help.
func _old_pieces() -> Dictionary:
	if not FileAccess.file_exists(_at("game/release.json")):
		return {}
	var list: Variant = JSON.parse_string(FileAccess.get_file_as_string(_at("game/release.json")))
	return _pieces(list) if list is Dictionary and _is_sound(list) else {}


## No file of a release may land outside the game's own folder.
func _is_sound(list: Dictionary) -> bool:
	if not list.get("files") is Array or not list.get("run") is String or not list.get("version") is String:
		return false
	var paths := []
	for file: Variant in list.files:
		if not file is Dictionary or not file.get("path") is String or not file.get("pieces") is Array or not file.has_all(["size", "runs"]):
			return false
		var path: String = file.path
		if path.is_absolute_path() or ".." in path.split("/") or "\\" in path or ":" in path:
			return false
		for piece: Variant in file.pieces:
			if not piece is Array or piece.size() != 5 or not piece[0] is String or piece[0].length() != 64 or not piece[0].is_valid_hex_number() or not piece[3] is String or not piece[3].is_valid_filename():
				return false
		paths.append(path)
	return list.run in paths


## A whole file of the release, or `size` bytes of it.
func _get_file(path: String, from := 0, size := 0) -> PackedByteArray:
	var request := HTTPRequest.new()
	request.use_threads = true
	request.accept_gzip = false
	request.timeout = 120.0 if size > 0 else 15.0
	add_child(request)
	var headers := ["Cache-Control: no-cache"]
	if size > 0:
		request.body_size_limit = size  # a server that sends the whole pack instead is cut off
		headers.append("Range: bytes=%d-%d" % [from, from + size - 1])
	var body := PackedByteArray()
	if request.request(url.path_join(path), headers) == OK:
		var answer: Array = await request.request_completed
		if answer[0] == HTTPRequest.RESULT_SUCCESS and answer[1] == (206 if size > 0 else 200):
			body = answer[3]
	request.queue_free()
	return body


func _id(data: PackedByteArray) -> String:
	if data.is_empty():
		return ""
	var hashing := HashingContext.new()
	hashing.start(HashingContext.HASH_SHA256)
	hashing.update(data)
	return hashing.finish().hex_encode()


func _save(path: String, data: PackedByteArray) -> bool:
	var file := FileAccess.open(path, FileAccess.WRITE)
	return file != null and file.store_buffer(data)


func _remove(path: String) -> void:
	var folder := DirAccess.open(path) if DirAccess.dir_exists_absolute(path) else null
	if not folder:
		return
	folder.include_hidden = true
	for file in folder.get_files():
		folder.remove(file)
	for inner in folder.get_directories():
		_remove(path.path_join(inner))
	DirAccess.remove_absolute(path)


func _at(path: String) -> String:
	return home.path_join(path)


## Lets the window draw while there is a lot to read.
func _breathe() -> void:
	if Time.get_ticks_msec() - _breath > BUSY_MSEC:
		await get_tree().process_frame
		_breath = Time.get_ticks_msec()
