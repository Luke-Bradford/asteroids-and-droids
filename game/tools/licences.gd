extends SceneTree
## Writes the notices that must travel with a build. OUT=<file>
func _initialize() -> void:
	var f := FileAccess.open(OS.get_environment("OUT"), FileAccess.WRITE)
	f.store_string("MODELS AND TEXTURES\nPoly Haven, https://polyhaven.com, and ambientCG, https://ambientcg.com, released to the public domain (CC0).\n\nLETTERING PAINTED IN THE SHIP\nDrawn with Barlow Condensed, Saira Stencil One and Reenie Beanie (SIL Open Font License 1.1) and Permanent Marker (Apache License 2.0). The fonts themselves are not in this build.\n\nFONT\nB612 Mono, SIL Open Font License 1.1.\n\n" + FileAccess.get_file_as_string("res://assets/fonts/OFL.txt"))
	f.store_string("\n\nGODOT ENGINE\n\n" + Engine.get_license_text() + "\n\nPARTS USED BY GODOT ENGINE\n\n")
	for part: Dictionary in Engine.get_copyright_info():
		f.store_string(part.name + "\n")
		for p: Dictionary in part.parts: f.store_string("  " + "\n  ".join(p.copyright) + "\n  License: " + p.license + "\n")
	var all := Engine.get_license_info()
	for name: String in all: f.store_string("\n\n" + name + "\n\n" + all[name])
	quit()
