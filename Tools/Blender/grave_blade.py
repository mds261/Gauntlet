"""Grave Blade kit: tomb-robber leathers fitted to the Grab3D rogue rest pose.

blender --background --factory-startup --python grave_blade.py -- <grab3d-rogue.glb> <out_dir>

Replaces the Blade's chrome hoops, glowing beads and horned plates in place (same asset names):
BladeCorselet  asymmetric charcoal + oxblood leather panels, stitched, side lacing   (Spine02)
RegentCollar1  baldric with three throwing-knife sheaths, silver buckle, bone charms  (Spine02 + 5)
BladeMantle    burgundy neck wrap with a tattered front-left tail                     (Spine01 - 2)
BladeBelt      two belts, buckles, three pouches, bone charm                          (Hips + 6)
BladeVeil      burgundy face wrap tucked under the hood                               (Head + 1)
RegentCrest1   knuckle-bone talisman on the hood                                      (Head)
DiademBlade    silver coffin brooch with a closed eye, the burial cult's mark         (Head)
RegentTasset1  layered thigh tassets + strap (symmetric, both legs)                   (UpLeg)
BladeGreave    linen shin wraps + knee guard (symmetric, both legs)                   (Leg)
BladeCuffL/R   forearm wraps + oxblood bracer with silver studs                        (ForeArm)
BladeGuard     low layered leather spaulder with a bone ridge (both shoulders)        (code-placed)
AstraTrain1    asymmetric tattered charcoal cloak, long on the left (skinned)
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from den_fit import *

GLB, OUT = map(Path, sys.argv[sys.argv.index('--') + 1:][:2]); OUT.mkdir(parents=True, exist_ok=True)
RB = 182 / 178  # game scales the 178 cm rogue to 182 actor units
random.seed(11)
load(GLB, hide_slots=('Oxhide', 'Tarnished_Bronze', 'Blackened_Steel', 'Honed_Steel'))
palette({
    'BladeLeather': ((.03, .027, .026), 0, .55), 'BladeOxblood': ((.11, .02, .025), 0, .6),
    'BladeWrap': ((.09, .02, .024), 0, .85), 'BladeLinen': ((.12, .11, .1), 0, .9),
    'BladeCloak': ((.025, .024, .026), 0, .85), 'BladeFray': ((.012, .011, .012), 0, .95),
    'BladeSilver': ((.6, .6, .62), 1, .35), 'BladeBone': ((.45, .39, .3), 0, .55), 'BladeThread': ((.12, .1, .08), 0, .8)})
TORSO = region('Hips', 'Spine02', 'Spine01', 'Spine', 'neck', 'LeftShoulder', 'RightShoulder')
NECK = region('Spine01', 'Spine', 'neck', 'Head', 'LeftShoulder', 'RightShoulder')
HEAD = region('Head', 'neck')
HIPS = region('Hips', 'Spine02', 'LeftUpLeg', 'RightUpLeg')
BODY = region()
CORE = region(*[b.name for b in S['arm'].data.bones if not any(k in b.name for k in ('Arm', 'Hand'))])
D = radians
def pt(bvh, O, Ax, h, th, off, ref=FWD, inside=False, sym=False):
    try: G, Dd = cyl(bvh, O, Ax, [h], [th], off, ref, inside, sym, fallback=CORE)
    except RuntimeError: G, Dd = cyl(BODY, O, Ax, [h], [th], off, ref, True, sym)  # armpits: first wall out from the axis
    return G[0][0], Dd[0][0]
def nearest_n(p): return BODY.find_nearest(Vector(p))[1]
def panel(A, bvh, O, Ax, ths, lo, hi, off, thick, mat, rows=10, ref=FWD, sym=False, seams=True, inside=False):
    G, Dd = [], []
    for s in np.linspace(0, 1, rows):
        r, d = zip(*[pt(bvh, O, Ax, lo(th) + s * (hi(th) - lo(th)), th, off, ref, inside, sym) for th in ths]); G.append(list(r)); Dd.append(list(d))
    band(A, G, Dd, thick, lambda i, j: mat)
    if seams:
        for k in (0, -1):
            stitches(A, [p + d * thick for p, d in zip(G[k], Dd[k])], Dd[k], 'BladeThread')
    return G, Dd
def rrect(w, h, r, n=4):
    out = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, pi / 2), (-w / 2 + r, -h / 2 + r, pi), (w / 2 - r, -h / 2 + r, 1.5 * pi)):
        out += [(cx + r * cos(a0 + a), cy + r * sin(a0 + a)) for a in np.linspace(0, pi / 2, n)]
    return out
def loop_frame(A, c, e1, e2, w, h, mat, r=.2):
    pts = [c + e1 * x + e2 * y for x, y in rrect(w, h, min(w, h) * .2, 3)]
    sweep(A, pts + pts[:1], ring(r, 6), mat, up=e1.cross(e2))
def charms(A, top, out, count=3):
    for k in range(count):
        s = top + LEFT * (k - (count - 1) / 2) * .9; e = s - UP * (3.5 + 1.6 * k) + out * .5
        sweep(A, [s, s.lerp(e, .5) + out * .2, e], ring(.1, 4), 'BladeThread')
        capsule(A, e, e - UP * (2.0 + .4 * k) + out * .2, .45, 'BladeBone')
placed = []

# ---- corselet: asymmetric layered leather over the coat, stitched, laced on the right side
sp2 = bone('Spine02'); O = Vector((sp2.x, sp2.y, 0))
A = Asset('BladeCorselet', Frame(sp2))
panel(A, TORSO, O, UP, [D(a) for a in np.linspace(-100, 85, 44)], lambda t: 109 + .02 * np.degrees(t), lambda t: 128 - .05 * np.degrees(t), .5, .35, 'BladeLeather')
G, Dd = panel(A, TORSO, O, UP, [D(a) for a in np.linspace(-95, 75, 38)], lambda t: 112.5 + .09 * np.degrees(t), lambda t: 119.5 + .09 * np.degrees(t), .95, .35, 'BladeOxblood', rows=6)
for j in (0, -1): ball(A, G[3][j] + Dd[3][j] * .55, .38, 'BladeSilver')
lace = [pt(TORSO, O, UP, 110 + 1.1 * k, D(-100 + (4 if k % 2 else -4)), 1.0) for k in range(16)]
sweep(A, [p for p, d in lace], ring(.13, 5), 'BladeThread')
placed.append(finish(A, OUT))

# ---- baldric: right shoulder to left hip, three knife sheaths, buckle, bone charms
A = Asset('RegentCollar1', Frame(sp2 + UP * 5 / RB))
def front(x, z, off):
    o = Vector((x, sp2.y, z)); r = next(r for r in (cast(TORSO, o, FWD), cast(CORE, o, FWD), cast(BODY, o, FWD, True), 12.0) if r is not None)
    p = o + FWD * r; n = nearest_n(p)
    if n.dot(FWD) < 0: n = -n
    return p + n * off, n
path = [front(-11 + 25 * s, 139 - 36 * s, 1.5) for s in np.linspace(0, 1, 26)]
rows = []
for i, (p, n) in enumerate(path):
    t = (path[min(i + 1, 25)][0] - path[max(i - 1, 0)][0]).normalized(); sd = n.cross(t).normalized()
    rows.append([p - sd * 1.7, p - sd * 1.7 + n * .45, p + sd * 1.7 + n * .45, p + sd * 1.7])
loft(A, rows, 'BladeLeather')
stitches(A, [r[1] + (r[2] - r[1]) * .08 for r in rows], [n for p, n in path], 'BladeThread')
for s in (.12, .25, .38):
    i = int(s * 25); p, n = path[i]; t = (path[i + 1][0] - p).normalized(); sd = n.cross(t).normalized()
    ax = (sd * .92 + t * .38).normalized(); ay = n.cross(ax); o = p + n * .45
    plate(A, [(-3, -1.2), (6, -.7), (7.3, 0), (6, .7), (-3, 1.2)], o, ax, ay, n, 1.1, 'BladeLeather')
    sweep(A, [o + ax * -3.3 + n * .55, o + ax * -2.6 + n * .55], ring(1.0, 8), 'BladeSilver', up=n)
    capsule(A, o + ax * -3.2 + n * .55, o + ax * -6.6 + n * .55, .5, 'BladeBone')
    ball(A, o + ax * -7.0 + n * .55, .5, 'BladeSilver')
p, n = path[16]; t = (path[17][0] - p).normalized(); sd = n.cross(t).normalized()
loop_frame(A, p + n * .7, t, sd, 4.2, 3.0, 'BladeSilver', .24)
charms(A, p + n * .7 - sd * 1.6, n)
placed.append(finish(A, OUT))

# ---- neck wrap with a tattered front-left tail
sp1 = bone('Spine01'); nk = bone('neck'); ON = Vector((nk.x, nk.y, 0))
A = Asset('BladeMantle', Frame(sp1 - UP * 2 / RB))
ths = [D(a) for a in np.linspace(0, 360, 49)[:-1]]
for k in range(2):
    G, Dd = [], []
    for s in np.linspace(0, 1, 5):
        r, d = zip(*[pt(NECK, ON, UP, 141.0 + 2.6 * k + 1.4 * sin(th + 1.7 * k) - 2.1 + 4.2 * s, th, 1.4 + .7 * k + .35 * sin(6 * th + k)) for th in ths]); G.append(list(r)); Dd.append(list(d))
    band(A, G, Dd, .45, lambda i, j: 'BladeWrap', closed=True)
placed.append(finish(A, OUT))

# ---- belts, buckles, pouches, charm
hp = bone('Hips'); OH = Vector((hp.x, hp.y, 0))
A = Asset('BladeBelt', Frame(hp + UP * 6 / RB))
def belt(zc, height, off, thick, mat):
    G, Dd = [], []
    for s in np.linspace(0, 1, 4):
        r, d = zip(*[pt(HIPS, OH, UP, zc(th) - height / 2 + height * s, th, off) for th in ths]); G.append(list(r)); Dd.append(list(d))
    band(A, G, Dd, thick, lambda i, j: mat, closed=True); return G, Dd
G1, D1 = belt(lambda t: 102.5 + .6 * sin(t), 3.2, .6, .4, 'BladeLeather')
G2, D2 = belt(lambda t: 97.5 + 3.2 * sin(t + .6), 2.4, 1.1, .4, 'BladeOxblood')
for G, Dd, j in ((G1, D1, 3), (G2, D2, int(((-pi / 2 - .6) % tau) / tau * 48))):
    c = (G[1][j] + G[2][j]) / 2; d = Dd[1][j]; loop_frame(A, c + d * .6, UP, UP.cross(d).normalized(), 3.6, 3.0, 'BladeSilver', .22)
for deg in (-70, 150, 45):
    j = int((D(deg) % tau) / tau * 48); c = (G1[1][j] + G1[2][j]) / 2; d = D1[1][j]; sd = UP.cross(d).normalized()
    plate(A, rrect(6.5, 8, 1.4), c + d * .4 - UP * 3, sd, UP, d, 3.0, 'BladeLeather')
    plate(A, rrect(7.0, 4.4, 1.2), c + d * 3.35 - UP * .4, sd, UP, d, .45, 'BladeOxblood')
    ball(A, c + d * 3.9 - UP * 1.3, .42, 'BladeSilver')
j = int((D(60) % tau) / tau * 48); charms(A, G1[0][j] + D1[0][j] * .8, D1[0][j])
placed.append(finish(A, OUT))

# ---- face wrap: cloth hung from the nose bridge, falling straight below it, tucked into the hood sides
hd = bone('Head'); OHd = Vector((hd.x, hd.y - .8, 0))
A = Asset('BladeVeil', Frame(hd + UP * 1 / RB))
_, U, V = basis(UP, FWD); G, Dd = [], []; rf_max = 0
for z in np.linspace(160, 151.5, 12):
    o = OHd + UP * z
    rf = max(x for x in (cast(HEAD, o, FWD), 8.0) if x is not None); rf_max = max(rf_max, rf)
    rs = min(x for x in (cast(HEAD, o, (FWD + LEFT * 1.4).normalized()), cast(HEAD, o, (FWD - LEFT * 1.4).normalized()), 8.0) if x is not None)
    row, drow = [], []
    for a in np.linspace(-100, 100, 34):
        th = radians(a); d = U * cos(th) + V * sin(th); k = abs(a) / 100
        r = (rf_max + .7) * (1 - k ** 2) + (rs + .2) * k ** 2 - .9 * k ** 6 + .18 * sin(z * 1.9 + a * .05)
        row.append(o + d * r); drow.append(d)
    G.append(row); Dd.append(drow)
band(A, G, Dd, .25, lambda i, j: 'BladeWrap')
stitches(A, [p + d * .25 for p, d in zip(G[0], Dd[0])], Dd[0], 'BladeThread')
placed.append(finish(A, OUT))
# ---- knuckle-bone talisman on the hood
A = Asset('RegentCrest1', Frame(hd))
c = Vector((hd.x, hd.y, 160)); d = (LEFT * .85 + FWD * .35 + UP * .1).normalized(); P = c + d * (cast(HEAD, c, d) + .4)
e1 = d.cross(UP).normalized(); e2 = d.cross(e1)
sweep(A, [P + (e1 * cos(a) + e2 * sin(a)) * .7 for a in np.linspace(0, tau, 13)], ring(.15, 6), 'BladeSilver', up=d)
cord = [P, P - UP * 2 + d * .3, P - UP * 5 + d * .6, P - UP * 8 + d * .8]
sweep(A, cord, ring(.1, 4), 'BladeThread', up=d)
capsule(A, P - UP * 2.3 + d * .35, P - UP * 4.4 + d * .5, .48, 'BladeBone')
ball(A, P - UP * 4.9 + d * .55, .32, 'BladeSilver')
capsule(A, P - UP * 5.3 + d * .6, P - UP * 7.3 + d * .75, .42, 'BladeBone')
capsule(A, P - UP * 8 + d * .8, P - UP * 10.6 + d * 1.2, .34, 'BladeBone', knuckle=.05)
placed.append(finish(A, OUT))

# ---- coffin brooch with a closed eye at the throat
A = Asset('DiademBlade', Frame(hd))
o = Vector((hd.x, hd.y, 149.0)); P = o + FWD * (cast(NECK, o, FWD) + .25)
coffin = [(-.9, -2.6), (.9, -2.6), (1.5, .9), (.7, 2.6), (-.7, 2.6), (-1.5, .9)]
plate(A, coffin, P, LEFT, UP, FWD, .35, 'BladeSilver')
sweep(A, [P + FWD * .35 + LEFT * x + UP * y for x, y in coffin + coffin[:1]], ring(.12, 5), 'BladeSilver', up=FWD)
lid = [P + FWD * .42 + LEFT * x + UP * (.3 - .35 * (1 - (x / .9) ** 2)) for x in np.linspace(-.9, .9, 9)]
sweep(A, lid, ring(.09, 4), 'BladeBone', up=FWD)
for x in np.linspace(-.6, .6, 5): sweep(A, [P + FWD * .42 + LEFT * x + UP * (.3 - .35 * (1 - (x / .9) ** 2)), P + FWD * .42 + LEFT * x * 1.1 + UP * (-.35 - .35 * (1 - (x / .9) ** 2))], ring(.06, 4), 'BladeBone', up=FWD)
placed.append(finish(A, OUT))

# ---- thigh tassets (one asset, both legs: symmetric radii)
ul = bone('LeftUpLeg'); LT = region('LeftUpLeg', 'Hips')
A = Asset('RegentTasset1', Frame(ul)); DN = Vector((0, 0, -1))
tt = [D(a) for a in np.linspace(-50, 50, 24)]
panel(A, LT, ul, DN, tt, lambda t: 6, lambda t: 15, .7, .35, 'BladeLeather', rows=8, sym=True)
G, Dd = panel(A, LT, ul, DN, tt, lambda t: 12.5, lambda t: 21 + 1.2 * cos(3 * t), 1.15, .35, 'BladeOxblood', rows=8, sym=True)
G, Dd = cyl(LT, ul, DN, [8.4, 9.2, 10.0], ths, .45, sym=True)
band(A, G, Dd, .3, lambda i, j: 'BladeLeather', closed=True)
for j in (2, 21):
    p, d = pt(LT, ul, DN, 7, tt[j], 1.05, sym=True); ball(A, p + d * .1, .33, 'BladeSilver')
placed.append(finish(A, OUT))

# ---- shin wraps and knee guard (one asset, both legs)
kn = bone('LeftLeg'); SH = region('LeftLeg'); KN = region('LeftLeg', 'LeftUpLeg')
A = Asset('BladeGreave', Frame(kn)); AX = Vector((0, 5.2, -38.4)).normalized()
spiral(A, SH, kn, AX, 3, 17, 3, 4.6, .25, .3, 'BladeLinen', sym=True)
G, Dd = cyl(SH, kn, AX, [1.8, 2.6], ths, .55, sym=True); band(A, G, Dd, .3, lambda i, j: 'BladeWrap', closed=True)
G, Dd = panel(A, KN, kn, AX, [D(a) for a in np.linspace(-50, 50, 20)], lambda t: -4 - 1.2 * cos(2 * t), lambda t: 5.5, .95, .4, 'BladeLeather', rows=7, sym=True)
for j in (1, -2): ball(A, G[3][j] + Dd[3][j] * .55, .32, 'BladeSilver')
placed.append(finish(A, OUT))

# ---- forearm wraps and oxblood bracers
for side, fore, name in ((1, 'LeftForeArm', 'BladeCuffL'), (-1, 'RightForeArm', 'BladeCuffR')):
    el = bone(fore); AX = bone(fore, tail=True) - el; FA = region(fore)
    A = Asset(name, Frame(el))
    _, U, V = basis(AX); out = LEFT * side; tc = atan2(out.dot(V), out.dot(U))
    spiral(A, FA, el, AX, 3, 19, 3.5, 4.2, .25, .3, 'BladeLinen', phase=tc)
    G, Dd = panel(A, FA, el, AX, [tc + D(a) for a in np.linspace(-65, 65, 20)], lambda t: 7, lambda t: 19.5, .65, .35, 'BladeOxblood', rows=8)
    for i in (2, 4, 6): ball(A, G[i][10] + Dd[i][10] * .55, .36, 'BladeSilver')
    placed.append(finish(A, OUT))

# ---- low layered spaulder (code-placed at each shoulder; mirror-symmetric radii)
la = bone('LeftArm'); og = la + LEFT * 1.5 + UP * 3.7; C = og - UP * 5; SHO = region('LeftArm', 'LeftShoulder')
A = Asset('BladeGuard', Frame(og))
azs = [D(a) for a in np.linspace(0, 360, 41)[:-1]]
def dome(el, az):
    d = FWD * cos(el) * cos(az) + LEFT * cos(el) * sin(az) + UP * sin(el)
    m = Vector((-d.x, d.y, d.z))
    rs = [x for x in (cast(SHO, C, d), cast(SHO, C, m)) if x is not None]
    return C + d * (max(rs) if rs else 9.0), d
for (e0, e1, off, mat) in ((60, 90, .75, 'BladeLeather'), (40, 66, 1.1, 'BladeOxblood'), (20, 46, 1.45, 'BladeLeather')):
    G, Dd = [], []
    for el in np.linspace(D(e0), D(e1), 6):
        r, d = zip(*[dome(el, az) for az in azs]); G.append([p + dd * off for p, dd in zip(r, d)]); Dd.append(list(d))
    band(A, G, Dd, .4, lambda i, j: mat, closed=True)
    for j in range(0, 40, 5): ball(A, G[0][j] + Dd[0][j] * .55, .3, 'BladeSilver')
ridge = [dome(D(e), az) for e, az in [(55, 0), (70, 0), (85, 0), (85, pi), (70, pi), (55, pi)]]
ridge = [p + d * 2.1 for p, d in ridge]
for a, b in zip(ridge, ridge[1:]): capsule(A, a, b, .55, 'BladeBone')
placed.append(finish(A, OUT))

# ---- asymmetric tattered cloak, long on the left
cape('AstraTrain1', OUT, RB, 146, lambda u: 90 + 16 * u, 17, 30,
     lambda s, j, tend: 'BladeFray' if s > 1 - .06 / max(tend, .3) else 'BladeCloak',
     [(.26, .09), (.18, .07), (.3, .1), (.14, .06)], BODY, seed=5, depth=1.0)
qa(OUT, close_z=140)
save_source(OUT, 'GraveBlade')
print('GRAVE DONE', OUT)
