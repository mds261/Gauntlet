"""Ashen Knight regalia, fitted to the Darkplates knight by raycasting its rest pose.

blender --background --factory-startup --python ashen_knight.py -- <darkplates-knight.glb> <out_dir>

Exports (cm, +X front, Z up, origin on the attach bone, same paths the game already loads):
  RegentCrest0.fbx   forged comb crest + singed horsehair tail        (bone: head)
  DiademKnight.fbx   engraved brass brow band + Three Fires plaque    (bone: head)
  RegentCollar0.fbx  order medallion, leather straps, torn tabard     (bone: spine_03 + 5cm)
  AstraTrain0.fbx    torn, singed skinned cape, bones Root + Fold0-4  (actor root, actor units)
Also writes tileable detail maps (textures/), AshenKnight.blend and qa_turnaround.png.
"""
import bpy, bmesh, sys, random
import numpy as np
from math import sin, cos, pi, tau, radians
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from pathlib import Path

GLB, OUT = map(Path, sys.argv[sys.argv.index('--') + 1:][:2])
(OUT / 'textures').mkdir(parents=True, exist_ok=True)
random.seed(7); rng = np.random.default_rng(7)
RATIO = 197 / 186  # game scales the 186 cm knight to 197 actor units
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------------------------------------------------------------- materials
PALETTE = {  # slot: (linear rgb, metallic, roughness). Unreal MIs use the same names.
    'AshenSteel': ((.045, .048, .052), .9, .42), 'AshenBrass': ((.33, .21, .09), .85, .5),
    'AshenWool': ((.16, .022, .018), 0, .86), 'AshenSinged': ((.03, .022, .02), 0, .95),
    'AshenLeather': ((.07, .045, .03), 0, .7), 'AshenThread': ((.28, .17, .06), .4, .6)}
MATS = {}
for k, (c, m, r) in PALETTE.items():
    mat = bpy.data.materials.new(k); mat.use_nodes = True
    p = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = (*c, 1)
    p.inputs['Metallic'].default_value = m
    p.inputs['Roughness'].default_value = r
    MATS[k] = mat

# ---------------------------------------------------------------- detail textures
N = 512
def fnoise(beta, seed):
    r = np.random.default_rng(seed); f = np.fft.fftfreq(N)
    k = np.sqrt(f[None, :] ** 2 + f[:, None] ** 2); k[0, 0] = 1
    spec = (r.normal(size=(N, N)) + 1j * r.normal(size=(N, N))) / k ** beta; spec[0, 0] = 0
    a = np.real(np.fft.ifft2(spec)); a -= a.min(); return a / a.max()
