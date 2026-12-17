# Expedition set dressing

Built by `Tools/Blender/realm_props.py` (helpers in `kit_lib.py`), imported by `Tools/Unreal/import_realm.py` into `/Game/GoblinDen/Realm`. All meshes are original; slots are named P* and are instances of the credited Rootvein master with Poly Haven CC0 scans (cobblestone, mossy rock, pine bark) or the existing iron and moss materials.

| Prop | Used for |
|---|---|
| PColumn, PObelisk, PStones, PSarcophagus, PPool, PWell, PForge, PFurnace, PCottage, PCart, PCrate, PMushroom, PBrazier | Solid room cover (a cell value of 8: drawn as floor plus prop, not walkable) |
| PBanner, PPew, PArbor, PBarrel, PUrn, PBones | Wall-side dressing and litter in wide spaces only |
| PThrone, PFurnace, PColumn | Signature set piece in each realm's last floor arena |
| PLavaRun | Imported, not yet placed |

`DenRealms.cpp` holds the per-floor table: stone multiplier, banner cloth, lamp colour, key light, fog tint and density, plus the prop lists for each of the 15 floors. `StampSolids()` runs at the end of `PlanExpedition()`: a cell becomes solid only when its eight neighbours are open, no objective is within two cells and no other solid touches it.

Review any floor with `-game -FloorQA=N` (0 to 14). It writes `Saved/FloorN_k.png`: eight gameplay-camera waypoints and two raised overviews.

## Checks and cost
- `-ExpeditionQA` logs `EXPEDITION plan N solids M` for all 15 plans (34 to 62 cover cells each) and still reports 0 errors, so every key, nest, gate and exit stays reachable.
- `-FloorQA=N` is its own flag (`-FloorQA` alone does nothing). `Tools/Validation/floor_sheet.ps1 -Floor N -Slots 1,3,4 -Out sheet.png` tiles the captures.
- `-DenNoDress` skips set dressing for frame-time A/B runs. Props use no shadows except cover, at most 16 extra lamps per floor, and share the 4000 to 4900 cm cull distance. Bones, mushrooms and arbors were reduced to 700 to 1400 triangles.
