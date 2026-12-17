"""Import the Ashen Knight pass into Unreal (run with UnrealEditor-Cmd -run=pythonscript).

- Detail maps -> /Game/GoblinDen/Forge/Knight/Ashen
- M_AshenSurface: tint + grime/wear/ash layers + detail normal, for regalia slots (MI_Ashen*)
- M_AshenPBR: Darkplates BaseColor/Normal/ORM + the same grime and ash layers (MI_AshenKnight_*)
- Re-imports RegentCrest0, DiademKnight, RegentCollar0 (static) and AstraTrain0 (skinned) in place
- Assigns MI_AshenKnight_* to darkplates-knight. Originals stay untouched for rollback.
"""
import unreal as u
from pathlib import Path

ROOT = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
SRC = ROOT / 'ArtSource' / 'Characters' / 'AshenKnight'
DST = '/Game/GoblinDen/Forge/Knight/Ashen'
CAST = '/Game/GoblinDen/Cathedral'
KNIGHT = '/Game/GoblinDen/Forge/Knight/Darkplates/darkplates-knight'
lib, me = u.EditorAssetLibrary, u.MaterialEditingLibrary
tools = u.AssetToolsHelpers.get_asset_tools()
lib.make_directory(DST)

def task(path, dest, options=None):
    t = u.AssetImportTask()
    t.filename, t.destination_path = str(path), dest
    t.automated = t.replace_existing = t.save = True
    if options: t.options = options
    tools.import_asset_tasks([t])
    return lib.load_asset(dest + '/' + path.stem)

tex = {}
for name in ('T_Ashen_Metal_N', 'T_Ashen_Weave_N', 'T_Ashen_Masks'):
    t = task(SRC / 'textures' / (name + '.png'), DST)
    t.set_editor_property('srgb', False)
    t.set_editor_property('compression_settings', u.TextureCompressionSettings.TC_NORMALMAP if name.endswith('_N') else u.TextureCompressionSettings.TC_MASKS)
    lib.save_loaded_asset(t); tex[name] = t