def to_normal(h, strength):  # DirectX convention, row 0 = top
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    n = np.dstack([-gx, -gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * .5 + .5
def save_png(name, rgb, linear):
    img = bpy.data.images.new(name, N, N, alpha=False)
    img.colorspace_settings.name = 'Non-Color' if linear else 'sRGB'
    px = np.dstack([rgb, np.ones((N, N))]).astype(np.float32)[::-1]
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = str(OUT / 'textures' / (name + '.png')); img.file_format = 'PNG'; img.save()
# scratches: wrapped anti-aliased segments, mostly one dominant direction
Y, X = np.mgrid[0:N, 0:N].astype(np.float32)
scr = np.zeros((N, N), np.float32)
for i in range(260):
    x0, y0 = rng.uniform(0, N, 2); ang = rng.normal(.5, .35) if i % 4 else rng.uniform(0, pi)
    ln = rng.uniform(15, 110); w = rng.uniform(.5, 1.3); d = Vector((cos(ang), sin(ang)))
    dx = (X - x0 + N / 2) % N - N / 2; dy = (Y - y0 + N / 2) % N - N / 2
    t = np.clip(dx * d.x + dy * d.y, 0, ln)
    dist = np.hypot(dx - t * d.x, dy - t * d.y)
    scr = np.maximum(scr, np.clip(1 - dist / w, 0, 1) * rng.uniform(.4, 1))
dents = fnoise(1.9, 1); grime = fnoise(1.5, 2); speck = .55 * fnoise(.4, 3) + .45 * fnoise(1.1, 4)
save_png('T_Ashen_Metal_N', to_normal(dents * 6 - scr * .5 + fnoise(.6, 5) * .25, 2.2), True)
grime_c = np.clip((grime - .35) * 1.9, 0, 1)
save_png('T_Ashen_Masks', np.dstack([np.clip(scr * 1.2, 0, 1), grime_c, speck]), True)
T = 32  # twill threads per tile
u, v = X / N * T, Y / N * T; cu, cv = np.floor(u), np.floor(v); fu, fv = u - cu, v - cv
over = ((cu + cv) % 4) < 2
h = np.where(over, np.sin(pi * fu) ** .6 * (.75 + .25 * np.sin(pi * fv)), np.sin(pi * fv) ** .6 * (.75 + .25 * np.sin(pi * fu)))
h = h * (.85 + .3 * fnoise(1.2, 6)) + .12 * fnoise(.3, 7)
save_png('T_Ashen_Weave_N', to_normal(h, 1.6), True)

# ---------------------------------------------------------------- knight rest pose
bpy.ops.import_scene.gltf(filepath=str(GLB))
for o in list(bpy.data.objects):
    if o.type == 'MESH' and len(o.data.vertices) < 100: bpy.data.objects.remove(o)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
knight = next(o for o in bpy.data.objects if o.type == 'MESH')
root = arm
while root.parent: root = root.parent
root.scale = Vector(root.scale) * 100  # metres -> centimetre numbers
arm.data.pose_position = 'REST'
bpy.context.view_layer.update()
scene.unit_settings.scale_length = .01
ev = knight.evaluated_get(bpy.context.evaluated_depsgraph_get())
kbm = bmesh.new(); kbm.from_mesh(ev.to_mesh()); kbm.transform(knight.matrix_world); kbm.normal_update()
BVH = BVHTree.FromBMesh(kbm)
R = Matrix(((0, -1, 0), (1, 0, 0), (0, 0, 1)))  # knight faces -Y: piece X = -ky, Y = kx
RT = R.transposed()
def bone(name): return arm.matrix_world @ arm.data.bones[name].head_local

class Frame:
    def __init__(s, origin, scale=1.0): s.o = Vector(origin); s.k = scale
    def to_w(s, p): return s.o + RT @ (Vector(p) * s.k)
    def to_p(s, w): return (R @ (Vector(w) - s.o)) / s.k
    def matrix(s): return Matrix.Translation(s.o) @ RT.to_4x4() @ Matrix.Scale(s.k, 4)
    def cast(s, p0, d, reach=60.0):
        """Distance along piece direction d from p0 to the outermost knight surface."""
        d = Vector(d).normalized(); w0 = s.to_w(p0); dw = (RT @ d).normalized()
        hit = BVH.ray_cast(w0 + dw * reach * s.k, -dw, reach * s.k)
        return (reach * s.k - hit[3]) / s.k if hit[0] else 0.0
    def push(s, p, gap):
        w = s.to_w(p); loc, nrm, _, _ = BVH.find_nearest(w)
        if loc is not None and (w - loc).dot(nrm) < gap * s.k: w = loc + nrm * gap * s.k
        return s.to_p(w)

# ---------------------------------------------------------------- mesh builders
class Asset:
    def __init__(s, name): s.name, s.v, s.f, s.m = name, [], [], []
def loft(A, rows, mat, closed=True, caps=True):
    rows = [[Vector(p) for p in r] for r in rows]; n = len(rows[0]); b = len(A.v)
    for r in rows: A.v += [tuple(p) for p in r]
    fs = [(b + i * n + j, b + i * n + (j + 1) % n, b + (i + 1) * n + (j + 1) % n, b + (i + 1) * n + j)
          for i in range(len(rows) - 1) for j in range(n if closed else n - 1)]
    if caps and closed:
        fs += [tuple(b + j for j in reversed(range(n))), tuple(b + (len(rows) - 1) * n + j for j in range(n))]
    A.f += fs; A.m += [mat] * len(fs)
def frames(path, up):
    out = []
    for i in range(len(path)):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        sd = up.cross(t)
        if sd.length < 1e-4: sd = Vector((0, 1, 0)).cross(t)
        sd.normalize(); out.append((t, sd, t.cross(sd)))
    return out
def sweep(A, path, prof, mat, up=(0, 0, 1), scales=None, caps=True):
    path = [Vector(p) for p in path]
    rows = [[p + sd * (a * (scales[i] if scales else 1)) + n * (b * (scales[i] if scales else 1)) for a, b in prof]
            for i, (p, (t, sd, n)) in enumerate(zip(path, frames(path, Vector(up))))]
    loft(A, rows, mat, True, caps)
def ring(r, n=10): return [(r * cos(a), r * sin(a)) for a in np.linspace(0, tau, n, endpoint=False)]
def ball(A, c, r, mat, n=6):
    c = Vector(c)
    loft(A, [[c + Vector((r * sin(pi * k / n) * cos(a), r * sin(pi * k / n) * sin(a), r * cos(pi * k / n)))
              for a in np.linspace(0, tau, 2 * n, endpoint=False)] for k in range(1, n)], mat)
def plate(A, poly, o, ax, ay, az, depth, mat):
    o, ax, ay, az = map(Vector, (o, ax, ay, az))
    loft(A, [[o + ax * x + ay * y for x, y in poly], [o + ax * x + ay * y + az * depth for x, y in poly]], mat)
def sheet(A, G, off, matf):
    """Two-sided cloth from a grid of rows; back surface = front + off; rim closes the edges."""
    G = [[Vector(p) for p in r] for r in G]; off = Vector(off); H, W = len(G), len(G[0]); b = len(A.v)
    A.v += [tuple(p) for r in G for p in r] + [tuple(p + off) for r in G for p in r]
    F = lambda i, j: b + i * W + j; Bk = lambda i, j: b + H * W + i * W + j
    for i in range(H - 1):
        for j in range(W - 1):
            m = matf(i, j)
            A.f += [(F(i, j), F(i, j + 1), F(i + 1, j + 1), F(i + 1, j)), (Bk(i, j), Bk(i + 1, j), Bk(i + 1, j + 1), Bk(i, j + 1))]
            A.m += [m, m]
    edge = [(0, j) for j in range(W)] + [(i, W - 1) for i in range(1, H)] + [(H - 1, j) for j in range(W - 2, -1, -1)] + [(i, 0) for i in range(H - 2, 0, -1)]
    for (i, j), (k, l) in zip(edge, edge[1:] + edge[:1]):
        A.f.append((F(i, j), Bk(i, j), Bk(k, l), F(k, l))); A.m.append(matf(min(i, H - 2), min(j, W - 2)))
def flame(cx, base, h, w, lean=0.0, n=30):
    pts = []
    for a in np.linspace(0, tau, n, endpoint=False):
        yy = (cos(a) + 1) / 2; x = sin(a) * abs(sin(a / 2)) ** 1.6
        pts.append((cx + w * x + lean * h * yy ** 2 + .1 * w * sin(2 * pi * yy), base + h * yy))
    return pts
def sigil(size):  # the Three Fires: a tall central tongue flanked by two leaning flames
    return [[(x * size, y * size) for x, y in f] for f in
            (flame(0, 0, 1, .34), flame(-.36, .02, .68, .25, -.22), flame(.36, .02, .68, .25, .22))]
def build(A, sharp=50):
    mesh = bpy.data.meshes.new(A.name); mesh.from_pydata(A.v, [], A.f)
    names = list(dict.fromkeys(A.m))
    for k in names: mesh.materials.append(MATS[k])
    for p, k in zip(mesh.polygons, A.m): p.material_index = names.index(k); p.use_smooth = True
    bm = bmesh.new(); bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(mesh); bm.free()
    mesh.set_sharp_from_angle(angle=radians(sharp))
    uv = mesh.uv_layers.new()
    for p in mesh.polygons:
        ax = max(range(3), key=lambda k: abs(p.normal[k]))
        for li in p.loop_indices:
            c = mesh.vertices[mesh.loops[li].vertex_index].co
            uv.data[li].uv = (c[(ax + 1) % 3] / 25, c[(ax + 2) % 3] / 25)
    obj = bpy.data.objects.new(A.name, mesh); scene.collection.objects.link(obj)
    tris = sum(len(p.vertices) - 2 for p in mesh.polygons)
    print('ASHEN', A.name, 'tris', tris, 'slots', names, 'dims', [round(d, 1) for d in obj.dimensions])
    return obj
FBX = dict(use_selection=True, apply_unit_scale=True, axis_forward='-Y', axis_up='Z', use_triangles=True,
           bake_anim=False, mesh_smooth_type='FACE', add_leaf_bones=False)
def export(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(filepath=str(OUT / (name + '.fbx')), **FBX)

HEAD = Frame(bone('head'))
COL = Frame(bone('spine_03') + Vector((0, 0, 5 / RATIO)))
CAPE = Frame(Vector((0, 0, 0)), 1 / RATIO)  # cape lives in actor units at actor (-0.9, 0, 159)
placed = []

# ---------------------------------------------------------------- crest: forged comb + singed tail
A = Asset('RegentCrest0')
phis = np.radians(np.linspace(46, -104, 64)); base, top = [], []
for k, ph in enumerate(phis):
    d = Vector((sin(ph), 0, cos(ph))); r = HEAD.cast((0, 0, 0), d); s = k / (len(phis) - 1)
    h = .6 + 6.4 * sin(pi * s) ** .55 - sum(1.1 * max(0, 1 - abs(s - c) / .035) for c in (.28, .46, .64))
    base.append(d * (r - .6)); top.append(d * (r + h))
poly = [(p.x, p.z) for p in base] + [(p.x, p.z) for p in reversed(top)]
plate(A, poly, (0, -.42, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), .84, 'AshenSteel')
sweep(A, [p + p.normalized() * .1 for p in top[2:-2]], [(0, -.56), (.36, -.44), (.55, 0), (.36, .44), (0, .56), (-.3, 0)], 'AshenBrass', up=(0, 1, 0))
sweep(A, [p.normalized() * (p.length + .55) for p in base[3:-3]], [(-.1, -1.0), (.42, -.82), (.42, .82), (-.1, 1.0)], 'AshenBrass', up=(0, 1, 0))
for k in range(5, len(base) - 5, 6):
    for sy in (-1, 1): ball(A, base[k].normalized() * (base[k].length + 1.25) + Vector((0, sy * .72, 0)), .36, 'AshenBrass')
ds = Vector((sin(radians(-100)), 0, cos(radians(-100)))); P = ds * (HEAD.cast((0, 0, 0), ds) + .2)
D = (ds + Vector((-.6, 0, 0))).normalized()
sweep(A, [P - D * .5, P + D * 3.2], ring(1.25, 12), 'AshenBrass')
sweep(A, [P + D * 2.5, P + D * 3.3], ring(1.6, 12), 'AshenBrass')
for i in range(42):
    L = random.uniform(14, 22); sp = random.uniform(-6, 6)
    S0 = P + D * 3.0 + Vector((0, random.uniform(-.8, .8), random.uniform(-.7, .7)))
    ts = np.linspace(0, 1, 14)
    pts = [HEAD.push(S0 + D * (3.5 * t) + Vector((-L * .42 * t, sp * t ** 1.4 + .6 * sin(t * 5 + i), -L * .88 * t ** 1.7)), .9) for t in ts]
    sc = [(1 - t) ** .45 + .25 for t in ts]; prof = [(0, -.38), (.09, 0), (0, .38), (-.09, 0)]
    cut = 10 - i % 3
    sweep(A, pts[:cut + 1], prof, 'AshenWool', up=(0, 1, 0), scales=sc[:cut + 1])
    sweep(A, pts[cut:], prof, 'AshenSinged', up=(0, 1, 0), scales=sc[cut:])
o = build(A); export([o], A.name); placed.append((o, HEAD))

# ---------------------------------------------------------------- Three Fires plaque seated on the dome, ahead of the crest
A = Asset('DiademKnight')
def dome(ph): d = Vector((sin(ph), 0, cos(ph))); return d * HEAD.cast((0, 0, 0), d)
ph = radians(63); Q0, Qa, Qb = dome(ph), dome(ph + radians(4)), dome(ph - radians(4))
vq = (Qb - Qa).normalized(); nq = vq.cross(Vector((0, 1, 0))).normalized()
if nq.dot(Q0) < 0: nq = -nq
Q = Q0 - nq * .15; lozenge = [(0, -2.4), (1.5, -1.0), (1.5, 1.2), (0, 2.6), (-1.5, 1.2), (-1.5, -1.0)]
plate(A, lozenge, Q, (0, 1, 0), vq, nq, .38, 'AshenSteel')
rim = [Q + nq * .36 + Vector((0, x, 0)) + vq * y for x, y in lozenge + lozenge[:1]]
sweep(A, rim, ring(.17, 6), 'AshenBrass', up=tuple(nq))
for f in sigil(3.4): plate(A, [(x, y - 1.75) for x, y in f], Q + nq * .38, (0, 1, 0), vq, nq, .3, 'AshenBrass')
o = build(A); export([o], A.name); placed.append((o, HEAD))

# ---------------------------------------------------------------- order medallion, straps, torn tabard
A = Asset('RegentCollar0')
def F(y, z): return COL.cast((0, y, z), (1, 0, 0))
def nrm(y, z): return Vector((1, -(F(y + 1, z) - F(y - 1, z)) / 2, -(F(y, z + 1) - F(y, z - 1)) / 2)).normalized()
Mz = 8.0; nM = nrm(0, Mz); M = Vector((F(0, Mz) + .15, 0, Mz))
axm = (Vector((0, 1, 0)) - nM * nM.y).normalized(); aym = nM.cross(axm)
sweep(A, [M - nM * .2, M + nM * .7], ring(3.4, 28), 'AshenSteel', up=tuple(aym))
sweep(A, [M + nM * .62 + axm * 3.3 * cos(a) + aym * 3.3 * sin(a) for a in np.linspace(0, tau, 41)], ring(.3, 8), 'AshenBrass', up=tuple(nM))
for f in sigil(4.4): plate(A, [(x, y - 2.3) for x, y in f], M + nM * .7, axm, aym, nM, .32, 'AshenBrass')
def strap(pts, width, th, mat):
    rows = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); n = nrm(p.y, p.z); sd = n.cross(t).normalized()
        rows.append([p - sd * width / 2, p - sd * width / 2 + n * th, p + sd * width / 2 + n * th, p + sd * width / 2])
    loft(A, rows, mat)
for sy in (-1, 1):
    pts = [Vector((F(sy * (1.8 + 6.5 * s), Mz + 2.6 + 9 * s) + .2, sy * (1.8 + 6.5 * s), Mz + 2.6 + 9 * s)) for s in np.linspace(0, 1, 10)]
    strap(pts, 1.7, .3, 'AshenLeather')
    ball(A, pts[0] + nrm(pts[0].y, pts[0].z) * .35, .4, 'AshenBrass'); ball(A, pts[-1] + nrm(pts[-1].y, pts[-1].z) * .35, .4, 'AshenBrass')
zt, zb = Mz - 4.0, -22.0
def panel_x(y, z):  # cloth falls straight from the breastplate bulge with a slight inward drape
    x = -1e9; zz = zt
    while zz >= z - 1e-6:
        x = max(F(y, zz) + .55, x - .12); zz -= 1.0
    return x
cols = np.linspace(-1, 1, 19); tear = .05 + np.abs(np.cumsum(rng.normal(0, .03, 19)))
for _ in range(4):
    u0, dep, wid = rng.uniform(-.8, .8), rng.uniform(.1, .24), rng.uniform(.06, .12)
    tear += dep * np.clip(1 - np.abs(cols - u0) / wid, 0, None)
G = []
for s in np.linspace(0, 1, 24):
    row = []
    for j, uu in enumerate(cols):
        z = zt + (zb - zt) * s * (1 - tear[j]); w = 5.4 + 2.6 * (zt - z) / (zt - zb); y = uu * w
        fold = (.25 + .9 * s) * (sin(y * 1.1 + s * 2) + .5 * sin(y * 2.3 - 1))
        row.append(Vector((panel_x(y, z) + fold + .45 * s, y, z)))
    G.append(row)
sheet(A, G, (-.28, 0, 0), lambda i, j: 'AshenSinged' if i >= 20 else 'AshenWool')
sweep(A, [Vector((panel_x(y, zt) + .6, y, zt + .3)) for y in np.linspace(-7.2, 7.2, 12)], ring(.35, 8), 'AshenBrass', up=(1, 0, 0))
for sy in (-1, 1): ball(A, Vector((panel_x(sy * 7.4, zt) + .6, sy * 7.6, zt + .3)), .55, 'AshenBrass')
for f in sigil(7.0):
    pts = [Vector((panel_x(x, -11.5 + y) + .45, x, -11.5 + y)) for x, y in f[::2] + f[:1]]
    sweep(A, pts, ring(.16, 5), 'AshenThread', up=(1, 0, 0))
o = build(A, 40); export([o], A.name); placed.append((o, COL))

# ---------------------------------------------------------------- torn, singed cape (skinned)
A = Asset('AstraTrain0'); L = 116.0; OFF = Vector((-.9, 0, 159.0))
cols = np.linspace(-1, 1, 57); walk = np.cumsum(rng.normal(0, .012, 57)); walk -= walk.mean()
tear = .03 + np.abs(walk)
for _ in range(6):
    u0, dep, wid = rng.uniform(-.9, .9), rng.uniform(.06, .16), rng.uniform(.03, .07)
    tear += dep * np.clip(1 - np.abs(cols - u0) / wid, 0, None)
tend = 1 - tear
def drape(t, u):
    fold = cos(13 * u + t * 1.6) + .55 * sin(27 * u - t * 2.7) + .3 * sin(41 * u + 1)
    return Vector((-16 - 10 * t - 7 * t * t + (1.8 + 4.6 * t) * fold + 6 * u * u, u * (21 + 9 * t), -L * t + abs(u) ** 1.8 * (8 + 7 * t)))
G = []
for i, s in enumerate(np.linspace(0, 1, 36)):
    row = []
    for j, uu in enumerate(cols):
        p = drape(s * tend[j], uu)
        if s < .6: p = CAPE.push(p + OFF, 1.7) - OFF  # keep the drape off the back plate
        row.append(p)
    G.append(row)
sheet(A, G, (.35, 0, 0), lambda i, j: 'AshenSinged' if (i + .5) / 35 > 1 - .055 / tend[j] else 'AshenWool')
sweep(A, [p + Vector((-.2, 0, .5)) for p in G[0]], ring(.75, 8), 'AshenWool', up=(1, 0, 0))
for j in range(4, 57, 8): ball(A, G[0][j] + Vector((-.9, 0, .4)), .42, 'AshenBrass')
for f in sigil(20):
    seg = [(x, y - 44) for x, y in f] + [(f[0][0], f[0][1] - 44)]
    for a in range(0, len(seg) - 1, 3):
        if random.random() < .18: continue  # frayed, missing stitches
        pts = []
        for x, y in seg[a:a + 4]:
            t = -y / L; pts.append(drape(t, x / (21 + 9 * t)) + Vector((-.5, 0, 0)))
        if len(pts) > 1: sweep(A, pts, ring(.2, 5), 'AshenThread', up=(1, 0, 0))
obj = build(A, 60)
armd = bpy.data.armatures.new('AstraTrain0Rig'); rig = bpy.data.objects.new('Armature', armd)
scene.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
bones = [('Root', (0, 0, 0), None)] + [('Fold%d' % j, (-17 - 12 * (j / 5) - 9 * (j / 5) ** 2, 0, -L * j / 5), 'Root' if j == 0 else 'Fold%d' % (j - 1)) for j in range(5)]
for nme, hd, par in bones:
    eb = armd.edit_bones.new(nme); eb.head = hd; eb.tail = Vector(hd) + Vector((0, 0, 8))
    if par: eb.parent = armd.edit_bones[par]
bpy.ops.object.mode_set(mode='OBJECT')
obj.parent = rig; obj.modifiers.new('Skin', 'ARMATURE').object = rig
groups = {b[0]: obj.vertex_groups.new(name=b[0]) for b in bones}
def mix(x, a, b): f = min(1., max(0., x)); return {a: 1 - f, b: f}
for v in obj.data.vertices:
    f = min(4., max(0., (-v.co.z / L * 5) - .45))
    w = mix(-v.co.z / 9, 'Root', 'Fold0') if f == 0 else mix(f - min(3, int(f)), 'Fold%d' % min(3, int(f)), 'Fold%d' % (min(3, int(f)) + 1))
    for g, x in w.items():
        if x > 0: groups[g].add([v.index], x, 'REPLACE')
export([rig, obj], 'AstraTrain0')
rig.matrix_world = Frame(CAPE.to_w(OFF), 1 / RATIO).matrix()

# ---------------------------------------------------------------- QA turnaround
for o, fr in placed: o.matrix_world = fr.matrix()
for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE', 'CYCLES'):
    try: scene.render.engine = eng; break
    except TypeError: pass
if scene.render.engine == 'CYCLES': scene.cycles.samples = 24
scene.world = bpy.data.worlds.new('W'); scene.world.use_nodes = True
bg = next(n for n in scene.world.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.035, .035, .04, 1)
for nme, rot, col, e in [('Key', (50, 0, -35), (1, .82, .66), 3.2), ('Rim', (60, 0, 160), (.6, .75, 1), 4.0), ('Fill', (70, 0, 60), (.8, .8, .9), .7)]:
    l = bpy.data.objects.new(nme, bpy.data.lights.new(nme, 'SUN')); l.data.energy = e; l.data.color = col
    l.rotation_euler = [radians(a) for a in rot]; scene.collection.objects.link(l)
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); scene.collection.objects.link(cam); scene.camera = cam
cam.data.type = 'ORTHO'; scene.render.resolution_x, scene.render.resolution_y = 420, 700
shots = []
for nme, ang, zc, sc in [('front', 0, 95, 215), ('34', 40, 95, 215), ('side', 90, 95, 215), ('back', 180, 95, 215), ('close', 25, 158, 62)]:
    d = RT @ Vector((cos(radians(ang)), sin(radians(ang)), .12)); tgt = Vector((0, 0, zc))
    cam.location = tgt + d * 500; cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.ortho_scale = sc; scene.render.filepath = str(OUT / ('qa_' + nme + '.png'))
    bpy.ops.render.render(write_still=True); shots.append(scene.render.filepath)
ims = [np.array(bpy.data.images.load(p).pixels[:]).reshape(700, 420, 4) for p in shots]
sheet_img = np.concatenate(ims, axis=1); out = bpy.data.images.new('qa', 2100, 700)
out.pixels.foreach_set(sheet_img.astype(np.float32).ravel())
out.filepath_raw = str(OUT / 'qa_turnaround.png'); out.file_format = 'PNG'; out.save()
for o in {root, *root.children_recursive}:
    bpy.data.objects.remove(o)
for img in list(bpy.data.images):
    if img.packed_file or img.name.startswith('T_Knight'): bpy.data.images.remove(img)
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'AshenKnight.blend'))
print('ASHEN DONE', OUT)
