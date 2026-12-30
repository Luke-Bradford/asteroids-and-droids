class_name Pages
extends RefCounted
## Pictures for skins, as large as this machine has room for. On low graphics the largest size of each is never read at all: the file already
## holds it at half the size, and at half of that, and so on. A quarter of the memory, and what is lost is lost on that machine's screen anyway.

## Read the largest size or not. Set before anything is built; what is there already stays as it was read.
static var small := false
## What is no wider than this is read whole.
const KEEPS := 1024
const MAGIC := "GST2"
const FIRST := 36 ## bytes before the picture itself says what it is
const TOLD := 16
static var _had := {}


static func read(path: String) -> Texture2D:
	if not small: return load(path)
	var kept: WeakRef = _had.get(path); var was: Texture2D = kept.get_ref() if kept else null
	if was: return was
	var t := _half(path); if t == null: return load(path)
	_had[path] = weakref(t); return t


## The file the engine made of it on import, without its first size; or nothing, if it is small already or is not laid out as it should be.
static func _half(path: String) -> Texture2D:
	var c := ConfigFile.new(); if c.load(path + ".import") != OK: return null
	var at := ""
	for key in ["path.bptc", "path.s3tc", "path"]: if at == "" and c.has_section_key("remap", key): at = c.get_value("remap", key)
	var f := FileAccess.open(at, FileAccess.READ) if at != "" else null
	if f == null or f.get_buffer(4).get_string_from_ascii() != MAGIC: return null
	f.seek(FIRST); var kind := f.get_32(); var w := f.get_16(); var h := f.get_16(); var sizes := f.get_32(); var format := f.get_32() as Image.Format
	if kind != 0 or sizes < 2 or maxi(w, h) <= KEEPS or w % 2 or h % 2: return null
	var all := f.get_length() - FIRST - TOLD; var rest := _bytes(w / 2, h / 2, format); if _bytes(w, h, format) != all: return null
	f.seek(f.get_length() - rest); var i := Image.create_from_data(w / 2, h / 2, true, format, f.get_buffer(rest)); return ImageTexture.create_from_image(i) if i else null


## With every smaller size after it.
static func _bytes(w: int, h: int, format: Image.Format) -> int:
	var each := 16 if format in [Image.FORMAT_BPTC_RGBA, Image.FORMAT_BPTC_RGBF, Image.FORMAT_BPTC_RGBFU, Image.FORMAT_DXT5, Image.FORMAT_RGTC_RG, Image.FORMAT_DXT5_RA_AS_RG] else 8 if format in [Image.FORMAT_DXT1, Image.FORMAT_RGTC_R] else 0
	var sum := 0
	while each > 0:
		sum += maxi(1, (w + 3) / 4) * maxi(1, (h + 3) / 4) * each; if w == 1 and h == 1: break
		w = maxi(1, w / 2); h = maxi(1, h / 2)
	return sum
