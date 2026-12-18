"""Import only the original Blender passage set, reusing the scanned materials."""
import sys
from pathlib import Path
import unreal as u

sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / 'Tools' / 'Unreal'))
from den_materials import ROOT, lib, import_static
from refresh_index import refresh_index

names = ['CloisterBays', 'ThornPalisade', 'KilnVents', 'VaultSpring', 'Cooperage', 'PilgrimHoard']
slots = {}
for folder, keys in [('Realm', ('PWood','PStone','PIron','PCoal','PLava')), ('Abbey', ('PGold','PGlassR'))]:
    for key in keys:
        slots[key] = lib.load_asset('/Game/GoblinDen/%s/MI_%s' % (folder,key))
        assert slots[key], key
dest = '/Game/GoblinDen/Passages'
if '-VerifyOnly' not in u.SystemLibrary.get_command_line():
    import_static(names, ROOT / 'ArtSource' / 'Passages', slots, dest)
for name in names:
    mesh = lib.load_asset(dest + '/' + name)
    assert mesh and all(slot.material_interface for slot in mesh.static_materials), name
    u.log('PASSAGE OK %s %s' % (name, mesh.get_bounds().box_extent * 2.0))
refresh_index()
