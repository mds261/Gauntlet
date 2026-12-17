"""Expedition set dressing: themed props for the 15 floors. Original work.

blender --background --factory-startup --python Tools/Blender/realm_props.py -- <out_dir>
Piece space as the game places it: cm, +X front, Z up, origin on the floor. Material slots are
named P* so the game can tint stone, wood and cloth per floor.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import random
from math import sin, cos, pi, tau
import bpy
from mathutils import Vector
import den_fit as d
import kit_lib
from kit_lib import *

OUT = kit_lib.init(); OBJS = kit_lib.OBJS
R = random.Random


def crates():
    random.seed(1); A = new('PCrate')
    box(A, 0, 0, 0, 80, 80, 70, 'PWood', .1, .98)
    for z in (9, 55): box(A, 0, 0, z, 84, 84, 7, 'PIron', .1)
    box(A, 6, -4, 70, 62, 62, 56, 'PWood', .5, .96)
    box(A, 6, -4, 94, 66, 66, 6, 'PIron', .5)
    box(A, -58, 54, 0, 50, 50, 44, 'PWood', -.3, .97)
    ball(A, pv(-56, -52, 20), 24, 'PCloth', 6, (1, 1, .8))
    ball(A, pv(-30, -74, 14), 17, 'PCloth', 5, (1, 1, .75))
    done(A)


def barrels():
    random.seed(2); A = new('PBarrel')
    for x, y, h in ((0, 0, 82), (62, 24, 76), (-18, 66, 70)):
        tube(A, x, y, 0, h, 27, 24, 'PWood', 10, 6, 5)
        for z in (10, h * .5, h - 12): tube(A, x, y, z, z + 5, 29 if z < h * .6 and z > 15 else 26, 29 if z < h * .6 and z > 15 else 26, 'PIron', 10, 0, 2)
        profile(A, x, y, [(h, 24), (h + 3, 23), (h + 3, 0.5)], 'PWood', 10)
    tube(A, -70, -30, 0, 30, 26, 26, 'PWood', 10)  # fallen barrel stub
    done(A)


def urns():
    random.seed(3); A = new('PUrn')
    for x, y, s in ((0, 0, 1.0), (58, -30, .78), (-34, 54, .9)):
        profile(A, x, y, [(0, 11 * s), (7 * s, 19 * s), (30 * s, 28 * s), (54 * s, 24 * s), (70 * s, 13 * s), (78 * s, 12 * s), (84 * s, 17 * s)], 'PCeram', 12)
        for k in range(2): tube(A, x + 21 * s * (1 if k else -1), y, 40 * s, 66 * s, 3.5 * s, 3.5 * s, 'PCeram', 5, 3, 3)
    shard(A, pv(-60, -40, 0), pv(-52, -34, 30), 14, 'PCeram', 5, 4)
    done(A)


def bones():
    random.seed(4); A = new('PBones')
    spine = [pv(x, 0, 6 + 2 * sin(x / 18)) for x in (-70, -35, 0, 35, 70)]
    cane(A, spine, 4, 3, 'PBone', n=6, sides=4)
    for k in range(7):
        x = -58 + k * 19
        for s in (-1, 1): cane(A, [pv(x, s * 3, 8), pv(x + 4, s * 26, 30 - k % 3 * 3), pv(x + 8, s * 14, 52 - k * 1.5)], 3.2, 1.2, 'PBone', n=5, sides=4)
    ball(A, pv(96, 8, 14), 12, 'PBone', 6, (1.2, .9, .9)); shard(A, pv(106, 8, 10), pv(122, 8, 8), 7, 'PBone', 4, 2)
    for s, (x, y, ang) in enumerate(((-20, 70, .4), (30, -74, -.5), (-100, -50, 1.1))):
        cane(A, [pv(x, y, 5), pv(x + 24 * cos(ang), y + 24 * sin(ang), 8), pv(x + 52 * cos(ang), y + 52 * sin(ang), 5)], 4.5, 4, 'PBone', n=4, sides=4)
    done(A)


def column():
    random.seed(5); A = new('PColumn')
    box(A, 0, 0, 0, 84, 84, 16, 'PStone', .1)
    top = [pv(30 * cos(a) + 1, 30 * sin(a), 128 + random.uniform(-22, 22)) for a in [tau * k / 10 for k in range(10)]]
    d.loft(A, [poly(32, 16, 10), poly(29, 60, 10), poly(27, 100, 10), top], 'PStone')
    for k in range(3): tube(A, 0, 0, 40 + k * 28, 46 + k * 28, 33, 33, 'PStone', 10, 0, 2)
    for x, y, r in ((74, 22, 28), (60, -46, 24)):  # fallen drums
        pts = []
        for z in (0, 1):
            pts.append([pv(x + (30 if z else 0) + r * cos(a) * 0.0, y + r * cos(a), r + r * sin(a)) for a in [tau * k / 10 for k in range(10)]])
        d.loft(A, [[pv(x + dx, y + r * cos(a), r + r * sin(a)) for a in [tau * k / 10 for k in range(10)]] for dx in (-24, 24)], 'PStone')
    for k in range(5): shard(A, pv(random.uniform(30, 100), random.uniform(-70, 60), 0), pv(random.uniform(30, 100), random.uniform(-70, 60), 12), random.uniform(10, 18), 'PStone', 5, k)
    done(A)


def brazier():
    random.seed(6); A = new('PBrazier')
    for k in range(3):
        a = tau * k / 3 + .4
        cane(A, [pv(34 * cos(a), 34 * sin(a), 0), pv(24 * cos(a), 24 * sin(a), 40), pv(18 * cos(a), 18 * sin(a), 76)], 4.2, 3.2, 'PIron', n=10, sides=5)
    tube(A, 0, 0, 40, 40, 11, 11, 'PIron', 8, 0, 2)
    profile(A, 0, 0, [(74, 12), (80, 30), (96, 41), (102, 43), (98, 39), (86, 33), (80, 25)], 'PIron', 12)
    profile(A, 0, 0, [(95, 36), (96, 36), (96, 0.5)], 'PCoal', 12)
    for k in range(7):
        a = random.uniform(0, tau); r = random.uniform(0, 24)
        shard(A, pv(r * cos(a), r * sin(a), 94), pv(r * cos(a) * .6, r * sin(a) * .6, 94 + random.uniform(34, 70)), random.uniform(8, 13), 'PLava', 4, k)
    done(A)


def banner():
    random.seed(7); A = new('PBanner')
    box(A, 0, 0, 0, 44, 44, 9, 'PStone', .2, .8)
    tube(A, 0, 0, 9, 300, 4.2, 3.4, 'PWood', 8, 0, 3)
    box(A, 0, 0, 282, 90, 5, 6, 'PWood', 0)
    for s in (-1, 1): ball(A, pv(0, s * 46, 285), 6, 'PIron', 5)
    d.loft(A, [rect(2, 0, 138, 72, 2.4, 0, 0.78), rect(2, 0, 278, 78, 2.6, 0, 1.0)], 'PCloth')
    shard(A, pv(2, -28, 138), pv(2, 0, 100), 28, 'PCloth', 3, 1); shard(A, pv(2, 28, 138), pv(2, 0, 100), 28, 'PCloth', 3, 2)
    ball(A, pv(4, 0, 214), 14, 'PIron', 6, (.2, 1, 1))
    done(A)


def sarcophagus():
    random.seed(8); A = new('PSarcophagus')
    box(A, 0, 0, 0, 210, 92, 56, 'PStone', 0, .92, 1.0)
    box(A, 6, 10, 56, 212, 92, 20, 'PStone', .12, .85)
    box(A, 6, 10, 76, 150, 20, 7, 'PStone', .12)
    box(A, 6, 10, 76, 20, 80, 7, 'PStone', .12)
    for x in (-60, 0, 60): box(A, x, -48, 22, 6, 4, 20, 'PBone', 0)
    ball(A, pv(-110, -42, 8), 16, 'PBone', 5, (1.2, 1, .55))
    done(A)


def pews():
    random.seed(9); A = new('PPew')
    for row, y in enumerate((-70, 0, 70)):
        j = random.uniform(-.05, .05)
        box(A, 0, y, 42, 170, 36, 8, 'PWood', j)
        box(A, -14, y - 20, 50, 170, 6, 52, 'PWood', j, .96)
        for x in (-72, 72): box(A, x, y, 0, 8, 30, 44, 'PWood', j)
    box(A, 120, 30, 0, 70, 6, 36, 'PWood', .7)  # splintered plank
    done(A)


def forge():
    random.seed(10); A = new('PForge')
    tube(A, 0, 0, 0, 22, 44, 42, 'PStone', 12, 0, 2)
    profile(A, 0, 0, [(22, 54), (46, 62), (58, 60), (58, 44), (52, 40)], 'PStone', 12)
    profile(A, 0, 0, [(50, 46), (51, 46), (51, 0.5)], 'PLava', 12)
    for k in range(3): shard(A, pv(25 * cos(k * 2.1), 25 * sin(k * 2.1), 52), pv(20 * cos(k * 2.1), 20 * sin(k * 2.1), 52 + random.uniform(30, 52)), 10, 'PLava', 4, k)
    for s in (-1, 1): cane(A, [pv(-50, s * 40, 0), pv(-50, s * 40, 90), pv(-20, s * 22, 128)], 3.4, 3, 'PIron', n=8, sides=5)
    tube(A, 96, 6, 0, 52, 34, 28, 'PWood', 10)  # quench stump
    box(A, 96, 6, 52, 58, 24, 12, 'PIron', .3); box(A, 96, 6, 64, 20, 18, 22, 'PIron', .3); box(A, 96, 6, 86, 86, 26, 14, 'PIron', .3, .96)
    shard(A, pv(138, -8, 92), pv(165, -14, 88), 14, 'PIron', 4, 3)
    cane(A, [pv(80, -54, 6), pv(94, -42, 40), pv(104, -30, 70)], 3.2, 3.2, 'PWood', n=8, sides=5)
    box(A, 76, -58, 2, 40, 18, 18, 'PIron', .5)
    done(A)


def cart():
    random.seed(11); A = new('PCart')
    d.loft(A, [rect(0, 0, 36, 170, 90, .05), rect(0, 0, 46, 170, 90, .05)], 'PWood')
    for s in (-1, 1):
        d.loft(A, [rect(0, s * 42, 46, 170, 6, .05), rect(-6 + s * 4, s * 42, 80 - 12 * (s > 0), 160, 6, .05, .96)], 'PWood')
    d.loft(A, [rect(-80, 0, 46, 6, 90, .05), rect(-82, 0, 84, 6, 90, .05)], 'PWood')
    for s, tilt in ((1, 0), (-1, 1)):
        y = s * 56
        wheel = [pv(-50 + 36 * cos(a) * (1.0 if tilt == 0 else .9), y, 36 + 36 * sin(a) * (1.0 if tilt == 0 else .9)) for a in [tau * k / 14 for k in range(14)]]
        wheel2 = [pv(p.y * 0 + -50 + (p.x - 0) * 0 + 0, 0, 0) for p in []]
        d.loft(A, [[pv(-50 + 36 * cos(a), y + dy, 36 + 36 * sin(a)) for a in [tau * k / 14 for k in range(14)]] for dy in (-5, 5)], 'PWood')
        d.loft(A, [[pv(-50 + 28 * cos(a), y + dy, 36 + 28 * sin(a)) for a in [tau * k / 14 for k in range(14)]] for dy in (-6, 6)], 'PIron')
        for k in range(4): cane(A, [pv(-50, y, 36), pv(-50 + 32 * cos(k * pi / 4 + .3), y, 36 + 32 * sin(k * pi / 4 + .3))], 3, 2.5, 'PWood', n=3, sides=5)
    cane(A, [pv(80, 0, 36), pv(150, 0, 18), pv(210, 4, 4)], 4, 4, 'PWood', n=8, sides=5)  # dropped shaft
    ball(A, pv(-10, 14, 56), 20, 'PCloth', 6, (1.3, 1, .6)); box(A, 40, -16, 46, 40, 34, 28, 'PWood', .4)
    done(A)


def cottage():
    random.seed(12); A = new('PCottage')
    random.seed(12)
    for cx, cy, w, dp, h, rot in ((0, -90, 260, 44, 200, 0), (-108, 0, 44, 220, 150, 0), (96, -90, 40, 44, 124, 0)):
        box(A, cx, cy, 0, w, dp, h, 'PStone', rot, .94, 1.0, jit=34)
        for k in range(3): box(A, cx + random.uniform(-w * .3, w * .3), cy + dp * .5 + 1, h * .2 + k * 40, random.uniform(40, 70), 6, 24, 'PStone', 0)
    box(A, -8, -90, 150, 54, 56, 140, 'PStone', 0, .85, 1.0, jit=12)
    box(A, -30, -90, 120, 54, 52, 16, 'PWood', 0)  # lintel
    for k in range(4): cane(A, [pv(-100 + k * 66, -128, 170), pv(-96 + k * 66, -50, 188), pv(-90 + k * 66, 26, 160)], 5, 4, 'PWood', n=8, sides=5)
    cane(A, [pv(-108, -110, 190), pv(-30, -20, 130), pv(60, 40, 12)], 6, 5, 'PWood', n=10, sides=5)
    for k in range(7): shard(A, pv(random.uniform(-80, 130), random.uniform(-40, 90), 0), pv(random.uniform(-80, 130), random.uniform(-40, 90), 16), random.uniform(10, 22), 'PStone', 5, k)
    done(A)


def stones():
    random.seed(13); A = new('PStones')
    for k in range(6):
        a = tau * k / 6; r = 104 + random.uniform(-8, 8); h = random.uniform(120, 190)
        box(A, r * cos(a), r * sin(a), 0, 40, 26, h, 'PStone', a + pi / 2 + random.uniform(-.2, .2), .7, 1.0, jit=10)
        box(A, r * cos(a) + 13.5 * cos(a), r * sin(a) + 13.5 * sin(a), h * .25, 20, 2.6, h * .46, 'PFung', a + pi / 2, 1.0)
        ball(A, pv(r * cos(a), r * sin(a), 8), 20, 'PMoss', 5, (1, 1, .4))
    box(A, 0, 0, 0, 70, 70, 14, 'PStone', .4, .9)
    done(A)


def mushrooms():
    random.seed(14); A = new('PMushroom')
    for x, y, h, rr in ((0, 0, 150, 56), (86, 40, 92, 36), (-60, 70, 70, 30), (46, -80, 60, 26), (-88, -34, 112, 40), (20, 110, 44, 20)):
        tube(A, x, y, 0, h, rr * .26, rr * .16, 'PBone', 6, 3, 3)
        profile(A, x, y, [(h - 6, rr * .22), (h - 2, rr * .8), (h + rr * .3, rr), (h + rr * .62, rr * .6), (h + rr * .78, rr * .22), (h + rr * .8, .5)], 'PCap', 9)
        profile(A, x, y, [(h - 4, rr * .8), (h - 2.5, rr * .92), (h - 1, rr * .5)], 'PFung', 9)
        ball(A, pv(x + rr * .2, y, h + rr * .66), rr * .1, 'PFung', 4)
    done(A)


def well():
    random.seed(15); A = new('PWell')
    tube(A, 0, 0, 0, 58, 56, 52, 'PStone', 10, 4, 4)
    profile(A, 0, 0, [(58, 56), (62, 54), (62, 38), (40, 36)], 'PStone', 10)
    profile(A, 0, 0, [(50, 38), (51, 38), (51, .5)], 'PWater', 10)
    for s in (-1, 1): tube(A, 0, s * 58, 0, 176, 5, 4.6, 'PWood', 6, 0, 3)
    tube(A, 0, 0, 170, 172, 4, 4, 'PWood', 6, 0, 2)
    d.loft(A, [rect(0, 0, 176, 20, 132, 0), rect(0, 0, 196, 6, 128, 0, .98)], 'PWood')
    box(A, 0, 0, 160, 8, 120, 8, 'PWood', 0)
    tube(A, 0, 24, 100, 130, 12, 10, 'PWood', 8, 2, 3); cane(A, [pv(0, 24, 160), pv(0, 24, 130)], 1.2, 1.2, 'PIron', n=3, sides=4)
    done(A)


def obelisk():
    random.seed(16); A = new('PObelisk')
    box(A, 0, 0, 0, 110, 110, 14, 'PStone', .1, .92); box(A, 0, 0, 14, 84, 84, 14, 'PStone', .1, .92)
    d.loft(A, [rect(0, 0, 28, 62, 62, 0), rect(0, 0, 238, 36, 36, 0, 1.0, 5)], 'PStone')
    shard(A, pv(0, 0, 236), pv(2, 0, 300), 36, 'PStone', 4, 3)
    for z, w in ((80, 56), (126, 50), (172, 44)):
        for rot in (0, pi / 2): box(A, 0, 0, z, w + 4, w + 4, 5, 'PLava', rot, 1.0) if rot == 0 else None
    for s in (-1, 1): box(A, 0, s * 30, 60, 3, 3, 150, 'PLava', 0)
    for k in range(5): shard(A, pv(random.uniform(40, 110), random.uniform(-80, 80), 0), pv(random.uniform(40, 110), random.uniform(-80, 80), 20), 14, 'PStone', 5, k)
    done(A)


def lavarun():
    random.seed(17); A = new('PLavaRun')
    for s in (-1, 1):
        for x in range(-165, 165, 55):
            box(A, x + 27, s * 74, 0, 58, 34, 20 + random.uniform(-4, 8), 'PStone', random.uniform(-.1, .1), .85, 1.0, 5)
    box(A, 0, 0, 0, 330, 116, 7, 'PLava', 0)
    for k in range(7): ball(A, pv(random.uniform(-150, 150), random.uniform(-40, 40), 8), random.uniform(8, 16), 'PStone', 5, (1.4, 1, .45))
    done(A)


def pool():
    random.seed(18); A = new('PPool')
    d.loft(A, [poly(116, 0, 12, .13), poly(116, 24, 12, .13), poly(96, 24, 12, .13), poly(96, 10, 12, .13)], 'PStone')
    profile(A, 0, 0, [(11, 96), (11.5, 96), (11.5, .5)], 'PWater', 12)
    for k in range(3):
        a = k * 2.1 + .5; box(A, 70 * cos(a), 70 * sin(a), 10, 22, 22, random.uniform(40, 70), 'PStone', a, .8, 1.0, 12)
    d.loft(A, [poly(34, 12, 8), poly(26, 70, 8), poly(12, 112, 8)], 'PStone')
    ball(A, pv(0, 0, 120), 17, 'PStone', 6)
    done(A)


def arbor():
    random.seed(19); A = new('PArbor')
    for s in (-1, 1): tube(A, 0, s * 82, 0, 210, 7, 6, 'PWood', 6, 0, 3)
    cane(A, [pv(0, -82, 206), pv(0, -46, 262), pv(0, 0, 276), pv(0, 46, 262), pv(0, 82, 206)], 6, 6, 'PWood', n=20, sides=6)
    for k in range(6):
        y = -70 + k * 28
        pts = cane(A, [pv(0, y, 256 - abs(y) * .3), pv(random.uniform(-9, 9), y, 190), pv(random.uniform(-14, 14), y + random.uniform(-10, 10), 120 - k % 2 * 40)], 3, 1.2, 'PMoss', n=12, sides=5)
        dead_leaves(A, pts, 4, 'PMoss', 9)
    for s in (-1, 1):
        profile(A, 36, s * 52, [(138, 7), (146, 20), (170, 22), (172, 17), (166, 14)], 'PCeram', 10)
        for k in range(3): ball(A, pv(36 + random.uniform(-9, 9), s * 52 + random.uniform(-9, 9), 176), 9, 'PCloth', 5)
        cane(A, [pv(36, s * 52, 166), pv(18, s * 66, 220), pv(0, s * 82, 236)], 1.2, 1.2, 'PIron', n=4, sides=4)
    done(A)


def throne():
    random.seed(20); A = new('PThrone')
    for i, (r, h) in enumerate(((158, 16), (130, 18), (98, 20))):
        d.loft(A, [poly(r, sum(x[1] for x in ((158, 16), (130, 18), (98, 20))[:i]), 10, .15), poly(r - 6, sum(x[1] for x in ((158, 16), (130, 18), (98, 20))[:i]) + h, 10, .15)], 'PStone')
    box(A, -20, 0, 54, 70, 66, 36, 'PStone', 0, .95); box(A, -40, 0, 90, 18, 70, 116, 'PStone', 0, .6)
    for k in range(9):
        a = (k - 4) * .26
        cane(A, [pv(-44, 90 * sin(a) * .4, 90), pv(-70 - 20 * cos(a), 120 * sin(a), 200), pv(-50 - 20 * cos(a), 168 * sin(a), 290 + 24 * cos(a * 2))], 6, 1.4, 'PBone', 'PIron', 5, 2, n=14, sides=5)
    for s in (-1, 1): shard(A, pv(10, s * 56, 90), pv(20, s * 66, 170), 14, 'PIron', 4, 3)
    done(A)


def furnace():
    random.seed(21); A = new('PFurnace')
    box(A, 0, 0, 0, 220, 270, 40, 'PStone', 0, .94)
    box(A, -10, 0, 40, 180, 230, 150, 'PStone', 0, .92, 1.0, 8)
    box(A, 82, 0, 52, 10, 110, 82, 'PLava', 0)
    for z in (44, 96, 148): box(A, -10, 0, z, 186, 236, 8, 'PIron', 0)
    d.loft(A, [poly(50, 190, 8, pi / 8, ox=-40), poly(40, 330, 8, pi / 8, ox=-40), poly(46, 372, 8, pi / 8, ox=-40)], 'PStone')
    profile(A, -40, 0, [(366, 42), (367, 42), (367, .5)], 'PLava', 8)
    for k in range(8): shard(A, pv(random.uniform(86, 140), random.uniform(-50, 50), 0), pv(random.uniform(86, 160), random.uniform(-50, 50), 16), random.uniform(10, 18), 'PCoal', 5, k)
    for s in (-1, 1): cane(A, [pv(100, s * 70, 190), pv(120, s * 80, 80), pv(130, s * 74, 4)], 6, 5, 'PIron', n=10, sides=5)
    done(A)


for f in (crates, barrels, urns, bones, column, brazier, banner, sarcophagus, pews, forge, cart, cottage, stones, mushrooms, well, obelisk, lavarun, pool, arbor, throne, furnace):
    f()
sheet(OBJS, OUT, 'RealmProps.blend', per_row=7, spacing=(460, 440), scale=3300, aim=(1380, 440, 120), size=(2000, 1000), eye=(-900, -1700, 1300))
print('REALM PROPS DONE', len(OBJS))
