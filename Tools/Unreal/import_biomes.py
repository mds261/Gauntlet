"""Biome set pieces into /Game/GoblinDen/Depths: oath shrine, Thornveil hive, Cinder kiln, distant skyline.

Run after import_depths.py (it needs MI_TV*/MI_CE* and the Rootvein M_Rootvein master):
UnrealEditor-Cmd <uproject> -run=pythonscript -script=Tools/Unreal/import_biomes.py   (editor closed)
Nest hearts keep an `Emissive` parameter in slot 0 because the game pulses it with the nest's heat.
"""
import sys, unreal as u
from pathlib import Path
sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / 'Tools' / 'Unreal'))
from den_materials import *

DST, RV = '/Game/GoblinDen/Depths', '/Game/GoblinDen/Rootvein'
scan = lambda s, k: lib.load_asset('%s/%s_%s' % (RV, s, k))
common = lib.load_asset(RV + '/M_Rootvein')
ashen = lib.load_asset(LIB + '/M_AshenSurface')
mi = lambda n: lib.load_asset('%s/%s' % (DST, n))

def kit_mi(name, s, tint, rep, rb, rs, emit=(0, 0, 0)):
    return instance(name, common, {'Repeat': rep, 'RoughBase': rb, 'RoughScale': rs}, {'Pigment': tint, 'Emissive': emit},
                    {k: scan(s, k) for k in ('Diffuse', 'nor_dx', 'rough')}, DST)

metal_n = lib.load_asset(LIB + '/T_Ashen_Metal_N')
slots = {k: mi('MI_' + k) for k in ('TVBark', 'TVThorn', 'TVLeaf', 'TVHip', 'TVMoss', 'CEChar', 'CEAsh', 'CEBasalt', 'CEEmber', 'CEFruit')}
slots['CEIron'] = lib.load_asset('/Game/GoblinDen/Bosses/MI_LEIron')
slots['OAIron'] = slots['CEIron']
slots['OAStone'] = kit_mi('MI_OAStone', 'cobblestone_floor_001', (.17, .165, .16), .6, .4, .5)
slots['OABronze'] = instance('MI_OABronze', ashen, {'Metallic': .85, 'Roughness': .42, 'RoughVar': .25, 'Wear': .4, 'Ash': .25, 'Grime': .5},
                             {'Tint': (.24, .137, .057), 'WearTint': (.55, .35, .15)}, {'DetailNormal': metal_n}, DST)
slots['OAFlame'] = kit_mi('MI_OAFlame', 'mossy_rock', (.12, .4, 1.0), .5, .12, .1, (.3, 1.2, 4.5))
assert all(slots.values()), [k for k, v in slots.items() if not v]
names = ('OathBrazier', 'TVNestRoots', 'TVNestRib', 'TVNestHeart', 'CENestBase', 'CENestRib', 'CENestHeart', 'TVElder', 'CEChimney')
import_static(names, ROOT / 'ArtSource' / 'Biomes', slots, DST)
open(str(ROOT / 'Saved' / 'biomes.txt'), 'w').write('done %d' % len(names))
from refresh_index import refresh_index; refresh_index()
