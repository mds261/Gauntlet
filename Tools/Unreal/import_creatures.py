"""Creature body detailing: M_CreatureSkin and per-slot instances in /Game/GoblinDen/Creatures.

UnrealEditor-Cmd <uproject> -run=pythonscript -script=<this file>
Each MI_<Folder>_<Slot> keeps the original glTF slot's colour, normal and emissive maps and adds
detail normals, cavity darkening from the base normal, mottling, veins, roughness break-up and
grime that rises from the feet (pre-skinned height). DenStone.cpp swaps these in at runtime when
they exist, so deleting the folder restores the original look. Original assets are untouched.
"""
import sys, unreal as u
from pathlib import Path
sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / 'Tools' / 'Unreal'))
from den_materials import *

DST = '/Game/GoblinDen/Creatures'
SRC = ROOT / 'ArtSource' / 'Creatures' / 'textures'
lib.make_directory(DST)

def import_maps():
    out = {}
    for name in ('T_Creature_Skin_N', 'T_Creature_Scale_N', 'T_Creature_Horn_N', 'T_Creature_Masks'):
        t = task(SRC / (name + '.png'), DST)
        t.set_editor_property('srgb', False)
        t.set_editor_property('compression_settings', u.TextureCompressionSettings.TC_NORMALMAP if name.endswith('_N') else u.TextureCompressionSettings.TC_MASKS)
        lib.save_loaded_asset(t); out[name] = t
    return out

def build_master(maps):
    ref = lib.load_asset('/Game/GoblinDen/Art/Stalker/Claw')  # glTF defaults: white and flat-normal textures
    white, flat = (me.get_material_instance_texture_parameter_value(ref, n) for n in ('BaseColorTexture', 'NormalTexture'))
    g = Graph('M_CreatureSkin', DST)
    M = u.MaterialExpressionMultiply; A = u.MaterialExpressionAdd; S = u.MaterialExpressionSubtract
    C3 = lambda r, gg, b: g.node(u.MaterialExpressionConstant3Vector, constant=u.LinearColor(r, gg, b, 1))
    sat = lambda e: (lambda n: (g.link(e, n, ''), n)[1])(g.node(u.MaterialExpressionSaturate))
    mask = lambda e, ch: (lambda n: (g.link(e, n, ''), n)[1])(g.node(u.MaterialExpressionComponentMask, r=ch == 'r', g=ch == 'g', b=ch == 'b', a=False))
    mask3 = lambda e: (lambda n: (g.link(e, n, ''), n)[1])(g.node(u.MaterialExpressionComponentMask, r=True, g=True, b=True, a=False))
    rg = lambda e: (lambda n: (g.link(e, n, ''), n)[1])(g.node(u.MaterialExpressionComponentMask, r=True, g=True, b=False, a=False))
    uv0 = g.node(u.MaterialExpressionTextureCoordinate)
    col = g.tex('BaseTex', white)
    nrm = g.tex('NormalTex', flat)
    det = g.tex('DetailNormal', maps['T_Creature_Skin_N'], g.op(M, uv0, g.scalar('DetailTiling', 8.0)))
    msk = g.tex('Masks', maps['T_Creature_Masks'], g.op(M, uv0, g.scalar('MaskTiling', 1.5)))
    mottle, grime, veins = mask(msk, 'r'), mask(msk, 'g'), mask(msk, 'b')
    # Normal: base + detail XY, renormalised. Cavity: how far the base normal tilts away from flat.
    xy = g.op(A, rg(nrm), g.op(M, rg(det), g.scalar('DetailStrength', 1.0)))
    app = g.node(u.MaterialExpressionAppendVector); g.link(xy, app, 'A'); g.link(mask(nrm, 'b'), app, 'B')
    nn = g.node(u.MaterialExpressionNormalize); g.link(app, nn, '')
    g.out(nn, 'NORMAL')
    tiltb = g.op(S, None, mask(nrm, 'b'), const_a=1.0)
    dtilt = g.op(S, None, mask(det, 'b'), const_a=1.0)
    cavity = sat(g.op(M, g.op(A, tiltb, g.op(M, dtilt, const_b=.5)), g.scalar('CavityGain', 6.0)))
    # Grime rises from the feet: pre-skinned Z against the mesh's own floor and height.
    # Pre-skinned position exists only in the vertex shader; carry it to the pixel shader.
    vi = g.node(u.MaterialExpressionVertexInterpolator); g.link(g.node(u.MaterialExpressionPreSkinnedPosition), vi, 'VS')
    z = g.node(u.MaterialExpressionComponentMask, r=False, g=False, b=True, a=False); me.connect_material_expressions(vi, 'PS', z, '')
    rise = sat(g.op(u.MaterialExpressionDivide, g.op(S, g.scalar('MudHeight', 30.0), z), g.scalar('MudFade', 25.0)))
    mud = sat(g.op(M, g.op(M, rise, g.op(A, grime, const_b=.35)), g.scalar('Mud', .6)))
    # Colour: tint, large mottling, vein network, cavity darkening, mud.
    # The glTF masters multiply vertex colour into albedo; the arcade rigs keep their hue there.
    vcol = g.lerp(None, g.node(u.MaterialExpressionVertexColor), g.scalar('VertexTint', 1.0), bo='', const_a=1.0)
    base = g.op(M, g.op(M, col, g.vec('Tint', (1, 1, 1)), ao='RGB'), mask3(vcol))
    base = g.lerp(base, g.op(M, base, g.vec('MottleTint', (.6, .55, .5))), g.op(M, mottle, g.scalar('Mottle', .5)))
    base = g.lerp(base, g.op(M, base, g.vec('VeinTint', (.5, .15, .15))), g.op(M, veins, g.scalar('Veins', 0.0)))
    base = g.op(M, base, g.lerp(None, g.scalar('CavityDark', .35), g.op(M, cavity, g.scalar('Cavity', .7)), const_a=1.0))
    base = g.lerp(base, g.op(M, g.vec('MudTint', (.06, .05, .035)), g.op(A, grime, const_b=.5)), mud)
    g.out(base, 'BASE_COLOR')
    rough = g.op(A, g.scalar('Roughness', .5), g.op(M, g.op(S, grime, const_b=.5), g.scalar('RoughVar', .3)))
    rough = g.op(A, rough, g.op(A, g.op(M, cavity, const_b=.15), g.op(M, mud, const_b=.35)))
    g.out(sat(rough), 'ROUGHNESS')
    g.out(g.op(M, g.scalar('Specular', .5), g.lerp(None, None, cavity, const_a=1.0, const_b=.4)), 'SPECULAR')
    # Emissive: the slot's own glow map, plus an optional thin-skin rim (faked translucency).
    emi = g.op(M, g.op(M, g.tex('EmissiveTex', white), g.vec('EmissiveColor', (0, 0, 0)), ao='RGB'), g.scalar('EmissiveStrength', 1.0))
    fres = g.node(u.MaterialExpressionFresnel, exponent=3.0)
    rim = g.op(M, g.op(M, fres, g.vec('RimTint', (.6, .2, .15))), g.scalar('Rim', 0.0))
    g.out(g.op(A, emi, g.op(M, rim, g.op(S, None, mud, const_a=1.0))), 'EMISSIVE_COLOR')
    return g.done()

