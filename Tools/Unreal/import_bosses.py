"""Import the Bramble Crown and Last Ember kits into /Game/GoblinDen/Bosses (UnrealEditor-Cmd -run=pythonscript).

DenStone.cpp binds these by name when present; otherwise the bosses keep DiademCrown/DiademEmber and WardenPauldron.
Glowing slots reuse each boss's own emissive material (Glow_White, Glow_Lava).
"""
import sys, unreal as u
from pathlib import Path
sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / 'Tools' / 'Unreal'))
from den_materials import *

DST = '/Game/GoblinDen/Bosses'
lib.make_directory(DST)
tex = {n: lib.load_asset(LIB + '/' + n) for n in ('T_Ashen_Metal_N', 'T_Ashen_Weave_N', 'T_Ashen_Masks')}
surface = lib.load_asset(LIB + '/M_AshenSurface')
M, W = tex['T_Ashen_Metal_N'], tex['T_Ashen_Weave_N']
mi = lambda name, s, v, n: instance(name, surface, s, v, {'DetailNormal': n}, DST)
slot_mi = {
    'BCBark': mi('MI_BCBark', {'Roughness': .78, 'RoughVar': .15, 'Grime': .6, 'Wear': .3, 'Ash': .1, 'Tiling': 4, 'NormalStrength': 1}, {'Tint': (.03, .021, .014), 'WearTint': (.09, .065, .04)}, W),
    'BCThorn': mi('MI_BCThorn', {'Roughness': .45, 'RoughVar': .2, 'Grime': .4, 'Wear': .3, 'Tiling': 4}, {'Tint': (.014, .011, .009), 'WearTint': (.07, .05, .035)}, W),
    'BCMoss': mi('MI_BCMoss', {'Roughness': .92, 'Grime': .5, 'Wear': 0, 'Tiling': 5, 'NormalStrength': .9}, {'Tint': (.045, .075, .025)}, W),
    'BCLeaf': mi('MI_BCLeaf', {'Roughness': .8, 'Grime': .6, 'GrimeDark': .45, 'Wear': .2, 'Tiling': 3}, {'Tint': (.15, .08, .025), 'WearTint': (.22, .13, .05)}, W),
    'BCBone': mi('MI_BCBone', {'Roughness': .55, 'Grime': .75, 'GrimeDark': .4, 'Wear': .25, 'Tiling': 2, 'NormalStrength': .3}, {'Tint': (.42, .37, .28), 'WearTint': (.55, .5, .4)}, W),
    'BCShroud': mi('MI_BCShroud', {'Roughness': .9, 'Grime': .7, 'Wear': 0, 'Ash': .2, 'Tiling': 3, 'NormalStrength': .8}, {'Tint': (.05, .055, .045)}, W),
    'BCDeadwood': mi('MI_BCDeadwood', {'Roughness': .72, 'RoughVar': .2, 'Grime': .65, 'GrimeDark': .5, 'Wear': .35, 'Tiling': 4}, {'Tint': (.2, .175, .14), 'WearTint': (.32, .29, .24)}, W),
    'BCWisp': lib.load_asset('/Game/GoblinDen/Art/Crown/Glow_White'),
    'LEIron': mi('MI_LEIron', {'Metallic': .9, 'Roughness': .48, 'RoughVar': .25, 'Wear': .5, 'Ash': .55, 'Grime': .6}, {'Tint': (.04, .038, .036), 'WearTint': (.3, .27, .24), 'AshColor': (.12, .11, .1)}, M),
    'LEObsidian': mi('MI_LEObsidian', {'Roughness': .1, 'RoughVar': .15, 'Grime': .3, 'Wear': 0, 'Ash': .3, 'NormalStrength': .3}, {'Tint': (.008, .008, .01)}, M),
    'LEBasalt': mi('MI_LEBasalt', {'Roughness': .88, 'RoughVar': .1, 'Grime': .5, 'Wear': .3, 'Ash': .6, 'Tiling': 3}, {'Tint': (.05, .046, .042), 'WearTint': (.11, .1, .09)}, M),
    'LEEmber': lib.load_asset('/Game/GoblinDen/Art/Ember/Glow_Lava'),
}
import_static(('BCWreath', 'BCYoke', 'BCGirdle', 'BCWrist', 'BCShin'), ROOT / 'ArtSource' / 'Bosses' / 'BrambleCrown', slot_mi, DST)
import_static(('LECrown', 'LEYoke', 'LEGirdle', 'LEShackle', 'LEFetter', 'LECrust'), ROOT / 'ArtSource' / 'Bosses' / 'LastEmber', slot_mi, DST)
print('BOSSES COMPLETE')
from refresh_index import refresh_index; refresh_index()
