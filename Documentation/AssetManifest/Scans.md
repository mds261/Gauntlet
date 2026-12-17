# Expedition scan surfaces (December 2026)

Each of the 15 expedition floors (index Level*5+FloorIndex) has its own scanned ground and wall. The sets are CC0 Poly Haven 2K texture sets downloaded with the user's approval through the public Poly Haven API: the colour (`diff`), DirectX normal (`nor_dx`) and roughness (`rough`) JPG maps only.

- Source files: `ArtSource/Scans/<id>/`, with `sources.json` (URL, authors, licence, real-world size and measured mean linear albedo).
- Unreal: `/Game/GoblinDen/Scans`. `Tools/Unreal/import_scans.py` imports the maps with the same compression, sRGB and LOD group as the existing Rootvein scans. It then builds `MI_Floor00`–`MI_Floor14`, `MI_Wall00`–`MI_Wall14` and `MI_Bedrock` on `Depths/M_DepthStone` (world box projection, crack fill, moss or ash on top, soot, ember glow).
- Pigments are scaled by each scan's measured albedo (pulled 70% toward the monastery flagstone), and walls sit at 0.55 of that, so wall tops never outshine the walkable floor.
- `Tools/Unreal/import_realm.py` (run after `import_scans.py`) rebuilds the prop wood, stone and iron instances from the scans.
- `DenStone.cpp` loads only the current floor's pair by path, so a floor never loads the other 14 floors' textures. When a material is missing, the floor falls back to the depth's original stone with the mood tint.
- Modifications: retinted, tiled at about 1.0–3.0 times real size, blended with procedural cracks, moss or ash and ember glow in the material. The source images are unmodified.

| Set | Authors | Licence | Mean albedo |
|---|---|---|---|
| [monastery_stone_floor](https://polyhaven.com/a/monastery_stone_floor) | Amal Kumar | CC0 1.0 | 0.099 |
| [worn_tile_floor](https://polyhaven.com/a/worn_tile_floor) | Dimitrios Savva | CC0 1.0 | 0.059 |
| [medieval_blocks_05](https://polyhaven.com/a/medieval_blocks_05) | Rob Tuytel | CC0 1.0 | 0.263 |
| [stony_dirt_path](https://polyhaven.com/a/stony_dirt_path) | eye-candy.xyz | CC0 1.0 | 0.038 |
| [forest_ground_04](https://polyhaven.com/a/forest_ground_04) | Rob Tuytel, Rico Cilliers | CC0 1.0 | 0.107 |
| [rock_tile_floor](https://polyhaven.com/a/rock_tile_floor) | Charlotte Baglioni | CC0 1.0 | 0.279 |
| [castle_wall_varriation](https://polyhaven.com/a/castle_wall_varriation) | Rob Tuytel | CC0 1.0 | 0.227 |
| [burned_ground_01](https://polyhaven.com/a/burned_ground_01) | Rob Tuytel | CC0 1.0 | 0.101 |
| [volcanic_rock_tiles](https://polyhaven.com/a/volcanic_rock_tiles) | Charlotte Baglioni | CC0 1.0 | 0.037 |
| [volcanic_herringbone_01](https://polyhaven.com/a/volcanic_herringbone_01) | Charlotte Baglioni | CC0 1.0 | 0.065 |
| [dark_brick_wall](https://polyhaven.com/a/dark_brick_wall) | Dario Barresi, Dimitrios Savva | CC0 1.0 | 0.078 |
| [dark_rock](https://polyhaven.com/a/dark_rock) | Amal Kumar | CC0 1.0 | 0.009 |
| [old_planks_02](https://polyhaven.com/a/old_planks_02) | Rob Tuytel | CC0 1.0 | 0.094 |
| [rusty_metal_02](https://polyhaven.com/a/rusty_metal_02) | Rob Tuytel | CC0 1.0 | 0.306 |

## Use
- monastery_stone_floor: floors 0 and 7
- worn_tile_floor: floors 2 and 9
- stony_dirt_path: floors 1 and 5
- forest_ground_04: floors 4 and 6
- rock_tile_floor: floors 3 and 8
- burned_ground_01: floor 10
- volcanic_herringbone_01: floors 11 and 14
- volcanic_rock_tiles: floors 12 and 13
- castle_wall_varriation: walls 0, 2, 4, 5, 6, 9 and 10
- medieval_blocks_05: walls 1, 3, 7 and 8; prop stone (MI_PStone)
- dark_brick_wall: walls 11 to 14
- dark_rock: bedrock under the maze (MI_Bedrock)
- old_planks_02: prop wood (MI_PWood)
- rusty_metal_02: prop iron (MI_PIron)

## Checks
- `-ExpeditionQA`: 0 errors. `-MotionQA`: 26.7 fps with dressing, 27.3 fps without (Iris Xe standalone preset).
- `-FloorQA=N` captures were reviewed for floors 0, 2, 3, 5, 7, 10, 12, 13 and 14.
- Wall tops in expeditions drop the panelled coping. They show the scanned cap with rubble and an occasional kit crown.
