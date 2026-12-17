"""Per-floor scan surfaces: CC0 Poly Haven 2K sets from ArtSource/Scans into /Game/GoblinDen/Scans.

UnrealEditor-Cmd <uproject> -run=pythonscript -script=Tools/Unreal/import_scans.py   (editor closed)
Writes, per expedition floor N (0-14, Level*5+FloorIndex):
  MI_Floor%02d / MI_Wall%02d   instances of Depths/M_DepthStone (world box projection, crack fill, moss/ash, soot)
import_realm.py then builds the prop wood, stone and iron from these scans.
Texture compression, sRGB and LOD group are copied from the scans already in Rootvein, so the shared
masters keep their sampler types. DenStone.cpp loads only the current floor's pair.
"""
import json, sys, unreal as u
from pathlib import Path
sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / 'Tools' / 'Unreal'))
from den_materials import *

DST, RV, SRC = '/Game/GoblinDen/Scans', '/Game/GoblinDen/Rootvein', ROOT / 'ArtSource' / 'Scans'
lib.make_directory(DST)
ref = {k: lib.load_asset('%s/cobblestone_floor_001_%s' % (RV, v)) for k, v in (('diff', 'Diffuse'), ('nor_dx', 'nor_dx'), ('rough', 'rough'))}
sources = json.load(open(str(SRC / 'sources.json'), encoding='utf-8-sig'))
size_mm = {e['id']: (e['size_m'] or [2000])[0] for e in sources}
# Mean linear albedo of each colour map (measured into sources.json). Pigments below are written for the
# monastery flagstone; other scans are pulled most of the way toward it so a pale photo never outshines a dark one.
albedo = {e['id']: e.get('albedo') or .1 for e in sources}
REF = albedo.get('monastery_stone_floor', .1)
level = lambda s, c: tuple(v * (REF / albedo.get(s, REF)) ** .7 for v in c)

def scan_set(s):
    out = {}
    for key in ('diff', 'nor_dx', 'rough'):
        path = DST + '/%s_%s_2k' % (s, key)
        t = lib.load_asset(path) if lib.does_asset_exist(path) else task(SRC / s / ('%s_%s_2k.jpg' % (s, key)), DST)
        for p in ('srgb', 'compression_settings', 'lod_group'):
            t.set_editor_property(p, ref[key].get_editor_property(p))
        if key == 'nor_dx': t.set_editor_property('flip_green_channel', ref[key].get_editor_property('flip_green_channel'))
        lib.save_loaded_asset(t); out[key] = t
    return out

stone = lib.load_asset('/Game/GoblinDen/Depths/M_DepthStone')
common = lib.load_asset(RV + '/M_Rootvein')
cache = {}
def tex(s):
    if s not in cache: cache[s] = scan_set(s)
    return cache[s]

def surface(name, s, pigment, scale=1.3, crack=.12, fill=.35, top=0.0, toptint=(.05, .08, .03), soot=0.0, glow=(0, 0, 0), rough=(.3, .6), glowthr=.8):
    t = tex(s)
    textures = {}
    for k, key in (('Diffuse', 'diff'), ('Normal', 'nor_dx'), ('Rough', 'rough')):
        for sfx in ('', '_y', '_x'): textures[k + sfx] = t[key]
    tile_cm = size_mm.get(s, 2000) / 10 * scale  # real-world size, enlarged a little for the high camera
    scalars = {'Repeat': 1 / tile_cm, 'CrackLevel': crack, 'CrackGain': 6, 'CrackFill': fill, 'TopAmount': top,
               'Soot': soot, 'SootStart': 60, 'SootRange': 220, 'GlowThreshold': glowthr, 'GlowHeight': 60,
               'RoughBase': rough[0], 'RoughScale': rough[1]}
    vectors = {'Pigment': pigment, 'CrackTint': (.012, .011, .01), 'TopTint': toptint, 'CrackGlow': glow}
    return instance(name, stone, scalars, vectors, textures, DST)

