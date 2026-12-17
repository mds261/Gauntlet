"""Shared helpers for the Goblin Den biome kit scripts (depth_kits.py, biome_kits.py). Original work.

Authoring is in den_fit world space. pv(x, y, z) takes piece-space numbers (+X front, Y lateral, Z up, as the
game places the mesh) and returns the world point that exports to them.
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


def init(argv_index=None):
    global OUT
    OUT = Path(sys.argv[sys.argv.index('--') + 1]); OUT.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.scale_length = .01
    d.palette(PALETTE)
    OBJS.clear()
    return OUT

OUT = None
OBJS = []
PALETTE = {
    'TVBark': ((.035, .028, .022), 0, .75), 'TVThorn': ((.14, .12, .1), 0, .5), 'TVLeaf': ((.18, .1, .04), 0, .8),
    'TVHip': ((.35, .02, .02), 0, .35), 'TVMoss': ((.06, .1, .035), 0, .95),
    'CEChar': ((.02, .018, .016), 0, .85), 'CEAsh': ((.2, .19, .18), 0, .95), 'CEIron': ((.06, .055, .05), .9, .5),
    'CEBasalt': ((.04, .037, .035), 0, .8), 'CEEmber': ((1, .35, .05), 0, .5), 'CEFruit': ((.06, .025, .02), 0, .6),
    'PWood': ((.12, .07, .035), 0, .8), 'PIron': ((.06, .055, .05), .9, .5), 'PStone': ((.2, .19, .17), 0, .85),
    'PBone': ((.6, .55, .42), 0, .7), 'PCloth': ((.35, .05, .05), 0, .9), 'PCeram': ((.3, .12, .06), 0, .6),
    'PCoal': ((.9, .25, .05), 0, .5), 'PLava': ((1, .4, .06), 0, .4), 'PWater': ((.02, .12, .14), 0, .1),
    'PFung': ((.1, .9, .7), 0, .4), 'PCap': ((.25, .08, .3), 0, .5), 'PMoss': ((.06, .1, .035), 0, .95),
    'PGold': ((.8, .55, .15), 1, .3), 'PGlass': ((.12, .22, .9), 0, .2), 'PGlassR': ((.9, .1, .08), 0, .2),
    'OAStone': ((.05, .048, .046), 0, .8), 'OABronze': ((.24, .137, .057), .7, .5), 'OAFlame': ((.3, .6, 1), 0, .3), 'OAIron': ((.06, .055, .05), .9, .5)}

def pv(x, y, z): return Vector((y, -x, z))  # piece space (+X front) to den_fit world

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

def sheet(objs, out, blend, per_row=6, spacing=(420, 520), scale=2600, aim=(1050, 260, 120), size=(1800, 900), eye=(-900, -1600, 1100)):
    """One oblique orthographic render of every object laid out in a grid, plus the .blend."""
    scene = bpy.context.scene
    for i, o in enumerate(objs): o.location = Vector(((i % per_row) * spacing[0], (i // per_row) * spacing[1], 0))
    for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
        try: scene.render.engine = eng; break
        except TypeError: pass
    scene.world = bpy.data.worlds.new('W'); scene.world.use_nodes = True
    next(n for n in scene.world.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.04, .04, .045, 1)
    for nme, rot, e in (('Key', (55, 0, 30), 3.5), ('Fill', (70, 0, 200), 1.2)):
        l = bpy.data.objects.new(nme, bpy.data.lights.new(nme, 'SUN')); l.data.energy = e
        l.rotation_euler = [x * pi / 180 for x in rot]; scene.collection.objects.link(l)
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); scene.collection.objects.link(cam); scene.camera = cam
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = scale; cam.data.clip_end = 50000
    scene.render.resolution_x, scene.render.resolution_y = size
    tgt = Vector(aim); cam.location = tgt + Vector(eye); cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = str(OUT / 'qa_sheet.png'); bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / blend), compress=True)


# ---- shared prop primitives (piece space, cm, +X front, origin on the floor)
def new(name): return d.Asset(name, d.Frame((0, 0, 0)))


def poly(r, z, n=8, rot=0.0, sx=1.0, sy=1.0, ox=0.0, oy=0.0):
    return [pv(ox + r * sx * cos(rot + tau * k / n), oy + r * sy * sin(rot + tau * k / n), z) for k in range(n)]


def rect(cx, cy, z, w, dp, rot=0.0, k=1.0, jit=0.0):
    c, s = cos(rot), sin(rot)
    return [pv(cx + px * k * c - py * k * s, cy + px * k * s + py * k * c, z + (random.uniform(-jit, jit) if jit else 0))
            for px, py in ((-w / 2, -dp / 2), (w / 2, -dp / 2), (w / 2, dp / 2), (-w / 2, dp / 2))]


def box(A, cx, cy, z0, w, dp, h, mat, rot=0.0, top=1.0, bot=1.0, jit=0.0):
    d.loft(A, [rect(cx, cy, z0, w, dp, rot, bot), rect(cx, cy, z0 + h, w, dp, rot, top, jit)], mat)


def tube(A, cx, cy, z0, z1, r0, r1, mat, n=12, bulge=0.0, rows=5):
    out = []
    for k in range(rows):
        t = k / (rows - 1); out.append(poly(r0 + (r1 - r0) * t + bulge * sin(pi * t), z0 + (z1 - z0) * t, n, ox=cx, oy=cy))
    d.loft(A, out, mat)


def profile(A, cx, cy, pts, mat, n=12):
    """Lathe: pts = [(z, r), ...] bottom to top."""
    d.loft(A, [poly(r, z, n, ox=cx, oy=cy) for z, r in pts], mat)

