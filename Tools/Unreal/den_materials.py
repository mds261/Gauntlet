"""Shared Goblin Den material library and import helpers (Unreal Python, UE 5.5).

Masters in /Game/GoblinDen/Forge/Knight/Ashen:
  M_AshenSurface  tint + grime/wear/up-facing ash + tileable detail normal (authored fittings)
  M_AshenPBR      BaseColor/Normal/ORM sets + the same weathering, Desaturate and AOStrength
Each champion script imports this module, defines its MIs with instance() and re-imports its FBX files.
"""
import unreal as u
from pathlib import Path

ROOT = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
LIB = '/Game/GoblinDen/Forge/Knight/Ashen'
CAST = '/Game/GoblinDen/Cathedral'
lib, me = u.EditorAssetLibrary, u.MaterialEditingLibrary
tools = u.AssetToolsHelpers.get_asset_tools()
lib.make_directory(LIB)

def task(path, dest, options=None):
    t = u.AssetImportTask()
    t.filename, t.destination_path = str(path), dest
    t.automated = t.replace_existing = t.save = True
    if options: t.options = options
    tools.import_asset_tasks([t])
    return lib.load_asset(dest + '/' + Path(path).stem)

def import_detail_maps(folder=ROOT / 'ArtSource' / 'Characters' / 'AshenKnight' / 'textures'):
    out = {}
    for name in ('T_Ashen_Metal_N', 'T_Ashen_Weave_N', 'T_Ashen_Masks'):
        t = task(folder / (name + '.png'), LIB)
        t.set_editor_property('srgb', False)
        t.set_editor_property('compression_settings', u.TextureCompressionSettings.TC_NORMALMAP if name.endswith('_N') else u.TextureCompressionSettings.TC_MASKS)
        lib.save_loaded_asset(t); out[name] = t
    return out

def sampler_for(t):
    S, C = u.MaterialSamplerType, u.TextureCompressionSettings
    cs, srgb = t.get_editor_property('compression_settings'), t.get_editor_property('srgb')
    if cs == C.TC_NORMALMAP: return S.SAMPLERTYPE_NORMAL
    if cs == C.TC_MASKS: return S.SAMPLERTYPE_MASKS
    if cs == C.TC_GRAYSCALE: return S.SAMPLERTYPE_GRAYSCALE if srgb else S.SAMPLERTYPE_LINEAR_GRAYSCALE
    return S.SAMPLERTYPE_COLOR if srgb else S.SAMPLERTYPE_LINEAR_COLOR

