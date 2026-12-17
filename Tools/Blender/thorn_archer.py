"""Thorn Archer kit: briar warden's leathers fitted to the Grab3D elf rest pose.

blender --background --factory-startup --python thorn_archer.py -- <grab3d-elf.glb> <out_dir>

Replaces the gold antler crown, cyan beads and gold hoops in place (same asset names):
RegentCrest2   twisted bramble circlet with thorns                         (Head + 6)
DiademArcher   bronze leaf brow clasp                                      (Head + 5)
ArcherCorselet tan jerkin with leaf-cut hem + left-breast archer's guard   (Spine02)
RegentCollar2  quiver strap, left shoulder to right hip, leaf buckle       (Spine02 + 5)
ArcherMantle   moss cowl with leaf-cut drape                               (Spine01 - 2)
ArcherBelt     belt, pouches, leaf charms                                  (Hips + 6)
RegentTasset2  leaf-cut thigh tassets (both legs)                          (UpLeg)
ArcherGreave   laced shin guards (both legs)                               (Leg)
ArcherCuffL    long bow-arm bracer, laced; ArcherCuffR shooting cuff       (ForeArm)
ArcherGuard    leaf-layered spaulder (both shoulders, code-placed)
AstraTrain2    moss cloak with a leaf-cut hem (skinned)
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from den_fit import *

GLB, OUT = map(Path, sys.argv[sys.argv.index('--') + 1:][:2]); OUT.mkdir(parents=True, exist_ok=True)
RA = 182 / 172
random.seed(7)
load(GLB, hide_slots=('Stained_Yew', 'Waxed_Linen', 'Oxhide', 'Tarnished_Bronze'))
palette({
    'ArcherLeather': ((.09, .06, .035), 0, .55), 'ArcherBark': ((.035, .024, .015), 0, .6), 'ArcherMoss': ((.022, .04, .024), 0, .85),
    'ArcherCloak': ((.018, .03, .02), 0, .85), 'ArcherFray': ((.01, .014, .01), 0, .95), 'ArcherBronze': ((.35, .24, .12), 1, .45),
    'ArcherAntler': ((.42, .37, .29), 0, .55), 'ArcherThread': ((.1, .085, .06), 0, .8), 'ArcherThorn': ((.025, .02, .014), 0, .7)})
TORSO = region('Hips', 'Spine02', 'Spine01', 'Spine', 'neck', 'LeftShoulder', 'RightShoulder')
NECK = region('Spine01', 'Spine', 'neck', 'Head', 'LeftShoulder', 'RightShoulder')
HEAD = region('Head', 'neck', 'head_end', 'headfront')
HIPS = region('Hips', 'Spine02', 'LeftUpLeg', 'RightUpLeg')
BODY = region(); CORE = core_region(); chain(CORE)
D = radians
ths = [tau * k / 48 for k in range(48)]
leafcut = lambda base, amp, k: (lambda th: base - amp * abs(sin(k * th)))

# ---- jerkin with leaf-cut hem, archer's guard on the left breast
sp2 = bone('Spine02'); O = Vector((sp2.x, sp2.y, 0))
A = Asset('ArcherCorselet', Frame(sp2))
panel(A, TORSO, O, UP, [D(a) for a in np.linspace(-115, 115, 52)], leafcut(107, 2.5, 9), lambda t: 127 - 2 * cos(t), .55, .35, 'ArcherLeather', seam='ArcherThread')
G, Dd = panel(A, TORSO, O, UP, [D(a) for a in np.linspace(10, 75, 18)], lambda t: 118 + .03 * np.degrees(t), lambda t: 131.5 - .04 * np.degrees(t), 1.0, .45, 'ArcherBark', rows=8, seam='ArcherThread')
for i in (1, 6):
    for j in (1, 16): ball(A, G[i][j] + Dd[i][j] * .5, .32, 'ArcherBronze')
lace = [pt(TORSO, O, UP, 108 + 1.1 * k, D(-118 + (4 if k % 2 else -4)), .95) for k in range(17)]
sweep(A, [p for p, d in lace], ring(.13, 5), 'ArcherThread')
finish(A, OUT)

# ---- quiver strap: left shoulder to right hip, bronze leaf buckle, two fletching tokens
A = Asset('RegentCollar2', Frame(sp2 + UP * 5 / RA))
path = [front(TORSO, 11 - 24 * s, sp2.y, 136 - 33 * s, 1.45) for s in np.linspace(0, 1, 26)]
rows = strap(A, path, 3.0, .45, 'ArcherBark', seam='ArcherThread')
p, n = path[11]; t = (path[12][0] - p).normalized(); sd = n.cross(t).normalized()
loop_frame(A, p + n * .7, t, sd, 3.6, 2.8, 'ArcherBronze', .22)
leaf(A, p + n * .9 - t * 1.5, p + n * .9 + t * 3.0, n, 2.4, 'ArcherBronze', .3, vein='ArcherBronze')
charms(A, p + n * .8 - sd * 1.6 + t * .5, n, ('ArcherThread', 'ArcherAntler'), 2, kind='leaf')
finish(A, OUT)

# ---- moss cowl with a leaf-cut drape over chest and back (kept high at the arm roots)
sp1 = bone('Spine01'); nk = bone('neck'); ON = Vector((nk.x, nk.y, 0))
A = Asset('ArcherMantle', Frame(sp1 - UP * 2 / RA))
for k in range(2):
    G, Dd = [], []
    for s in np.linspace(0, 1, 5):
        r, d = zip(*[pt(NECK, ON, UP, 138.5 + 2.4 * k - 2 + 4 * s, th, 1.3 + .6 * k + .3 * sin(5 * th + k)) for th in ths]); G.append(list(r)); Dd.append(list(d))
    band(A, G, Dd, .45, lambda i, j: 'ArcherMoss', closed=True)
drape = lambda th: 127.5 + 7.5 * sin(th) ** 2 - 2.6 * abs(sin(7 * th))
G, Dd = panel(A, NECK, ON, UP, ths + [ths[0]], drape, lambda th: 138, 2.1, .4, 'ArcherMoss', rows=7)
finish(A, OUT)

# ---- belt, pouches, leaf charms
hp = bone('Hips'); OH = Vector((hp.x, hp.y, 0))
A = Asset('ArcherBelt', Frame(hp + UP * 6 / RA))
G1, D1 = ring_band(A, HIPS, OH, UP, lambda t: 101.5 + .8 * sin(t), 3.0, .6, .4, 'ArcherBark')
c = (G1[1][0] + G1[2][0]) / 2; d = D1[1][0]; loop_frame(A, c + d * .6, UP, UP.cross(d).normalized(), 3.4, 3.0, 'ArcherBronze', .22)
leaf(A, c + d * .9 - UP * .2 + UP.cross(d) * -1.2, c + d * .9 + UP.cross(d) * 1.6, d, 1.8, 'ArcherBronze', .25, vein='ArcherBronze')
for deg in (-60, 140, 60):
    j = int((D(deg) % tau) / tau * 48); c = (G1[1][j] + G1[2][j]) / 2; d = D1[1][j]; sd = UP.cross(d).normalized()
    plate(A, rrect(6.0, 7.5, 1.4), c + d * .4 - UP * 2.8, sd, UP, d, 2.8, 'ArcherLeather')
    plate(A, [(x, y) for x, y in rrect(6.5, 4.0, 1.2)], c + d * 3.15 - UP * .4, sd, UP, d, .45, 'ArcherBark')
    ball(A, c + d * 3.7 - UP * 1.2, .4, 'ArcherBronze')
j = int((D(-25) % tau) / tau * 48); charms(A, G1[0][j] + D1[0][j] * .8, D1[0][j], ('ArcherThread', 'ArcherMoss'), 3, kind='leaf')
finish(A, OUT)

# ---- bramble circlet with thorns (radii clamped so the long ears do not bend it)
hd = bone('Head'); OHd = Vector((hd.x, hd.y, 0))
A = Asset('RegentCrest2', Frame(hd + UP * 6 / RA))
zc = lambda th: 163.5 - 2.2 * (1 - cos(th)) / 2
raw = [cast(HEAD, OHd + UP * zc(th), FWD * cos(th) + LEFT * sin(th)) for th in ths]
med = float(np.median([r for r in raw if r is not None]))
rad = [min(r if r is not None else med, med + 1.2) for r in raw]
pts = [OHd + UP * zc(th) + (FWD * cos(th) + LEFT * sin(th)) * (r + .5) for th, r in zip(ths, rad)]
nrm = [(FWD * cos(th) + LEFT * sin(th)) for th in ths]
for ph in (0, pi):
    strand = []
    for k in range(97):
        th = tau * k / 96; i = k % 48; a = ph + 6 * th
        strand.append(pts[i] + nrm[i] * .32 * cos(a) + UP * .32 * sin(a))
    sweep(A, strand, ring(.3, 6), 'ArcherThorn', up=UP, caps=False)
thorns(A, pts, nrm, 'ArcherThorn', every=3, length=1.3, r=.22)
finish(A, OUT)

# ---- bronze leaf brow clasp
A = Asset('DiademArcher', Frame(hd + UP * 5 / RA))
p = pts[0] + nrm[0] * .5
leaf(A, p - UP * 1.4, p + UP * 2.8 + LEFT * .5, FWD, 2.2, 'ArcherBronze', .3, vein='ArcherBronze')
leaf(A, p - UP * .8, p + UP * 1.4 + LEFT * 2.2, FWD, 1.4, 'ArcherBronze', .25)
leaf(A, p - UP * .8, p + UP * 1.4 - LEFT * 2.2, FWD, 1.4, 'ArcherBronze', .25)
ball(A, p - UP * 1.2 + FWD * .3, .5, 'ArcherAntler')
finish(A, OUT)

# ---- leaf-cut thigh tassets (one asset, both legs)
ul = bone('LeftUpLeg'); LT = region('LeftUpLeg', 'Hips'); DN = Vector((0, 0, -1))
A = Asset('RegentTasset2', Frame(ul))
tt = [D(a) for a in np.linspace(-55, 55, 26)]
panel(A, LT, ul, DN, tt, lambda t: 6, lambda t: 15 + 1.6 * abs(sin(4 * t)), .7, .35, 'ArcherLeather', rows=8, sym=True, seam='ArcherThread')
panel(A, LT, ul, DN, tt, lambda t: 13, lambda t: 21.5 + 2.2 * abs(sin(5 * t)), 1.15, .35, 'ArcherBark', rows=8, sym=True)
G, Dd = cyl(LT, ul, DN, [8.0, 8.8, 9.6], ths, .45, sym=True); band(A, G, Dd, .3, lambda i, j: 'ArcherBark', closed=True)
finish(A, OUT)

# ---- laced shin guards (one asset, both legs)
kn = bone('LeftLeg'); SH = region('LeftLeg'); KN = region('LeftLeg', 'LeftUpLeg')
A = Asset('ArcherGreave', Frame(kn)); kn, AX = limb('LeftLeg'); SH = region('LeftLeg', 'LeftFoot')
G, Dd = panel(A, SH, kn, AX, [D(a) for a in np.linspace(-70, 70, 22)], lambda t: 4, lambda t: 30, .6, .4, 'ArcherLeather', rows=12, sym=True, seam='ArcherThread')
panel(A, KN, kn, AX, [D(a) for a in np.linspace(-50, 50, 18)], lambda t: -4 - 1.2 * cos(2 * t), lambda t: 5, 1.0, .4, 'ArcherBark', rows=6, sym=True)
for h in (9, 17, 25):
    R, Dr = cyl(SH, kn, AX, [h - .7, h + .7], ths, .95, sym=True); band(A, R, Dr, .25, lambda i, j: 'ArcherBark', closed=True)
finish(A, OUT)

# ---- bracers: long laced bow-arm bracer (left), short shooting cuff (right)
for side, fore, name, lo, hi in ((1, 'LeftForeArm', 'ArcherCuffL', 2, 21), (-1, 'RightForeArm', 'ArcherCuffR', 12, 21)):
    A = Asset(name, Frame(bone(fore))); el, AX = limb(fore); FA = region(fore)
    _, U, V = basis(AX); inner = -LEFT * side; tc = atan2(inner.dot(V), inner.dot(U))
    G, Dd = panel(A, FA, el, AX, [tc + pi + D(a) for a in np.linspace(-150, 150, 30)], lambda t: lo, lambda t: hi, .6, .4, 'ArcherLeather', rows=9, seam='ArcherThread')
    lace = [pt(FA, el, AX, lo + 1 + (hi - lo - 2) * k / 13, tc + (D(16) if k % 2 else -D(16)), .9)[0] for k in range(14)]
    sweep(A, lace, ring(.12, 5), 'ArcherThread')
    if side > 0: leaf(A, G[4][15] + Dd[4][15] * .5, G[7][15] + Dd[7][15] * .5, Dd[5][15], 2.0, 'ArcherBronze', .3, vein='ArcherBronze')
    finish(A, OUT)

# ---- leaf-layered spaulder (code-placed at each shoulder)
la = bone('LeftArm'); og = la + LEFT * 1.5 + UP * 3.7
A = Asset('ArcherGuard', Frame(og))
spaulder(A, region('LeftArm', 'LeftShoulder'), og - UP * 5, [(62, 90, .7, 'ArcherBark'), (42, 68, 1.05, 'ArcherLeather'), (24, 48, 1.4, 'ArcherMoss')], 'ArcherBronze', scallop=9, lobes=8)
finish(A, OUT)

# ---- moss cloak, leaf-cut hem
cape('AstraTrain2', OUT, RA, 146, lambda u: 88 - 6 * u * u, 16, 27,
     lambda s, j, tend: 'ArcherFray' if s > 1 - .05 / max(tend, .3) else 'ArcherCloak',
     [(.12, .08), (.1, .06)], BODY, seed=9, depth=.9, hem=lambda u: .05 * abs(sin(7 * pi * u)))
qa(OUT, close_z=140)
save_source(OUT, 'ThornArcher')
print('ARCHER DONE', OUT)
