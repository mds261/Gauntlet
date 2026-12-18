"""Enable instanced dungeon geometry on the existing ice material."""
import unreal as u
lib = u.EditorAssetLibrary
ice = lib.load_asset('/Game/GoblinDen/Cathedral/Cast_Ice')
flag = 'used_with_instanced_static_meshes'
if not ice.get_editor_property(flag):
    ice.set_editor_property(flag, True)
    u.MaterialEditingLibrary.recompile_material(ice)
    assert lib.save_loaded_asset(ice, False)
assert ice.get_editor_property(flag)
u.log('Ice instancing enabled')
