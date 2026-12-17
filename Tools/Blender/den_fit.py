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

def cape(name, out, ratio, collar, length, wtop, wbot, matf, tears, bvh, seed=3, cols=57, rows=34, depth=1.0, hem=None):
    """Skinned cape in actor units hung at actor (-0.9, 0, collar). length(u) per column, u=-1 right .. +1 left."""
    rng = np.random.default_rng(seed); us = np.linspace(-1, 1, cols)
    walk = np.convolve(np.cumsum(rng.normal(0, .012, cols)), np.ones(5) / 5, 'same'); walk -= walk.mean(); tear = .03 + np.abs(walk)
    for dep, wid in tears:
        u0 = rng.uniform(-.92, .92); tear += dep * np.clip(1 - np.abs(us - u0) / wid, 0, None)
    if hem: tear += np.array([hem(u) for u in us])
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

def qa(out, close_z, close_scale=62, size=(420, 700), full_z=92, full_scale=210):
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
    for nme, ang, zc, sc in [('front', 0, full_z, full_scale), ('34', 40, full_z, full_scale), ('side', 90, full_z, full_scale), ('back', 180, full_z, full_scale), ('close', 25, close_z, close_scale)]:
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


# ---------------------------------------------------------------- kit helpers shared by champion scripts
def core_region():
    """Body without arms and hands: torso casts that must not hit the A-posed arms."""
    skip = ('arm', 'hand', 'thumb', 'index', 'middle', 'ring', 'pinky')
    return region(*[b.name for b in S['arm'].data.bones if not any(k in b.name.lower() for k in skip)])

def chain(*bvhs): S['chain'] = bvhs

def pt(bvh, O, Ax, h, th, off, ref=FWD, inside=False, sym=False):
    """Surface point with fallbacks: the given region, then S['chain'], then the first wall out from the axis."""
    for b in (bvh,) + tuple(S.get('chain', ())) + ('inside',):
        try:
            G, D = cyl(region(), O, Ax, [h], [th], off, ref, True, sym) if b == 'inside' else cyl(b, O, Ax, [h], [th], off, ref, inside, sym)
            axis = Vector(O) + Vector(Ax).normalized() * h; S['last_r'] = (G[0][0] - axis).length - off
            return G[0][0], D[0][0]
        except RuntimeError: pass
    _, U, V = basis(Ax, ref); d = U * cos(th) + V * sin(th)  # nothing hit: keep the previous radius
    return Vector(O) + Vector(Ax).normalized() * h + d * (S.get('last_r', 6.0) + off), d

def panel(A, bvh, O, Ax, ths, lo, hi, off, thick, mat, rows=10, ref=FWD, sym=False, seam=None, inside=False):
    """Conformed panel between lo(th) and hi(th) along the axis; scalloped lo/hi give leaf-cut or torn edges."""
    G, Dd = [], []
    for s in np.linspace(0, 1, rows):
        r, d = zip(*[pt(bvh, O, Ax, lo(th) + s * (hi(th) - lo(th)), th, off, ref, inside, sym) for th in ths]); G.append(list(r)); Dd.append(list(d))
    band(A, G, Dd, thick, lambda i, j: mat)
    if seam:
        for k in (0, -1): stitches(A, [p + d * thick for p, d in zip(G[k], Dd[k])], Dd[k], seam)
    return G, Dd

def ring_band(A, bvh, O, Ax, zc, height, off, thick, mat, n=48, ref=FWD, sym=False):
    """Closed band (belt, collar, circlet) centred on zc(th)."""
    ths = [tau * k / n for k in range(n)]; G, Dd = [], []
    for s in np.linspace(0, 1, 4):
        r, d = zip(*[pt(bvh, O, Ax, zc(th) - height / 2 + height * s, th, off, ref, sym=sym) for th in ths]); G.append(list(r)); Dd.append(list(d))
    band(A, G, Dd, thick, lambda i, j: mat, closed=True); return G, Dd

def rrect(w, h, r, n=4):
    out = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, pi / 2), (-w / 2 + r, -h / 2 + r, pi), (w / 2 - r, -h / 2 + r, 1.5 * pi)):
        out += [(cx + r * cos(a0 + a), cy + r * sin(a0 + a)) for a in np.linspace(0, pi / 2, n)]
    return out

def loop_frame(A, c, e1, e2, w, h, mat, r=.2):
    pts = [c + e1 * x + e2 * y for x, y in rrect(w, h, min(w, h) * .2, 3)]
    sweep(A, pts + pts[:1], ring(r, 6), mat, up=e1.cross(e2))

def front(bvh, x, y0, z, off):
    """Point on the front surface at (x, z), cast along -Y, with its outward normal."""
    o = Vector((x, y0, z)); r = None
    for b in (bvh,) + tuple(S.get('chain', ())):
        r = cast(b, o, FWD)
        if r is not None: break
    if r is None: r = cast(region(), o, FWD, True) or 12.0
    p = o + FWD * r; n = region().find_nearest(p)[1] or FWD
    if n.dot(FWD) < 0: n = -n
    return p + n * off, n

def strap(A, path, width, thick, mat, seam=None):
    """Flat strap along [(point, normal)] (a baldric or quiver belt)."""
    rows = []
    for i, (p, n) in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)][0] - path[max(i - 1, 0)][0]).normalized(); sd = n.cross(t).normalized()
        rows.append([p - sd * width / 2, p - sd * width / 2 + n * thick, p + sd * width / 2 + n * thick, p + sd * width / 2])
    loft(A, rows, mat)
    if seam: stitches(A, [r[1] + (r[2] - r[1]) * .1 for r in rows], [n for p, n in path], seam)
    return rows

