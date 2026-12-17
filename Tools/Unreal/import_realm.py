"""Expedition set dressing into /Game/GoblinDen/Realm (meshes from ArtSource/Realm, built by realm_props.py).

UnrealEditor-Cmd <uproject> -run=pythonscript -script=Tools/Unreal/import_realm.py   (editor closed)
Every slot is a named P* instance of M_Rootvein; stone, wood and cloth are re-tinted per floor in game.
"""
import sys, unreal as u
from pathlib import Path
sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / 'Tools' / 'Unreal'))
from den_materials import *

DST, RV = '/Game/GoblinDen/Realm', '/Game/GoblinDen/Rootvein'
scan = lambda s, k: lib.load_asset('%s/%s_%s' % (RV, s, k))
common = lib.load_asset(RV + '/M_Rootvein')
ashen = lib.load_asset(LIB + '/M_AshenSurface')
lib.make_directory(DST)

def kit_mi(name, s, tint, rep, rb, rs, emit=(0, 0, 0)):
    return instance(name, common, {'Repeat': rep, 'RoughBase': rb, 'RoughScale': rs}, {'Pigment': tint, 'Emissive': emit},
                    {k: scan(s, k) for k in ('Diffuse', 'nor_dx', 'rough')}, DST)

metal_n = lib.load_asset(LIB + '/T_Ashen_Metal_N')
slots = {
    'PWood': kit_mi('MI_PWood', 'pine_bark', (.55, .36, .2), .7, .35, .5),
    'PStone': kit_mi('MI_PStone', 'cobblestone_floor_001', (.5, .48, .44), .45, .4, .5),
    'PBone': kit_mi('MI_PBone', 'mossy_rock', (.78, .7, .52), .8, .45, .3),
    'PCeram': kit_mi('MI_PCeram', 'cobblestone_floor_001', (.62, .26, .12), 1.2, .3, .25),
    'PCap': kit_mi('MI_PCap', 'mossy_rock', (.36, .13, .42), .8, .4, .3, (.05, .0, .09)),
    'PCoal': kit_mi('MI_PCoal', 'cobblestone_floor_001', (.05, .03, .02), 1.0, .5, .3, (2.6, .7, .1)),
    'PLava': kit_mi('MI_PLava', 'mossy_rock', (.2, .05, .01), .6, .3, .1, (7.0, 1.9, .22)),
    'PWater': kit_mi('MI_PWater', 'mossy_rock', (.02, .08, .09), .4, .05, .05, (.02, .33, .36)),
    'PFung': kit_mi('MI_PFung', 'mossy_rock', (.1, .4, .33), .8, .3, .2, (.22, 1.7, 1.25)),
    'PCloth': instance('MI_PCloth', ashen, {'Metallic': 0.0, 'Roughness': .92, 'RoughVar': .2, 'Wear': .5, 'Ash': .1, 'Grime': .4},
                       {'Tint': (.42, .04, .035), 'WearTint': (.22, .05, .04)}, {'DetailNormal': metal_n}, DST),
    'PIron': lib.load_asset('/Game/GoblinDen/Bosses/MI_LEIron'),
    'PMoss': lib.load_asset('/Game/GoblinDen/Depths/MI_TVMoss'),
}
assert all(slots.values()), [k for k, v in slots.items() if not v]
names = ('PCrate', 'PBarrel', 'PUrn', 'PBones', 'PColumn', 'PBrazier', 'PBanner', 'PSarcophagus', 'PPew', 'PForge', 'PCart', 'PCottage',
         'PStones', 'PMushroom', 'PWell', 'PObelisk', 'PLavaRun', 'PPool', 'PArbor', 'PThrone', 'PFurnace')
import_static(names, ROOT / 'ArtSource' / 'Realm', slots, DST)
open(str(ROOT / 'Saved' / 'realm.txt'), 'w').write('done %d' % len(names))
from refresh_index import refresh_index; refresh_index()