maps = import_maps()
master = build_master(maps)
KIND = {'skin': maps['T_Creature_Skin_N'], 'scale': maps['T_Creature_Scale_N'], 'horn': maps['T_Creature_Horn_N']}

# Per slot: detail kind and look. Values multiply the original glTF factors; unlisted slots keep their material.
CLAW = dict(kind='horn', tiling=3, strength=.9, rough=.42, var=.35, mottle=.4, mt=(2.4, 2.1, 1.8), cavity=.4, mud=.8, mudtint=(.05, .035, .02))
TOOTH = dict(kind='horn', tiling=2, strength=.6, rough=.5, var=.3, mottle=.7, mt=(.7, .55, .3), cavity=.8, mud=0)
HORN = dict(kind='horn', tiling=4, strength=1.0, rough=.5, var=.35, mottle=.6, mt=(.55, .45, .35), cavity=.9, mud=0)
SPEC = {
    'Stalker': {'Skin_Wet': dict(kind='skin', tiling=9, strength=.9, rough=.36, var=.35, mottle=.55, mt=(.72, .7, .74), veins=.25, vt=(.5, .3, .32), cavity=.9, rim=.08, rt=(.45, .3, .3), mud=.7),
                'Claw': CLAW, 'Tooth': TOOTH},
    'Spitter': {'Scales': dict(kind='scale', tiling=12, strength=1.0, rough=.3, var=.4, mottle=.7, mt=(.35, .45, .4), veins=.25, vt=(.1, .5, .4), cavity=1.0, rim=.25, rt=(.05, .3, .25), mud=.5),
                'Claw': CLAW, 'Horn_Teal': dict(HORN, mt=(.5, .7, .7))},
    'Cyclops': {'Skin': dict(kind='skin', tiling=8, strength=1.0, rough=.55, var=.35, mottle=.6, mt=(.62, .58, .5), veins=.3, vt=(.4, .25, .2), cavity=1.0, rim=.12, rt=(.45, .2, .12), mud=.8),
                'Leather': dict(kind='skin', tiling=5, strength=1.0, rough=.6, var=.4, mottle=.6, mt=(.6, .5, .4), cavity=.8, mud=.6),
                'Fur': dict(kind='horn', tiling=6, strength=.7, rough=.8, var=.2, mottle=.6, mt=(.55, .5, .45), cavity=.6, mud=.6),
                'Horn': HORN, 'Claw': CLAW, 'Tooth_Old': TOOTH},
    'Crown': {'Skin': dict(kind='skin', tiling=8, strength=1.0, rough=.6, var=.35, mottle=.6, mt=(.6, .62, .55), veins=.35, vt=(.25, .3, .2), cavity=1.0, rim=.1, rt=(.3, .35, .4), mud=.8, mudtint=(.04, .05, .03)),
              'Fur': dict(kind='horn', tiling=6, strength=.7, rough=.85, var=.2, mottle=.6, mt=(.55, .55, .5), cavity=.6, mud=.7, mudtint=(.04, .05, .03)),
              'Antler': dict(HORN, mt=(.5, .42, .35)), 'Claw': CLAW, 'Tooth_Old': TOOTH},
    'Ember': {'Basalt': dict(kind='skin', tiling=6, strength=1.2, rough=.8, var=.3, mottle=.6, mt=(.5, .45, .42), cavity=1.0, mud=.7, mudtint=(.03, .028, .026)),
              'Lava_Skin': dict(kind='skin', tiling=7, strength=1.0, rough=.75, var=.3, mottle=.5, mt=(.55, .5, .5), cavity=.8, mud=.6, mudtint=(.025, .022, .02), glow=1.6),
              'Claw': CLAW},
}
MESH = {'Stalker': 'foe-runner', 'Spitter': 'foe-spitter', 'Cyclops': 'foe-brute', 'Crown': 'boss-bramble', 'Ember': 'boss-ember'}

