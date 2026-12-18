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

## Poly Haven furniture (CC0)

Downloaded with user approval on 2026-12-17 as glTF 1k plus 1k DirectX normal and roughness maps (`ArtSource/PolyHaven/<id>`, records in `sources.json`). `Tools/Blender/polyhaven_props.py` joins each model, keeps real-world centimetres, puts the origin at the base, decimates anything over 20k triangles to 6k, and writes `ArtSource/PolyHaven/fbx/PH*.fbx`, `report.json` and `qa_sheet.png`. `Tools/Unreal/import_polyhaven.py` imports them into `/Game/GoblinDen/PolyHaven` with one M_Rootvein instance per model using its own maps; the lantern panes get an amber emissive instance.

| Mesh | Source | Author | Triangles | Use |
|---|---|---|---|---|
| PHCrate | wooden_crate_01 | James Ray Cock | 6.6k | Camp and treasury stores |
| PHBucket | wooden_bucket_01 | James Ray Cock | 5.1k | Camp, barracks, entrance |
| PHCandle | wooden_candlestick | Josh Dean | 6k (decimated from 213k) | Catacomb tombs, cathedral altar |
| PHLantern | wooden_lantern_01 | James Ray Cock | 8.3k | Lit lanterns at the entrance and camp |
| PHCabinet | GothicCabinet_01 | Kirill Sannikov | 12.2k | Barracks and treasury |

Barrel_01 was downloaded and discarded: it is an industrial oil drum with hazard decals.
In game, `Fit()` in DenRealms.cpp scales them up slightly to match the den's larger-than-life build.
