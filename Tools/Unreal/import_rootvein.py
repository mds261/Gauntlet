"""UE 5.5 commandlet. Stage scanned materials first, then import the fitted Blender kit."""
import sys, os
from pathlib import Path
import unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools/Unreal'))
import den_materials as dm
from den_materials import me, lib, tools, task, instance, Graph, import_static
D='/Game/GoblinDen/Rootvein'
dm.LIB=D
src=root/'ArtSource/Rootvein'
lib.make_directory(D)
def load(n):return lib.load_asset(D+'/'+n)
def master(name,world=False):
    g=Graph(name)
    g.m.set_editor_property('used_with_instanced_static_meshes',True)
    uv=g.node(u.MaterialExpressionTextureCoordinate)
    def mul(a,b,ao='',bo=''):return g.op(u.MaterialExpressionMultiply,a,b,ao,bo)
    if world:
        pos=g.node(u.MaterialExpressionWorldPosition)
        uv=g.node(u.MaterialExpressionComponentMask,r=True,g=True,b=False,a=False)
        g.link(pos,uv,'')
    uv=mul(uv,g.scalar('Repeat',1.0))
    def tex(n):return g.tex(n,load('pine_bark_'+n),uv)
    base=tex('Diffuse')
    norm=tex('nor_dx')
    rough=tex('rough')
    # A low frequency lichen wash breaks the repeating grout pattern across tile boundaries.
    tint=g.vec('Pigment',(1,1,1))
    if world:
        broad=g.tex('Lichen',load('mossy_rock_Diffuse'),mul(uv,g.scalar('Macro',.43)))
        tint=mul(tint,g.op(u.MaterialExpressionAdd,mul(broad,g.vec('Stain',(.9,1.55,1.36)),'RGB'),const_b=.51))
    for prop,expr in [('BASE_COLOR',mul(base,tint,'RGB')),('ROUGHNESS',g.op(u.MaterialExpressionAdd,mul(rough,g.scalar('RoughScale',.55),'R'),g.scalar('RoughBase',.15))),('NORMAL',norm),('EMISSIVE_COLOR',mul(base,g.vec('Emissive',(0,0,0)),'RGB'))]:
        assert me.connect_material_property(expr,'',getattr(u.MaterialProperty,'MP_'+prop)),prop
    me.layout_material_expressions(g.m)
    me.recompile_material(g.m)
    lib.save_loaded_asset(g.m,False)
    return g.m
# tint multiplies the linear albedo of the scan
palette={
'Peat':('pine_bark',(.41,.36,.32),.68,.28,.47),
'Rind':('pine_bark',(1.06,.67,.37),.58,.26,.53),
'Husk':('pine_bark',(.23,.42,.49),.55,.16,.32),
'Marrow':('pine_bark',(2.6,2.65,2.15),.42,.26,.41),
'Brine':('mossy_rock',(.16,.62,.76),.43,.18,.29),
'Gill':('pine_bark',(1.35,.26,.10),.45,.24,.40),
'Stone':('mossy_rock',(.74,1.02,.88),.72,.26,.56),
'Moss':('mossy_rock',(.39,.85,.24),.76,.38,.55),
'Heart':('pine_bark',(1.34,.14,.06),.67,.12,.25,(1.2,.075,.01)),
'Amber':('pine_bark',(2.7,1.37,.28),.35,.19,.24,(5.8,1.3,.13)),
'Spore':('mossy_rock',(.33,1.45,1.27),.5,.21,.34,(.48,3.7,3.4)),
'Obsidian':('mossy_rock',(.17,.135,.16),2.7,.26,.49),
'Chitin':('pine_bark',(.68,.23,.15),2.4,.12,.40),
'Grotto':('cobblestone_floor_001',(.34,.355,.38),1/423,.26,.64)}
if os.environ.get('DEN_MESH_ONLY')!='1':
    for name in ('pine_bark','mossy_rock','cobblestone_floor_001'):
        for k in ('Diffuse','nor_dx','rough'):
            f=src/(name+'_'+k+'.jpg')
            t=load(f.stem) if lib.does_asset_exist(D+'/'+f.stem) else task(f,D)
            assert t, f
            if name=='cobblestone_floor_001':
                # World-space UVs lack mesh texture density metadata. Keep the three floor maps resident.
                t.set_editor_property('never_stream',True)
                lib.save_loaded_asset(t,False)
            if k!='Diffuse':
                t.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP if k=='nor_dx' else u.TextureCompressionSettings.TC_MASKS)
                t.set_editor_property('srgb',False)
                lib.save_loaded_asset(t,False)
    common=master('M_Rootvein')
    stone=master('M_Grotto',True)
    for k,(scan,tint,uv,r,s,*emit) in palette.items():
        instance('MI_'+k,stone if k=='Grotto' else common,{'Repeat':uv,'RoughBase':r,'RoughScale':s},
            {'Pigment':tint,'Emissive':emit[0] if emit else (0,0,0)},
            {n:load(scan+'_'+n) for n in ('Diffuse','nor_dx','rough')},D)
    for n in ('Gore','Hide','Oxide','Wine'):
        mat=lib.load_asset('/Game/GoblinDen/Cathedral/Cast_'+n)
        if mat and not mat.get_editor_property('used_with_instanced_static_meshes'):
            mat.set_editor_property('used_with_instanced_static_meshes',True)
            me.recompile_material(mat)
            lib.save_loaded_asset(mat,False)
    for folder,mesh in [('Stalker','foe-runner'),('Spitter','foe-spitter'),('Cyclops','foe-brute'),('Broodmother','boss-broodmother')]:
        m=lib.load_asset('/Game/GoblinDen/Art/'+folder+'/'+mesh)
        print('RV_SLOTS',folder,[(str(x.material_slot_name),x.material_interface.get_name() if x.material_interface else '') for x in m.materials])
slots={k:load('MI_'+k) for k in palette}
assert all(slots.values())
pieces=sorted(f.stem for f in src.glob('RV*.fbx'))
if pieces:import_static(pieces,src,slots,D)
print('RV_COMPLETE',len(pieces))