for folder, slots in SPEC.items():
    sk = lib.load_asset('/Game/GoblinDen/Art/%s/%s' % (folder, MESH[folder]))
    b = sk.get_bounds(); floor = b.origin.z - b.box_extent.z; height = 2 * b.box_extent.z
    for mat in sk.get_editor_property('materials'):
        slot = str(mat.material_slot_name); spec = slots.get(slot); src = mat.material_interface
        if not spec or not src: continue
        P = lambda kind, n: getattr(me, 'get_material_instance_%s_parameter_value' % kind)(src, n)
        f = P('vector', 'BaseColorFactor'); ef = P('vector', 'EmissiveFactor')
        tex = {'BaseTex': P('texture', 'BaseColorTexture'), 'NormalTex': P('texture', 'NormalTexture'), 'DetailNormal': KIND[spec['kind']]}
        vec = {'Tint': (f.r, f.g, f.b), 'MottleTint': spec['mt'], 'VeinTint': spec.get('vt', (.5, .15, .15)), 'RimTint': spec.get('rt', (.6, .2, .15)), 'MudTint': spec.get('mudtint', (.06, .05, .035))}
        if 'glow' in spec:
            tex['EmissiveTex'] = P('texture', 'EmissiveTexture'); vec['EmissiveColor'] = (ef.r, ef.g, ef.b)
        sc = {'DetailTiling': spec['tiling'], 'DetailStrength': spec['strength'], 'Roughness': spec['rough'], 'RoughVar': spec['var'], 'Mottle': spec['mottle'],
              'Veins': spec.get('veins', 0), 'Cavity': spec['cavity'], 'Rim': spec.get('rim', 0), 'Mud': spec['mud'], 'EmissiveStrength': spec.get('glow', 1),
              'MudHeight': floor + height * .2, 'MudFade': height * .14}
        instance('MI_%s_%s' % (folder, slot), master, sc, vec, {k: v for k, v in tex.items() if v}, DST)
        print('CREATURE MI_%s_%s' % (folder, slot))
print('CREATURES COMPLETE')
open(str(ROOT / 'Saved' / 'creatures.txt'), 'w').write('done')
from refresh_index import refresh_index; refresh_index()
