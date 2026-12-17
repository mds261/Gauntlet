"""Print the Darkplates knight's scale, facing and key bone positions (cm, Blender space)."""
import bpy, sys
from mathutils import Vector
src = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
print('ARM', arm.name, 'bones', len(arm.data.bones), 'meshes', [(m.name, len(m.data.vertices), [s.name for s in m.material_slots]) for m in meshes])
lo = Vector((1e9,) * 3); hi = -lo
for m in meshes:
    for c in m.bound_box:
        w = m.matrix_world @ Vector(c); lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
print('BOUNDS cm', [round(v * 100, 1) for v in lo], [round(v * 100, 1) for v in hi])
for b in arm.data.bones:
    if any(k in b.name.lower() for k in ('head', 'spine', 'neck', 'foot', 'hips', 'pelvis', 'hand', 'arm', 'leg', 'shoulder', 'clavicle')):
        h = arm.matrix_world @ b.head_local; t = arm.matrix_world @ b.tail_local
        print('BONE', b.name, [round(v * 100, 1) for v in h], [round(v * 100, 1) for v in t])
