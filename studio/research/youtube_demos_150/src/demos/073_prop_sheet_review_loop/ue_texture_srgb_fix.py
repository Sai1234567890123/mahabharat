"""Unreal 5.9 editor Python: fix texture compression / sRGB by file-name suffix after a Blender import.
Run: Tools > Execute Python Script. Edit ROOT first. Saves only the textures it changed."""
import unreal

ROOT = "/Game/Hermitage"
NORMAL = ("_n", "_nor", "_normal", "_nrm", "_nor_gl", "_nor_dx")
MASKS = ("_r", "_rough", "_roughness", "_ao", "_arm", "_orm", "_disp", "_height", "_mask", "_metal", "_spec")
lib = unreal.EditorAssetLibrary
changed = []
for path in lib.list_assets(ROOT, recursive=True):
    tex = lib.load_asset(path)
    if not isinstance(tex, unreal.Texture2D):
        continue
    n = tex.get_name().lower()
    if n.endswith(NORMAL):
        want = (unreal.TextureCompressionSettings.TC_NORMALMAP, False)
    elif n.endswith(MASKS):
        want = (unreal.TextureCompressionSettings.TC_MASKS, False)
    else:  # base colour / albedo / diffuse: colour data
        want = (unreal.TextureCompressionSettings.TC_DEFAULT, True)
    have = (tex.get_editor_property("compression_settings"), tex.get_editor_property("srgb"))
    if have != want:
        tex.set_editor_property("compression_settings", want[0])
        tex.set_editor_property("srgb", want[1])
        lib.save_loaded_asset(tex)
        changed.append(f"{path}: {have} -> {want}")
unreal.log(f"srgb fix: {len(changed)} textures changed")
for c in changed:
    unreal.log("  " + c)
