"""Poly Haven CC0 models (ArtSource/PolyHaven/<id>, glTF 1k) to game-ready FBX props for the Forgotten Abbey.

blender --background --factory-startup --python Tools/Blender/polyhaven_props.py
Each model is joined into one mesh, kept in cm (scene unit .01), decimated to 6k triangles if denser, its origin set to the centre of
its base, and exported as ArtSource/PolyHaven/fbx/PH<Name>.fbx. Material slots are named for the Unreal
instances import_polyhaven.py builds: PH<Name> for the body, PHLanternGlass for the lantern panes.
Writes qa_sheet.png and report.json (triangles and size in cm) beside the FBX files.
"""
import bpy, json
from math import pi
from pathlib import Path
from mathutils import Vector, Matrix

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'ArtSource' / 'PolyHaven'
OUT = SRC / 'fbx'; OUT.mkdir(exist_ok=True)
MODELS = {'wooden_crate_01': 'Crate', 'wooden_bucket_01': 'Bucket', 'wooden_candlestick': 'Candle',
          'wooden_lantern_01': 'Lantern', 'GothicCabinet_01': 'Cabinet'}
FBX = dict(use_selection=True, apply_unit_scale=True, axis_forward='-Y', axis_up='Z', use_triangles=True,
           bake_anim=False, mesh_smooth_type='FACE', add_leaf_bones=False)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.scale_length = .01
report, objs = {}, []
for pid, short in MODELS.items():
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(SRC / pid / (pid + '_1k.gltf')))
    meshes = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        m = o.matrix_world.copy(); o.parent = None; o.matrix_world = m; o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1: bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active; ob.name = 'PH' + short
    for o in [o for o in bpy.data.objects if o not in before and o != ob]: bpy.data.objects.remove(o)
    # The glTF importer already converts metres to scene centimetres; just bake the transform.
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    # Some glTF exports carry the dense sculpt (the candlestick ships ~213k triangles): cap props at 6k.
    n = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    if n > 20000:
        mod = ob.modifiers.new('Decimate', 'DECIMATE'); mod.ratio = 6000 / n
        bpy.ops.object.modifier_apply(modifier=mod.name)
    # Origin to the centre of the base.
    pts = [ob.matrix_world @ v.co for v in ob.data.vertices]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    base = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    ob.data.transform(Matrix.Translation(-base)); ob.location = (0, 0, 0)
    for slot in ob.material_slots:
        if slot.material: slot.material.name = 'PHLanternGlass' if 'glass' in slot.material.name.lower() else 'PH' + short
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True)
    bpy.ops.export_scene.fbx(filepath=str(OUT / (ob.name + '.fbx')), **FBX)
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    report[ob.name] = {'id': pid, 'tris': tris, 'size_cm': [round(v, 1) for v in (hi - lo)],
                       'slots': sorted({s.material.name for s in ob.material_slots if s.material})}
    objs.append(ob)

(OUT / 'report.json').write_text(json.dumps(report, indent=1))
# Contact sheet: one row, lit from above like the game camera.
x = 0
for ob in objs:
    w = report[ob.name]['size_cm'][0]; ob.location = (x + w / 2, 0, 0); x += w + 40
scene = bpy.context.scene
for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
    try: scene.render.engine = eng; break
    except TypeError: pass
scene.world = bpy.data.worlds.new('W'); scene.world.use_nodes = True
next(n for n in scene.world.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.05, .05, .055, 1)
for nme, rot, e in (('Key', (50, 0, 30), 4), ('Fill', (70, 0, 200), 1.5)):
    l = bpy.data.objects.new(nme, bpy.data.lights.new(nme, 'SUN')); l.data.energy = e
    l.rotation_euler = [a * pi / 180 for a in rot]; scene.collection.objects.link(l)
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); scene.collection.objects.link(cam); scene.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = x * 1.05; cam.data.clip_end = 50000
scene.render.resolution_x, scene.render.resolution_y = 1600, 600
tgt = Vector((x / 2, 0, 50)); cam.location = tgt + Vector((0, -1500, 700))
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
scene.render.filepath = str(OUT / 'qa_sheet.png'); bpy.ops.render.render(write_still=True)
print('POLYHAVEN', json.dumps(report))
