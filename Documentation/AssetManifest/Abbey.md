# Forgotten Abbey props

Original Goblin Den work, December 2026. Built by `Tools/Blender/abbey_props.py` (15 meshes, 270-2800 triangles each, contact sheet `ArtSource/Abbey/qa_sheet.png`, source `ArtSource/Abbey/AbbeyProps.blend`) and imported by `Tools/Unreal/import_abbey.py` into `/Game/GoblinDen/Abbey` (run import_scans.py and import_realm.py first).

| Mesh | Use |
|---|---|
| PTent, PCage, PCampfire | Goblin Encampment and the courtyard raider camp |
| PRack, PBunk, PArmour | Abandoned Barracks walls and bunk rooms |
| PGold | Treasury hoards and stolen loot |
| PChains | Hanging in the Great Chasm |
| PPlank | Bridge deck, one per bridge cell |
| PGateRuin | Broken outer gate at the entrance |
| PGlass | Stained glass in the cathedral walls (blue MI_PGlass, red MI_PGlassR) |
| PFountain | Courtyard centrepiece |
| PFall | Underground waterfall in the catacombs |
| PStatue | Warden and guardian statues |
| PAltar | Broken cathedral altar |

Materials: slots reuse the Realm MI_P* instances (scan-textured wood, stone and iron). New instances of M_Rootvein: MI_PGold (rusty_metal_02), MI_PGlass and MI_PGlassR (worn_tile_floor with emissive), and MI_AbbeyWater (monastery_stone_floor, glossy cold film) for the flooded catacombs. All textures are the Poly Haven CC0 scans listed in Scans.md; no new third-party files.
