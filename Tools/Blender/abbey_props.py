"""Forgotten Abbey showcase props: the eight locations of the hand-built Abbey floor. Original work.

blender --background --factory-startup --python Tools/Blender/abbey_props.py -- <out_dir>
Piece space as the game places it: cm, +X front, Z up, origin on the floor; one floor cell is 330 cm.
Slots reuse the realm P* names (stone, wood, iron and cloth are re-tinted per floor) plus PGold, PGlass, PGlassR.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import random
from math import sin, cos, pi, tau
from mathutils import Vector
import den_fit as d
import kit_lib
from kit_lib import *
from den_fit import ball, shard

OUT = kit_lib.init(); OBJS = kit_lib.OBJS


def tent():  # goblin hide tent: leaning poles, patched hide drape, open front
    random.seed(31); A = new('PTent')
    apex = pv(0, 0, 250)
    for k in range(7):
        a = tau * k / 7 + .2; r = 140 + random.uniform(-10, 12)
        foot = pv(r * cos(a), r * sin(a), 0)
        cane(A, [foot, foot.lerp(apex, .5) + Vector((0, 0, 8)), apex + Vector((random.uniform(-8, 8), random.uniform(-8, 8), random.uniform(10, 40)))], 4, 3, 'PWood', n=6, sides=5)
    rings = []
    for z, r in ((6, 142), (70, 112), (140, 72), (200, 34), (236, 10)):
        ring = []
        for k in range(14):
            a = tau * k / 14
            open_front = cos(a) > .82 and z < 150  # flap opening faces +X
            rr = r * (.55 if open_front else 1.0) + random.uniform(-6, 6)
            ring.append(pv(rr * cos(a), rr * sin(a), z + random.uniform(-4, 4)))
        rings.append(ring)
    d.loft(A, rings, 'PCloth')
    for k in range(4): box(A, random.uniform(-60, 60), random.uniform(-60, 60), 4, 40, 30, 3, 'PCloth', random.uniform(0, 3))  # patches on the floor
    ball(A, pv(150, 60, 18), 22, 'PBone', 5, (1.1, 1, .8))  # skull ward
    cane(A, [pv(150, 60, 0), pv(150, 60, 120)], 3, 2.5, 'PWood', n=3, sides=5)
    done(A)


def cage():  # prisoner cage: iron bars, chained door, bones
    random.seed(32); A = new('PCage')
    box(A, 0, 0, 0, 170, 170, 12, 'PWood', 0)
    box(A, 0, 0, 200, 180, 180, 10, 'PIron', 0)
    for k in range(9):
        t = -80 + k * 20
        for x, y in ((t, -82), (t, 82), (-82, t)):
            tube(A, x, y, 12, 200, 3, 3, 'PIron', 5, 0, 2)
    for k in range(9):  # door ajar on the front
        t = -80 + k * 20
        tube(A, 82 + k * 4, t + k * 6, 12, 196, 3, 3, 'PIron', 5, 0, 2)
    cane(A, [pv(0, 0, 210), pv(0, 0, 330)], 4, 4, 'PIron', n=3, sides=5)
    d.loft(A, [rect(-20, 10, 12, 60, 40, .4), rect(-20, 10, 22, 50, 30, .4)], 'PCloth')
    ball(A, pv(-40, -30, 16), 14, 'PBone', 5, (1.2, 1, .9))
    done(A)


def rack():  # weapon rack: spears, blades, shields
    random.seed(33); A = new('PRack')
    for y in (-110, 110): box(A, 0, y, 0, 30, 14, 170, 'PWood', 0)
    for z in (40, 150): box(A, 0, 0, z, 18, 236, 12, 'PWood', 0)
    for k in range(6):
        y = -90 + k * 36; lean = random.uniform(-6, 6)
        cane(A, [pv(8, y, 4), pv(14, y + lean, 210)], 2.6, 2.2, 'PWood', n=3, sides=5)
        if k % 2: shard(A, pv(14, y + lean, 210), pv(15, y + lean, 246), 6, 'PIron', 4, k)
        else: box(A, 12, y, 120, 4, 9, 100, 'PIron', 0, .4)
    for y in (-60, 60):
        d.loft(A, [poly(34, 0, 12, sx=.12, ox=24, oy=y), poly(34, 0, 12, sx=.12, ox=30, oy=y)], 'PWood')
    for s in (-1, 1): ball(A, pv(30, s * 60, 60), 8, 'PIron', 5, (.6, 1, 1))
    done(A)


def bunk():  # barracks bunk: two-tier bed, rumpled blankets, footlocker
    random.seed(34); A = new('PBunk')
    for x in (-95, 95):
        for y in (-42, 42): box(A, x, y, 0, 9, 9, 180, 'PWood', 0)
    for z in (40, 130):
        box(A, 0, 0, z, 200, 92, 10, 'PWood', 0)
        d.loft(A, [rect(4, 0, z + 10, 186, 80, .02), rect(6, 2, z + 26, 176, 70, .05, 1, 5)], 'PCloth')
        ball(A, pv(-74, 0, z + 30), 20, 'PBone', 5, (1.2, 1.6, .5))
    box(A, 0, 70, 0, 80, 44, 46, 'PWood', .05); box(A, 0, 70, 46, 82, 46, 6, 'PIron', .05)
    done(A)


def gold():  # treasure heap: coins, goblets, a crown, a toppled chest
    random.seed(35); A = new('PGold')
    profile(A, 0, 0, [(0, 120), (20, 105), (45, 76), (65, 40), (74, 8), (75, .5)], 'PGold', 16)
    for k in range(22):
        a = random.uniform(0, tau); r = random.uniform(30, 135)
        z = max(2, 70 * (1 - r / 125))
        d.loft(A, [poly(7, z, 8, ox=r * cos(a), oy=r * sin(a)), poly(7, z + 2, 8, ox=r * cos(a), oy=r * sin(a))], 'PGold')
    for x, y in ((40, 30), (-50, -20)):
        profile(A, x, y, [(30, 5), (32, 3), (44, 3), (48, 9), (62, 11), (64, 10)], 'PGold', 10)
    profile(A, -6, 8, [(70, 18), (76, 19), (86, 17)], 'PGold', 12)
    for k in range(5): shard(A, pv(-6 + 17 * cos(k * 1.26), 8 + 17 * sin(k * 1.26), 84), pv(-6 + 15 * cos(k * 1.26), 8 + 15 * sin(k * 1.26), 100), 4, 'PGold', 4, k)
    box(A, 110, 70, 0, 70, 48, 44, 'PWood', .9, .95); box(A, 118, 82, 40, 72, 50, 8, 'PIron', 1.3)
    for k in range(4): shard(A, pv(random.uniform(-90, 90), random.uniform(-90, 90), 20), pv(random.uniform(-90, 90), random.uniform(-90, 90), 40), 7, 'PGlassR', 5, k + 10)
    done(A)


def chains():  # hanging chains for the chasm: tall, from a broken beam
    random.seed(36); A = new('PChains')
    box(A, 0, 0, 600, 40, 360, 34, 'PWood', .05)
    for k, y in enumerate((-140, -60, 30, 120)):
        top = 600; length = random.uniform(260, 520)
        z = top
        while z > top - length:
            ring = [pv(0, y + 6 * cos(a), z - 10 + 10 * sin(a)) for a in [tau * j / 6 for j in range(6)]]
            d.loft(A, [ring, [p + Vector((4, 0, 0)) for p in ring]], 'PIron')
            z -= 14
        if k % 2: box(A, 0, y, z - 30, 26, 26, 30, 'PIron', .3)  # weight
        else: shard(A, pv(0, y, z), pv(0, y, z - 50), 10, 'PIron', 4, k)  # hook
    done(A)


def plank():  # rope-and-plank bridge deck for one 330 cm cell, spans X
    random.seed(37); A = new('PPlank')
    for k in range(13):
        x = -156 + k * 26
        box(A, x, random.uniform(-4, 4), -6 + random.uniform(-2, 2), 22, 230 + random.uniform(-16, 10), 8, 'PWood', random.uniform(-.04, .04))
    for s in (-1, 1):
        box(A, 0, s * 112, -14, 334, 12, 10, 'PWood', 0)
        for x in (-150, 0, 150): box(A, x, s * 118, -20, 10, 10, 120, 'PWood', 0)
        cane(A, [pv(-165, s * 118, 96), pv(0, s * 118, 78), pv(165, s * 118, 96)], 2.6, 2.6, 'PCloth', n=8, sides=4)
    done(A)


def gateruin():  # broken abbey gate: two posts, one leaf fallen, one hanging askew
    random.seed(38); A = new('PGateRuin')
    for y in (-170, 170):
        box(A, 0, y, 0, 70, 70, 330, 'PStone', 0, .9)
        box(A, 0, y, 330, 86, 86, 26, 'PStone', 0)
        shard(A, pv(0, y, 356), pv(4, y, 390), 22, 'PStone', 5, int(y))
    box(A, 0, -94, 6, 14, 140, 270, 'PWood', .05)  # hanging leaf
    for z in (40, 140, 240): box(A, 4, -94, z, 6, 146, 12, 'PIron', .05)
    d.loft(A, [rect(120, 70, 0, 260, 146, 1.2), rect(120, 70, 16, 260, 146, 1.2)], 'PWood')  # fallen leaf
    for x in (60, 150): box(A, x, 70, 16, 10, 150, 5, 'PIron', 1.2)
    for k in range(6): shard(A, pv(random.uniform(-60, 160), random.uniform(-160, 160), 0), pv(random.uniform(-60, 160), random.uniform(-160, 160), 18), random.uniform(12, 22), 'PStone', 5, k)
    done(A)


def glass():  # stained-glass lancet set into a wall face (faces +X)
    random.seed(39); A = new('PGlass')
    box(A, -8, 0, 0, 30, 220, 40, 'PStone', 0)
    for y in (-100, 100): box(A, -8, y, 40, 30, 20, 400, 'PStone', 0)
    arch = [pv(-8, 100 * cos(a), 440 + 110 * sin(a)) for a in [pi * k / 10 for k in range(11)]]
    d.loft(A, [arch, [p + Vector((0, 0, 0)) + pv(0, 0, 18) - pv(0, 0, 0) for p in arch]], 'PStone')
    for row in range(8):
        for col in range(4):
            y = -66 + col * 44; z = 60 + row * 46
            mat = 'PGlassR' if (row + col) % 3 == 0 else 'PGlass'
            box(A, 0, y, z, 4, 40, 42, mat, 0)
    d.loft(A, [poly(60, 470, 12, sx=.05, oy=0), poly(60, 470, 12, sx=.05, ox=2)], 'PGlassR')  # rose
    for z in (60, 245, 430): box(A, 4, 0, z, 6, 186, 5, 'PIron', 0)
    done(A)


def campfire():  # cooking fire: stone ring, embers, spit with a roast, stools
    random.seed(40); A = new('PCampfire')
    for k in range(10):
        a = tau * k / 10
        ball(A, pv(62 * cos(a), 62 * sin(a), 10), 16, 'PStone', 4, (1.2, 1, .8))
    profile(A, 0, 0, [(2, 50), (8, 46), (10, 0.5)], 'PCoal', 12)
    for k in range(6): shard(A, pv(random.uniform(-20, 20), random.uniform(-20, 20), 8), pv(random.uniform(-10, 10), random.uniform(-10, 10), random.uniform(50, 90)), 12, 'PLava', 4, k)
    for y in (-80, 80): cane(A, [pv(0, y - 10, 0), pv(0, y, 70), pv(0, y + 10, 0)], 3, 3, 'PWood', n=4, sides=5)
    cane(A, [pv(0, -90, 68), pv(0, 90, 68)], 2.5, 2.5, 'PIron', n=3, sides=5)
    ball(A, pv(0, 0, 68), 22, 'PCeram', 6, (1, 1.6, .8))
    for a in (.8, 2.6, 4.3): tube(A, 130 * cos(a), 130 * sin(a), 0, 34, 20, 18, 'PWood', 9)
    profile(A, -110, -40, [(0, 22), (30, 30), (44, 26), (46, 1)], 'PIron', 10)  # cauldron
    done(A)


def armour():  # armour stand: cuirass, pauldrons, helm on a post
    random.seed(41); A = new('PArmour')
    box(A, 0, 0, 0, 60, 60, 10, 'PWood', 0)
    tube(A, 0, 0, 10, 190, 4, 4, 'PWood', 6, 0, 2)
    box(A, 0, 0, 150, 10, 90, 8, 'PWood', 0)
    d.loft(A, [poly(30, 90, 10, sy=1.2), poly(34, 130, 10, sy=1.3), poly(30, 162, 10, sy=1.2)], 'PIron')
    for s in (-1, 1): ball(A, pv(0, s * 46, 158), 18, 'PIron', 5, (1, 1.1, .6))
    profile(A, 0, 0, [(176, 15), (190, 18), (205, 17), (214, 10), (216, .5)], 'PIron', 10)
    box(A, 14, 0, 186, 4, 22, 6, 'PCloth', 0)
    d.loft(A, [rect(-6, 0, 90, 8, 60, 0, 1), rect(-10, 0, 40, 8, 70, 0, 1, 6)], 'PCloth')  # tabard
    shard(A, pv(30, -40, 0), pv(26, -44, 130), 5, 'PIron', 4, 2)  # leaning sword
    done(A)


def fountain():  # courtyard fountain: octagonal basin, cracked tiers, water
    random.seed(42); A = new('PFountain')
    profile(A, 0, 0, [(0, 150), (40, 150), (46, 140), (46, 128), (8, 128)], 'PStone', 8)
    profile(A, 0, 0, [(30, 128), (31, 128), (31, .5)], 'PWater', 8)
    tube(A, 0, 0, 0, 120, 22, 18, 'PStone', 8)
    profile(A, 0, 0, [(110, 20), (124, 70), (134, 72), (138, 60), (128, 20)], 'PStone', 8)
    profile(A, 0, 0, [(130, 58), (131, 58), (131, .5)], 'PWater', 8)
    profile(A, 0, 0, [(136, 16), (180, 12), (196, 22), (214, 8), (220, .5)], 'PStone', 8)
    for k in range(4):  # spill sheets from the upper tier
        a = tau * k / 4 + .4
        d.loft(A, [rect(66 * cos(a), 66 * sin(a), 120, 6, 30, a), rect(80 * cos(a), 80 * sin(a), 40, 4, 26, a)], 'PWater')
    shard(A, pv(150, 40, 0), pv(170, 60, 36), 26, 'PStone', 5, 1)  # broken rim chunk
    ball(A, pv(-40, 150, 50), 24, 'PMoss', 5, (1.4, 1, .4))
    done(A)


def waterfall():  # underground fall: water sheet from a wall slot into a churned pool
    random.seed(43); A = new('PFall')
    box(A, -40, 0, 0, 60, 240, 420, 'PStone', 0, .96, 1.0, 10)
    pts = [(0, 400), (24, 300), (38, 200), (46, 100), (52, 6)]
    d.loft(A, [rect(x, 0, z, 6, 150 - z * .08, 0) for x, z in pts], 'PWater')
    profile(A, 70, 0, [(0, 110), (6, 104), (7, 0.5)], 'PWater', 12)
    for k in range(8):
        a = random.uniform(0, tau); r = random.uniform(80, 120)
        ball(A, pv(70 + r * cos(a), r * sin(a), 6), random.uniform(10, 18), 'PStone', 4, (1.2, 1, .7))
    done(A)


def statue():  # guardian statue: hooded warden leaning on a greatsword, on a plinth
    random.seed(44); A = new('PStatue')
    box(A, 0, 0, 0, 130, 130, 50, 'PStone', 0, .94)
    box(A, 0, 0, 50, 110, 110, 14, 'PStone', 0)
    d.loft(A, [poly(46, 64, 10, sy=1.1), poly(40, 140, 10, sy=1.15), poly(36, 210, 10, sy=1.35), poly(26, 262, 10, sy=1.6)], 'PStone')  # robed body
    for s in (-1, 1): ball(A, pv(0, s * 36, 262), 20, 'PStone', 5, (1, 1, .8))
    profile(A, 4, 0, [(266, 14), (284, 22), (300, 21), (318, 12), (326, .5)], 'PStone', 10)  # hood
    box(A, 34, 0, 64, 8, 22, 230, 'PIron', 0, .3)  # blade, point down
    box(A, 34, 0, 290, 8, 72, 10, 'PIron', 0)
    tube(A, 34, 0, 300, 330, 4, 4, 'PIron', 6, 0, 2)
    for s in (-1, 1): cane(A, [pv(0, s * 40, 255), pv(24, s * 22, 300), pv(34, s * 6, 300)], 9, 8, 'PStone', n=5, sides=6)
    ball(A, pv(-30, 50, 120), 20, 'PMoss', 5, (1.4, 1, .5))
    done(A)


def altar():  # broken altar: split slab, candles, corruption roots
    random.seed(45); A = new('PAltar')
    box(A, 0, 0, 0, 260, 160, 30, 'PStone', 0)
    box(A, -40, 0, 30, 150, 110, 70, 'PStone', .04, .96)
    box(A, 70, 10, 30, 90, 110, 52, 'PStone', -.2, .9)
    d.loft(A, [rect(-30, 0, 100, 170, 120, .05), rect(-30, 0, 114, 170, 120, .05)], 'PStone')
    for k in range(7): tube(A, random.uniform(-110, 40), random.uniform(-50, 50), 114, 114 + random.uniform(12, 40), 4, 4, 'PBone', 6, 0, 2)
    for k in range(5):
        a = random.uniform(0, tau)
        cane(A, [pv(70 * cos(a), 70 * sin(a), 110), pv(140 * cos(a), 120 * sin(a), 40), pv(190 * cos(a), 170 * sin(a), 0)], 9, 4, 'PCloth', n=8, sides=5)
    shard(A, pv(-30, 0, 114), pv(-30, 0, 200), 16, 'PGlassR', 5, 7)
    done(A)


for f in (tent, cage, rack, bunk, gold, chains, plank, gateruin, glass, campfire, armour, fountain, waterfall, statue, altar):
    f()
sheet(OBJS, OUT, 'AbbeyProps.blend', per_row=5, spacing=(520, 560), scale=3300, aim=(1040, 560, 160), size=(2000, 1100), eye=(-900, -1900, 1500))
print('ABBEY PROPS DONE', len(OBJS))
