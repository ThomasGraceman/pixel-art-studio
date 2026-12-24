@tool
extends RefCounted
## Pixel Art Studio project tools: running-scene preview capture.
## Registered by Godot MCP as godot_project_capture_*.

const Lib = preload("res://tools/mcp/scene_lib.gd")


## Launch the game once in QA mode so it writes <out_dir>/running_scene.png and qa_report.json.
## The game (scripts/scene_manager.gd) captures its own viewport at 1402x1122 and quits.
## @mcp_tool safety=mutating
func scene_preview(out_dir: String = "res://qa", dry_run: bool = false) -> Dictionary:
	var abs_out := ProjectSettings.globalize_path(out_dir).replace("\\", "/")
	var project_dir := ProjectSettings.globalize_path("res://").replace("\\", "/")
	var exe := OS.get_executable_path()
	var args := PackedStringArray(["--path", project_dir, "--", "--qa=" + abs_out, "--qa-quit=1"])
	var shot := abs_out + "/running_scene.png"
	if dry_run:
		return {"ok": true, "dry_run": true, "executable": exe, "args": args, "expected_screenshot": shot, "persisted": false}
	var pid := OS.create_process(exe, args)
	return {"ok": pid > 0, "pid": pid, "executable": exe, "expected_screenshot": shot, "report": abs_out + "/qa_report.json", "note": "The launched game captures the screenshot itself, then quits. Poll for expected_screenshot.", "persisted": false, "undoable": false}
