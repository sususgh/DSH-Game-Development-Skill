@tool
extends EditorScript
## Run from Godot: FileSystem > Scripts > Run, after configuring the manifest path.
## Copies manifest assets into res://Assets/Imported/DSH without overwriting files.

const DEFAULT_MANIFEST := "res://pipelines/manifests/survival_asset_manifest.json"
const DESTINATION := "res://Assets/Imported/DSH"

func _run() -> void:
    var manifest_path := OS.get_environment("DSH_GAME_ASSET_MANIFEST")
    if manifest_path.is_empty():
        manifest_path = ProjectSettings.globalize_path(DEFAULT_MANIFEST)
    var file := FileAccess.open(manifest_path, FileAccess.READ)
    if file == null:
        push_error("DSH asset manifest not found: " + manifest_path)
        return
    var parsed = JSON.parse_string(file.get_as_text())
    if typeof(parsed) != TYPE_DICTIONARY or typeof(parsed.get("assets")) != TYPE_ARRAY:
        push_error("Invalid DSH asset manifest: expected assets array")
        return

    var manifest_dir := manifest_path.get_base_dir()
    var absolute_destination := ProjectSettings.globalize_path(DESTINATION)
    DirAccess.make_dir_recursive_absolute(absolute_destination)
    for entry in parsed["assets"]:
        if typeof(entry) != TYPE_DICTIONARY or not entry.has("path"):
            push_error("Invalid asset entry")
            return
        var source := manifest_dir.path_join(str(entry["path"])).simplify_path()
        var destination := absolute_destination.path_join(source.get_file())
        if not FileAccess.file_exists(source):
            push_error("Asset file missing: " + source)
            return
        if FileAccess.file_exists(destination):
            push_error("Refusing to overwrite existing asset: " + destination)
            return
        var err := DirAccess.copy_absolute(source, destination)
        if err != OK:
            push_error("Copy failed: " + source + " error=" + str(err))
            return
    get_editor_interface().get_resource_filesystem().scan()
    print("DSH asset import staged. Review resources under ", DESTINATION)
