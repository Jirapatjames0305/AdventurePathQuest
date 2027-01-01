class_name AccountStore
extends RefCounted
## The server's database (SQLite): accounts and their heroes. Passwords are
## stored only as salted PBKDF2-HMAC-SHA256 hashes.

const ITERATIONS := 600000

# Not typed as SQLite, so clients can ship without the add-on.
var _db: Object


func open(path: String) -> bool:
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	if not ClassDB.class_exists("SQLite"):
		printerr("[Net] The godot-sqlite add-on is missing")
		return false
	_db = ClassDB.instantiate("SQLite")
	_db.path = path
	_db.verbosity_level = 0
	if not _db.open_db():
		return false
	FileAccess.set_unix_permissions(path, FileAccess.UNIX_READ_OWNER | FileAccess.UNIX_WRITE_OWNER)
	_db.query("PRAGMA journal_mode = WAL;")
	_db.query("PRAGMA synchronous = NORMAL;")
	return _db.query("""CREATE TABLE IF NOT EXISTS accounts (
		id INTEGER PRIMARY KEY, name_key TEXT NOT NULL UNIQUE, name TEXT NOT NULL,
		salt BLOB NOT NULL, hash BLOB NOT NULL, iterations INTEGER NOT NULL,
		created INTEGER NOT NULL);""") and _db.query("""CREATE TABLE IF NOT EXISTS heroes (
		account_id INTEGER PRIMARY KEY REFERENCES accounts(id),
		data TEXT NOT NULL, updated INTEGER NOT NULL);""") and _db.query("""CREATE TABLE IF NOT EXISTS sales (
		id INTEGER PRIMARY KEY, at INTEGER NOT NULL, seller INTEGER NOT NULL, buyer INTEGER NOT NULL,
		item TEXT NOT NULL, plus INTEGER NOT NULL, qty INTEGER NOT NULL, price INTEGER NOT NULL, tax INTEGER NOT NULL);""")


func close() -> void:
	_db.close_db()


## {id, name, salt, hash, iterations}, or {} if there is no such account.
func find(name: String) -> Dictionary:
	_db.query_with_bindings("SELECT id, name, salt, hash, iterations FROM accounts WHERE name_key = ?;", [name.to_lower()])
	return _db.query_result[0] if not _db.query_result.is_empty() else {}


## Returns the new account's id, or 0 if the name is taken. It has no hero yet.
func create(name: String, salt: PackedByteArray, password_hash: PackedByteArray) -> int:
	if not find(name).is_empty():
		return 0
	var ok: bool = _db.query_with_bindings("INSERT INTO accounts (name_key, name, salt, hash, iterations, created) VALUES (?, ?, ?, ?, ?, ?);",
		[name.to_lower(), name, salt, password_hash, ITERATIONS, int(Time.get_unix_time_from_system())])
	return _db.last_insert_rowid if ok else 0


func has_hero(account: int) -> bool:
	_db.query_with_bindings("SELECT 1 FROM heroes WHERE account_id = ?;", [account])
	return not _db.query_result.is_empty()


func load_hero(account: int) -> Dictionary:
	_db.query_with_bindings("SELECT data FROM heroes WHERE account_id = ?;", [account])
	if _db.query_result.is_empty():
		return {}
	var data = JSON.parse_string(_db.query_result[0].data)
	return data if data is Dictionary else {}


## Seconds since the hero was last saved, which is when its player left.
func seconds_away(account: int) -> int:
	_db.query_with_bindings("SELECT updated FROM heroes WHERE account_id = ?;", [account])
	return int(Time.get_unix_time_from_system()) - _db.query_result[0].updated if not _db.query_result.is_empty() else 0


func save_hero(account: int, hero: Dictionary) -> bool:
	return _db.query_with_bindings("INSERT INTO heroes (account_id, data, updated) VALUES (?, ?, ?) ON CONFLICT(account_id) DO UPDATE SET data = excluded.data, updated = excluded.updated;",
		[account, JSON.stringify(hero, "", false), int(Time.get_unix_time_from_system())])


## Changes the hero of someone who isn't playing, which leaves seconds_away() as it was.
func change_hero(account: int, hero: Dictionary) -> bool:
	return _db.query_with_bindings("UPDATE heroes SET data = ? WHERE account_id = ?;", [JSON.stringify(hero, "", false), account])


## Every hero with an open stall: [{id, name, data}].
func sellers() -> Array:
	_db.query("SELECT a.id, a.name, h.data FROM heroes h JOIN accounts a ON a.id = h.account_id WHERE json_extract(h.data, '$.stall.place') IS NOT NULL;")
	return _db.query_result.map(func(row: Dictionary) -> Dictionary: return {"id": row.id, "name": row.name, "data": JSON.parse_string(row.data)})


## A sale: both heroes and a line in the book, or nothing at all.
## `sale`: [item id, plus, how many, price of one, tax].
func trade(seller: int, seller_hero: Dictionary, buyer: int, buyer_hero: Dictionary, sale: Array) -> bool:
	if not _db.query("BEGIN IMMEDIATE;"):
		return false
	if change_hero(seller, seller_hero) and change_hero(buyer, buyer_hero) and _db.query_with_bindings(
			"INSERT INTO sales (at, seller, buyer, item, plus, qty, price, tax) VALUES (?, ?, ?, ?, ?, ?, ?, ?);",
			[int(Time.get_unix_time_from_system()), seller, buyer] + sale) and _db.query("COMMIT;"):
		return true
	_db.query("ROLLBACK;")
	return false


## PBKDF2-HMAC-SHA256, 32 bytes. Slow on purpose: run it off the main thread.
static func hash_password(password: String, salt: PackedByteArray, iterations: int) -> PackedByteArray:
	var crypto := Crypto.new()
	var key := password.to_utf8_buffer()
	var block := salt.duplicate()
	block.append_array(PackedByteArray([0, 0, 0, 1]))
	var u := crypto.hmac_digest(HashingContext.HASH_SHA256, key, block)
	var a := u.decode_s64(0)
	var b := u.decode_s64(8)
	var c := u.decode_s64(16)
	var d := u.decode_s64(24)
	for i in iterations - 1:
		u = crypto.hmac_digest(HashingContext.HASH_SHA256, key, u)
		a ^= u.decode_s64(0)
		b ^= u.decode_s64(8)
		c ^= u.decode_s64(16)
		d ^= u.decode_s64(24)
	u.encode_s64(0, a)
	u.encode_s64(8, b)
	u.encode_s64(16, c)
	u.encode_s64(24, d)
	return u
