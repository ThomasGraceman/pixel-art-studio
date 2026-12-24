@tool
extends RefCounted
## Pixel Art Studio project tools: editor-side scene assembly.
## Registered by Godot MCP as godot_project_build_scene_*.

const Lib = preload("res://tools/mcp/scene_lib.gd")


## Assemble Godot scenes inside the live editor from a layout manifest (data/scene/layout.json).
## scene_ids: comma separated ids from the manifest "scenes" map, or a res:// .tscn path; empty = all.
## @mcp_tool safety=mutating
func from_manifest(manifest_path: String = "res://data/scene/layout.json", scene_ids: String = "", dry_run: bool = false) -> Dictionary:
	var layout = Lib.read_json(manifest_path)
	if layout == null or not (layout is Dictionary):
		return {"ok": false, "error": "layout manifest not readable: " + manifest_path, "persisted": false, "undoable": false}
	var scenes: Dictionary = layout.get("scenes", {})
	var wanted: Array = []
	if scene_ids.strip_edges() == "":
		for k in scenes.keys():
			wanted.append(k)
	else:
		for part in scene_ids.split(","):
			var key := part.strip_edges()
			if key == "":
				continue
			for k in scenes.keys():
				if k == key or str(scenes[k].get("path", "")) == key:
					if not wanted.has(k):
						wanted.append(k)
	var results: Array = []
	var errors: Array = []
	var all_saved := true
	var main_path := ""
	for key in scenes.keys():
		if str(scenes[key].get("path", "")).ends_with("scenes/main/cathedral.tscn"):
			main_path = str(scenes[key]["path"])
	for key in wanted:
		var def: Dictionary = scenes[key]
		var errs: Array = []
		if dry_run:
			var ps := Lib.build_scene(def, errs)
			var nodes := 0
			if ps != null:
				var inst = ps.instantiate()
				nodes = Lib.count_nodes(inst)
				inst.free()
			results.append({"id": key, "path": str(def.get("path", "")), "nodes": nodes, "would_save": ps != null})
		else:
			var r := Lib.save_scene(def, errs)
			results.append({"id": key, "path": r["path"], "saved": r["saved"], "error": r.get("error", 0)})
			all_saved = all_saved and bool(r["saved"])
		for e in errs:
			errors.append("%s: %s" % [key, e])
	var report := {"ok": all_saved and errors.is_empty(), "dry_run": dry_run, "manifest": manifest_path, "scene_ids": wanted, "scenes": results, "errors": errors, "persisted": (not dry_run) and all_saved, "undoable": false, "reversible_by": "re-run godot_project_build_scene_from_manifest (deterministic rebuild from layout.json)"}
	if not dry_run:
		var fs := EditorInterface.get_resource_filesystem()
		for r in results:
			if fs != null and bool(r.get("saved", false)):
				fs.update_file(str(r["path"]))
		if main_path != "" and ResourceLoader.exists(main_path):
			EditorInterface.open_scene_from_path(main_path)
			EditorInterface.reload_scene_from_path(main_path)
			report["active_scene"] = main_path
		report["rescan_pending"] = true
	else:
		report["rescan_pending"] = false
	return report
