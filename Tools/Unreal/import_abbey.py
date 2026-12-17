"""Forgotten Abbey showcase props into /Game/GoblinDen/Abbey (meshes from ArtSource/Abbey, built by abbey_props.py).

UnrealEditor-Cmd <uproject> -run=pythonscript -script=Tools/Unreal/import_abbey.py   (editor closed; run import_realm.py first)
Slots reuse the realm MI_P* instances, so stone, wood and cloth follow each floor's tint; gold and glass are new.
"""
import sys, unreal as u
from pathlib import Path
sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / 'Tools' / 'Unreal'))
from den_materials import *

DST, REALM, RV = '/Game/GoblinDen/Abbey', '/Game/GoblinDen/Realm', '/Game/GoblinDen/Rootvein'
lib.make_directory(DST)
common = lib.load_asset(RV + '/M_Rootvein')
scan = lambda s, k: lib.load_asset('/Game/GoblinDen/Scans/%s_%s_2k' % (s, k))
def lit(name, s, tint, rep, rb, rs, emit):
    return instance(name, common, {'Repeat': rep, 'RoughBase': rb, 'RoughScale': rs}, {'Pigment': tint, 'Emissive': emit},
                    {'Diffuse': scan(s, 'diff'), 'nor_dx': scan(s, 'nor_dx'), 'rough': scan(s, 'rough')}, DST)
slots = {k: lib.load_asset('%s/MI_%s' % (REALM, k)) for k in ('PWood', 'PStone', 'PBone', 'PCeram', 'PCoal', 'PLava', 'PWater', 'PCloth', 'PIron')}
slots['PMoss'] = lib.load_asset('/Game/GoblinDen/Depths/MI_TVMoss')
slots['PGold'] = lit('MI_PGold', 'rusty_metal_02', (1.6, 1.05, .3), 2.0, .12, .25, (.12, .06, .0))
slots['PGlass'] = lit('MI_PGlass', 'worn_tile_floor', (.08, .14, .6), 1.0, .1, .2, (.25, .55, 2.6))
slots['PGlassR'] = lit('MI_PGlassR', 'worn_tile_floor', (.6, .06, .05), 1.0, .1, .2, (2.4, .18, .1))
# Catacomb floodwater: the abbey flagstones under a glossy, cold film with a faint teal glow.
lit('MI_AbbeyWater', 'monastery_stone_floor', (.28, .4, .4), 1.0, .02, .05, (.004, .03, .034))
assert all(slots.values()), [k for k, v in slots.items() if not v]
names = ('PTent', 'PCage', 'PRack', 'PBunk', 'PGold', 'PChains', 'PPlank', 'PGateRuin', 'PGlass', 'PCampfire', 'PArmour', 'PFountain', 'PFall', 'PStatue', 'PAltar')
import_static(names, ROOT / 'ArtSource' / 'Abbey', slots, DST)
open(str(ROOT / 'Saved' / 'abbey.txt'), 'w').write('done %d' % len(names))
from refresh_index import refresh_index; refresh_index()
