"""Per-dungeon architecture kits for Thornveil (TV*, depth 2) and Cinder Orchard (CE*, depth 3). Original work.

blender --background --factory-startup --python Tools/Blender/depth_kits.py -- <out_dir>
Mesh space is what DenStone.cpp's Place() expects: cm, origin on the floor (or wall top), Z up,
+X out of the wall face (authored here as -Y through den_fit's Frame). Footprints follow the shared
cathedral kit: wall cells are 318 cm, faces sit ~165 cm from the cell centre, coping covers 327 cm,
CathedralPier is r110 x 317 cm.
  TVBriarFall0/1  briar curtains hanging from a wall top down its face (nominal 240 cm wall)
  TVCrown         briar tangle replacing the choir coping on wall tops
  TVSnag          arching thorn roots breaking the floor (replaces RootSpur on depth 2)
  TVPierWrap      briars spiralling a cathedral pier
  CESeam0/1       cooled lava flows down a wall face with live ember cracks and a floor pool
  CERafter        charred roof beams, iron spikes and embers fallen across wall tops
  CETree          a burnt orchard tree with flared roots, ember-hollow trunk and shrivelled fruit
  CEPierCollar    basalt kiln collar with glowing vents around a pier base
"""
import sys, random
from pathlib import Path
from math import sin, cos, pi, tau
import numpy as np
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).parent))
import den_fit as d
from den_fit import Asset, Frame, sweep, ring, ball, leaf, thorns, shard, loft, FWD, LEFT, UP

OUT = Path(sys.argv[sys.argv.index('--') + 1]); OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.scale_length = .01
d.palette({
    'TVBark': ((.035, .028, .022), 0, .75), 'TVThorn': ((.14, .12, .1), 0, .5), 'TVLeaf': ((.18, .1, .04), 0, .8),
    'TVHip': ((.35, .02, .02), 0, .35), 'TVMoss': ((.06, .1, .035), 0, .95),
    'CEChar': ((.02, .018, .016), 0, .85), 'CEAsh': ((.2, .19, .18), 0, .95), 'CEIron': ((.06, .055, .05), .9, .5),
    'CEBasalt': ((.04, .037, .035), 0, .8), 'CEEmber': ((1, .35, .05), 0, .5), 'CEFruit': ((.06, .025, .02), 0, .6)})
OBJS = []

def at(x, out, z): return Vector((x, -out, z))  # lateral x, distance out of the wall, height

def smooth(ctrl, n=24):
    """Catmull-Rom through control points."""
    P = [Vector(p) for p in ctrl]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1:i + 3]
        for t in np.linspace(0, 1, max(2, n // (len(ctrl) - 1)), endpoint=i == len(P) - 3):
            out.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    return out

def cane(A, ctrl, r0, r1, mat, thorn=None, tl=3.0, every=2, n=24, sides=7):
    pts = smooth(ctrl, n); k = len(pts)
    sweep(A, pts, ring(1, sides), mat, scales=[r0 + (r1 - r0) * (i / (k - 1)) ** .8 for i in range(k)])
    if thorn:
        nrm = []
        for i in range(k):
            t = (pts[min(i + 1, k - 1)] - pts[max(i - 1, 0)]).normalized()
            s = t.cross(Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1)))).normalized(); nrm.append(s)
        thorns(A, pts[1:-1], nrm[1:-1], thorn, every=every, length=tl, r=max(.35, r0 * .28))
    return pts

def hips(A, p, mat, count=3, r=1.4):
    for j in range(count):
        ball(A, Vector(p) + Vector((random.uniform(-2, 2), random.uniform(-2, 2), -random.uniform(0, 3))), r * random.uniform(.8, 1.15), mat, n=4)

def dead_leaves(A, pts, count, mat, size=6):
    for _ in range(count):
        p = random.choice(pts); dirv = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, .2))).normalized()
        leaf(A, p, p + dirv * size * random.uniform(.7, 1.2), dirv.cross(UP).normalized() if abs(dirv.z) < .9 else FWD, size * .55, mat, thick=.25)

def done(A):
    obj = d.build(A); d.export([obj], OUT, A.name); OBJS.append(obj); return obj

