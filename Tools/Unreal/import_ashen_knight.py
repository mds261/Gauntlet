"""Import the Ashen Knight pass into Unreal (run with UnrealEditor-Cmd -run=pythonscript).

Rebuilds the shared masters (den_materials.py), the Ashen regalia MIs, re-imports RegentCrest0,
DiademKnight, RegentCollar0 (static) and AstraTrain0 (skinned) in place, retints the shared
PlatePauldron and assigns MI_AshenKnight_* to darkplates-knight. Original materials are untouched.
"""
import sys, unreal as u
from pathlib import Path
sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / 'Tools' / 'Unreal'))
from den_materials import *

SRC = ROOT / 'ArtSource' / 'Characters' / 'AshenKnight'
KNIGHT = '/Game/GoblinDen/Forge/Knight/Darkplates/darkplates-knight'
tex = import_detail_maps()
surface, pbr = build_masters(tex)
M, W = tex['T_Ashen_Metal_N'], tex['T_Ashen_Weave_N']
slot_mi = {
    'AshenSteel': instance('MI_AshenSteel', surface, {'Metallic': .9, 'Roughness': .38, 'RoughVar': .25, 'Wear': .6, 'Ash': .45, 'Grime': .5}, {'Tint': (.05, .052, .056), 'WearTint': (.32, .31, .29)}, {'DetailNormal': M}),
    'AshenBrass': instance('MI_AshenBrass', surface, {'Metallic': .9, 'Roughness': .42, 'Grime': .8, 'GrimeDark': .35, 'Wear': .5, 'Ash': .3}, {'Tint': (.36, .23, .10), 'WearTint': (.62, .47, .26)}, {'DetailNormal': M}),
    'AshenWool': instance('MI_AshenWool', surface, {'Roughness': .86, 'RoughVar': .1, 'Grime': .55, 'Wear': 0, 'Ash': .55, 'Tiling': 3, 'NormalStrength': .8}, {'Tint': (.12, .018, .015)}, {'DetailNormal': W}),
    'AshenSinged': instance('MI_AshenSinged', surface, {'Roughness': .93, 'Grime': .7, 'Wear': 0, 'Ash': .85, 'Tiling': 3}, {'Tint': (.024, .019, .017)}, {'DetailNormal': W}),
    'AshenLeather': instance('MI_AshenLeather', surface, {'Roughness': .6, 'RoughVar': .2, 'Grime': .5, 'Wear': .35, 'Tiling': 2, 'NormalStrength': .4}, {'Tint': (.075, .045, .028), 'WearTint': (.13, .085, .05)}, {'DetailNormal': M}),
    'AshenThread': instance('MI_AshenThread', surface, {'Metallic': .45, 'Roughness': .55, 'Grime': .6, 'Wear': .2, 'Tiling': 6}, {'Tint': (.30, .18, .07)}, {'DetailNormal': W}),
}
import_static(('RegentCrest0', 'DiademKnight', 'RegentCollar0'), SRC, slot_mi)
retint_static(CAST + '/PlatePauldron', {'Steel': 'AshenSteel', 'Aurum': 'AshenBrass'}, slot_mi)  # shared with the Battlemage
import_skinned('AstraTrain0', SRC, slot_mi)

folder = KNIGHT.rsplit('/', 1)[0]
knight_mi = {}
for key in ('Body', 'Gauntlet', 'Helmet', 'Longsword'):
    t = {tag: lib.load_asset('%s/T_Knight_%s_%s' % (folder, key, tag)) for tag in ('basecolor', 'normal', 'orm')}
    sword = key == 'Longsword'
    knight_mi['M_Knight_' + key] = instance('MI_AshenKnight_' + key, pbr,
        {'RoughScale': 1.0 if sword else 1.12, 'RoughAdd': .08 if sword else .06, 'Ash': .12 if sword else .4, 'Grime': .35 if sword else .55, 'GrimeDark': .55},
        {'Tint': (.55, .55, .57) if sword else (.8, .78, .76)},
        {'BaseColor': t['basecolor'], 'Normal': t['normal'], 'ORM': t['orm']})
assign_skeletal(KNIGHT, knight_mi)
print('ASHEN COMPLETE')
