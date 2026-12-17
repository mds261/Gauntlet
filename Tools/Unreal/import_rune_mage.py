"""Import the Rune Mage pass into Unreal (run with UnrealEditor-Cmd -run=pythonscript).

Creates MI_Mage* in /Game/GoblinDen/Forge/Mage/RuneMage, re-imports the Mage fittings and the shared
RegentBoot in Cathedral in place (same names) and weathers the Darkplates witch's body, gauntlets and hood.
"""
import sys, unreal as u
from pathlib import Path
sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / 'Tools' / 'Unreal'))
from den_materials import *

SRC = ROOT / 'ArtSource' / 'Characters' / 'RuneMage'
DST = '/Game/GoblinDen/Forge/Mage/RuneMage'
WITCH = '/Game/GoblinDen/Forge/Mage/Darkplates/'
tex = {n: lib.load_asset(LIB + '/' + n) for n in ('T_Ashen_Metal_N', 'T_Ashen_Weave_N', 'T_Ashen_Masks')}
surface, pbr = lib.load_asset(LIB + '/M_AshenSurface'), lib.load_asset(LIB + '/M_AshenPBR')
M, W = tex['T_Ashen_Metal_N'], tex['T_Ashen_Weave_N']
mi = lambda name, s, v, n: instance(name, surface, s, v, {'DetailNormal': n}, DST)
cloth = {'Wear': 0, 'Ash': .3, 'Tiling': 3, 'NormalStrength': .8}
slot_mi = {
    'MageIron': mi('MI_MageIron', {'Metallic': .9, 'Roughness': .42, 'RoughVar': .25, 'Wear': .55, 'Ash': .4, 'Grime': .55}, {'Tint': (.045, .045, .05), 'WearTint': (.28, .27, .26)}, M),
    'MageBronze': mi('MI_MageBronze', {'Metallic': .9, 'Roughness': .42, 'Grime': .8, 'GrimeDark': .35, 'Wear': .5, 'Ash': .25}, {'Tint': (.3, .19, .08), 'WearTint': (.58, .44, .24)}, M),
    'MageLeather': mi('MI_MageLeather', {'Roughness': .58, 'RoughVar': .2, 'Grime': .5, 'Wear': .35, 'Ash': .2, 'Tiling': 2, 'NormalStrength': .45}, {'Tint': (.034, .025, .02), 'WearTint': (.09, .065, .045)}, M),
    'MageRobe': mi('MI_MageRobe', dict(cloth, Roughness=.84, Grime=.5), {'Tint': (.075, .013, .016)}, W),
    'MageCloak': mi('MI_MageCloak', dict(cloth, Roughness=.86, Grime=.55, Ash=.45), {'Tint': (.045, .01, .012)}, W),
    'MageFray': mi('MI_MageFray', dict(cloth, Roughness=.95, Grime=.8, Ash=.85), {'Tint': (.016, .012, .011)}, W),
    'MageParchment': mi('MI_MageParchment', dict(cloth, Roughness=.8, Grime=.85, GrimeDark=.4, Tiling=2), {'Tint': (.3, .25, .16)}, W),
    'MageBone': mi('MI_MageBone', {'Roughness': .55, 'Grime': .7, 'GrimeDark': .45, 'Wear': .2, 'Tiling': 2, 'NormalStrength': .3}, {'Tint': (.38, .33, .25), 'WearTint': (.5, .45, .36)}, W),
    'MageThread': mi('MI_MageThread', {'Roughness': .8, 'Grime': .6, 'Wear': 0, 'Tiling': 6, 'NormalStrength': .5}, {'Tint': (.085, .065, .05)}, W),
}
import_static(('MageCorselet', 'RegentCollar3', 'MageMantle', 'MageBelt', 'RegentCrest3', 'DiademMage', 'RegentTasset3',
               'MageGreave', 'MageCuffL', 'MageCuffR', 'MageGuard', 'RegentBoot'), SRC, slot_mi)
import_skinned('AstraTrain3', SRC, slot_mi)

witch_mi = {}
for key, tint, ash in (('Body', (.85, .8, .8), .3), ('Gauntlet', (.8, .78, .78), .25), ('Helmet', (.8, .76, .76), .35)):
    t = {tag: lib.load_asset('%sT_Witch_%s_%s' % (WITCH, key, tag)) for tag in ('basecolor', 'normal', 'orm')}
    witch_mi['M_Witch_' + key] = instance('MI_RuneMage_' + key, pbr,
        {'Desaturate': .2, 'RoughScale': 1.08, 'RoughAdd': .04, 'Ash': ash, 'Grime': .5, 'GrimeDark': .55},
        {'Tint': tint}, {'BaseColor': t['basecolor'], 'Normal': t['normal'], 'ORM': t['orm']}, DST)
assign_skeletal(WITCH + 'darkplates-witch', witch_mi)
print('MAGE COMPLETE')
