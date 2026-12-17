"""Per-dungeon architecture: Thornveil (TV*) and Cinder Orchard (CE*) kits plus wall and floor stone.

UnrealEditor-Cmd <uproject> -run=pythonscript -script=<this file>
Writes /Game/GoblinDen/Depths:
  M_DepthStone   world box-projected scan stone (the CC0 Poly Haven scans already staged by Codex in
                 /Game/GoblinDen/Rootvein), with crack fill, crack glow, up-facing moss/ash and height soot
  MI_TVWall / MI_TVFloor / MI_CEWall / MI_CEFloor
  MI_TV* / MI_CE*  kit slot materials (M_Rootvein scan instances; iron reuses MI_LEIron)
  TVBriarFall0/1, TVCrown, TVSnag, TVPierWrap, CESeam0/1, CERafter, CETree, CEPierCollar
DenStone.cpp uses each asset only when it exists, so the cathedral kit remains the fallback.
"""
import math, sys, unreal as u
from pathlib import Path
sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / 'Tools' / 'Unreal'))
from den_materials import *

DST, RV = '/Game/GoblinDen/Depths', '/Game/GoblinDen/Rootvein'
lib.make_directory(DST)
scan = lambda s, k: lib.load_asset('%s/%s_%s' % (RV, s, k))