MOSS, ASH = (.045, .085, .03), (.16, .15, .14)
EMBER = (2.4, .55, .06)
# (floor scan, floor pigment, floor extras) , (wall scan, wall pigment, wall extras)
plan = [
    # Rootvein: Forgotten Abbey, Warrens, Drowned Crypt, Fungal Cathedral, Heart of Rootvein
    (('monastery_stone_floor', (.42, .43, .45), {}), ('castle_wall_varriation', (.46, .46, .48), {'top': .35, 'toptint': MOSS})),
    (('stony_dirt_path', (.5, .45, .4), {}), ('medieval_blocks_05', (.36, .32, .28), {'soot': .45})),
    (('worn_tile_floor', (.4, .48, .5), {'top': .25, 'toptint': (.03, .07, .065)}), ('castle_wall_varriation', (.32, .4, .42), {'top': .6, 'toptint': (.03, .07, .06)})),
    (('rock_tile_floor', (.24, .21, .28), {'top': .3, 'toptint': (.09, .04, .12)}), ('medieval_blocks_05', (.32, .27, .38), {'top': .5, 'toptint': (.08, .03, .11)})),
    (('forest_ground_04', (.5, .36, .34), {'scale': 1.0}), ('castle_wall_varriation', (.42, .3, .28), {'soot': .4})),
    # Thornveil: Village, Woods, Hanging Gardens, Kingdom in Ruins, Briar Throne
    (('stony_dirt_path', (.42, .4, .37), {}), ('castle_wall_varriation', (.5, .48, .44), {'top': .3, 'toptint': MOSS})),
    (('forest_ground_04', (.52, .58, .44), {'scale': 1.0}), ('castle_wall_varriation', (.4, .46, .38), {'top': .7, 'toptint': MOSS})),
    (('monastery_stone_floor', (.34, .38, .3), {'top': .45, 'toptint': MOSS}), ('medieval_blocks_05', (.3, .34, .26), {'top': .8, 'toptint': MOSS})),
    (('rock_tile_floor', (.44, .44, .47), {'crack': .15, 'fill': .5}), ('medieval_blocks_05', (.4, .38, .37), {'soot': .4})),
    (('worn_tile_floor', (.48, .36, .36), {'top': .25, 'toptint': (.07, .03, .03)}), ('castle_wall_varriation', (.42, .32, .32), {'top': .5, 'toptint': (.06, .03, .03)})),
    # Cinder Orchard: Ashen Approach, Black Foundry, River of Embers, Citadel, Last Furnace
    (('burned_ground_01', (.62, .58, .55), {'scale': 3.0, 'top': .3, 'toptint': ASH}), ('castle_wall_varriation', (.3, .28, .27), {'top': .4, 'toptint': ASH, 'soot': .6})),
    (('volcanic_herringbone_01', (.48, .46, .44), {'crack': .1, 'fill': .6}), ('dark_brick_wall', (.55, .5, .46), {'soot': .6})),
    (('volcanic_rock_tiles', (.66, .56, .5), {'glowthr': .72, 'glow': EMBER, 'crack': .14, 'fill': .9}), ('dark_brick_wall', (.48, .4, .36), {'soot': .6, 'glow': EMBER, 'crack': .12, 'fill': .9})),
    (('volcanic_rock_tiles', (.62, .62, .66), {'crack': .1, 'fill': .6}), ('dark_brick_wall', (.52, .52, .55), {'soot': .5})),
    (('volcanic_herringbone_01', (.56, .43, .38), {'glowthr': .72, 'glow': EMBER, 'crack': .12, 'fill': .9}), ('dark_brick_wall', (.45, .36, .32), {'soot': .8, 'glow': EMBER, 'crack': .12, 'fill': .9})),
]
for n, ((fs, fp, fx), (ws, wp, wx)) in enumerate(plan):
    surface('MI_Floor%02d' % n, fs, level(fs, fp), **fx)
    # Walls sit at .55 of their listed pigment so their lit tops never outshine the walkable floor.
    surface('MI_Wall%02d' % n, ws, tuple(c * .55 for c in level(ws, wp)), **{'scale': 1.0, **wx})

# Bedrock under and around the maze: one shared dark rock, broad tiling, no cracks.
surface('MI_Bedrock', 'dark_rock', (.5, .48, .46), scale=4.0, crack=0, fill=0, rough=(.5, .4))
for s in ('old_planks_02', 'rusty_metal_02'): tex(s)  # prop wood and iron, used by import_realm.py
open(str(ROOT / 'Saved' / 'scans.txt'), 'w').write('done %d floors %d sets' % (len(plan), len(cache)))
from refresh_index import refresh_index; refresh_index()
