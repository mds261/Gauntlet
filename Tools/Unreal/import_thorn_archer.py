"""Import the Thorn Archer pass into Unreal (run with UnrealEditor-Cmd -run=pythonscript).

Creates MI_Archer* in /Game/GoblinDen/Forge/Archer/ThornArcher, re-imports the Archer fittings in Cathedral
in place (same names) and re-materials the Grab3D elf's leathers through M_AshenPBR.
"""
import sys, unreal as u
from pathlib import Path
sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / 'Tools' / 'Unreal'))
from den_materials import *

SRC = ROOT / 'ArtSource' / 'Characters' / 'ThornArcher'
DST = '/Game/GoblinDen/Forge/Archer/ThornArcher'
ELF = '/Game/GoblinDen/Forge/Archer/Grab3D/'
tex = {n: lib.load_asset(LIB + '/' + n) for n in ('T_Ashen_Metal_N', 'T_Ashen_Weave_N', 'T_Ashen_Masks')}
surface, pbr = lib.load_asset(LIB + '/M_AshenSurface'), lib.load_asset(LIB + '/M_AshenPBR')
M, W = tex['T_Ashen_Metal_N'], tex['T_Ashen_Weave_N']
mi = lambda name, s, v, n: instance(name, surface, s, v, {'DetailNormal': n}, DST)
cloth = {'Wear': 0, 'Ash': .12, 'Tiling': 3, 'NormalStrength': .8}
slot_mi = {
    'ArcherLeather': mi('MI_ArcherLeather', {'Roughness': .55, 'RoughVar': .25, 'Grime': .5, 'Wear': .4, 'Ash': .08, 'Tiling': 2, 'NormalStrength': .45}, {'Tint': (.075, .048, .028), 'WearTint': (.15, .1, .06)}, M),
    'ArcherBark': mi('MI_ArcherBark', {'Roughness': .6, 'RoughVar': .2, 'Grime': .55, 'Wear': .35, 'Ash': .08, 'Tiling': 2, 'NormalStrength': .5}, {'Tint': (.03, .02, .012), 'WearTint': (.08, .055, .035)}, M),
    'ArcherMoss': mi('MI_ArcherMoss', dict(cloth, Roughness=.86, Grime=.55), {'Tint': (.018, .034, .02)}, W),
    'ArcherCloak': mi('MI_ArcherCloak', dict(cloth, Roughness=.88, Grime=.6, Ash=.2), {'Tint': (.014, .025, .016)}, W),
    'ArcherFray': mi('MI_ArcherFray', dict(cloth, Roughness=.95, Grime=.8, Ash=.35), {'Tint': (.008, .011, .008)}, W),
    'ArcherBronze': mi('MI_ArcherBronze', {'Metallic': .9, 'Roughness': .45, 'RoughVar': .25, 'Grime': .85, 'GrimeDark': .3, 'Wear': .5, 'Ash': .05}, {'Tint': (.26, .17, .08), 'WearTint': (.55, .42, .24)}, M),
    'ArcherAntler': mi('MI_ArcherAntler', {'Roughness': .55, 'Grime': .7, 'GrimeDark': .45, 'Wear': .2, 'Tiling': 2, 'NormalStrength': .3}, {'Tint': (.34, .29, .21), 'WearTint': (.48, .42, .33)}, W),
    'ArcherThread': mi('MI_ArcherThread', {'Roughness': .8, 'Grime': .6, 'Wear': 0, 'Tiling': 6, 'NormalStrength': .5}, {'Tint': (.08, .065, .045)}, W),
    'ArcherThorn': mi('MI_ArcherThorn', {'Roughness': .62, 'RoughVar': .2, 'Grime': .6, 'Wear': .25, 'Tiling': 4, 'NormalStrength': .7}, {'Tint': (.02, .016, .011), 'WearTint': (.06, .045, .03)}, W),
}
import_static(('ArcherCorselet', 'RegentCollar2', 'ArcherMantle', 'ArcherBelt', 'RegentCrest2', 'DiademArcher',
               'RegentTasset2', 'ArcherGreave', 'ArcherCuffL', 'ArcherCuffR', 'ArcherGuard'), SRC, slot_mi)
import_skinned('AstraTrain2', SRC, slot_mi)

t = {k: lib.load_asset(ELF + 'elf_rig_' + k) for k in ('basecolor', 'normal', 'metallic-rig_roughness')}
leathers = instance('MI_ThornArcher_Leathers', pbr,
    {'Desaturate': .35, 'AOStrength': 0, 'RoughScale': 1.05, 'RoughAdd': .04, 'Ash': .1, 'Grime': .5, 'GrimeDark': .55, 'DetailTiling': 6},
    {'Tint': (.62, .64, .55), 'AshColor': (.11, .12, .1)},
    {'BaseColor': t['basecolor'], 'Normal': t['normal'], 'ORM': t['metallic-rig_roughness']}, DST)
assign_skeletal(ELF + 'grab3d-elf', {'Thorn_Archer_Leathers': leathers})
print('ARCHER COMPLETE')
