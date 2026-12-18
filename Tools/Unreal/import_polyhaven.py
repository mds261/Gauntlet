"""Poly Haven CC0 props (ArtSource/PolyHaven/fbx, prepared by Tools/Blender/polyhaven_props.py) into /Game/GoblinDen/PolyHaven.

UnrealEditor-Cmd <uproject> -run=pythonscript -script=Tools/Unreal/import_polyhaven.py   (editor closed)
Each model keeps its own 1k colour, DirectX normal and roughness maps on an M_Rootvein instance (mesh UVs).
The lantern panes get an amber emissive instance so lit lanterns glow. Sources and authors: ArtSource/PolyHaven/sources.json.
"""
import sys, unreal as u
from pathlib import Path
sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / 'Tools' / 'Unreal'))
from den_materials import *

DST, RV, SRC = '/Game/GoblinDen/PolyHaven', '/Game/GoblinDen/Rootvein', ROOT / 'ArtSource' / 'PolyHaven'
lib.make_directory(DST)
common = lib.load_asset(RV + '/M_Rootvein')
ref = {k: lib.load_asset('%s/cobblestone_floor_001_%s' % (RV, v)) for k, v in (('diff', 'Diffuse'), ('nor_dx', 'nor_dx'), ('rough', 'rough'))}
MODELS = {'Crate': 'wooden_crate_01', 'Bucket': 'wooden_bucket_01', 'Candle': 'wooden_candlestick',
          'Lantern': 'wooden_lantern_01', 'Cabinet': 'GothicCabinet_01'}

def maps(pid):
    out = {}
    for key, names in (('diff', ('diff',)), ('nor_dx', ('nor_dx',)), ('rough', ('rough', 'roughness'))):
        src = next(SRC / pid / 'textures' / ('%s_%s_1k.jpg' % (pid, n)) for n in names if (SRC / pid / 'textures' / ('%s_%s_1k.jpg' % (pid, n))).exists())
        path = '%s/%s' % (DST, src.stem)
        t = lib.load_asset(path) if lib.does_asset_exist(path) else task(src, DST)
        for p in ('srgb', 'compression_settings', 'lod_group'):
            t.set_editor_property(p, ref[key].get_editor_property(p))
        if key == 'nor_dx': t.set_editor_property('flip_green_channel', ref[key].get_editor_property('flip_green_channel'))
        lib.save_loaded_asset(t); out[key] = t
    return {'Diffuse': out['diff'], 'nor_dx': out['nor_dx'], 'rough': out['rough']}

slots = {}
for short, pid in MODELS.items():
    m = maps(pid)
    slots['PH' + short] = instance('MI_PH' + short, common, {'Repeat': 1.0, 'RoughBase': .05, 'RoughScale': .95},
                                   {'Pigment': (.82, .8, .78), 'Emissive': (0, 0, 0)}, m, DST)
    if short == 'Lantern':
        slots['PHLanternGlass'] = instance('MI_PHLanternGlass', common, {'Repeat': 1.0, 'RoughBase': .1, 'RoughScale': .2},
                                           {'Pigment': (.4, .3, .15), 'Emissive': (2.4, 1.1, .3)}, m, DST)
names = ['PH' + s for s in MODELS]
import_static(names, SRC / 'fbx', slots, DST)
open(str(ROOT / 'Saved' / 'polyhaven.txt'), 'w').write('done %d' % len(names))
from refresh_index import refresh_index; refresh_index()
