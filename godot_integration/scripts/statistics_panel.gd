extends PanelContainer
## Upper-right statistics panel: Piety / Faith / Influence with icon, progress bar and editable percentage.

@export_range(0, 100) var piety: int = 74:
	set(value):
		piety = clampi(value, 0, 100)
		_refresh()
@export_range(0, 100) var faith: int = 58:
	set(value):
		faith = clampi(value, 0, 100)
		_refresh()
@export_range(0, 100) var influence: int = 41:
	set(value):
		influence = clampi(value, 0, 100)
		_refresh()

const STAT_DATA := {
	"Piety": {"color": Color("#d1a248"), "dark": Color("#734e20")},
	"Faith": {"color": Color("#e4822f"), "dark": Color("#883f14")},
	"Influence": {"color": Color("#4b7998"), "dark": Color("#203b53")},
}


func _ready() -> void:
	_apply_style()
	_refresh()


func _bar_style(name: String, is_fill: bool) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.set_corner_radius_all(3)
	if is_fill:
		sb.bg_color = STAT_DATA[name]["color"]
		sb.border_color = STAT_DATA[name]["dark"]
		sb.border_width_bottom = 2
	else:
		sb.bg_color = Color(0.055, 0.05, 0.07, 1.0)
		sb.border_color = Color(0.36, 0.28, 0.16, 1.0)
		sb.border_width_left = 1
		sb.border_width_top = 1
		sb.border_width_right = 1
		sb.border_width_bottom = 1
	return sb


func _apply_style() -> void:
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.062, 0.056, 0.078, 0.90)
	sb.border_color = Color(0.50, 0.38, 0.19, 1.0)
	sb.border_width_left = 2
	sb.border_width_top = 2
	sb.border_width_right = 2
	sb.border_width_bottom = 4
	sb.set_corner_radius_all(4)
	sb.shadow_color = Color(0.0, 0.0, 0.0, 0.45)
	sb.shadow_size = 6
	sb.shadow_offset = Vector2(2, 3)
	add_theme_stylebox_override("panel", sb)
	var heading := get_node_or_null("Margin/Rows/Heading") as Label
	if heading != null:
		heading.add_theme_color_override("font_color", Color("#c9b27f"))
		heading.add_theme_font_size_override("font_size", 14)
	for stat_name in STAT_DATA.keys():
		var bar := get_node_or_null("Margin/Rows/Row%s/Bar%s" % [stat_name, stat_name]) as ProgressBar
		if bar != null:
			bar.add_theme_stylebox_override("background", _bar_style(stat_name, false))
			bar.add_theme_stylebox_override("fill", _bar_style(stat_name, true))
		var lbl := get_node_or_null("Margin/Rows/Row%s/Name%s" % [stat_name, stat_name]) as Label
		if lbl != null:
			lbl.add_theme_color_override("font_color", Color("#ece4cf"))
			lbl.add_theme_font_size_override("font_size", 17)
		var val := get_node_or_null("Margin/Rows/Row%s/Value%s" % [stat_name, stat_name]) as Label
		if val != null:
			val.add_theme_color_override("font_color", Color("#e8c067"))
			val.add_theme_font_size_override("font_size", 16)


func _refresh() -> void:
	if not is_node_ready():
		return
	var values := {"Piety": piety, "Faith": faith, "Influence": influence}
	for stat_name in values.keys():
		var v: int = int(values[stat_name])
		var bar := get_node_or_null("Margin/Rows/Row%s/Bar%s" % [stat_name, stat_name]) as ProgressBar
		if bar != null:
			bar.value = v
		var val := get_node_or_null("Margin/Rows/Row%s/Value%s" % [stat_name, stat_name]) as Label
		if val != null:
			val.text = "%d%%" % v


## Update one stat by name ("Piety", "Faith" or "Influence").
func set_stat(stat_name: String, value: int) -> void:
	match stat_name.to_lower():
		"piety":
			piety = value
		"faith":
			faith = value
		"influence":
			influence = value


func get_stats() -> Dictionary:
	return {"piety": piety, "faith": faith, "influence": influence}
