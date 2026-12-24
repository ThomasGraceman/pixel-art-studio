@tool
extends RefCounted
## Pixel Art Studio project tools: asset import verification.
## Registered by Godot MCP as godot_project_import_*.

const Lib = preload("res://tools/mcp/scene_lib.gd")


## Verify and import one PNG/texture asset into the live editor filesystem.
## @mcp_tool safety=mutating
func sprite(path: String, dry_run: bool = false) -> Dictionary:
	var exists := FileAccess.file_exists(path)
	var result := {"path": path, "exists": exists}
	if dry_run:
		result["dry_run"] = true
		result["imported"] = false
		return result
	if not exists:
		result["imported"] = false
		result["error"] = "file not found"
		return result
	var fs := EditorInterface.get_resource_filesystem()
	if fs != null:
		fs.update_file(path)
	var res = ResourceLoader.load(path, "", ResourceLoader.CACHE_MODE_REUSE)
	result["imported"] = res != null
	result["class"] = res.get_class() if res != null else ""
	if res != null and res is Texture2D:
		result["size"] = [int(res.get_width()), int(res.get_height())]
	result["rescan_pending"] = not result["imported"]
	return result


## Verify that every texture referenced by the production manifest exists and loads in Godot.
## @mcp_tool safety=read_only
func asset_collection(manifest_path: String = "res://data/assets_manifest.json") -> Dictionary:
	var data = Lib.read_json(manifest_path)
	if data == null:
		return {"ok": false, "error": "manifest not readable: " + manifest_path}
	var assets: Array = data.get("assets", [])
	var loaded := 0
	var missing: Array = []
	var failed: Array = []
	var seen: Dictionary = {}
	for a in assets:
		var tex := str(a.get("texture", ""))
		if tex == "" or tex.begins_with("res://data/"):
			continue
		if seen.has(tex):
			continue
		seen[tex] = true
		if not FileAccess.file_exists(tex):
			missing.append(tex)
			continue
		var res = ResourceLoader.load(tex)
		if res != null and res is Texture2D:
			loaded += 1
		else:
			failed.append(tex)
	return {"ok": missing.is_empty() and failed.is_empty(), "manifest": manifest_path, "checked": seen.size(), "loaded": loaded, "missing": missing, "failed": failed, "rescan_pending": not failed.is_empty()}
