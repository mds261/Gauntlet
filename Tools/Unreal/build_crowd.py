"""Build lightweight copies for gameplay. Never write to the original imported assets."""
import sys
from pathlib import Path
import unreal as u

sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / 'Tools' / 'Unreal'))
from refresh_index import refresh_index
lib = u.EditorAssetLibrary
sub = u.get_editor_subsystem(u.SkeletalMeshEditorSubsystem)
for folder, name in [('Stalker', 'foe-runner'), ('Spitter', 'foe-spitter'), ('Cyclops', 'foe-brute')]:
    source = '/Game/GoblinDen/Art/' + folder + '/' + name
    dest = '/Game/GoblinDen/Crowd/' + name
    mesh = lib.load_asset(dest) if lib.does_asset_exist(dest) else lib.duplicate_asset(source, dest)
    assert mesh
    before = sub.get_num_verts(lib.load_asset(source), 0)
    u.log('CROWD ' + name + ' verts ' + str(before))
    if sub.get_lod_count(mesh) < 3:
        assert sub.regenerate_lod(mesh, 3)
    after = sub.get_num_verts(mesh, 2)
    u.log('CROWD ' + name + ' after ' + str(after))
    assert after < before and after > 500
    assert lib.save_loaded_asset(mesh, False)

from den_materials import Graph
g = Graph('M_FootprintShade', '/Game/GoblinDen/Crowd')
g.m.set_editor_property('blend_mode', u.BlendMode.BLEND_TRANSLUCENT)
g.m.set_editor_property('shading_model', u.MaterialShadingModel.MSM_UNLIT)
uv = g.op(u.MaterialExpressionSubtract, g.node(u.MaterialExpressionTextureCoordinate), const_b=0.5)
r2 = g.op(u.MaterialExpressionDotProduct, uv, uv)
falloff = g.node(u.MaterialExpressionClamp)
g.link(g.op(u.MaterialExpressionSubtract, None, g.op(u.MaterialExpressionMultiply, r2, const_b=4.0), const_a=1.0), falloff, '')
shade = g.op(u.MaterialExpressionMultiply, falloff, falloff)
g.out(g.op(u.MaterialExpressionMultiply, shade, const_b=0.7), 'OPACITY')
g.done()

static = u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
options = u.StaticMeshReductionOptions()
options.set_editor_property('auto_compute_lod_screen_size', False)
options.set_editor_property('reduction_settings', [
    u.StaticMeshReductionSettings(percent_triangles=1.0, screen_size=1.0),
    u.StaticMeshReductionSettings(percent_triangles=0.19, screen_size=0.45)])
for name in ('RVBlindSkull','RVBlindMantle','RVTideFrill','RVTideGlands','RVCairnBrow','RVCairnYoke'):
    source = '/Game/GoblinDen/Rootvein/' + name
    dest = '/Game/GoblinDen/Crowd/' + name
    mesh = lib.load_asset(dest) if lib.does_asset_exist(dest) else lib.duplicate_asset(source, dest)
    static.set_lods(mesh, options)
    before, after = (static.get_number_verts(mesh, i) for i in [0, 1])
    u.log('CROWD %s %d -> %d' % (name, before, after))
    assert 0 < after < before
    assert lib.save_loaded_asset(mesh, False)
refresh_index()