# ---------------------------------------------------------------- Thornveil
def briar_fall(v):
    random.seed(40 + v); A = Asset('TVBriarFall%d' % v, Frame((0, 0, 0))); H = 240
    for j in range(4):  # canes knotted along the wall top
        xs = np.linspace(-130, 130, 6)
        cane(A, [at(x + random.uniform(-15, 15), random.uniform(2, 20), H + random.uniform(-6, 10)) for x in xs], 6.5, 4.0, 'TVBark', 'TVThorn', 5.0, 3)
    for j in range(15 + v):
        x0 = random.uniform(-115, 115); L = random.uniform(70, 195); o = random.uniform(10, 28)
        ctrl = [at(x0, 4, H + 4), at(x0 + random.uniform(-20, 20), o, H - L * .25), at(x0 + random.uniform(-35, 35), o * .7, H - L * .62), at(x0 + random.uniform(-30, 30), o * .4 + 3, H - L)]
        pts = cane(A, ctrl, random.uniform(3.6, 5.2), .9, 'TVBark', 'TVThorn', 4.5, 2)
        dead_leaves(A, pts, 5, 'TVLeaf', 8)
        if j % 2: hips(A, pts[len(pts) // 2] + FWD * 2, 'TVHip')
        end = pts[-1]  # a curled tendril at the tip
        cane(A, [end, end + Vector((6, -4, -4)), end + Vector((8, -8, 3)), end + Vector((3, -9, 6))], .7, .2, 'TVBark', n=10, sides=5)
    for j in range(5):  # moss clumps on the wall top
        ball(A, at(random.uniform(-120, 120), random.uniform(4, 16), H + 3), random.uniform(5, 9), 'TVMoss', stretch=(1.4, 1.1, .45))
    done(A)

def crown():
    random.seed(7); A = Asset('TVCrown', Frame((0, 0, 0)))
    for j in range(7):  # loops arching over the cap and spilling over its edges
        a = random.uniform(0, tau); b = a + pi + random.uniform(-.8, .8); r = 150
        p0 = Vector((r * cos(a), r * sin(a), -random.uniform(15, 40))); p1 = Vector((r * cos(b), r * sin(b), -random.uniform(15, 40)))
        mid = (p0 + p1) / 2 + Vector((random.uniform(-40, 40), random.uniform(-40, 40), random.uniform(30, 70)))
        pts = cane(A, [p0 * 1.08, p0 * .8 + UP * 25, mid, p1 * .8 + UP * 25, p1 * 1.08], 7.5, 4.5, 'TVBark', 'TVThorn', 6.0, 3, n=30)
        dead_leaves(A, pts, 4, 'TVLeaf', 7)
        if j % 2: hips(A, pts[len(pts) // 3], 'TVHip', 4, 1.6)
    for j in range(6):  # thorn spires
        b = Vector((random.uniform(-120, 120), random.uniform(-120, 120), 8))
        cane(A, [b, b + Vector((random.uniform(-8, 8), random.uniform(-8, 8), 28)), b + Vector((random.uniform(-14, 14), random.uniform(-14, 14), random.uniform(55, 85)))], 5.5, .5, 'TVBark', 'TVThorn', 3, 2, n=12)
    for j in range(8):
        ball(A, Vector((random.uniform(-140, 140), random.uniform(-140, 140), 10)), random.uniform(10, 18), 'TVMoss', stretch=(1.3, 1.2, .4))
    done(A)

def snag():
    random.seed(11); A = Asset('TVSnag', Frame((0, 0, 0)))
    for j in range(4):  # roots dive out of the paving and back in
        x0, x1 = random.uniform(-130, -40), random.uniform(40, 135); y = random.uniform(-40, 40); h = random.uniform(28, 55)
        pts = cane(A, [Vector((x0, y, -12)), Vector((x0 * .6, y + random.uniform(-20, 20), h * .8)), Vector(((x0 + x1) / 2, y + random.uniform(-25, 25), h)), Vector((x1 * .7, y + random.uniform(-20, 20), h * .6)), Vector((x1, y, -12))], random.uniform(5, 8), 3, 'TVBark', 'TVThorn', 4.5, 2, n=26)
        dead_leaves(A, pts, 3, 'TVLeaf', 7)
    for j in range(9):  # torn paving lifted by the roots
        c = Vector((random.uniform(-110, 110), random.uniform(-50, 50), 2))
        shard(A, c, c + Vector((random.uniform(-6, 6), random.uniform(-6, 6), random.uniform(6, 14))), random.uniform(9, 16), 'TVMoss' if j % 3 == 0 else 'TVThorn', facets=4, seed=j)
    done(A)

def pier_wrap():
    random.seed(19); A = Asset('TVPierWrap', Frame((0, 0, 0)))
    for k in range(6):
        ph = k * tau / 6; ctrl = []
        for t in np.linspace(0, 1, 12):
            a = ph + t * tau * 1.4; r = 118 + 7 * sin(t * 17 + k) + (k % 2) * 6
            ctrl.append(Vector((r * cos(a), r * sin(a), 5 + t * 290)))
        pts = cane(A, ctrl, 10 if k % 2 == 0 else 6, 5 if k % 2 == 0 else 3, 'TVBark', 'TVThorn', 6, 3, n=60)
        dead_leaves(A, pts, 10, 'TVLeaf', 9)
        for i in range(8, len(pts), 14): hips(A, pts[i] + (pts[i] - Vector((0, 0, pts[i].z))).normalized() * 4, 'TVHip', 3, 1.8)
    for k in range(5):  # roots splaying from the base
        a = k * tau / 5 + .3
        cane(A, [Vector((112 * cos(a), 112 * sin(a), 20)), Vector((140 * cos(a + .1), 140 * sin(a + .1), 4)), Vector((175 * cos(a + .15), 175 * sin(a + .15), -8))], 7, 2, 'TVBark', 'TVThorn', 4, 2, n=12)
    done(A)

# ---------------------------------------------------------------- Cinder Orchard
def lumpy_flow(A, path, widths, depth, mat, seed):
    """Half-pipe crust laid on the wall face (-Y out) along a downward path."""
    rng = random.Random(seed); rows = []
    for p, w in zip(path, widths):
        row = []
        for s in np.linspace(-1, 1, 9):
            bulge = (1 - s * s) ** .5 * depth * rng.uniform(.75, 1.25)
            row.append(Vector((p.x + s * w * .5, -(bulge + 1), p.z + rng.uniform(-2, 2))))
        rows.append(row)
    flat = [[Vector((q.x, -0.5, q.z)) for q in r] for r in rows]  # back face against the wall
    d.sheet(A, flat, rows, lambda i, j: mat)
    return rows

def seam(v):
    random.seed(60 + v); A = Asset('CESeam%d' % v, Frame((0, 0, 0))); H = 245
    for f in range(2 + v):
        x = random.uniform(-70, 70); zs = np.linspace(H, random.uniform(0, 30), 14)
        path = [Vector((x + 12 * sin(i * .7 + f) + random.uniform(-4, 4), 0, z)) for i, z in enumerate(zs)]
        widths = [18 + 40 * (i / 13) ** 1.5 + random.uniform(-4, 4) for i in range(14)]
        rows = lumpy_flow(A, path, widths, random.uniform(7, 12), 'CEBasalt', f + v * 9)
        for c in range(4):  # live cracks, proud of the crust
            j0 = random.randint(0, 6); col = random.randint(2, 6)
            pts = [rows[i][min(8, max(0, col + random.randint(-1, 1)))] + FWD * .6 for i in range(j0, min(14, j0 + random.randint(4, 8)))]
            if len(pts) > 1: sweep(A, pts, ring(.9, 5), 'CEEmber', scales=[1 - .7 * i / len(pts) for i in range(len(pts))])
        foot = path[-1]  # pool spreading onto the floor
        loft(A, [[Vector((foot.x + r * cos(a) * 1.3, -(10 + r * (1 + sin(a)) * .6), h)) for a in np.linspace(0, tau, 14, endpoint=False)] for r, h in ((38, 1), (34, 6), (22, 9))], 'CEBasalt')
        for c in range(3):
            a = random.uniform(0, tau); r = random.uniform(8, 28)
            sweep(A, [Vector((foot.x, -20, 9.4)), Vector((foot.x + r * cos(a), -(20 + r * sin(a) * .6 + r * .3), 9.6))], ring(1.1, 5), 'CEEmber')
    for c in range(6):  # soot halo smudges above the flow
        ball(A, Vector((random.uniform(-90, 90), -1, H - random.uniform(0, 40))), random.uniform(10, 18), 'CEAsh', stretch=(1.3, .1, .8))
    done(A)

def beam(A, p, q, w, mat, seed):
    rng = random.Random(seed); n = 10; ax = (q - p)
    prof = [(w * .5 * cos(a) * rng.uniform(.85, 1.1), w * .5 * sin(a) * rng.uniform(.85, 1.1)) for a in np.linspace(pi / 4, pi / 4 + tau, 4, endpoint=False)]
    pts = [p + ax * t for t in np.linspace(0, 1, n)]
    sweep(A, pts, prof, mat, scales=[rng.uniform(.88, 1.05) for _ in range(n)])
    for k in range(5):  # splintered broken end
        tip = q + ax.normalized() * rng.uniform(6, 22) + Vector((rng.uniform(-w, w), rng.uniform(-w, w), rng.uniform(-w, w))) * .35
        shard(A, q - ax.normalized() * 3 + Vector((rng.uniform(-w, w), rng.uniform(-w, w), rng.uniform(-w, w))) * .3, tip, w * .18, mat, 4, seed * 10 + k)
    ball(A, q - ax.normalized() * 2, w * .32, 'CEEmber', n=4)

def rafter():
    random.seed(23); A = Asset('CERafter', Frame((0, 0, 0)))
    for j in range(4):
        a = random.uniform(0, pi); c = Vector((random.uniform(-60, 60), random.uniform(-60, 60), 14 + j * 15))
        ax = Vector((cos(a), sin(a), random.uniform(-.25, .25))).normalized(); L = random.uniform(230, 330)
        p, q = c - ax * L * .45, c + ax * L * .55
        beam(A, p, q, random.uniform(22, 30), 'CEChar', j)
        for k in range(3):  # iron spikes and straps
            s = p.lerp(q, .2 + .3 * k)
            sweep(A, [s, s + UP * random.uniform(18, 30)], ring(1.6, 4), 'CEIron', scales=[1, .1])
    for j in range(10):
        ball(A, Vector((random.uniform(-150, 150), random.uniform(-150, 150), 6)), random.uniform(10, 22), 'CEAsh', stretch=(1.5, 1.3, .35))
    for j in range(7):
        ball(A, Vector((random.uniform(-140, 140), random.uniform(-140, 140), 9)), random.uniform(2, 4), 'CEEmber', n=4)
    done(A)

def branch(A, p, d0, L, r, depth, rng):
    ctrl = [p]; q = p; dirv = d0
    for i in range(3):
        dirv = (dirv + Vector((rng.uniform(-.45, .45), rng.uniform(-.45, .45), rng.uniform(-.1, .25)))).normalized(); q = q + dirv * L / 3; ctrl.append(q)
    cane(A, ctrl, r, r * .45, 'CEChar', n=14, sides=6)
    if depth == 0 or r < 1.6:
        for _ in range(rng.randint(0, 2)):  # shrivelled fruit
            f = q + Vector((rng.uniform(-4, 4), rng.uniform(-4, 4), -rng.uniform(6, 12)))
            sweep(A, [q, f], ring(.25, 4), 'CEChar'); ball(A, f, rng.uniform(2.6, 3.6), 'CEFruit', n=5, stretch=(1, 1, 1.2))
        return
    for k in range(rng.randint(2, 3)):
        nd = (dirv + Vector((rng.uniform(-.9, .9), rng.uniform(-.9, .9), rng.uniform(.1, .6)))).normalized()
        branch(A, q, nd, L * rng.uniform(.55, .75), r * .45, depth - 1, rng)

def tree():
    rng = random.Random(31); random.seed(31); A = Asset('CETree', Frame((0, 0, 0)))
    trunk = [Vector((0, 0, -6)), Vector((6, 3, 60)), Vector((-4, 8, 120)), Vector((8, 2, 170))]
    cane(A, trunk, 22, 12, 'CEChar', n=30, sides=10)
    for k in range(4):  # twisted bark ridges
        cane(A, [t + Vector((cos(k * tau / 4 + t.z * .02), sin(k * tau / 4 + t.z * .02), 0)) * (19 - t.z * .05) for t in trunk[:3]], 3.4, 2, 'CEChar', n=18, sides=5)
    for k in range(6):  # flared roots
        a = k * tau / 6 + rng.uniform(-.3, .3)
        cane(A, [Vector((14 * cos(a), 14 * sin(a), 18)), Vector((40 * cos(a), 40 * sin(a), 3)), Vector((75 * cos(a + .2), 75 * sin(a + .2), -6))], 9, 2, 'CEChar', n=12, sides=6)
    ball(A, Vector((4, -15, 40)), 9, 'CEEmber', n=5, stretch=(1, .5, 1.8))  # burning hollow
    for k in range(3):
        sweep(A, [Vector((rng.uniform(-14, 14), -17, rng.uniform(55, 140))), Vector((rng.uniform(-14, 14), -20, rng.uniform(55, 140)))], ring(.8, 4), 'CEEmber')
    for k in range(4):
        a = k * tau / 4 + .5
        branch(A, trunk[-1] + Vector((0, 0, -10 * k)), Vector((cos(a), sin(a), 1.1)).normalized(), rng.uniform(80, 115), 9, 2, rng)
    for k in range(8):
        ball(A, Vector((rng.uniform(-80, 80), rng.uniform(-80, 80), 1)), rng.uniform(12, 24), 'CEAsh', stretch=(1.5, 1.3, .22))
    done(A)

def pier_collar():
    random.seed(43); A = Asset('CEPierCollar', Frame((0, 0, 0))); rng = random.Random(43)
    rows = []
    for h, r in ((-4, 150), (14, 140), (34, 128), (52, 120), (64, 113)):
        rows.append([Vector(((r + rng.uniform(-6, 6)) * cos(a), (r + rng.uniform(-6, 6)) * sin(a), h + rng.uniform(-3, 3))) for a in np.linspace(0, tau, 36, endpoint=False)])
    loft(A, rows, 'CEBasalt', caps=False)
    for k in range(6):  # vents
        a = k * tau / 6 + .25; c = Vector((132 * cos(a), 132 * sin(a), 28)); n = Vector((cos(a), sin(a), 0))
        sweep(A, [c - UP * 10 + n * 2, c + UP * 12 + n * 2], ring(3, 6), 'CEEmber', scales=[.6, .6])
        for s in (-1, 1): shard(A, c + n.cross(UP) * 7 * s, c + n.cross(UP) * 9 * s + n * 10 + UP * 30, 6, 'CEBasalt', 4, k * 2 + (s > 0))
    for k in range(10):
        a = rng.uniform(0, tau); b = Vector((140 * cos(a), 140 * sin(a), 0))
        shard(A, b, b + Vector((cos(a), sin(a), 0)) * rng.uniform(5, 15) + UP * rng.uniform(15, 40), rng.uniform(7, 12), 'CEBasalt', 5, 100 + k)
    done(A)

for v in (0, 1): briar_fall(v)
crown(); snag(); pier_wrap()
for v in (0, 1): seam(v)
rafter(); tree(); pier_collar()

# Contact sheet: every piece in a row, one oblique ortho view each.
scene = bpy.context.scene
for i, o in enumerate(OBJS): o.location = Vector(((i % 6) * 420, (i // 6) * 520, 0))
for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
    try: scene.render.engine = eng; break
    except TypeError: pass
scene.world = bpy.data.worlds.new('W'); scene.world.use_nodes = True
next(n for n in scene.world.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.04, .04, .045, 1)
for nme, rot, e in (('Key', (55, 0, 30), 3.5), ('Fill', (70, 0, 200), 1.2)):
    l = bpy.data.objects.new(nme, bpy.data.lights.new(nme, 'SUN')); l.data.energy = e; l.rotation_euler = [x * pi / 180 for x in rot]; scene.collection.objects.link(l)
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); scene.collection.objects.link(cam); scene.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2600; cam.data.clip_end = 50000; scene.render.resolution_x, scene.render.resolution_y = 1800, 900
tgt = Vector((1050, 260, 120)); cam.location = tgt + Vector((-900, -1600, 1100)); cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
scene.render.filepath = str(OUT / 'qa_sheet.png'); bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'DepthKits.blend'), compress=True)
print('DEPTH KITS DONE', len(OBJS))