class Graph:
    def __init__(s, name):
        path = DST + '/' + name
        s.m = lib.load_asset(path) if lib.does_asset_exist(path) else tools.create_asset(name, DST, u.Material, u.MaterialFactoryNew())
        me.delete_all_material_expressions(s.m)
        s.m.set_editor_property('used_with_skeletal_mesh', True)
        s.y = 0
    def node(s, cls, **props):
        s.y += 90
        e = me.create_material_expression(s.m, cls, -900 + (s.y // 1800) * 300, s.y % 1800)
        for k, v in props.items(): e.set_editor_property(k, v)
        return e
    def link(s, a, b, inp, out=''):
        me.connect_material_expressions(a, out, b, inp)
    def scalar(s, n, v): return s.node(u.MaterialExpressionScalarParameter, parameter_name=n, default_value=v)
    def vec(s, n, c): return s.node(u.MaterialExpressionVectorParameter, parameter_name=n, default_value=u.LinearColor(*c, 1))
    def tex(s, n, t, sampler, uv=None):
        e = s.node(u.MaterialExpressionTextureSampleParameter2D, parameter_name=n, texture=t, sampler_type=sampler)
        if uv: s.link(uv, e, 'UVs')
        return e
    def op(s, cls, a=None, b=None, ao='', bo='', **consts):
        e = s.node(cls, **consts)
        if a is not None: s.link(a, e, 'A', ao)
        if b is not None: s.link(b, e, 'B', bo)
        return e
    def lerp(s, a, b, alpha, ao='', bo='', al='', **consts):
        e = s.node(u.MaterialExpressionLinearInterpolate, **consts)
        if a is not None: s.link(a, e, 'A', ao)
        if b is not None: s.link(b, e, 'B', bo)
        s.link(alpha, e, 'Alpha', al)
        return e
    def out(s, e, prop, o=''):
        me.connect_material_property(e, o, getattr(u.MaterialProperty, 'MP_' + prop))
    def done(s):
        me.recompile_material(s.m); lib.save_loaded_asset(s.m); return s.m

def layers(g, uv_masks):
    """Shared weathering: masks R scratches, G grime clouds, B fine speckle; ash settles on up-facing surfaces."""
    masks = g.tex('Masks', tex['T_Ashen_Masks'], u.MaterialSamplerType.SAMPLERTYPE_MASKS, uv_masks)
    up = g.node(u.MaterialExpressionComponentMask, r=False, g=False, b=True, a=False)
    g.link(g.node(u.MaterialExpressionVertexNormalWS), up, '')
    face_up = g.node(u.MaterialExpressionClamp)
    g.link(g.op(u.MaterialExpressionMultiply, g.op(u.MaterialExpressionSubtract, up, const_b=.3), const_b=2.0), face_up, '')
    ash = g.op(u.MaterialExpressionMultiply, g.op(u.MaterialExpressionMultiply, face_up, masks, bo='B'), g.scalar('Ash', .35))
    grime = g.op(u.MaterialExpressionMultiply, masks, g.scalar('Grime', .6), ao='G')
    darken = g.lerp(None, g.scalar('GrimeDark', .45), grime, const_a=1.0)
    return masks, ash, grime, darken

def finish(g, base, rough, metal, ash):
    g.out(g.lerp(base, g.vec('AshColor', (.16, .15, .14)), ash), 'BASE_COLOR')
    g.out(g.lerp(rough, None, ash, const_b=.92), 'ROUGHNESS')
    one_minus = g.node(u.MaterialExpressionOneMinus); g.link(ash, one_minus, '')
    g.out(g.op(u.MaterialExpressionMultiply, metal, one_minus), 'METALLIC')

# ---- M_AshenSurface: authored regalia
g = Graph('M_AshenSurface')
uv = g.op(u.MaterialExpressionMultiply, g.node(u.MaterialExpressionTextureCoordinate), g.scalar('Tiling', 1.0))
masks, ash, grime, darken = layers(g, g.op(u.MaterialExpressionMultiply, uv, const_b=.37))
nrm = g.tex('DetailNormal', tex['T_Ashen_Metal_N'], u.MaterialSamplerType.SAMPLERTYPE_NORMAL, uv)
g.out(g.lerp(g.node(u.MaterialExpressionConstant3Vector, constant=u.LinearColor(0, 0, 1, 1)), nrm, g.scalar('NormalStrength', 1.0), bo='RGB'), 'NORMAL')
wear = g.op(u.MaterialExpressionMultiply, masks, g.scalar('Wear', .5), ao='R')
dirty = g.op(u.MaterialExpressionMultiply, g.vec('Tint', (.05, .05, .05)), darken)
base = g.lerp(dirty, g.vec('WearTint', (.3, .29, .27)), wear)
rough = g.op(u.MaterialExpressionAdd, g.scalar('Roughness', .45), g.op(u.MaterialExpressionMultiply, masks, g.scalar('RoughVar', .25), ao='G'))
rough = g.op(u.MaterialExpressionSubtract, rough, g.op(u.MaterialExpressionMultiply, wear, const_b=.2))
finish(g, base, rough, g.scalar('Metallic', 0.0), ash)
surface = g.done()

# ---- M_AshenPBR: Darkplates texture sets + the same weathering
g = Graph('M_AshenPBR')
coords = g.node(u.MaterialExpressionTextureCoordinate)
masks, ash, grime, darken = layers(g, g.op(u.MaterialExpressionMultiply, coords, g.scalar('DetailTiling', 5.0)))
def sampler_for(t):
    S, C = u.MaterialSamplerType, u.TextureCompressionSettings
    cs, srgb = t.get_editor_property('compression_settings'), t.get_editor_property('srgb')
    if cs == C.TC_NORMALMAP: return S.SAMPLERTYPE_NORMAL
    if cs == C.TC_MASKS: return S.SAMPLERTYPE_MASKS
    if cs == C.TC_GRAYSCALE: return S.SAMPLERTYPE_GRAYSCALE if srgb else S.SAMPLERTYPE_LINEAR_GRAYSCALE
    return S.SAMPLERTYPE_COLOR if srgb else S.SAMPLERTYPE_LINEAR_COLOR
DP = KNIGHT.rsplit('/', 1)[0] + '/T_Knight_Body_'
dflt = {k: lib.load_asset(DP + k) for k in ('basecolor', 'normal', 'orm')}
col = g.tex('BaseColor', dflt['basecolor'], sampler_for(dflt['basecolor']))
orm = g.tex('ORM', dflt['orm'], sampler_for(dflt['orm']))
g.out(g.tex('Normal', dflt['normal'], sampler_for(dflt['normal'])), 'NORMAL', 'RGB')
g.out(orm, 'AMBIENT_OCCLUSION', 'R')
base = g.op(u.MaterialExpressionMultiply, g.op(u.MaterialExpressionMultiply, col, g.vec('Tint', (1, 1, 1)), ao='RGB'), darken)
rough = g.op(u.MaterialExpressionAdd, g.op(u.MaterialExpressionMultiply, orm, g.scalar('RoughScale', 1.0), ao='G'), g.scalar('RoughAdd', 0.0))
rough = g.op(u.MaterialExpressionAdd, rough, g.op(u.MaterialExpressionMultiply, grime, const_b=.35))
finish(g, base, rough, g.op(u.MaterialExpressionMultiply, orm, g.scalar('MetalScale', 1.0), ao='B'), ash)
pbr = g.done()

def instance(name, parent, scalars={}, vectors={}, textures={}):
    path = DST + '/' + name
    mi = lib.load_asset(path) if lib.does_asset_exist(path) else tools.create_asset(name, DST, u.MaterialInstanceConstant, u.MaterialInstanceConstantFactoryNew())
    me.set_material_instance_parent(mi, parent)
    for k, v in scalars.items(): me.set_material_instance_scalar_parameter_value(mi, k, v)
    for k, v in vectors.items(): me.set_material_instance_vector_parameter_value(mi, k, u.LinearColor(*v, 1))
    for k, v in textures.items(): me.set_material_instance_texture_parameter_value(mi, k, v)
    me.update_material_instance(mi); lib.save_loaded_asset(mi)
    return mi

M, W = tex['T_Ashen_Metal_N'], tex['T_Ashen_Weave_N']
slot_mi = {
    'AshenSteel': instance('MI_AshenSteel', surface, {'Metallic': .9, 'Roughness': .38, 'RoughVar': .25, 'Wear': .6, 'Ash': .45, 'Grime': .5}, {'Tint': (.05, .052, .056), 'WearTint': (.32, .31, .29)}, {'DetailNormal': M}),
    'AshenBrass': instance('MI_AshenBrass', surface, {'Metallic': .9, 'Roughness': .42, 'Grime': .8, 'GrimeDark': .35, 'Wear': .5, 'Ash': .3}, {'Tint': (.36, .23, .10), 'WearTint': (.62, .47, .26)}, {'DetailNormal': M}),
    'AshenWool': instance('MI_AshenWool', surface, {'Roughness': .86, 'RoughVar': .1, 'Grime': .55, 'Wear': 0, 'Ash': .55, 'Tiling': 3, 'NormalStrength': .8}, {'Tint': (.12, .018, .015)}, {'DetailNormal': W}),
    'AshenSinged': instance('MI_AshenSinged', surface, {'Roughness': .93, 'Grime': .7, 'Wear': 0, 'Ash': .85, 'Tiling': 3}, {'Tint': (.024, .019, .017)}, {'DetailNormal': W}),
    'AshenLeather': instance('MI_AshenLeather', surface, {'Roughness': .6, 'RoughVar': .2, 'Grime': .5, 'Wear': .35, 'Tiling': 2, 'NormalStrength': .4}, {'Tint': (.075, .045, .028), 'WearTint': (.13, .085, .05)}, {'DetailNormal': M}),
    'AshenThread': instance('MI_AshenThread', surface, {'Metallic': .45, 'Roughness': .55, 'Grime': .6, 'Wear': .2, 'Tiling': 6}, {'Tint': (.30, .18, .07)}, {'DetailNormal': W}),
}

def static_options():
    o = u.FbxImportUI()
    o.import_mesh, o.import_as_skeletal, o.import_materials, o.import_textures = True, False, False, False
    o.automated_import_should_detect_type = False
    o.mesh_type_to_import = u.FBXImportType.FBXIT_STATIC_MESH
    d = o.static_mesh_import_data
    d.combine_meshes, d.auto_generate_collision, d.generate_lightmap_u_vs = True, False, False
    d.normal_import_method = u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    return o
for name in ('RegentCrest0', 'DiademKnight', 'RegentCollar0'):
    mesh = task(SRC / (name + '.fbx'), CAST, static_options())
    for i, slot in enumerate(mesh.static_materials):
        mesh.set_material(i, slot_mi[str(slot.material_slot_name)])
    lib.save_loaded_asset(mesh, False)
    u.log('ASHEN static %s tris=%d slots=%s' % (name, mesh.get_num_triangles(0), [str(s.material_slot_name) for s in mesh.static_materials]))

# Shared heavy pauldron overlay (Knight and Battlemage): retint only, no geometry change.
pauldron = lib.load_asset(CAST + '/PlatePauldron')
for i, slot in enumerate(pauldron.static_materials):
    key = {'Steel': 'AshenSteel', 'Aurum': 'AshenBrass'}.get(str(slot.material_slot_name))
    if key: pauldron.set_material(i, slot_mi[key])
lib.save_loaded_asset(pauldron, False)

old = lib.load_asset(CAST + '/AstraTrain0')
o = u.FbxImportUI()
o.import_mesh, o.import_as_skeletal, o.import_materials, o.import_textures, o.import_animations = True, True, False, False, False
o.automated_import_should_detect_type = False
o.mesh_type_to_import = u.FBXImportType.FBXIT_SKELETAL_MESH
o.create_physics_asset = False
if old: o.skeleton = old.skeleton
o.skeletal_mesh_import_data.normal_import_method = u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
cape = task(SRC / 'AstraTrain0.fbx', CAST, o)
slots = list(cape.get_editor_property('materials'))
for s in slots: s.set_editor_property('material_interface', slot_mi[str(s.material_slot_name).split('.')[0]])
cape.set_editor_property('materials', slots); lib.save_loaded_asset(cape, False)
u.log('ASHEN cape skeleton=%s bones=%d' % (cape.skeleton.get_name(), cape.skeleton.get_editor_property('bone_tree').__len__() if hasattr(cape.skeleton, 'bone_tree') else -1))

knight = lib.load_asset(KNIGHT)
slots = list(knight.get_editor_property('materials'))
for s in slots:
    src = s.material_interface; key = str(s.material_slot_name).replace('M_Knight_', '')
    folder = KNIGHT.rsplit('/', 1)[0]
    used = {tag: lib.load_asset('%s/T_Knight_%s_%s' % (folder, key, tag)) for tag in ('basecolor', 'normal', 'orm')
            if lib.does_asset_exist('%s/T_Knight_%s_%s' % (folder, key, tag))}
    if len(used) < 3:
        u.log('ASHEN knight slot %s kept (textures %s)' % (key, sorted(used))); continue
    pick = used.get
    sword = key == 'Longsword'
    mi = instance('MI_AshenKnight_' + key, pbr,
                  {'RoughScale': 1.0 if sword else 1.12, 'RoughAdd': .08 if sword else .06, 'Ash': .12 if sword else .4, 'Grime': .35 if sword else .55, 'GrimeDark': .55},
                  {'Tint': (.55, .55, .57) if sword else (.8, .78, .76)},
                  {'BaseColor': pick('basecolor'), 'Normal': pick('normal'), 'ORM': pick('orm')})
    u.log('ASHEN knight slot %s <- %s textures %s' % (key, mi.get_name(), sorted(used)))
    s.set_editor_property('material_interface', mi)
knight.set_editor_property('materials', slots); lib.save_loaded_asset(knight, False)
u.log('ASHEN COMPLETE')
