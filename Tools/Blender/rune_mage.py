"""Rune Mage kit: a cinder-cult runecaster's iron, leather and robes fitted to the Darkplates witch rest pose.

blender --background --factory-startup --python rune_mage.py -- <darkplates-witch.glb> <out_dir>

Replaces the gold halo, cyan beads and gold hoops in place (same asset names):
RegentCrest3   blackened iron circlet with three flame tines (the Three Fires)   (head)
DiademMage     bronze rune plaque with three bone pips                           (head)
RegentCollar3  flared standing iron-edged collar at the nape                     (spine_03 + 5)
MageCorselet   leather corset with iron ribs and front lacing                    (spine_02)
MageMantle     oxblood stole with bronze rune tablets                            (spine_03 - 2)
MageBelt       belt, sagging chain, grimoire on the left hip, scroll case        (pelvis + 6)
RegentTasset3  robe tassets with iron hem bands (both legs)                      (thigh)
MageGreave     leather wraps + iron shin plate (both legs)                       (calf)
MageCuffL/R    iron bracers with bronze rune bands                               (lowerarm)
MageGuard      layered iron spaulder with bronze studs (both shoulders)          (upperarm + 3)
RegentBoot     leather ankle straps with a buckle (shared by Blade, Archer, Mage) (foot)
AstraTrain3    heavy oxblood cloak, singed hem (skinned)
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from den_fit import *

GLB, OUT = map(Path, sys.argv[sys.argv.index('--') + 1:][:2]); OUT.mkdir(parents=True, exist_ok=True)
RM = 182 / 172
random.seed(13)
load(GLB, hide_slots=('M_Witch_Staff',))
palette({
    'MageIron': ((.05, .05, .055), 1, .45), 'MageBronze': ((.36, .24, .1), 1, .4), 'MageLeather': ((.04, .03, .025), 0, .6),
    'MageRobe': ((.07, .015, .018), 0, .8), 'MageCloak': ((.04, .01, .012), 0, .85), 'MageFray': ((.012, .009, .009), 0, .95),
    'MageParchment': ((.36, .3, .2), 0, .8), 'MageBone': ((.45, .4, .32), 0, .55), 'MageThread': ((.1, .08, .06), 0, .8)})
TORSO = region('pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'clavicle_l', 'clavicle_r')
NECK = region('spine_03', 'neck_01', 'head', 'clavicle_l', 'clavicle_r')
HEAD = region('head', 'neck_01')
HIPS = region('pelvis', 'spine_01', 'thigh_l', 'thigh_r')
BODY = region(); CORE = core_region(); chain(CORE)
D = radians
ths = [tau * k / 48 for k in range(48)]

# ---- corset: leather band, iron ribs, front lacing
s2 = bone('spine_02'); O = Vector((s2.x, s2.y, 0))
A = Asset('MageCorselet', Frame(s2))
cths = [D(a) for a in np.linspace(-125, 125, 54)]
G, Dd = panel(A, TORSO, O, UP, cths, lambda t: 106 + 2.5 * abs(sin(t)), lambda t: 125 - 3 * cos(t), .6, .4, 'MageLeather', rows=12, seam='MageThread')
for j in range(4, 54, 7):
    if abs(j - 26.5) < 3: continue
    sweep(A, [G[i][j] + Dd[i][j] * .75 for i in range(1, 11)], ring(.35, 6), 'MageIron', up=Dd[5][j])
for i in range(1, 11, 2): ball(A, G[i][26] + Dd[i][26] * .4 + LEFT * 1.1, .28, 'MageBronze'); ball(A, G[i][27] + Dd[i][27] * .4 - LEFT * 1.1, .28, 'MageBronze')
lace = [(G[i][25] if i % 2 else G[i][28]) + Dd[i][26] * .7 for i in range(1, 11)]
sweep(A, lace, ring(.12, 5), 'MageThread')
finish(A, OUT)

# ---- flared standing collar at the nape, iron edge
s3 = bone('spine_03'); nk = bone('neck_01'); ON = Vector((nk.x, nk.y, 0))
A = Asset('RegentCollar3', Frame(s3 + UP * 5 / RM))
kths = [D(a) for a in np.linspace(65, 295, 40)]
G, Dd = [], []
for s in np.linspace(0, 1, 7):
    r, d = zip(*[pt(NECK, ON, UP, 142 + 10 * s - 3 * cos(th) ** 2, th, 1.0 + 3.2 * s ** 1.6) for th in kths]); G.append(list(r)); Dd.append(list(d))
band(A, G, Dd, .45, lambda i, j: 'MageRobe')
sweep(A, [p + d * .5 for p, d in zip(G[-1], Dd[-1])], ring(.35, 6), 'MageIron', up=UP, caps=True)
sweep(A, [p + d * .5 for p, d in zip(G[0], Dd[0])], ring(.3, 6), 'MageBronze', up=UP, caps=True)
finish(A, OUT)

# ---- stole: two oxblood strips over the chest, hanging free below the corset, bronze rune tablets
A = Asset('MageMantle', Frame(s3 - UP * 2 / RM))
for side in (1, -1):
    path = [front(NECK if z > 136 else TORSO, side * (5.5 + 3 * (148 - z) / 40), s3.y, z, 1.6 + (.0 if z > 128 else .9)) for z in np.linspace(147, 106, 18)]
    last, n = path[-1]
    path += [(last + n * .25 * k - UP * 4 * k, n) for k in range(1, 7)]
    strap(A, path, 5.2, .3, 'MageRobe')
    for edge in (-1, 1):
        rows = []
        for i, (p, n) in enumerate(path):
            t = (path[min(i + 1, len(path) - 1)][0] - path[max(i - 1, 0)][0]).normalized(); sd = n.cross(t).normalized()
            rows.append(p + sd * edge * 2.55 + n * .3)
        sweep(A, rows, ring(.17, 5), 'MageBronze', up=n)
    p, n = path[-1]; t = (path[-1][0] - path[-2][0]).normalized(); sd = n.cross(t).normalized()
    tab = p + n * .4 + t * 2.5
    plate(A, rrect(5.4, 6.2, 1.0), tab, sd, -t, n, .55, 'MageBronze')
    for k in range(3): ball(A, tab + n * .6 + (sd * cos(D(90 + 120 * k)) - t * sin(D(90 + 120 * k))) * 1.4, .45, 'MageBone')
    for k in range(5): sweep(A, [tab + t * 3.1 + sd * (k - 2) * 1.1, tab + t * (6.2 + .6 * (k % 2)) + sd * (k - 2) * 1.2], ring(.14, 4), 'MageThread', up=n)
finish(A, OUT)

# ---- belt, sagging chain, grimoire, scroll case
pv = bone('pelvis'); OP = Vector((pv.x, pv.y, 0))
A = Asset('MageBelt', Frame(pv + UP * 6 / RM))
G1, D1 = ring_band(A, HIPS, OP, UP, lambda t: 99.5 + 1.2 * sin(t), 3.6, .7, .45, 'MageLeather')
c = (G1[1][0] + G1[2][0]) / 2; d = D1[1][0]; loop_frame(A, c + d * .6, UP, UP.cross(d).normalized(), 4.0, 3.4, 'MageIron', .26)
ja, jb = int((D(-25) % tau) / tau * 48), int((D(-95) % tau) / tau * 48)
pa, pb = G1[1][ja] + D1[1][ja] * 1.0, G1[1][jb] + D1[1][jb] * 1.0
for k in range(15):
    q = pa.lerp(pb, k / 14) - UP * 5 * sin(pi * k / 14) + (D1[1][ja] + D1[1][jb]).normalized() * 1.5 * sin(pi * k / 14)
    e1 = (pb - pa).normalized(); e2 = UP if k % 2 else e1.cross(UP).normalized()
    sweep(A, [q + (e1 * cos(a) * .7 + e2 * sin(a) * .45) for a in np.linspace(0, tau, 11)], ring(.13, 4), 'MageIron', up=e1.cross(e2))
j = int((D(85) % tau) / tau * 48); c = (G1[1][j] + G1[2][j]) / 2; d = D1[1][j]; sd = UP.cross(d).normalized()
book = c + d * 1.0 - UP * 9
plate(A, rrect(8.0, 10.5, .7), book, sd, UP, d, .45, 'MageLeather')
plate(A, rrect(7.4, 9.8, .3), book + d * .45, sd, UP, d, 2.2, 'MageParchment')
plate(A, rrect(8.0, 10.5, .7), book + d * 2.65, sd, UP, d, .45, 'MageLeather')
for x, y in ((-3.6, -4.8), (3.6, -4.8), (-3.6, 4.8), (3.6, 4.8)): ball(A, book + sd * x + UP * y + d * 3.1, .5, 'MageIron')
plate(A, rrect(2.4, 2.4, .5), book + d * 3.1, sd, UP, d, .3, 'MageBronze')
sweep(A, [c + d * .5, book + d * 3.2 + UP * 5.5, book + d * 3.3 + UP * 2], ring(.25, 5), 'MageLeather', up=sd)
j = int((D(205) % tau) / tau * 48); c = (G1[1][j] + G1[2][j]) / 2; d = D1[1][j]
axis = (UP * .92 + d.cross(UP).normalized() * .4).normalized(); base = c + d * 2.4 - UP * 7
sweep(A, [base + axis * h for h in np.linspace(0, 16, 6)], ring(1.6, 10), 'MageLeather', up=d)
for h in (0, 8, 16): sweep(A, [base + axis * (h - .5), base + axis * (h + .5)], ring(1.75, 10), 'MageBronze', up=d)
finish(A, OUT)

# ---- circlet with three flame tines on the helmet
hd = bone('head'); OHd = Vector((hd.x, hd.y, 0))
A = Asset('RegentCrest3', Frame(hd))
zc = lambda th: 167.2 - 2.0 * (1 - cos(th)) / 2
raw = [cast(HEAD, OHd + UP * zc(th), FWD * cos(th) + LEFT * sin(th)) for th in ths]
med = float(np.median([r for r in raw if r is not None]))
rad = [min(r if r is not None else med, med + 1.5) for r in raw]
nrm = [(FWD * cos(th) + LEFT * sin(th)) for th in ths]
G = [[OHd + UP * (zc(th) + dz) + n * (r + .4) for th, r, n in zip(ths, rad, nrm)] for dz in (-.9, .9)]
band(A, G, [nrm, nrm], .5, lambda i, j: 'MageIron', closed=True)
for dz in (-1.0, 1.0): sweep(A, [OHd + UP * (zc(th) + dz) + n * (r + .95) for th, r, n in zip(ths, rad, nrm)] + [OHd + UP * (zc(0) + dz) + nrm[0] * (rad[0] + .95)], ring(.22, 5), 'MageBronze', up=UP, caps=False)
for j, hgt in ((44, 3.6), (0, 5.2), (4, 3.6)):
    b = G[1][j] + nrm[j] * .25
    leaf(A, b - UP * .4, b + UP * hgt + nrm[j] * .5 + LEFT * .3 * sin(j), nrm[j], 2.0 if j else 2.5, 'MageIron', .45)
finish(A, OUT)

# ---- bronze rune plaque with three bone pips
A = Asset('DiademMage', Frame(hd))
p = G[0][0] + nrm[0] * 1.0 - UP * .4
plate(A, [(-1.6, -1.2), (1.6, -1.2), (1.9, .6), (0, 2.2), (-1.9, .6)], p, LEFT, UP, FWD, .35, 'MageBronze')
for k in range(3): ball(A, p + FWD * .4 + (LEFT * cos(D(90 + 120 * k)) + UP * sin(D(90 + 120 * k))) * .85 + UP * .2, .3, 'MageBone')
finish(A, OUT)

# ---- robe tassets (one asset, both legs)
th_l = bone('thigh_l'); LT = region('thigh_l', 'pelvis'); DN = Vector((0, 0, -1))
A = Asset('RegentTasset3', Frame(th_l))
tt = [D(a) for a in np.linspace(-60, 60, 26)]
panel(A, LT, th_l, DN, tt, lambda t: 5, lambda t: 24 + 1.5 * cos(2 * t), .9, .35, 'MageRobe', rows=10, sym=True)
G, Dd = panel(A, LT, th_l, DN, tt, lambda t: 21 + 1.5 * cos(2 * t), lambda t: 23.5 + 1.5 * cos(2 * t), 1.3, .4, 'MageIron', rows=3, sym=True)
for j in (2, 13, 23): ball(A, G[1][j] + Dd[1][j] * .5, .35, 'MageBronze')
G, Dd = cyl(LT, th_l, DN, [7.0, 7.8, 8.6], ths, .45, sym=True); band(A, G, Dd, .3, lambda i, j: 'MageLeather', closed=True)
finish(A, OUT)

# ---- calf wraps + iron shin plate (one asset, both legs)
A = Asset('MageGreave', Frame(bone('calf_l'))); cf, AX = limb('calf_l'); SH = region('calf_l', 'foot_l', *[b.name for b in S['arm'].data.bones if 'calf_twist' in b.name and b.name.endswith('_l')])
spiral(A, SH, cf, AX, 6, 30, 4, 4.4, .25, .3, 'MageLeather', sym=True)
G, Dd = panel(A, SH, cf, AX, [D(a) for a in np.linspace(-45, 45, 16)], lambda t: 8, lambda t: 27, 1.0, .5, 'MageIron', rows=10, sym=True)
for i in (1, 8):
    for j in (1, 14): ball(A, G[i][j] + Dd[i][j] * .6, .3, 'MageBronze')
finish(A, OUT)

# ---- iron bracers with bronze rune bands
for side, fore, name in ((1, 'lowerarm_l', 'MageCuffL'), (-1, 'lowerarm_r', 'MageCuffR')):
    A = Asset(name, Frame(bone(fore))); el, AX = limb(fore)
    FA = region(fore, *[b.name for b in S['arm'].data.bones if 'lowerarm_twist' in b.name and b.name.endswith(fore[-2:])])
    L = (bone(fore, True) - bone(fore)).length + 9
    G, Dd = panel(A, FA, el, AX, [tau * k / 36 for k in range(37)], lambda t: L * .35, lambda t: L * .95, .9, .45, 'MageIron', rows=8)
    for h in (L * .4, L * .9):
        R, Dr = cyl(FA, el, AX, [h - .5, h + .5], ths, 1.45); band(A, R, Dr, .25, lambda i, j: 'MageBronze', closed=True)
    finish(A, OUT)

# ---- layered iron spaulder (one asset, both shoulders; Fit adds 3 up)
ua = bone('upperarm_l'); og = ua + UP * 3 / RM
A = Asset('MageGuard', Frame(og))
spaulder(A, region('upperarm_l', 'clavicle_l', 'upperarm_twist_01_l'), og - UP * 5, [(60, 90, .9, 'MageIron'), (40, 66, 1.3, 'MageIron'), (20, 46, 1.7, 'MageLeather')], 'MageBronze', ridge='MageBronze')
finish(A, OUT)

# ---- leather ankle straps (shared by Blade, Archer and Mage feet)
ft = bone('foot_l'); FT = region('calf_l', *[b.name for b in S['arm'].data.bones if 'calf_twist' in b.name and b.name.endswith('_l')])
A = Asset('RegentBoot', Frame(ft)); _, FA = limb('calf_l')
for h, w in ((3.0, 1.8), (7.5, 1.5)):
    R, Dr = cyl(FT, ft, FA, [-h - w / 2, -h + w / 2], ths, .8, fallback=region('foot_l', 'calf_l')); band(A, R, Dr, .35, lambda i, j: 'MageLeather', closed=True)
    c = (R[0][0] + R[1][0]) / 2; d = Dr[0][0]; loop_frame(A, c + d * .55, UP, LEFT, 1.4, 1.8, 'MageIron', .16)
finish(A, OUT)

# ---- heavy oxblood cloak, singed hem
cape('AstraTrain3', OUT, RM, 146, lambda u: 96 - 8 * u * u, 18, 30,
     lambda s, j, tend: 'MageFray' if s > 1 - .07 / max(tend, .3) else 'MageCloak',
     [(.14, .06), (.1, .05), (.16, .07)], BODY, seed=21, depth=1.0)
qa(OUT, close_z=140)
save_source(OUT, 'RuneMage')
print('MAGE DONE', OUT)