def leaf(A, base, tip, normal, width, mat, thick=.18, vein=None):
    """Leaf or feather blade from base to tip, lying on normal; optional raised vein."""
    base, tip, normal = Vector(base), Vector(tip), Vector(normal).normalized()
    ax = tip - base; L = ax.length; ax.normalize(); sd = normal.cross(ax).normalized()
    pts = [(L * t, width / 2 * sin(pi * t ** .8) ** .9) for t in np.linspace(0, 1, 9)]
    poly = [(x, y) for x, y in pts] + [(x, -y) for x, y in reversed(pts[1:-1])]
    plate(A, poly, base, ax, sd, normal, thick, mat)
    if vein: sweep(A, [base + normal * thick, tip + normal * thick * .6], ring(.08, 4), vein, up=normal)

def charms(A, top, out, mats, count=3, kind='bone'):
    cord, charm = mats
    for k in range(count):
        s = top + LEFT * (k - (count - 1) / 2) * .9; e = s - UP * (3.5 + 1.6 * k) + out * .5
        sweep(A, [s, s.lerp(e, .5) + out * .2, e], ring(.1, 4), cord)
        if kind == 'bone': capsule(A, e, e - UP * (2.0 + .4 * k) + out * .2, .45, charm)
        else: leaf(A, e, e - UP * (4.5 + .6 * k) + out * .4, out, 1.3, charm, vein=cord)

def spaulder(A, bvh, C, layers, stud, ridge=None, scallop=0.0, lobes=6):
    """Mirror-symmetric layered dome over a shoulder centre C. layers: (el0, el1, off, mat); scallop cuts leaf lobes in each lower edge."""
    azs = [tau * k / 40 for k in range(40)]
    def dome(el, az):
        d = FWD * cos(el) * cos(az) + LEFT * cos(el) * sin(az) + UP * sin(el); m = Vector((-d.x, d.y, d.z))
        rs = [x for x in (cast(bvh, C, d), cast(bvh, C, m)) if x is not None]
        return C + d * (max(rs) if rs else 9.0), d
    for e0, e1, off, mat in layers:
        G, Dd = [], []
        for s in np.linspace(0, 1, 6):
            row, drow = [], []
            for az in azs:
                el = radians(e0 - scallop * abs(sin(lobes * az / 2)) * (1 - s)) + s * radians(e1 - e0)
                p, d = dome(el, az); row.append(p + d * off); drow.append(d)
            G.append(row); Dd.append(drow)
        band(A, G, Dd, .4, lambda i, j: mat, closed=True)
        for j in range(0, 40, 5): ball(A, G[1][j] + Dd[1][j] * .55, .3, stud)
    if ridge:
        pts = [dome(radians(e), az) for e, az in [(55, 0), (72, 0), (88, 0), (88, pi), (72, pi), (55, pi)]]
        pts = [p + d * (layers[0][2] + .9) for p, d in pts]
        sweep(A, pts, ring(.5, 6), ridge, up=LEFT)

def thorns(A, pts, normals, mat, every=3, length=1.6, r=.32):
    for k in range(0, len(pts), every):
        p, n = Vector(pts[k]), Vector(normals[k]).normalized()
        tip = p + (n + Vector((random.uniform(-.4, .4), random.uniform(-.4, .4), random.uniform(0, .5)))).normalized() * length
        sweep(A, [p, p.lerp(tip, .5), tip], ring(r, 5), mat, up=Vector((.2, .3, .93)), scales=[1, .55, .08])

def limb(name, to=None):
    """Cast axis through the cross-section centroids of a limb (bones can sit near the skin), starting level with the bone head."""
    h, t = bone(name), (bone(to) if to else bone(name, True)); ax = t - h; L = ax.length; ax = ax / L
    pts = [c for c, d in zip(S['co'], S['dom']) if d == name]
    def cen(a, b):
        sel = [p for p in pts if a <= (p - h).dot(ax) / L <= b]
        return sum(sel, Vector()) / len(sel) if sel else h + ax * L * (a + b) / 2
    c0, c1 = cen(.15, .35), cen(.65, .85)
    A = (c1 - c0).normalized(); return c0 - A * (c0 - h).dot(ax), A

def link(A, c, along, side, mat, length=2.6, width=1.6, r=.32):
    """One chain link centred at c, long axis along, loop plane spanned by along and side."""
    along, side = Vector(along).normalized(), Vector(side).normalized()
    loop_frame(A, Vector(c), along, side, length, width, mat, r)

def chain_path(A, p0, p1, sag, mat, pitch=2.0, **kw):
    """Links hanging from p0 to p1 with a parabolic sag (cm, downward)."""
    p0, p1 = Vector(p0), Vector(p1); n = max(2, int((p0 - p1).length / pitch) + 1)
    pts = [p0.lerp(p1, t) - UP * sag * 4 * t * (1 - t) for t in np.linspace(0, 1, n)]
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        sd = t.cross(UP if abs(t.z) < .9 else LEFT).normalized()
        link(A, p, t, sd if i % 2 else t.cross(sd), mat, **kw)

def shard(A, base, tip, width, mat, facets=5, seed=0):
    """Faceted crystal or rock spike from base to tip."""
    rng = random.Random(seed); base, tip = Vector(base), Vector(tip); ax = (tip - base).normalized()
    u = ax.cross(UP if abs(ax.z) < .9 else LEFT).normalized(); v = ax.cross(u)
    ring0 = [base + (u * cos(a) + v * sin(a)) * width * rng.uniform(.75, 1.1) for a in np.linspace(0, tau, facets, endpoint=False)]
    mid = [base.lerp(tip, .55) + (p - base) * .55 for p in ring0]
    loft(A, [ring0, mid, [tip + (p - base) * .02 for p in ring0]], mat)