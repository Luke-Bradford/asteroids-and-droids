class_name MillLink
extends Node
## The line between two machines playing one ship: ENet, one host and one guest. It carries whole messages and knows nothing of
## what is in them. It hangs from the root and not from the scene, so that it outlives the hall being built again.
## Whoever comes in has to know the ship's word, and until then is told nothing at all.

signal joined
signal lost(why: String)
signal said(message: Dictionary)

const PORT := 24642
## Both must speak the same way: raised whenever a message changes.
const SPEAKS := 3
const LETTERS := "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
## The most a message may be, sent and unpacked: a guest has little to say, a host may send the whole ship.
const FROM_GUEST := 64 * 1024
const FROM_HOST := 8 * 1024 * 1024
const PACKS := 1200
## Seconds somebody may stand at the door without giving the word, and how many wrong ones are heard before it is shut.
const WAITS := 6.0
const WRONG := 30

static var now: MillLink
## Which of this machine's addresses it answers on: every one, unless a test keeps it to itself.
static var answers_on := "*"
static var answers_at := PORT
var host := false
var word := ""
var guest_word := ""
## Guest only: the ship as it was handed over.
var whole := {}
## Is there somebody at the other end, let in?
var up := false
var sent := 0
## Seconds since the other end was heard, and since it was last told anything that may be lost. One that stands still for a while (it builds something)
## reads nothing, and what goes on being said to it fills its letter box: then what must not be lost is lost too, and said again later and later.
## So whoever has not answered for QUIET is told such things only every ECHO, until it answers.
const QUIET := 0.5
const ECHO := 1.0
var _unheard := 0.0
var _untold := 0.0
## After such a silence the line believes that every answer takes as long as that one did, and would wait as long again before it says a lost thing
## twice. It learns better from each sure thing that is answered: it is given small ones, one every ASKS, until it would wait no more than PATIENT.
const PATIENT := 400.0 ## milliseconds
const ASKS := 0.05
var _asked := 0.0
var heard := 0
var _peer := ENetMultiplayerPeer.new()
var _other := 0
var _door := {}
var _wrong := 0
var _begun := 0.0
## The way in from another house, once it has been asked for.
var way: MillWay


static func open_to(tree: SceneTree) -> MillLink: shut(); now = MillLink.new(); now.name = "Link"; tree.root.add_child(now); return now
static func shut() -> void:
	if now != null and is_instance_valid(now): now._peer.close(); now.queue_free()
	now = null


## Let one other in. Why not, or "".
func serve(port := answers_at) -> String:
	host = true; _peer.set_bind_ip(answers_on); if _peer.create_server(port, 4) != OK: return "The line is in use by something else on this machine."
	var r := RandomNumberGenerator.new(); r.randomize(); for k in 6: word += LETTERS[r.randi_range(0, LETTERS.length() - 1)]
	_peer.peer_connected.connect(func(id: int) -> void: _door[id] = WAITS; _patience(id)); _peer.peer_disconnected.connect(_gone); return ""


## Let them in from another house too.
func widely() -> MillWay:
	if way == null: way = MillWay.new(); add_child(way)
	return way


func call_up(address: String, what: String, port := PORT) -> String:
	host = false; guest_word = what.strip_edges().to_upper(); address = address.strip_edges(); if address == "" or address.length() > 200: return "It needs an address."
	# "10.0.0.4:5000": somebody whose way in is another number than usual.
	if address.count(":") == 1 and address.get_slice(":", 1).is_valid_int(): port = clampi(address.get_slice(":", 1).to_int(), 1, 65535); address = address.get_slice(":", 0)
	if _peer.create_client(address, port) != OK: return "That is not an address."
	_begun = 0.0; _peer.peer_connected.connect(func(id: int) -> void: _other = id; _patience(id); send({"k": "hello", "speaks": SPEAKS, "word": guest_word})); _peer.peer_disconnected.connect(_gone); return ""


## Silence that is put up with, in milliseconds, before the line is taken for dead. A machine that builds the hall says nothing while it does,
## which on an old one is most of a minute: until it has said that it is there, it is waited for.
const BUILDS := Vector2i(90000, 150000)
const TALKS := Vector2i(15000, 40000)
func _patience(id: int, how := BUILDS) -> void: var p := _peer.get_peer(id); if p != null: p.set_timeout(32, how.x, how.y)
## Both halls stand.
func settled() -> void: if _other != 0: _patience(_other, TALKS)


