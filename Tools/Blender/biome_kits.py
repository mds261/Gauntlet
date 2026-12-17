"""Biome set pieces: oath shrine, per-biome nests and distant backdrop silhouettes. Original work.

blender --background --factory-startup --python Tools/Blender/biome_kits.py -- <out_dir>
Piece space is what the game places: cm, +X toward the nest or shrine front, Z up, origin on the floor.
  OathBrazier   stepped stone plinth, bronze bowl, iron cradle and a cold crystal flame (all depths)
  TVNestRoots   briar tangle ring with a gap at the opening   TVNestRib  thorn bract (opens with pitch)
  TVNestHeart   red seed-pod cluster in a calyx of thorns
  CENestBase    cracked basalt crust ring, ember seams, chains   CENestRib   iron-banded basalt tooth
  CENestHeart   banded ember core in broken basalt shell
  TVElder       giant twisted thorn tree  (backdrop, scaled 2-3x in game)
  CEChimney     ruined kiln chimney with ember window  (backdrop)
Nest ribs pivot on their base and lean toward +X; the game pitches them open about Y.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import random
from math import sin, cos, pi, tau
import numpy as np
import bpy
from mathutils import Vector
import den_fit as d
import kit_lib
from kit_lib import *

OUT = kit_lib.init(); OBJS = kit_lib.OBJS
V3 = Vector


def poly(r, z, n=8, rot=0.0, sx=1.0, sy=1.0, wobble=0.0, ox=0.0, oy=0.0, rng=None):
    """Ring of n points in piece space around (ox, oy, z)."""
    return [pv(ox + r * sx * (1 + (rng.uniform(-wobble, wobble) if rng else 0)) * cos(rot + tau * k / n),
               oy + r * sy * (1 + (rng.uniform(-wobble, wobble) if rng else 0)) * sin(rot + tau * k / n), z) for k in range(n)]


def new(name): return Asset(name, Frame((0, 0, 0)))


# ---------------------------------------------------------------- oath shrine
def oath_brazier():
    random.seed(5); A = new('OathBrazier')
    loft(A, [poly(62, 0, 8, pi / 8), poly(62, 13, 8, pi / 8), poly(54, 13, 8, pi / 8), poly(54, 26, 8, pi / 8), poly(47, 26, 8, pi / 8), poly(47, 38, 8, pi / 8)], 'OAStone')
    for k in range(8):  # engraved rim studs
        a = tau * (k + .5) / 8; ball(A, pv(58 * cos(a), 58 * sin(a), 13.5), 3.2, 'OABronze', n=4)
    loft(A, [poly(14, 38), poly(11, 50), poly(15, 60)], 'OAIron')
    loft(A, [poly(12, 58), poly(30, 62), poly(42, 74), poly(46, 84), poly(42, 85), poly(34, 74), poly(14, 66)], 'OABronze')
    for k in range(4):  # iron prongs cradling the flame
        a = tau * k / 4 + pi / 4; c, s = cos(a), sin(a)
        cane(A, [pv(46 * c, 46 * s, 44), pv(58 * c, 58 * s, 84), pv(46 * c, 46 * s, 124), pv(22 * c, 22 * s, 152)], 3.4, 1.0, 'OAIron', n=16, sides=5)
    shard(A, pv(0, 0, 80), pv(0, 0, 182), 15, 'OAFlame', 5, 1)
    for k in range(6):
        a = tau * k / 6 + .4; base = pv(14 * cos(a), 14 * sin(a), 80)
        shard(A, base, base + pv(18 * cos(a), 18 * sin(a), random.uniform(44, 84)), random.uniform(6, 9), 'OAFlame', 4, k + 3)
    for k in range(8):
        ball(A, pv(random.uniform(-30, 30), random.uniform(-30, 30), random.uniform(120, 215)), random.uniform(1.6, 2.6), 'OAFlame', n=4)
    done(A)


# ---------------------------------------------------------------- Thornveil nest
def tv_rib():
    random.seed(21); A = new('TVNestRib')
    cane(A, [pv(0, 0, -6), pv(10, 0, 42), pv(34, 0, 92), pv(52, 0, 140)], 7.5, 1.0, 'TVBark', 'TVThorn', 6.5, 2, n=24, sides=7)
    for s in (-1, 1):
        cane(A, [pv(13, 0, 46), pv(15, s * 14, 64), pv(26, s * 21, 90)], 2.6, .4, 'TVThorn', n=10, sides=5)
    ball(A, pv(0, 0, 2), 11, 'TVMoss', stretch=(1.3, 1.1, .5))
    done(A)


def tv_heart():
    random.seed(22); A = new('TVNestHeart')
    ball(A, pv(0, 0, 50), 24, 'TVHip', n=7, stretch=(1, 1, 1.45))  # first slot is the pulsing one
    for k in range(5):
        a = tau * k / 5 + .3; ball(A, pv(30 * cos(a), 30 * sin(a), random.uniform(20, 40)), random.uniform(12, 16), 'TVHip', n=5, stretch=(1, 1, 1.25))
    for k in range(9):
        a = tau * k / 9; c, s = cos(a), sin(a)
        cane(A, [pv(42 * c, 42 * s, -4), pv(46 * c, 46 * s, 36), pv(36 * c, 36 * s, 80), pv(20 * c, 20 * s, 104)], 5.2, .6, 'TVThorn', 'TVBark', 4.0, 2, n=14, sides=5)
    ball(A, pv(0, 0, 0), 38, 'TVMoss', stretch=(1, 1, .18))
    done(A)


def tv_roots():
    random.seed(23); A = new('TVNestRoots')
    loft(A, [poly(150, 0, 18, wobble=.1, rng=random.Random(2)), poly(142, 3, 18, wobble=.1, rng=random.Random(3)), poly(70, 6, 18)], 'TVBark')
    for k in range(18):
        a = random.uniform(40, 320) * pi / 180; r0 = random.uniform(95, 135); r1 = r0 + random.uniform(-45, 45); a2 = a + random.uniform(-.6, .6)
        h = random.uniform(20, 46)
        pts = cane(A, [pv(r0 * cos(a), r0 * sin(a), -6), pv((r0 + r1) * .5 * cos((a + a2) / 2), (r0 + r1) * .5 * sin((a + a2) / 2), h), pv(r1 * cos(a2), r1 * sin(a2), -6)],
                   random.uniform(4.5, 7.5), 2.5, 'TVBark', 'TVThorn', 5.0, 2, n=20)
        dead_leaves(A, pts, 2, 'TVLeaf', 8)
        if k % 3 == 0: hips(A, pts[len(pts) // 2], 'TVHip', 3, 1.8)
    done(A)


# ---------------------------------------------------------------- Cinder nest
def ce_rib():
    random.seed(43); A = new('CENestRib'); rows = []
    for z, x, w, t in ((-6, 0, 21, 13), (22, 5, 19, 12), (56, 15, 17, 10), (88, 27, 14, 8.5), (116, 42, 10, 6), (142, 56, 1.5, 1.5)):
        rows.append([pv(x + dx + random.uniform(-2, 2), dy + random.uniform(-2.5, 2.5), z + random.uniform(-2, 2)) for dx, dy in ((-t, -w), (-t * .2, -w * 1.08), (t, -w), (t * 1.1, 0), (t, w), (-t * .2, w * 1.08), (-t, w), (-t * 1.1, 0))])
    loft(A, rows, 'CEBasalt')
    for s in (-1, 1):  # splintered flanking spurs
        b = pv(8, s * 16, 20); shard(A, b, b + pv(18, s * 12, 52), 6, 'CEBasalt', 4, 80 + s)
    for z, x in ((40, 11), (82, 27)):  # iron bands
        loft(A, [[pv(x + dx, dy, z) for dx, dy in ((-13, -21), (13, -21), (13, 21), (-13, 21))], [pv(x + dx, dy, z + 8) for dx, dy in ((-13, -21), (13, -21), (13, 21), (-13, 21))]], 'CEIron')
    sweep(A, [pv(15, 0, 28), pv(25, 0, 66), pv(40, 0, 104)], ring(1.5, 5), 'CEEmber', scales=[.8, 1.1, .4])
    done(A)


def ce_heart():
    random.seed(41); A = new('CENestHeart')
    ball(A, pv(0, 0, 48), 21, 'CEEmber', n=7, stretch=(1, 1, 1.25))  # first slot is the pulsing one
    for k in range(7):
        a = tau * k / 7 + .2; base = pv(34 * cos(a), 34 * sin(a), 0)
        shard(A, base, pv(22 * cos(a), 22 * sin(a), random.uniform(62, 96)), random.uniform(10, 14), 'CEBasalt', 5, 40 + k)
    loft(A, [poly(32, 34, 12), poly(32, 41, 12)], 'CEIron')
    for k in range(5):
        a = random.uniform(0, tau); ball(A, pv(30 * cos(a), 30 * sin(a), random.uniform(6, 80)), 2.6, 'CEEmber', n=4)
    done(A)


def ce_base():
    random.seed(42); rng = random.Random(42); A = new('CENestBase')
    loft(A, [poly(152, 0, 20, wobble=.09, rng=rng), poly(144, 5, 20, wobble=.09, rng=rng), poly(96, 8, 20, wobble=.05, rng=rng)], 'CEBasalt')
    for k in range(12):  # ember seams radiating from the nest
        a = random.uniform(20, 340) * pi / 180; r0, r1 = random.uniform(70, 90), random.uniform(120, 146)
        sweep(A, [pv(r0 * cos(a), r0 * sin(a), 7.5), pv((r0 + r1) / 2 * cos(a + .12), (r0 + r1) / 2 * sin(a + .12), 7.8), pv(r1 * cos(a + .05), r1 * sin(a + .05), 6)], ring(1.5, 5), 'CEEmber', scales=[1, 1.2, .3])
    teeth = []
    for k in range(10):
        a = (30 + 300 * k / 9 + random.uniform(-9, 9)) * pi / 180; r = random.uniform(112, 140); b = pv(r * cos(a), r * sin(a), 2)
        shard(A, b, b + pv(-10 * cos(a), -10 * sin(a), random.uniform(24, 58)), random.uniform(11, 17), 'CEBasalt', 5, 60 + k); teeth.append(b)
    for i in range(0, len(teeth) - 2, 3):
        d.chain_path(A, teeth[i] + V3((0, 0, 30)), teeth[i + 2] + V3((0, 0, 24)), 12, 'CEIron', pitch=3.2)
    done(A)


# ---------------------------------------------------------------- backdrop silhouettes (instanced far outside the maze)
def tv_elder():
    random.seed(51); A = new('TVElder')
    pts = cane(A, [pv(0, 0, -10), pv(16, 8, 120), pv(-18, -4, 250), pv(8, 10, 360)], 66, 36, 'TVBark', 'TVThorn', 16, 4, n=22, sides=10)
    for k in range(7):  # flared roots
        a = tau * k / 7 + random.uniform(-.2, .2)
        cane(A, [pv(56 * cos(a), 56 * sin(a), 60), pv(120 * cos(a), 120 * sin(a), 14), pv(210 * cos(a + .15), 210 * sin(a + .15), -14)], 26, 6, 'TVBark', n=10, sides=7)
    top = pv(8, 10, 350)
    for k in range(8):  # canopy limbs and hanging briar curtains
        a = tau * k / 8 + random.uniform(-.2, .2); r = random.uniform(190, 280); h = random.uniform(330, 430)
        limb = cane(A, [top, pv(r * .4 * cos(a), r * .4 * sin(a), h + 30), pv(r * cos(a), r * sin(a), h)], 24, 6, 'TVBark', 'TVThorn', 10, 3, n=16, sides=7)
        end = limb[-1]
        for j in range(6):
            o = V3((random.uniform(-18, 18), random.uniform(-18, 18), 0))
            cane(A, [end + o, end + o + V3((random.uniform(-14, 14), random.uniform(-14, 14), -random.uniform(60, 110))), end + o + V3((random.uniform(-20, 20), random.uniform(-20, 20), -random.uniform(150, 250)))], 5, .8, 'TVBark', 'TVThorn', 6, 3, n=9, sides=5)
        dead_leaves(A, limb, 4, 'TVLeaf', 16)
    done(A)


def ce_chimney():
    random.seed(52); rng = random.Random(52); A = new('CEChimney')
    rows = [poly(78, 0, 8, pi / 8, wobble=.05, rng=rng), poly(70, 110, 8, pi / 8, wobble=.05, rng=rng), poly(60, 250, 8, pi / 8, wobble=.06, rng=rng), poly(54, 340, 8, pi / 8, wobble=.07, rng=rng)]
    top = poly(50, 392, 8, pi / 8, wobble=.1, rng=rng)
    top = [p + V3((0, 0, random.uniform(-38, 24))) for p in top]; rows.append(top)
    loft(A, rows, 'CEBasalt')
    for z, r in ((92, 71), (240, 62)):
        loft(A, [poly(r, z, 8, pi / 8), poly(r, z + 10, 8, pi / 8)], 'CEIron')
    # arched ember window in the kiln mouth
    for s in np.linspace(-1, 1, 9):
        sweep(A, [pv(76, s * 22, 18), pv(77, s * 22, 70 - 30 * s * s)], ring(1.6, 4), 'CEEmber')
    for k in range(5):  # fallen masonry and a charred beam
        a = random.uniform(0, tau); b = pv(105 * cos(a), 105 * sin(a), 2)
        shard(A, b, b + pv(random.uniform(-12, 12), random.uniform(-12, 12), random.uniform(18, 40)), random.uniform(14, 24), 'CEBasalt', 5, 70 + k)
    cane(A, [pv(60, -70, 2), pv(20, -30, 60), pv(-40, 10, 150)], 9, 6, 'CEChar', n=10, sides=4)
    ball(A, pv(0, 0, 380), 16, 'CEEmber', n=5, stretch=(1, 1, .5))
    done(A)


oath_brazier()
tv_rib(); tv_heart(); tv_roots()
ce_rib(); ce_heart(); ce_base()
tv_elder(); ce_chimney()
sheet(OBJS, OUT, 'BiomeKits.blend', per_row=5, spacing=(520, 560), scale=2300, aim=(1000, 280, 160), size=(1800, 900))
print('BIOME KITS DONE', len(OBJS))