def stone_master():
    g = Graph('M_DepthStone', DST)
    g.m.set_editor_property('used_with_instanced_static_meshes', True)
    M, A, S, D = u.MaterialExpressionMultiply, u.MaterialExpressionAdd, u.MaterialExpressionSubtract, u.MaterialExpressionDivide
    def cm(e, r, gg, b):
        n = g.node(u.MaterialExpressionComponentMask, r=r, g=gg, b=b, a=False); g.link(e, n, ''); return n
    def sat(e): n = g.node(u.MaterialExpressionSaturate); g.link(e, n, ''); return n
    wp = g.node(u.MaterialExpressionWorldPosition)
    p = g.op(M, wp, g.scalar('Repeat', 1 / 300))
    uvs = {'z': cm(p, 1, 1, 0), 'y': cm(p, 1, 0, 1), 'x': cm(p, 0, 1, 1)}
    n = g.node(u.MaterialExpressionVertexNormalWS)
    n4 = g.op(M, g.op(M, n, n), g.op(M, n, n))
    w = g.op(D, n4, g.op(u.MaterialExpressionDotProduct, n4, g.node(u.MaterialExpressionConstant3Vector, constant=u.LinearColor(1, 1, 1, 1))))
    wx, wy, wz = cm(w, 1, 0, 0), cm(w, 0, 1, 0), cm(w, 0, 0, 1)
    # Two incommensurate macro layers: the pattern no longer repeats on a visible grid.
    def macro_at(name, scale, rot):
        c, s = math.cos(rot), math.sin(rot)
        x, y = cm(wp, 1, 0, 0), cm(wp, 0, 1, 0)
        u_ = g.op(A, g.op(M, x, const_b=float(c * scale)), g.op(M, y, const_b=float(-s * scale)))
        v_ = g.op(A, g.op(M, x, const_b=float(s * scale)), g.op(M, y, const_b=float(c * scale)))
        app = g.node(u.MaterialExpressionAppendVector); g.link(u_, app, 'A'); g.link(v_, app, 'B')
        return g.tex(name, lib.load_asset('/Game/GoblinDen/Creatures/T_Creature_Masks'), app)
    mA = macro_at('MacroA', 1 / 1370., .0)
    mB = macro_at('MacroB', 1 / 610., .93)
    def box(name, default):
        acc = None
        for ax, wt in (('z', wz), ('y', wy), ('x', wx)):
            suffix = '' if ax == 'z' else '_' + ax
            t = g.tex(name + suffix, default, uvs[ax])  # instances set all three to one scan
            term = g.op(M, t, wt, ao='RGB')
            acc = term if acc is None else g.op(A, acc, term)
        return acc
    col = box('Diffuse', scan('cobblestone_floor_001', 'Diffuse'))
    nrm = box('Normal', scan('cobblestone_floor_001', 'nor_dx'))
    rough = box('Rough', scan('cobblestone_floor_001', 'rough'))
    macro = mA
    luma = g.op(u.MaterialExpressionDotProduct, col, g.node(u.MaterialExpressionConstant3Vector, constant=u.LinearColor(.3, .59, .11, 1)))
    crack = sat(g.op(M, g.op(S, g.scalar('CrackLevel', .3), luma), g.scalar('CrackGain', 5.0)))
    up = sat(g.op(M, g.op(S, cm(n, 0, 0, 1), const_b=.55), const_b=4.0))
    top = sat(g.op(M, g.op(M, up, macro, bo='G'), g.scalar('TopAmount', 0.0)))
    z = cm(wp, 0, 0, 1)
    soot = sat(g.op(M, sat(g.op(D, g.op(S, z, g.scalar('SootStart', 100.0)), g.scalar('SootRange', 200.0))), g.scalar('Soot', 0.0)))
    shade = g.op(A, g.op(M, cm(mB, 0, 1, 0), const_b=.5), const_b=.75)  # 0.75-1.25 broad light/dark drift hides the tile grid
    base = g.op(M, g.op(M, col, shade), g.vec('Pigment', (1, 1, 1)))
    base = g.lerp(base, g.vec('CrackTint', (.03, .03, .03)), g.op(M, crack, g.scalar('CrackFill', 0.0)))
    base = g.lerp(base, g.op(M, g.vec('TopTint', (.05, .08, .03)), g.op(A, macro, const_b=.4, ao='R')), top)
    base = g.op(M, base, g.lerp(None, None, soot, const_a=1.0, const_b=.15))
    g.out(base, 'BASE_COLOR')
    g.out(nrm, 'NORMAL')
    r = g.op(A, g.op(M, cm(rough, 1, 0, 0), g.scalar('RoughScale', .55)), g.scalar('RoughBase', .2))
    g.out(sat(g.op(A, r, g.op(A, g.op(M, top, const_b=.25), g.op(M, crack, const_b=.1)))), 'ROUGHNESS')
    # Live embers in the cracks: only where the macro mask peaks, fading out above GlowHeight.
    both = g.op(M, g.op(M, mA, mB, ao='R', bo='R'), const_b=2.0)  # peaks only where both layers agree: sparse, irregular
    hot = sat(g.op(M, g.op(S, both, g.scalar('GlowThreshold', .6)), const_b=5.0))
    low = sat(g.op(S, None, g.op(D, z, g.scalar('GlowHeight', 10000.0)), const_a=1.0))
    glow = g.op(M, g.op(M, g.op(M, crack, hot), low), g.lerp(None, None, top, const_a=1.0, const_b=0.0))
    g.out(g.op(M, g.vec('CrackGlow', (0, 0, 0)), glow), 'EMISSIVE_COLOR')
    return g.done()

stone = stone_master()
def stone_mi(name, s, scal, vec):
    tex = {}
    for k, key in (('Diffuse', 'Diffuse'), ('Normal', 'nor_dx'), ('Rough', 'rough')):
        t = scan(s, key)
        for sfx in ('', '_y', '_x'): tex[k + sfx] = t
    return instance(name, stone, scal, vec, tex, DST)