func _gone(id: int) -> void:
	_door.erase(id); if id != _other: return
	_other = 0; var was := up; up = false; _peer.refuse_new_connections = false; lost.emit("The other droid has gone quiet." if host else ("The line went dead." if was else "The ship did not know that word."))


func _process(dt: float) -> void:
	if _peer.get_connection_status() == MultiplayerPeer.CONNECTION_DISCONNECTED: return
	_peer.poll(); _unheard += dt; _untold += dt
	while _peer.get_connection_status() != MultiplayerPeer.CONNECTION_DISCONNECTED and _peer.get_available_packet_count() > 0:
		var from := _peer.get_packet_peer(); var bytes := _peer.get_packet(); heard += bytes.size(); var m := unpack(bytes, FROM_GUEST if host else FROM_HOST)
		if host and from != _other: _knocked(from, m)
		elif not m.is_empty(): up = true; _unheard = 0.0; said.emit(m)
		if now != self: return
	_asked += dt; if up and _other != 0 and _asked > ASKS and _unheard < QUIET and _wait() > PATIENT: _asked = 0.0; send({"k": "well"})
	for id: int in _door.keys(): _door[id] -= dt; if _door[id] <= 0.0: _door.erase(id); _peer.disconnect_peer(id)
	if not host and not up and _begun >= 0.0: _begun += dt; if _begun > 12.0: _begun = -1.0; lost.emit("Nobody answers there.")


## How long the line would wait for an answer before it said a thing again, in milliseconds.
func _wait() -> float:
	var p := _peer.get_peer(_other); return 0.0 if p == null else p.get_statistic(ENetPacketPeer.PEER_ROUND_TRIP_TIME) + 4.0 * p.get_statistic(ENetPacketPeer.PEER_ROUND_TRIP_TIME_VARIANCE)


func _knocked(from: int, m: Dictionary) -> void:
	if not _door.has(from) or _other != 0: return
	_door.erase(from)
	if m.get("k") is String and m.k == "hello" and m.get("speaks") is int and m.speaks == SPEAKS and m.get("word") is String and m.word == word and _wrong < WRONG: _other = from; up = true; _peer.refuse_new_connections = true; joined.emit(); return
	_wrong += 1; _peer.disconnect_peer(from)


func send(m: Dictionary, sure := true) -> void:
	if _other == 0 or _peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED: return
	if not sure:
		if _unheard > QUIET and _untold < ECHO: return
		_untold = 0.0
	var bytes := pack(m); sent += bytes.size(); _peer.set_target_peer(_other); _peer.transfer_channel = 1 if sure else 2; _peer.transfer_mode = MultiplayerPeer.TRANSFER_MODE_RELIABLE if sure else MultiplayerPeer.TRANSFER_MODE_UNRELIABLE_ORDERED; _peer.put_packet(bytes)


## A message as bytes: one to say whether it was squeezed, and then the message.
static func pack(m: Dictionary) -> PackedByteArray:
	var raw := var_to_bytes(m); var out := PackedByteArray([0])
	if raw.size() > PACKS: out[0] = 1; raw = raw.compress(FileAccess.COMPRESSION_DEFLATE)
	out.append_array(raw); return out


## What was sent, or nothing at all if it is too big or makes no sense. Objects are never read out of it.
static func unpack(bytes: PackedByteArray, most: int) -> Dictionary:
	if bytes.size() < 5 or bytes.size() > most or bytes[0] > 1: return {}
	var raw := bytes.slice(1); if bytes[0] == 1: raw = raw.decompress_dynamic(most, FileAccess.COMPRESSION_DEFLATE)
	if raw.size() < 4 or raw.decode_u32(0) & 0xFFFF != TYPE_DICTIONARY: return {}
	var m: Variant = bytes_to_var(raw); return m if m is Dictionary and m.get("k") is String else {}


## Networks that are only inside this machine, by what they are called.
const INSIDE: Array[String] = ["vethernet", "wsl", "docker", "virtualbox", "vmware", "loopback"]
## Where this machine can be reached from others beside it, the likeliest first.
static func addresses() -> Array[String]:
	var out: Array[String] = []
	for i in IP.get_local_interfaces():
		if INSIDE.any(func(w: String) -> bool: return w in ("%s %s" % [i.friendly, i.name]).to_lower()): continue
		for a: String in i.addresses: if a.count(".") == 3 and not a.begins_with("127.") and not a.begins_with("169.254."): out.append(a)
	out.sort_custom(func(a: String, b: String) -> bool: return a.begins_with("192.168.") and not b.begins_with("192.168.")); return out
