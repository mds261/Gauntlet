"""Boss kits fitted to the Vinish boss rest poses (pieces in bone frames, cm, +X front, scaled by Ratio in game).

blender --background --factory-startup --python boss_kits.py -- bramble <boss-bramble.glb> <out_dir>
blender --background --factory-startup --python boss_kits.py -- ember  <boss-ember.glb>   <out_dir>

Bramble Crown (Thornveil): a hollow forest king strangled by its own briars.
  BCWreath   bramble crown woven round the antler roots, five thorn spires, dead ivy   (Head)
  BCYoke     twisted briar collar, crossed chest vines, bone reliquary, hanging moss   (Chest)
  BCGirdle   root girdle with tattered shroud strips and bone charms                  (Hips)
  BCWrist    thorned vines spiralling the forearm (both arms)                         (Forearm)
  BCShin     thorned vines spiralling the shin (both legs)                            (Shin)
The Last Ember (Cinder Orchard): a fallen fire titan still wearing the cult's broken fetters.
  LECrown    charred iron crown with three flame tines and ember cores                 (Head)
  LEYoke     iron collar with an ember seam, hanging broken chains, obsidian dorsal shards (Chest)
  LEGirdle   iron belt with hanging plates and chain swags                            (Hips)
  LEShackle  riveted wrist shackle with a broken chain (both arms)                    (Forearm)
  LEFetter   ankle fetter with a broken chain (both legs)                             (Shin)
  LECrust    basalt and obsidian shoulder crust (both shoulders)                      (Arm)
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from den_fit import *

KIT, GLB, OUT = sys.argv[sys.argv.index('--') + 1:][:3]; GLB, OUT = Path(GLB), Path(OUT); OUT.mkdir(parents=True, exist_ok=True)
random.seed(17)
load(GLB)
NAMES = [b.name for b in S['arm'].data.bones]
BODY = region(); chain(region(*[n for n in NAMES if not any(k in n.lower() for k in ('arm', 'hand', 'finger', 'thumb'))]))
ths = [tau * k / 48 for k in range(48)]
D = radians

def centroid(bones, z0, z1):
    bones = (bones,) if isinstance(bones, str) else bones
    pts = [c for c, d in zip(S['co'], S['dom']) if d in bones and z0 <= c.z <= z1]
    return sum(pts, Vector()) / len(pts)

def head_ring(bvh, O, zc, off, slack=1.5):
    """Points round a skull at height zc(th), radius clamped so horns or antlers do not bend the ring."""
    nrm = [FWD * cos(th) + LEFT * sin(th) for th in ths]
    raw = [cast(bvh, Vector((O.x, O.y, zc(th))), n) for th, n in zip(ths, nrm)]
    med = float(np.median([r for r in raw if r is not None]))
    rad = [min(r if r is not None else med, med + slack) for r in raw]
    return [Vector((O.x, O.y, zc(th))) + n * (r + off) for th, n, r in zip(ths, nrm, rad)], nrm

def twist(A, pts, nrm, mat, r=.5, strands=2, turns=6, amp=.5, closed=True):
    """Strands twisted round a path (briars, roots)."""
    P = pts + pts[:1] if closed else pts; Nn = nrm + nrm[:1] if closed else nrm
    m = len(P) - 1; k = 2
    for st in range(strands):
        out = []
        for i in range(m * k + 1):
            t = i / k; a, b = int(t), min(int(t) + 1, m); f = t - a
            p = P[a].lerp(P[b], f); n = Nn[a].lerp(Nn[b], f).normalized()
            tg = (P[b] - P[a]).normalized(); sd = n.cross(tg).normalized()
            ang = tau * st / strands + tau * turns * i / (m * k)
            out.append(p + (n * cos(ang) + sd * sin(ang)) * amp)
        sweep(A, out, ring(r, 6), mat, up=UP, caps=not closed)

def helix(A, bvh, O, AX, h0, h1, turns, off, r, mat, thorn=None, phase=0.0, sym=False):
    pts, nr = [], []
    for t in np.linspace(0, 1, int(30 * turns) + 2):
        p, d = pt(bvh, O, AX, h0 + (h1 - h0) * t, phase + tau * turns * t, off, sym=sym); pts.append(p); nr.append(d)
    sweep(A, pts, ring(r, 6), mat, up=AX)
    if thorn: thorns(A, pts, nr, thorn, every=5, length=1.8, r=.3)

def drip(A, top, length, mat, r=.35, sway=1.0):
    pts = [top - UP * length * t + LEFT * sway * sin(3 * t) * t for t in np.linspace(0, 1, 7)]
    sweep(A, pts, ring(r, 5), mat, up=FWD, scales=[1, .9, .8, .7, .55, .35, .1])

def bramble():
    palette({'BCBark': ((.03, .022, .016), 0, .75), 'BCThorn': ((.012, .01, .008), 0, .5), 'BCMoss': ((.03, .05, .02), 0, .9),
             'BCLeaf': ((.16, .09, .03), 0, .8), 'BCBone': ((.42, .38, .3), 0, .55), 'BCShroud': ((.06, .065, .055), 0, .9), 'BCWisp': ((.9, .95, .85), 0, .4), 'BCDeadwood': ((.24, .21, .17), 0, .7)})
    TORSO = region('Hips', 'Spine', 'Chest', 'Neck', 'Shoulder_L', 'Shoulder_R'); HEAD = region('Head', 'Neck')
    # crown: wreath round the antler roots with five thorn spires and dead ivy
    hd = bone('Head'); A = Asset('BCWreath', Frame(hd)); O = centroid('Head', 198, 212)
    pts, nrm = head_ring(HEAD, O, lambda th: 205 - 4 * (1 - cos(th)) / 2, .9)
    twist(A, pts, nrm, 'BCBark', r=.55, strands=3, turns=7, amp=.65)
    thorns(A, pts, nrm, 'BCThorn', every=2, length=1.7, r=.28)
    for j, hgt in ((36, 28), (42, 40), (0, 52), (6, 40), (12, 28)):
        b = pts[j]; tip = b + UP * hgt + nrm[j] * hgt * .22
        sp = [b.lerp(tip, t) + nrm[j].cross(UP).normalized() * .5 * sin(5 * t) for t in np.linspace(0, 1, 9)]
        sweep(A, sp, ring(1.6, 6), 'BCDeadwood', up=nrm[j], scales=[1, .9, .8, .7, .6, .5, .38, .24, .06])
        if hgt < 45:
            cord = [b + UP * hgt * .35 + nrm[j] * 1.2, b + UP * hgt * .2 + nrm[j] * 2.4]; sweep(A, cord, ring(.12, 4), 'BCBark', up=nrm[j]); ball(A, cord[-1] - UP * 1.8, 1.8, 'BCWisp', stretch=(1, 1, 1.4))
        thorns(A, sp[1:-2], [nrm[j]] * 9, 'BCDeadwood', every=1, length=2.2, r=.35)
    for j in (14, 20, 28, 34): leaf(A, pts[j] - UP * .5, pts[j] - UP * 7 + nrm[j] * 1.2, nrm[j], 3.2, 'BCLeaf', vein='BCBark')
    for j in (17, 31): capsule(A, pts[j] - UP * 1, pts[j] - UP * 6 + nrm[j] * .8, .55, 'BCBone')
    finish(A, OUT)
    # yoke: briar collar, crossed chest vines, bone reliquary, moss
    ch = bone('Chest'); A = Asset('BCYoke', Frame(ch)); ON = bone('Neck')
    col = [pt(TORSO, Vector((ON.x, ON.y, 0)), UP, 181 - 5 * cos(th), th, 1.4)[0] for th in ths]
    cn = [(p - Vector((ON.x, ON.y, p.z))).normalized() for p in col]
    twist(A, col, cn, 'BCDeadwood', r=1.1, strands=3, turns=9, amp=1.2)
    thorns(A, col, cn, 'BCThorn', every=2, length=2.4, r=.4)
    for side in (1, -1):
        path = [front(TORSO, side * (16 - 30 * s), ch.y, 176 - 46 * s, 1.6) for s in np.linspace(0, 1, 16)]
        P, Nn = [p for p, n in path], [n for p, n in path]
        twist(A, P, Nn, 'BCBark', r=.7, strands=2, turns=5, amp=.7, closed=False); thorns(A, P, Nn, 'BCThorn', every=2, length=1.8, r=.3)
    c, n = front(TORSO, 0, ch.y, 157, 3.0)
    plate(A, [(-4.5, 3.5), (0, 6.5), (4.5, 3.5), (3.5, -3.5), (0, -6.5), (-3.5, -3.5)], c, LEFT, UP, n, 1.2, 'BCBone')
    sweep(A, [c + n * 1.3 + (LEFT * cos(a) + UP * sin(a)) * 2.2 for a in np.linspace(0, tau, 17)], ring(.3, 5), 'BCThorn', up=n)
    for j in (2, 9, 16, 22, 30, 38, 45):
        ball(A, col[j] + cn[j] * 1.3, 2.0, 'BCMoss', stretch=(1.3, 1.3, .6))
        if j in (9, 38): sweep(A, [col[j] + cn[j] * 2, col[j] + cn[j] * 3 - UP * 8], ring(.15, 4), 'BCBark', up=cn[j]); ball(A, col[j] + cn[j] * 3 - UP * 10, 2.2, 'BCWisp', stretch=(1, 1, 1.4))
        drip(A, col[j] + cn[j] * .8 - UP * 1.5, 9 + 9 * ((j * 7) % 5) / 4, 'BCMoss', r=.45)
    finish(A, OUT)
    # girdle: root belt, shroud strips, bone charms
    hp = bone('Hips'); A = Asset('BCGirdle', Frame(hp)); OH = Vector((hp.x, hp.y, 0))
    belt = [pt(TORSO, OH, UP, 121 + 2 * sin(th), th, 1.3)[0] for th in ths]
    bn = [(p - Vector((hp.x, hp.y, p.z))).normalized() for p in belt]
    twist(A, belt, bn, 'BCBark', r=.8, strands=3, turns=8, amp=.9)
    for j, L in ((1, 42), (6, 34), (43, 38), (18, 30), (24, 46), (30, 34)):
        sd = UP.cross(bn[j]).normalized(); G = []
        for s in np.linspace(0, 1, 10):
            w = 4.2 * (1 - .25 * s)
            G.append([belt[j] + bn[j] * (1.0 + 4 * s * s) + sd * w * x - UP * (L * s * (1 - .15 * abs(x) * ((j * 3) % 4)))
                      for x in np.linspace(-1, 1, 5)])
        sheet(A, G, [[p + bn[j] * .25 for p in r] for r in G], lambda i, k: 'BCShroud')
    for j in (10, 37): charms(A, belt[j] + bn[j] * 1.2, bn[j], ('BCBark', 'BCBone'), 3)
    finish(A, OUT)
    # forearm and shin vines (one asset each, mirrored limbs)
    for name, bn_, to in (('BCWrist', 'Forearm_L', 'Hand_L'), ('BCShin', 'Shin_L', 'Foot_L')):
        A = Asset(name, Frame(bone(bn_))); O, AX = limb(bn_, to); R = region(bn_)
        L = (bone(to) - bone(bn_)).length
        helix(A, R, O, AX, L * .1, L * .85, 2.5, .6, .55, 'BCBark', thorn='BCThorn', sym=True)
        helix(A, R, O, AX, L * .2, L * .75, 1.8, .7, .4, 'BCBark', phase=2.2, sym=True)
        finish(A, OUT)
    qa(OUT, close_z=200, close_scale=80, full_z=130, full_scale=300)
    save_source(OUT, 'BrambleCrown')

def ember():
    palette({'LEIron': ((.045, .042, .04), 1, .5), 'LEObsidian': ((.01, .01, .012), 0, .12), 'LEBasalt': ((.06, .055, .05), 0, .85),
             'LEEmber': ((1, .35, .05), 0, .5)})
    TORSO = region('Hips', 'Spine', 'Chest', 'Neck', 'Shoulder_L', 'Shoulder_R'); HEAD = region('Head', 'Neck')
    # crown: charred iron band, three flame tines with ember cores, chain at the nape
    hd = bone('Head'); A = Asset('LECrown', Frame(hd)); O = centroid('Head', 192, 204)
    lo, nrm = head_ring(HEAD, O, lambda th: 196.5 - 2 * (1 - cos(th)) / 2, .5)
    hi = [p + UP * 3.2 for p in lo]
    band(A, [lo, hi], [nrm, nrm], .8, lambda i, j: 'LEIron', closed=True)
    for G in (lo, hi): sweep(A, [p + n * .9 for p, n in zip(G, nrm)] + [G[0] + nrm[0] * .9], ring(.35, 5), 'LEIron', up=UP, caps=False)
    for j in range(0, 48, 4): ball(A, lo[j] + UP * 1.6 + nrm[j] * 1.0, .4, 'LEIron')
    for j, hgt, w in ((44, 9, 3.6), (0, 14, 4.6), (4, 9, 3.6)):
        b = hi[j] + nrm[j] * .4
        leaf(A, b - UP * .8, b + UP * hgt + nrm[j] * 1.2, nrm[j], w, 'LEIron', .9)
        leaf(A, b + nrm[j] * .95, b + UP * hgt * .62 + nrm[j] * 1.7, nrm[j], w * .4, 'LEEmber', .2)
    chain_path(A, lo[18] + nrm[18] * 1.2, lo[30] + nrm[30] * 1.2, 5, 'LEIron', pitch=1.6, length=2.2, width=1.3, r=.26)
    finish(A, OUT)
    # yoke: collar, ember seam, broken chains, obsidian dorsal shards
    ch = bone('Chest'); A = Asset('LEYoke', Frame(ch)); ON = centroid(('Neck', 'Chest', 'Shoulder_L', 'Shoulder_R'), 172, 182); OC = Vector((ON.x, ON.y, 0))
    col, cn = [], []
    for th in ths:
        p, d = pt(TORSO, OC, UP, 177 - 5 * cos(th), th, 2.2); col.append(p); cn.append(d)
    sweep(A, col + col[:1], [(x, y) for x, y in rrect(3.0, 6.0, .8, 3)], 'LEIron', up=UP, caps=False)
    sweep(A, [p - UP * 3.4 + n * .2 for p, n in zip(col, cn)] + [col[0] - UP * 3.4 + cn[0] * .2], ring(.55, 6), 'LEEmber', up=UP, caps=False)
    for j in range(0, 48, 3): ball(A, col[j] + cn[j] * 1.65 + UP * 1.8, .55, 'LEIron')
    chain_path(A, col[0] + cn[0] * 1.5 - UP * 3, col[0] + cn[0] * 4 - UP * 30, 0, 'LEIron', pitch=3.2, length=4.2, width=2.6, r=.55)
    for j in (8, 40): chain_path(A, col[j] + cn[j] * 1.5 - UP * 3, col[24] + cn[24] * 2 - UP * 6, 22, 'LEIron', pitch=3.2, length=4.2, width=2.6, r=.55)
    for k, (dx, z, L) in enumerate(((0, 168, 26), (9, 160, 19), (-9, 160, 19), (5, 147, 15), (-6, 146, 14))):
        o = Vector((ch.x + dx, ON.y, z)); r = cast(TORSO, o, -FWD) or cast(BODY, o, -FWD) or 20
        base = o - FWD * r  # back surface, cast from inside the chest outward
        shard(A, base - FWD * .5, base - FWD * L + UP * L * .55 + LEFT * dx * .25, 2.6 + L * .08, 'LEObsidian', seed=k)
    finish(A, OUT)
    # girdle: iron belt, hanging plates, chain swags
    hp = bone('Hips'); A = Asset('LEGirdle', Frame(hp)); OH = Vector((hp.x, hp.y, 0))
    G, Dd = ring_band(A, TORSO, OH, UP, lambda t: 106 + 1.5 * sin(t), 5, 1.3, .7, 'LEIron')
    for j in range(0, 48, 4): ball(A, (G[1][j] + G[2][j]) / 2 + Dd[1][j] * .8, .5, 'LEIron')
    for j, L in ((44, 22), (0, 28), (4, 22), (20, 20), (24, 24), (28, 20)):
        c = G[0][j] + Dd[0][j] * .9; sd = UP.cross(Dd[0][j]).normalized()
        plate(A, [(-4, 0), (4, 0), (3.4, -L), (0, -L - 3), (-3.4, -L)], c, sd, UP, Dd[0][j], .9, 'LEIron')
        sweep(A, [c + Dd[0][j] * 1.0 - UP * L * .2, c + Dd[0][j] * 1.0 - UP * L * .85], ring(.35, 4), 'LEEmber', up=Dd[0][j])
    for a, b in ((8, 16), (32, 40)): chain_path(A, G[0][a] + Dd[0][a], G[0][b] + Dd[0][b], 9, 'LEIron', pitch=2.4, length=3.2, width=2.0, r=.42)
    finish(A, OUT)
    # wrist shackle and ankle fetter with broken chains (one asset each, mirrored limbs)
    for name, bn_, to, h, links in (('LEShackle', 'Forearm_L', 'Hand_L', .72, 5), ('LEFetter', 'Shin_L', 'Foot_L', .78, 4)):
        A = Asset(name, Frame(bone(bn_))); O, AX = limb(bn_, to); R = region(bn_, to)
        L = (bone(to) - bone(bn_)).length
        Gs, Ds = cyl(R, O, AX, [L * h - 3.5, L * h + 3.5], ths, 1.4, sym=True, fallback=BODY)
        band(A, Gs, Ds, 1.4, lambda i, j: 'LEIron', closed=True)
        for G in Gs: sweep(A, [p + d * 1.6 for p, d in zip(G, Ds[0])] + [G[0] + Ds[0][0] * 1.6], ring(.4, 5), 'LEIron', up=AX, caps=False)
        for j in range(0, 48, 6): ball(A, (Gs[0][j] + Gs[1][j]) / 2 + Ds[0][j] * 1.6, .55, 'LEIron')
        low = min(range(48), key=lambda j: Gs[0][j].z); top = Gs[0][low] + Ds[0][low] * 1.8
        chain_path(A, top, top - UP * 3.6 * links + FWD * 2, 0, 'LEIron', pitch=3.6, length=4.6, width=2.8, r=.6)
        finish(A, OUT)
    # shoulder crust (code fits it at Arm_L and Arm_R)
    la = bone('Arm_L'); A = Asset('LECrust', Frame(la))
    spaulder(A, region('Arm_L', 'Shoulder_L'), la + UP * 2, [(58, 90, 1.2, 'LEBasalt'), (36, 64, 2.0, 'LEBasalt'), (18, 42, 2.8, 'LEObsidian')], 'LEBasalt', scallop=10, lobes=7)
    for k, (el, az, L) in enumerate(((80, 0, 12), (62, 40, 9), (62, -40, 9), (58, 140, 8), (70, 200, 10))):
        d = FWD * cos(D(el)) * cos(D(az)) + LEFT * cos(D(el)) * sin(D(az)) + UP * sin(D(el)); C = la + UP * 2
        r = cast(region('Arm_L', 'Shoulder_L'), C, d) or 12; base = C + d * (r + 2)
        shard(A, base, base + d * L + UP * L * .4, 1.8, 'LEObsidian', seed=10 + k)
    finish(A, OUT)
    qa(OUT, close_z=185, close_scale=90, full_z=110, full_scale=260)
    save_source(OUT, 'LastEmber')

{'bramble': bramble, 'ember': ember}[KIT]()
print('BOSS DONE', KIT, OUT)