class Graph:
    def __init__(s, name, folder=LIB):
        lib.make_directory(folder); path = folder + '/' + name
        s.m = lib.load_asset(path) if lib.does_asset_exist(path) else tools.create_asset(name, folder, u.Material, u.MaterialFactoryNew())
        me.delete_all_material_expressions(s.m)
        s.m.set_editor_property('used_with_skeletal_mesh', True)
        s.y = 0
    def node(s, cls, **props):
        s.y += 90
        e = me.create_material_expression(s.m, cls, -900 + (s.y // 1800) * 300, s.y % 1800)
        for k, v in props.items(): e.set_editor_property(k, v)
        return e
    def link(s, a, b, inp, out=''): me.connect_material_expressions(a, out, b, inp)
    def scalar(s, n, v): return s.node(u.MaterialExpressionScalarParameter, parameter_name=n, default_value=v)
    def vec(s, n, c): return s.node(u.MaterialExpressionVectorParameter, parameter_name=n, default_value=u.LinearColor(*c, 1))
    def tex(s, n, t, uv=None, sampler=None):
        e = s.node(u.MaterialExpressionTextureSampleParameter2D, parameter_name=n, texture=t, sampler_type=sampler or sampler_for(t))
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
    def out(s, e, prop, o=''): me.connect_material_property(e, o, getattr(u.MaterialProperty, 'MP_' + prop))
    def done(s):
        me.recompile_material(s.m); lib.save_loaded_asset(s.m); return s.m

def _layers(g, uv_masks, masks_tex):
    """Masks R scratches, G grime clouds, B speckle; ash settles on up-facing surfaces."""
    masks = g.tex('Masks', masks_tex, uv_masks)
    up = g.node(u.MaterialExpressionComponentMask, r=False, g=False, b=True, a=False)
    g.link(g.node(u.MaterialExpressionVertexNormalWS), up, '')
    face_up = g.node(u.MaterialExpressionClamp)
    g.link(g.op(u.MaterialExpressionMultiply, g.op(u.MaterialExpressionSubtract, up, const_b=.3), const_b=2.0), face_up, '')
    ash = g.op(u.MaterialExpressionMultiply, g.op(u.MaterialExpressionMultiply, face_up, masks, bo='B'), g.scalar('Ash', .35))
    grime = g.op(u.MaterialExpressionMultiply, masks, g.scalar('Grime', .6), ao='G')
    darken = g.lerp(None, g.scalar('GrimeDark', .45), grime, const_a=1.0)
    return masks, ash, grime, darken

def _finish(g, base, rough, metal, ash):
    g.out(g.lerp(base, g.vec('AshColor', (.16, .15, .14)), ash), 'BASE_COLOR')
    g.out(g.lerp(rough, None, ash, const_b=.92), 'ROUGHNESS')
    one_minus = g.node(u.MaterialExpressionOneMinus); g.link(ash, one_minus, '')
    g.out(g.op(u.MaterialExpressionMultiply, metal, one_minus), 'METALLIC')

def build_masters(tex):
    g = Graph('M_AshenSurface')
    uv = g.op(u.MaterialExpressionMultiply, g.node(u.MaterialExpressionTextureCoordinate), g.scalar('Tiling', 1.0))
    masks, ash, grime, darken = _layers(g, g.op(u.MaterialExpressionMultiply, uv, const_b=.37), tex['T_Ashen_Masks'])
    nrm = g.tex('DetailNormal', tex['T_Ashen_Metal_N'], uv)
    g.out(g.lerp(g.node(u.MaterialExpressionConstant3Vector, constant=u.LinearColor(0, 0, 1, 1)), nrm, g.scalar('NormalStrength', 1.0), bo='RGB'), 'NORMAL')
    wear = g.op(u.MaterialExpressionMultiply, masks, g.scalar('Wear', .5), ao='R')
    dirty = g.op(u.MaterialExpressionMultiply, g.vec('Tint', (.05, .05, .05)), darken)
    base = g.lerp(dirty, g.vec('WearTint', (.3, .29, .27)), wear)
    rough = g.op(u.MaterialExpressionAdd, g.scalar('Roughness', .45), g.op(u.MaterialExpressionMultiply, masks, g.scalar('RoughVar', .25), ao='G'))
    rough = g.op(u.MaterialExpressionSubtract, rough, g.op(u.MaterialExpressionMultiply, wear, const_b=.2))
    _finish(g, base, rough, g.scalar('Metallic', 0.0), ash)
    surface = g.done()

    g = Graph('M_AshenPBR')
    coords = g.node(u.MaterialExpressionTextureCoordinate)
    masks, ash, grime, darken = _layers(g, g.op(u.MaterialExpressionMultiply, coords, g.scalar('DetailTiling', 5.0)), tex['T_Ashen_Masks'])
    dp = '/Game/GoblinDen/Forge/Knight/Darkplates/T_Knight_Body_'
    col = g.tex('BaseColor', lib.load_asset(dp + 'basecolor'))
    orm = g.tex('ORM', lib.load_asset(dp + 'orm'))
    g.out(g.tex('Normal', lib.load_asset(dp + 'normal')), 'NORMAL', 'RGB')
    g.out(g.lerp(None, orm, g.scalar('AOStrength', 1.0), bo='R', const_a=1.0), 'AMBIENT_OCCLUSION')
    luma = g.op(u.MaterialExpressionDotProduct, col, g.node(u.MaterialExpressionConstant3Vector, constant=u.LinearColor(.3, .59, .11, 1)), ao='RGB')
    grey = g.lerp(col, luma, g.scalar('Desaturate', 0.0), ao='RGB')
    base = g.op(u.MaterialExpressionMultiply, g.op(u.MaterialExpressionMultiply, grey, g.vec('Tint', (1, 1, 1))), darken)
    rough = g.op(u.MaterialExpressionAdd, g.op(u.MaterialExpressionMultiply, orm, g.scalar('RoughScale', 1.0), ao='G'), g.scalar('RoughAdd', 0.0))
    rough = g.op(u.MaterialExpressionAdd, rough, g.op(u.MaterialExpressionMultiply, grime, const_b=.35))
    _finish(g, base, rough, g.op(u.MaterialExpressionMultiply, orm, g.scalar('MetalScale', 1.0), ao='B'), ash)
    return surface, g.done()

def instance(name, parent, scalars={}, vectors={}, textures={}, folder=LIB):
    path = folder + '/' + name
    lib.make_directory(folder)
    mi = lib.load_asset(path) if lib.does_asset_exist(path) else tools.create_asset(name, folder, u.MaterialInstanceConstant, u.MaterialInstanceConstantFactoryNew())
    me.set_material_instance_parent(mi, parent)
    for k, v in scalars.items(): me.set_material_instance_scalar_parameter_value(mi, k, v)
    for k, v in vectors.items(): me.set_material_instance_vector_parameter_value(mi, k, u.LinearColor(*v, 1))
    for k, v in textures.items(): me.set_material_instance_texture_parameter_value(mi, k, v)
    me.update_material_instance(mi); lib.save_loaded_asset(mi)
    return mi

def import_static(names, src, slot_mi, dest=CAST):
    o = u.FbxImportUI()
    o.import_mesh, o.import_as_skeletal, o.import_materials, o.import_textures = True, False, False, False
    o.automated_import_should_detect_type = False
    o.mesh_type_to_import = u.FBXImportType.FBXIT_STATIC_MESH
    d = o.static_mesh_import_data
    d.combine_meshes, d.auto_generate_collision, d.generate_lightmap_u_vs = True, False, False
    d.normal_import_method = u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    for name in names:
        mesh = task(Path(src) / (name + '.fbx'), dest, o)
        for i, slot in enumerate(mesh.static_materials):
            mesh.set_material(i, slot_mi[str(slot.material_slot_name)])
        lib.save_loaded_asset(mesh, False)

def import_skinned(name, src, slot_mi, dest=CAST):
    old = lib.load_asset(dest + '/' + name) if lib.does_asset_exist(dest + '/' + name) else None
    o = u.FbxImportUI()
    o.import_mesh, o.import_as_skeletal, o.import_materials, o.import_textures, o.import_animations = True, True, False, False, False
    o.automated_import_should_detect_type = False
    o.mesh_type_to_import = u.FBXImportType.FBXIT_SKELETAL_MESH
    o.create_physics_asset = False
    if old: o.skeleton = old.skeleton
    o.skeletal_mesh_import_data.normal_import_method = u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    mesh = task(Path(src) / (name + '.fbx'), dest, o)
    slots = list(mesh.get_editor_property('materials'))
    for s in slots: s.set_editor_property('material_interface', slot_mi[str(s.material_slot_name).split('.')[0]])
    mesh.set_editor_property('materials', slots); lib.save_loaded_asset(mesh, False)
    return mesh

def retint_static(path, mapping, slot_mi):
    mesh = lib.load_asset(path)
    for i, slot in enumerate(mesh.static_materials):
        key = mapping.get(str(slot.material_slot_name))
        if key: mesh.set_material(i, slot_mi[key])
    lib.save_loaded_asset(mesh, False)

def assign_skeletal(path, slot_to_mi):
    mesh = lib.load_asset(path)
    slots = list(mesh.get_editor_property('materials'))
    for s in slots:
        mi = slot_to_mi.get(str(s.material_slot_name))
        if mi: s.set_editor_property('material_interface', mi)
    mesh.set_editor_property('materials', slots); lib.save_loaded_asset(mesh, False)
