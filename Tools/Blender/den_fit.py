"""Goblin Den fitting workshop (Blender 4.5).

Gear is modelled in world space against a champion's rest pose (glb, scaled to cm), conformed to
per-bone surface regions by raycasts, then exported in its attach frame: cm, +X front, Z up, actor
axes, origin on the attach bone (what AGoblinDenMode::Fit expects). Capes are exported in actor units
with the Root + Fold0-4 rig the game's Cloth() drives.
"""
import bpy, bmesh, random
import numpy as np
from math import sin, cos, pi, tau, radians, atan2
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from pathlib import Path

R = Matrix(((0, -1, 0), (1, 0, 0), (0, 0, 1)))  # rest poses face -Y: piece X = -wy, piece Y = wx
RT = R.transposed()
FWD, LEFT, UP = Vector((0, -1, 0)), Vector((1, 0, 0)), Vector((0, 0, 1))
MATS, S = {}, {}

def palette(p):
    for k, (c, m, r) in p.items():
        mat = bpy.data.materials.new(k); mat.use_nodes = True
        b = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = m; b.inputs['Roughness'].default_value = r
        MATS[k] = mat

def load(glb, hide_slots=()):
    """Import a champion in rest pose (cm numbers), drop hidden material slots, index vertices by dominant bone."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(glb))
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and len(o.data.vertices) < 100: bpy.data.objects.remove(o)
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    body = next(o for o in bpy.data.objects if o.type == 'MESH')
    root = arm
    while root.parent: root = root.parent
    root.scale = Vector(root.scale) * 100
    arm.data.pose_position = 'REST'
    bpy.context.view_layer.update()
    bpy.context.scene.unit_settings.scale_length = .01
    if hide_slots:
        bm = bmesh.new(); bm.from_mesh(body.data)
        drop = {i for i, s in enumerate(body.material_slots) if s.name.split('.')[0] in hide_slots}
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in drop], context='FACES')
        bm.to_mesh(body.data); bm.free()
    M = body.matrix_world; names = [g.name for g in body.vertex_groups]
    S.update(arm=arm, body=body, root=root, co=[M @ v.co for v in body.data.vertices],
             dom=[names[max(v.groups, key=lambda g: g.weight).group] if len(v.groups) else '' for v in body.data.vertices],
             polys=[tuple(p.vertices) for p in body.data.polygons], bvh={})
    return arm, body

def region(*bones):
    """BVH of faces mostly weighted to the given bones (all faces when no bones are given)."""
    key = tuple(sorted(bones))
    if key not in S['bvh']:
        keep = set(bones); dom = S['dom']
        polys = [p for p in S['polys'] if not keep or sum(dom[i] in keep for i in p) * 2 >= len(p)]
        S['bvh'][key] = BVHTree.FromPolygons(S['co'], polys)
    return S['bvh'][key]

def bone(name, tail=False):
    b = S['arm'].data.bones[name]
    return S['arm'].matrix_world @ (b.tail_local if tail else b.head_local)

class Frame:
    def __init__(s, origin, scale=1.0): s.o = Vector(origin); s.k = scale
    def to_w(s, p): return s.o + RT @ (Vector(p) * s.k)
    def to_p(s, w): return (R @ (Vector(w) - s.o)) / s.k
    def matrix(s): return Matrix.Translation(s.o) @ RT.to_4x4() @ Matrix.Scale(s.k, 4)

def cast(bvh, origin, d, inside=False, reach=45.0):
    """Distance from origin along d to the outermost surface (inside=True: first surface from origin)."""
    d = Vector(d).normalized(); o = Vector(origin)
    hit = bvh.ray_cast(o, d, reach) if inside else bvh.ray_cast(o + d * reach, -d, reach)
    if hit[0] is None: return None
    return hit[3] if inside else reach - hit[3]

def basis(A, ref=FWD):
    A = Vector(A).normalized(); U = (Vector(ref) - A * Vector(ref).dot(A)).normalized(); return A, U, A.cross(U)

def cyl(bvh, O, A, hs, ths, off, ref=FWD, inside=False, sym=False, fallback=None):
    """Grid [h][theta] of surface points offset by off around axis O + A*h; theta 0 = ref side.
    sym=True takes the larger radius of theta and -theta, so one asset fits mirrored limbs."""
    A, U, V = basis(A, ref); O = Vector(O); G, D = [], []; last = None
    for h in hs:
        row, dirs = [], []
        for th in ths:
            d = U * cos(th) + V * sin(th); r = cast(bvh, O + A * h, d, inside)
            if sym:
                r2 = cast(bvh, O + A * h, U * cos(th) - V * sin(th), inside)
                r = max([x for x in (r, r2) if x is not None], default=None)
            row.append(r); dirs.append(d)
        valid = [i for i, x in enumerate(row) if x is not None]
        if not valid and last is None and fallback is not None:
            return cyl(fallback, O, A, hs, ths, off, ref, inside, sym)
        if not valid and last is None: raise RuntimeError('no surface at h=%s' % h)
        row = last if not valid else [x if x is not None else row[min(valid, key=lambda k: abs(k - i))] for i, x in enumerate(row)]
        last = row
        G.append([O + A * h + d * (r + off) for r, d in zip(row, dirs)]); D.append(dirs)
    return G, D

class Asset:
    def __init__(s, name, frame): s.name, s.frame, s.v, s.f, s.m = name, frame, [], [], []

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
        if sd.length < 1e-4: sd = Vector((0.31, 0.95, 0.07)).cross(t)
        sd.normalize(); out.append((t, sd, t.cross(sd)))
    return out

def sweep(A, path, prof, mat, up=UP, scales=None, caps=True):
    path = [Vector(p) for p in path]
    loft(A, [[p + sd * (a * (scales[i] if scales else 1)) + n * (b * (scales[i] if scales else 1)) for a, b in prof]
             for i, (p, (t, sd, n)) in enumerate(zip(path, frames(path, Vector(up))))], mat, True, caps)

def ring(r, n=8): return [(r * cos(a), r * sin(a)) for a in np.linspace(0, tau, n, endpoint=False)]

def ball(A, c, r, mat, n=6, stretch=(1, 1, 1)):
    c = Vector(c)
    loft(A, [[c + Vector((r * stretch[0] * sin(pi * k / n) * cos(a), r * stretch[1] * sin(pi * k / n) * sin(a), r * stretch[2] * cos(pi * k / n)))
              for a in np.linspace(0, tau, 2 * n, endpoint=False)] for k in range(1, n)], mat)

def capsule(A, p, q, r, mat, knuckle=.25):
    """Bone-like capsule with knuckled ends."""
    p, q = Vector(p), Vector(q); ts = np.linspace(0, 1, 9)
    sc = [.55 + knuckle * (abs(2 * t - 1) ** 3) + .3 * sin(pi * t) ** .5 for t in ts]
    sweep(A, [p.lerp(q, t) for t in ts], ring(r, 8), mat, up=Vector((.3, .2, .93)), scales=sc)

def plate(A, poly, o, ax, ay, az, depth, mat):
    o, ax, ay, az = map(Vector, (o, ax, ay, az))
    loft(A, [[o + ax * x + ay * y for x, y in poly], [o + ax * x + ay * y + az * depth for x, y in poly]], mat)

def sheet(A, G, Gb, matf, closed=False):
    """Two-sided panel between grid G (inner) and Gb (outer); rim closes open edges."""
    if closed: G = [r + r[:1] for r in G]; Gb = [r + r[:1] for r in Gb]
    G = [[Vector(p) for p in r] for r in G]; Gb = [[Vector(p) for p in r] for r in Gb]
    H, W = len(G), len(G[0]); b = len(A.v)
    A.v += [tuple(p) for r in G for p in r] + [tuple(p) for r in Gb for p in r]
    F = lambda i, j: b + i * W + j; B = lambda i, j: b + H * W + i * W + j
    for i in range(H - 1):
        for j in range(W - 1):
            m = matf(i, j)
            A.f += [(F(i, j), F(i + 1, j), F(i + 1, j + 1), F(i, j + 1)), (B(i, j), B(i, j + 1), B(i + 1, j + 1), B(i + 1, j))]
            A.m += [m, m]
    edge = [(0, j) for j in range(W)] + [(i, W - 1) for i in range(1, H)] + [(H - 1, j) for j in range(W - 2, -1, -1)] + [(i, 0) for i in range(H - 2, 0, -1)]
    for (i, j), (k, l) in zip(edge, edge[1:] + edge[:1]):
        if closed and j == l and j in (0, W - 1): continue
        A.f.append((F(i, j), F(k, l), B(k, l), B(i, j))); A.m.append(matf(min(i, H - 2), min(j, W - 2)))

def band(A, G, D, thick, matf, closed=False):
    sheet(A, G, [[p + d * thick for p, d in zip(r, dr)] for r, dr in zip(G, D)], matf, closed)

def spiral(A, bvh, O, Ax, h0, h1, turns, width, thick, off, mat, ref=FWD, sym=False, phase=0.0, steps=None):
    Ax, U, V = basis(Ax, ref); O = Vector(O); n = steps or int(36 * turns) + 2; rows = []
    for t in np.linspace(0, 1, n):
        h = h0 + (h1 - h0) * t; th = phase + tau * turns * t
        G, D = cyl(bvh, O, Ax, [h], [th], off, ref, sym=sym, fallback=region()); p, d = G[0][0], D[0][0]
        rows.append([p - Ax * width / 2, p - Ax * width / 2 + d * thick, p + Ax * width / 2 + d * thick, p + Ax * width / 2])
    loft(A, rows, mat)

def stitches(A, pts, normals, mat, gap=1.3, dash=.75, r=.11, lift=.18):
    """Raised running stitch along a surface polyline."""
    pts = [Vector(p) for p in pts]; acc = 0.0
    for a, b, n in zip(pts, pts[1:], normals):
        seg = (b - a).length
        while acc < seg:
            s = a + (b - a) * (acc / seg) + Vector(n) * lift
            e = s + (b - a).normalized() * dash
            sweep(A, [s, e], ring(r, 4), mat, up=Vector(n)); acc += gap
        acc -= seg

def build(A, sharp=50):
    mesh = bpy.data.meshes.new(A.name)
    mesh.from_pydata([tuple(A.frame.to_p(v)) for v in A.v], [], A.f)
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
    obj = bpy.data.objects.new(A.name, mesh); bpy.context.scene.collection.objects.link(obj)
    print('DEN', A.name, 'tris', sum(len(p.vertices) - 2 for p in mesh.polygons), 'slots', names, 'dims', [round(d, 1) for d in obj.dimensions])
    return obj

FBX = dict(use_selection=True, apply_unit_scale=True, axis_forward='-Y', axis_up='Z', use_triangles=True,
           bake_anim=False, mesh_smooth_type='FACE', add_leaf_bones=False)
def export(objs, out, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(filepath=str(Path(out) / (name + '.fbx')), **FBX)

def finish(A, out, sharp=50):
    obj = build(A, sharp); export([obj], out, A.name); obj.matrix_world = A.frame.matrix(); return obj

def cape(name, out, ratio, collar, length, wtop, wbot, matf, tears, bvh, seed=3, cols=57, rows=34, depth=1.0):
    """Skinned cape in actor units hung at actor (-0.9, 0, collar). length(u) per column, u=-1 right .. +1 left."""
    rng = np.random.default_rng(seed); us = np.linspace(-1, 1, cols)
    walk = np.convolve(np.cumsum(rng.normal(0, .012, cols)), np.ones(5) / 5, 'same'); walk -= walk.mean(); tear = .03 + np.abs(walk)
    for dep, wid in tears:
        u0 = rng.uniform(-.92, .92); tear += dep * np.clip(1 - np.abs(us - u0) / wid, 0, None)
    off = Vector((-.9, 0, collar)); world = Frame(Vector((0, 0, 0)), 1 / ratio)
    Lmax = max(length(u) for u in us)
    def drape(t, u):
        L = length(u); fold = cos(13 * u + t * 1.6) + .55 * sin(27 * u - t * 2.7) + .3 * sin(41 * u + 1)
        return Vector((-15 - 10 * t - 7 * t * t + depth * (1.6 + 4.2 * t) * fold + 6 * u * u, u * (wtop + (wbot - wtop) * t), -L * t + abs(u) ** 1.8 * (7 + 6 * t)))
    G = []
    for i, s in enumerate(np.linspace(0, 1, rows)):
        row = []
        for j, u in enumerate(us):
            p = drape(s * (1 - tear[j]), u)
            if s < .6:
                w = world.to_w(p + off); loc, nrm, _, _ = bvh.find_nearest(w)
                if loc is not None and (w - loc).dot(nrm) < 1.7 / ratio: w = loc + nrm * 1.7 / ratio
                p = world.to_p(w) - off
            row.append(p)
        G.append(row)
    A = Asset(name, Frame(Vector((0, 0, 0))))
    sheet(A, G, [[p + Vector((.32, 0, 0)) for p in r] for r in G], lambda i, j: matf(i / (rows - 1), j, 1 - tear[j]))
    sweep(A, [p + Vector((-.2, 0, .5)) for p in G[0]], ring(.7, 8), matf(0, 0, 1), up=Vector((1, 0, 0)))
    A.frame.to_p = lambda w: Vector(w)  # cape verts are already in actor-local units
    obj = build(A, 60)
    armd = bpy.data.armatures.new(name + 'Rig'); rig = bpy.data.objects.new('Armature', armd)
    bpy.context.scene.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    bones = [('Root', (0, 0, 0), None)] + [('Fold%d' % j, (-15 - 10 * (j / 5) - 7 * (j / 5) ** 2, 0, -Lmax * j / 5), 'Root' if j == 0 else 'Fold%d' % (j - 1)) for j in range(5)]
    for nme, hd, par in bones:
        eb = armd.edit_bones.new(nme); eb.head = hd; eb.tail = Vector(hd) + Vector((0, 0, 8))
        if par: eb.parent = armd.edit_bones[par]
    bpy.ops.object.mode_set(mode='OBJECT')
    obj.parent = rig; obj.modifiers.new('Skin', 'ARMATURE').object = rig
    groups = {b[0]: obj.vertex_groups.new(name=b[0]) for b in bones}
    def mix(x, a, b): f = min(1., max(0., x)); return {a: 1 - f, b: f}
    for v in obj.data.vertices:
        f = min(4., max(0., (-v.co.z / Lmax * 5) - .45)); j = min(3, int(f))
        w = mix(-v.co.z / 9, 'Root', 'Fold0') if f == 0 else mix(f - j, 'Fold%d' % j, 'Fold%d' % (j + 1))
        for g, x in w.items():
            if x > 0: groups[g].add([v.index], x, 'REPLACE')
    export([rig, obj], out, name)
    rig.matrix_world = Frame(world.to_w(off), 1 / ratio).matrix()
    return rig

def qa(out, close_z, close_scale=62, size=(420, 700)):
    scene = bpy.context.scene
    for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE', 'CYCLES'):
        try: scene.render.engine = eng; break
        except TypeError: pass
    if scene.render.engine == 'CYCLES': scene.cycles.samples = 24
    scene.world = bpy.data.worlds.new('W'); scene.world.use_nodes = True
    next(n for n in scene.world.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.035, .035, .04, 1)
    for nme, rot, col, e in [('Key', (50, 0, -35), (1, .82, .66), 3.2), ('Rim', (60, 0, 160), (.6, .75, 1), 4.0), ('Fill', (70, 0, 60), (.8, .8, .9), .7)]:
        l = bpy.data.objects.new(nme, bpy.data.lights.new(nme, 'SUN')); l.data.energy = e; l.data.color = col
        l.rotation_euler = [radians(a) for a in rot]; scene.collection.objects.link(l)
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); scene.collection.objects.link(cam); scene.camera = cam
    cam.data.type = 'ORTHO'; scene.render.resolution_x, scene.render.resolution_y = size
    shots = []
    for nme, ang, zc, sc in [('front', 0, 92, 210), ('34', 40, 92, 210), ('side', 90, 92, 210), ('back', 180, 92, 210), ('close', 25, close_z, close_scale)]:
        d = RT @ Vector((cos(radians(ang)), sin(radians(ang)), .12)); tgt = Vector((0, 0, zc))
        cam.location = tgt + d * 500; cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = sc; scene.render.filepath = str(Path(out) / ('qa_' + nme + '.png'))
        bpy.ops.render.render(write_still=True); shots.append(scene.render.filepath)
    w, h = size
    ims = [np.array(bpy.data.images.load(p).pixels[:]).reshape(h, w, 4) for p in shots]
    img = bpy.data.images.new('qa', w * len(ims), h); img.pixels.foreach_set(np.concatenate(ims, axis=1).astype(np.float32).ravel())
    img.filepath_raw = str(Path(out) / 'qa_turnaround.png'); img.file_format = 'PNG'; img.save()
    for p in shots: Path(p).unlink()

def save_source(out, name):
    for o in {S['root'], *S['root'].children_recursive}: bpy.data.objects.remove(o)
    for img in list(bpy.data.images):
        if img.packed_file or img.name == 'qa': bpy.data.images.remove(img)
    bpy.data.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(out) / (name + '.blend')), compress=True)