surf = {
    'MI_TVFloor': stone_mi('MI_TVFloor', 'cobblestone_floor_001', {'Repeat': 1 / 300, 'CrackLevel': .3, 'CrackGain': 5, 'CrackFill': .85, 'TopAmount': .55, 'RoughBase': .26, 'RoughScale': .6},
                           {'Pigment': (.27, .3, .27), 'CrackTint': (.022, .045, .018), 'TopTint': (.05, .1, .035)}),
    'MI_TVWall': stone_mi('MI_TVWall', 'mossy_rock', {'Repeat': 1 / 170, 'CrackLevel': .25, 'CrackGain': 4, 'CrackFill': .6, 'TopAmount': .9, 'Soot': .35, 'SootStart': 140, 'SootRange': 160, 'RoughBase': .3, 'RoughScale': .5},
                          {'Pigment': (.36, .4, .36), 'CrackTint': (.015, .03, .015), 'TopTint': (.04, .09, .03)}),
    'MI_CEFloor': stone_mi('MI_CEFloor', 'cobblestone_floor_001', {'Repeat': 1 / 300, 'CrackLevel': .17, 'CrackGain': 12, 'CrackFill': .95, 'TopAmount': .25, 'GlowThreshold': .68, 'RoughBase': .35, 'RoughScale': .5},
                           {'Pigment': (.15, .14, .135), 'CrackTint': (.015, .012, .01), 'TopTint': (.16, .15, .145), 'CrackGlow': (2.4, .5, .05)}),
    'MI_CEWall': stone_mi('MI_CEWall', 'mossy_rock', {'Repeat': 1 / 170, 'CrackLevel': .25, 'CrackGain': 5, 'CrackFill': .9, 'TopAmount': .5, 'Soot': .85, 'SootStart': 40, 'SootRange': 220, 'GlowThreshold': .68, 'GlowHeight': 80, 'RoughBase': .35, 'RoughScale': .5},
                          {'Pigment': (.2, .16, .155), 'CrackTint': (.01, .008, .007), 'TopTint': (.14, .13, .125), 'CrackGlow': (2.5, .5, .05)}),
}

common = lib.load_asset(RV + '/M_Rootvein')
def kit_mi(name, s, tint, rep, rb, rs, emit=(0, 0, 0)):
    return instance(name, common, {'Repeat': rep, 'RoughBase': rb, 'RoughScale': rs}, {'Pigment': tint, 'Emissive': emit},
                    {k: scan(s, k) for k in ('Diffuse', 'nor_dx', 'rough')}, DST)
slot_mi = {
    'TVBark': kit_mi('MI_TVBark', 'pine_bark', (.3, .26, .22), .6, .3, .5),
    'TVThorn': kit_mi('MI_TVThorn', 'pine_bark', (.62, .52, .4), .8, .2, .4),
    'TVLeaf': kit_mi('MI_TVLeaf', 'pine_bark', (1.0, .52, .2), 1.2, .5, .3),
    'TVHip': kit_mi('MI_TVHip', 'pine_bark', (1.3, .07, .04), 1.0, .15, .3, (.35, .01, 0)),
    'TVMoss': kit_mi('MI_TVMoss', 'mossy_rock', (.45, .8, .3), .5, .4, .5),
    'CEChar': kit_mi('MI_CEChar', 'pine_bark', (.09, .08, .075), .5, .35, .4),
    'CEAsh': kit_mi('MI_CEAsh', 'cobblestone_floor_001', (.32, .3, .28), .3, .55, .35),
    'CEBasalt': kit_mi('MI_CEBasalt', 'cobblestone_floor_001', (.13, .12, .115), .6, .3, .5),
    'CEEmber': kit_mi('MI_CEEmber', 'pine_bark', (2.6, .9, .2), .8, .2, .2, (8.0, 1.8, .18)),
    'CEFruit': kit_mi('MI_CEFruit', 'pine_bark', (.35, .12, .08), 2.0, .2, .3),
    'CEIron': lib.load_asset('/Game/GoblinDen/Bosses/MI_LEIron'),
}
# Kit pieces render through instanced static meshes; the iron reuses the boss material.
ashen = lib.load_asset(LIB + '/M_AshenSurface')
if not ashen.get_editor_property('used_with_instanced_static_meshes'):
    ashen.set_editor_property('used_with_instanced_static_meshes', True); me.recompile_material(ashen); lib.save_loaded_asset(ashen)
names = ('TVBriarFall0', 'TVBriarFall1', 'TVCrown', 'TVSnag', 'TVPierWrap', 'CESeam0', 'CESeam1', 'CERafter', 'CETree', 'CEPierCollar')
import_static(names, ROOT / 'ArtSource' / 'Depths', slot_mi, DST)
open(str(ROOT / 'Saved' / 'depths.txt'), 'w').write('done %d' % len(names))
from refresh_index import refresh_index; refresh_index()
