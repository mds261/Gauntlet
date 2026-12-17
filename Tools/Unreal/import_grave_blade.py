"""Import the Grave Blade pass into Unreal (run with UnrealEditor-Cmd -run=pythonscript).

Rebuilds the shared masters, creates MI_Blade* in /Game/GoblinDen/Forge/Blade/GraveBlade, re-imports the
Blade fittings in Cathedral in place (same names, so DenStone.cpp needs no change) and re-materials the
Grab3D rogue's leathers through M_AshenPBR (desaturated, charcoal tint). Original materials are untouched.
"""
import sys, unreal as u
from pathlib import Path
sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / 'Tools' / 'Unreal'))
from den_materials import *

SRC = ROOT / 'ArtSource' / 'Characters' / 'GraveBlade'
DST = '/Game/GoblinDen/Forge/Blade/GraveBlade'
ROGUE = '/Game/GoblinDen/Forge/Blade/Grab3D/'
tex = import_detail_maps()
surface, pbr = build_masters(tex)
M, W = tex['T_Ashen_Metal_N'], tex['T_Ashen_Weave_N']
mi = lambda name, s, v, n: instance(name, surface, s, v, {'DetailNormal': n}, DST)
cloth = {'Wear': 0, 'Ash': .2, 'Tiling': 3, 'NormalStrength': .8}
slot_mi = {
    'BladeLeather': mi('MI_BladeLeather', {'Roughness': .5, 'RoughVar': .25, 'Grime': .45, 'Wear': .4, 'Ash': .12, 'Tiling': 2, 'NormalStrength': .45}, {'Tint': (.026, .023, .022), 'WearTint': (.075, .06, .05)}, M),
    'BladeOxblood': mi('MI_BladeOxblood', {'Roughness': .55, 'RoughVar': .2, 'Grime': .5, 'Wear': .35, 'Ash': .1, 'Tiling': 2, 'NormalStrength': .45}, {'Tint': (.085, .014, .016), 'WearTint': (.16, .05, .04)}, M),
    'BladeWrap': mi('MI_BladeWrap', dict(cloth, Roughness=.85, Grime=.5), {'Tint': (.07, .014, .017)}, W),
    'BladeLinen': mi('MI_BladeLinen', dict(cloth, Roughness=.9, Grime=.85, GrimeDark=.4, Ash=.35, Tiling=4), {'Tint': (.16, .145, .12)}, W),
    'BladeCloak': mi('MI_BladeCloak', dict(cloth, Roughness=.88, Grime=.55, Ash=.3), {'Tint': (.022, .021, .024)}, W),
    'BladeFray': mi('MI_BladeFray', dict(cloth, Roughness=.95, Grime=.8, Ash=.5), {'Tint': (.012, .011, .011)}, W),
    'BladeSilver': mi('MI_BladeSilver', {'Metallic': 1, 'Roughness': .3, 'RoughVar': .3, 'Grime': .85, 'GrimeDark': .25, 'Wear': .6, 'Ash': .05}, {'Tint': (.42, .42, .44), 'WearTint': (.75, .75, .76)}, M),
    'BladeBone': mi('MI_BladeBone', {'Roughness': .55, 'RoughVar': .2, 'Grime': .75, 'GrimeDark': .4, 'Wear': .2, 'Ash': .15, 'Tiling': 2, 'NormalStrength': .3}, {'Tint': (.36, .31, .23), 'WearTint': (.5, .45, .36)}, W),
    'BladeThread': mi('MI_BladeThread', {'Roughness': .8, 'Grime': .6, 'Wear': 0, 'Tiling': 6, 'NormalStrength': .5}, {'Tint': (.09, .075, .06)}, W),
}
import_static(('BladeCorselet', 'RegentCollar1', 'BladeMantle', 'BladeBelt', 'BladeVeil', 'RegentCrest1', 'DiademBlade',
               'RegentTasset1', 'BladeGreave', 'BladeCuffL', 'BladeCuffR', 'BladeGuard'), SRC, slot_mi)
import_skinned('AstraTrain1', SRC, slot_mi)

t = {k: lib.load_asset(ROGUE + 'rogue_rig_' + k) for k in ('basecolor', 'normal', 'metallic-rig_roughness')}
print('GRAVE rogue orm', t['metallic-rig_roughness'].get_editor_property('compression_settings'), t['metallic-rig_roughness'].get_editor_property('srgb'))
rogue = instance('MI_GraveBlade_Leathers', pbr,
    {'Desaturate': .5, 'AOStrength': 0, 'RoughScale': 1.05, 'RoughAdd': .04, 'Ash': .18, 'Grime': .55, 'GrimeDark': .5, 'DetailTiling': 6},
    {'Tint': (.6, .55, .54), 'AshColor': (.13, .125, .12)},
    {'BaseColor': t['basecolor'], 'Normal': t['normal'], 'ORM': t['metallic-rig_roughness']}, DST)
assign_skeletal(ROGUE + 'grab3d-rogue', {'Weathered_Rogue_Leathers': rogue})
print('GRAVE COMPLETE')
