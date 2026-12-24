extends CanvasLayer
## Root of the in-game HUD (CanvasLayer layer 10). Owns wiring between the
## objective panel, statistics panel, portrait, bottom toolbar and the dialog.

signal action_selected(action: String)

const ACTION_INFO := {
	"management": ["Cathedral Management", "Assign stewards, repair the nave and raise new chapels from the tithe. Two masons await your orders."],
	"journal": ["Book of Rites", "Review the liturgy, blessings and the chronicle of the Ember Crown. Today's entry: 'The Sermon of the Ember Crown'."],
	"divinity": ["Path of Divinity", "Perform three miracles today to deepen the Covenant.\n\nCompleted: 2 of 3  -  Healing of the Bellringer, Calming of the Storm.\nRemaining: The Ember Crown demands a tithe of grain."],
	"followers": ["Followers", "24 souls gather in the nave this morning.\n\nDevout 11  -  Faithful 8  -  Wavering 5\nFive wavering souls stand near the west door; a blessing may steady them."],
	"settings": ["Settings", "Audio, display and accessibility options are managed from the main menu. The HUD scales with the viewport (1402 x 1122 logical resolution, keep aspect)."],
	"portrait": ["High Priest", "The shepherd of the Ember Crown, anointed to keep the flame. Role: main priest.\nRaise the piety of your followers through sermons and blessings."],
}
const BUTTON_COLORS := {"management": Color("#e8c067"), "journal": Color("#ece4cf"), "divinity": Color("#e8c067"), "followers": Color("#ece4cf"), "settings": Color("#ece4cf")}

@onready var objective_panel: PanelContainer = get_node_or_null("ObjectivePanel") as PanelContainer
@onready var statistics_panel: PanelContainer = get_node_or_null("StatisticsPanel") as PanelContainer
@onready var character_portrait: Control = get_node_or_null("CharacterPortrait") as Control
@onready var bottom_toolbar: PanelContainer = get_node_or_null("BottomToolbar") as PanelContainer
@onready var info_dialog: PanelContainer = get_node_or_null("InfoDialog") as PanelContainer


func _ready() -> void:
	_style_dialog()
	if info_dialog != null:
		info_dialog.visible = false
	if bottom_toolbar != null and bottom_toolbar.has_signal("action_pressed"):
		bottom_toolbar.connect("action_pressed", _on_action_pressed)
	if character_portrait != null and character_portrait.has_signal("portrait_clicked"):
		character_portrait.connect("portrait_clicked", _on_portrait_pressed)
	var close_btn := get_node_or_null("InfoDialog/DialogMargin/DialogVBox/DialogClose") as Button
	if close_btn != null and not close_btn.pressed.is_connected(close_dialog):
		close_btn.pressed.connect(close_dialog)


func _style_dialog() -> void:
	if info_dialog == null:
		return
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.062, 0.055, 0.078, 0.97)
	sb.border_color = Color(0.78, 0.62, 0.32, 1.0)
	sb.set_border_width_all(3)
	sb.set_corner_radius_all(8)
	sb.shadow_color = Color(0.0, 0.0, 0.0, 0.6)
	sb.shadow_size = 14
	sb.shadow_offset = Vector2(0, 6)
	info_dialog.add_theme_stylebox_override("panel", sb)
	var title := get_node_or_null("InfoDialog/DialogMargin/DialogVBox/DialogTitle") as Label
	if title != null:
		title.add_theme_color_override("font_color", Color("#e8c067"))
		title.add_theme_font_size_override("font_size", 25)
	var body := get_node_or_null("InfoDialog/DialogMargin/DialogVBox/DialogBody") as Label
	if body != null:
		body.add_theme_color_override("font_color", Color("#ece4cf"))
		body.add_theme_font_size_override("font_size", 17)
		body.add_theme_constant_override("line_spacing", 5)
	var close_btn := get_node_or_null("InfoDialog/DialogMargin/DialogVBox/DialogClose") as Button
	if close_btn != null:
		close_btn.add_theme_font_size_override("font_size", 17)
		close_btn.add_theme_color_override("font_color", Color("#f1dfbb"))


func _on_action_pressed(action: String) -> void:
	action_selected.emit(action)
	show_action(action)


func _on_portrait_pressed() -> void:
	show_action("portrait")


## Open the dialog with the text registered for a toolbar action.
func show_action(action: String) -> void:
	var info: Array = ACTION_INFO.get(action, ["", ""])
	show_dialog(str(info[0]), str(info[1]), BUTTON_COLORS.get(action, Color("#e8c067")))


func show_dialog(title: String, body: String, title_color: Color = Color("#e8c067")) -> void:
	if info_dialog == null:
		return
	var tl := get_node_or_null("InfoDialog/DialogMargin/DialogVBox/DialogTitle") as Label
	var bl := get_node_or_null("InfoDialog/DialogMargin/DialogVBox/DialogBody") as Label
	if tl != null:
		tl.text = title
		tl.add_theme_color_override("font_color", title_color)
	if bl != null:
		bl.text = body
	info_dialog.visible = true


func close_dialog() -> void:
	if info_dialog != null:
		info_dialog.visible = false


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		close_dialog()


# ---------------------------------------------------------------------------
# public API used by scene_manager / gameplay code
# ---------------------------------------------------------------------------
func set_stat(stat_name: String, value: int) -> void:
	if statistics_panel != null and statistics_panel.has_method("set_stat"):
		statistics_panel.set_stat(stat_name, value)


func set_objective(title: String, description: String) -> void:
	if objective_panel != null and objective_panel.has_method("set_objective"):
		objective_panel.set_objective(title, description)


func set_portrait(texture: Texture2D, character_name: String, character_id: String = "") -> void:
	if character_portrait != null and character_portrait.has_method("set_character"):
		character_portrait.set_character(texture, character_name, character_id)


func show_character(controller: Node) -> void:
	if controller == null or not controller.has_method("get_metadata"):
		return
	var md: Dictionary = controller.get_metadata()
	var tex: Texture2D = controller.get("texture")
	set_portrait(tex, str(md.get("display_name", "")), str(md.get("character_id", "")))
	var title: String = str(md.get("display_name", ""))
	var body: String = str(md.get("description", "")) + "\nRole: " + str(md.get("role", ""))
	show_dialog(title, body)


## QA helper: dump the live state of every HUD piece.
func get_ui_report() -> Dictionary:
	var out := {}
	if objective_panel != null:
		out["objective"] = objective_panel.get_objective()
		out["objective_rect"] = [objective_panel.global_position.x, objective_panel.global_position.y, objective_panel.size.x, objective_panel.size.y]
	if statistics_panel != null:
		out["stats"] = statistics_panel.get_stats()
		out["stats_rect"] = [statistics_panel.global_position.x, statistics_panel.global_position.y, statistics_panel.size.x, statistics_panel.size.y]
	if character_portrait != null:
		out["portrait"] = character_portrait.get_portrait_info()
		out["portrait_rect"] = [character_portrait.global_position.x, character_portrait.global_position.y, character_portrait.size.x, character_portrait.size.y]
	if bottom_toolbar != null:
		out["toolbar"] = bottom_toolbar.get_buttons_info()
		out["toolbar_rect"] = [bottom_toolbar.global_position.x, bottom_toolbar.global_position.y, bottom_toolbar.size.x, bottom_toolbar.size.y]
	out["dialog_visible"] = info_dialog.visible if info_dialog != null else false
	return out
