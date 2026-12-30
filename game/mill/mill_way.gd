class_name MillWay
extends Node
## A way in from another house: asks whatever this house's line comes in by (its router) to pass on what is sent to the ship's port, for as
## long as the ship stands open. Done only when somebody presses for it, since it lets the whole world knock; the ship's word is still wanted
## at the door. What it asked for it takes back when the ship is shut, and what it could not take back runs out by itself.
## A router takes seconds to answer, so all the asking is done on a thread.

signal turned

const NOT := 0
const ASKS := 1
const OPEN := 2
const SHUT := 3
## Seconds a router is asked to keep it, and how long before that is up it is asked again.
const LEASE := 7200
const AGAIN := 5400.0
const WAITS := 2500
const NAME := "Harrow"
const KIND := "UDP"
## What is said when nothing came of it.
const NOBODY := "No router answered. Many have this switched off. Then somebody has to let\nport %d (UDP) through to this machine by hand."
const REFUSED := "The router would not. Port %d (UDP) has to be let through to this machine by hand."
const TAKEN := "The router already sends port %d (UDP) to some other machine."
const SHARED := "Your router said yes, but the company your line comes from has it behind an address\nit shares between houses, and nobody can be sent there."

var state := NOT
## Where they are to call, or why they cannot.
var says := ""
var port := MillLink.PORT
## What talks to the router. A test puts something else here: no test may ever change anybody's router.
var asks: Object
var _work := Thread.new()
var _since := 0.0
var _held := false


func ask(which := MillLink.PORT) -> void:
	if state == ASKS or state == OPEN: return
	port = which; state = ASKS; says = ""; _begin(); turned.emit()


func _begin() -> void:
	if asks == null: asks = UPNP.new()
	_since = 0.0; _work.start(_try.bind(asks, port))


## On the thread: {open, says}.
static func _try(router: Object, port_: int) -> Dictionary:
	if router.get_device_count() == 0 and router.discover(WAITS, 2, "InternetGatewayDevice") != UPNP.UPNP_RESULT_SUCCESS or not router.get_gateway(): return {"held": false, "open": false, "says": NOBODY % port_}
	var got: int = router.add_port_mapping(port_, port_, NAME, KIND, LEASE)
	# Some know of no other lease than for good. That one is taken back by hand.
	if got == UPNP.UPNP_RESULT_ONLY_PERMANENT_LEASE_SUPPORTED or got == UPNP.UPNP_RESULT_INVALID_ARGS: got = router.add_port_mapping(port_, port_, NAME, KIND, 0)
	if got == UPNP.UPNP_RESULT_CONFLICT_WITH_OTHER_MAPPING: return {"held": false, "open": false, "says": TAKEN % port_}
	if got != UPNP.UPNP_RESULT_SUCCESS: return {"held": false, "open": false, "says": REFUSED % port_}
	var at: String = router.query_external_address(); if not outside(at): router.delete_port_mapping(port_, KIND); return {"held": false, "open": false, "says": SHARED}
	return {"held": true, "open": true, "says": at}


## Can this address be called from anywhere? Those kept for use inside houses, and inside the companies that serve them, cannot.
static func outside(at: String) -> bool:
	var p := at.split("."); if p.size() != 4 or not Array(p).all(func(s: String) -> bool: return s.is_valid_int() and s.to_int() >= 0 and s.to_int() < 256): return false
	var a := p[0].to_int(); var b := p[1].to_int()
	return not (a in [0, 10, 127] or a >= 224 or a == 192 and b == 168 or a == 172 and b >= 16 and b < 32 or a == 100 and b >= 64 and b < 128 or a == 169 and b == 254)


func _process(dt: float) -> void:
	if _work.is_started() and not _work.is_alive():
		var got: Dictionary = _work.wait_to_finish(); _held = _held or got.held; var now := OPEN if got.open else SHUT; if now != state or says != got.says: state = now; says = got.says; turned.emit()
	_since += dt; if state == OPEN and not _work.is_started() and _since > AGAIN: _begin()


func _exit_tree() -> void:
	if _work.is_started(): _held = _work.wait_to_finish().held or _held
	if _held: _held = false; asks.delete_port_mapping(port, KIND)
	state = NOT
