# Per-dungeon architecture: Thornveil and Cinder Orchard

Rootvein Grotto (depth 1) keeps Codex's kit. Depths 2 and 3 now have their own stone and dressing instead of tinted copies of the depth 1 cathedral. The geometry is original work. The stone reuses the CC0 Poly Haven scans that Codex had already staged in `/Game/GoblinDen/Rootvein`; nothing new was downloaded.

## Thornveil (depth 2): a briar-strangled cloister

| Asset | Use |
|---|---|
| MI_TVFloor | Dark cobble, moss-filled joints, moss patches |
| MI_TVWall | Mossy rock, moss on top faces, darker upper courses |
| TVCrown | Briar tangle with spires, hips and moss, replacing the choir coping on about two thirds of wall tops |
| TVBriarFall0/1 | Thorned canes hanging down wall faces that border the floor |
| TVSnag | Thorn roots arching out of torn paving (replaces RootSpur) |
| TVPierWrap | Briars spiralling the cathedral piers, including the boss piers |

## Cinder Orchard (depth 3): a burnt orchard and kiln yard

| Asset | Use |
|---|---|
| MI_CEFloor | Ash-dark cobble with thin live ember cracks where the macro mask peaks |
| MI_CEWall | Scorched rock, soot rising up the wall, ember cracks near the base |
| CERafter | Charred, splintered roof beams with iron spikes and embers (replaces coping) |
| CESeam0/1 | Cooled lava flows down wall faces with glowing cracks and a floor pool |
| CETree | Burnt orchard tree: flared roots, ember hollow, shrivelled fruit (replaces RootSpur) |
| CEPierCollar | Basalt kiln collar with glowing vents around the piers |

## Lighting

In dungeon play, LightScene() gives Cinder Orchard a lower, redder key light through smoke: denser grey-brown height fog with weaker directional inscattering, plus volumetric fog so the braziers and ember cracks glow in the haze. The hall, the menu and the other depths are unchanged. Comparison sheet: `Documentation/VisualQA/CinderLighting_before_after.png`.

## Biome set pieces (review follow-up)

Built by `Tools/Blender/biome_kits.py` (helpers shared with `depth_kits.py` in `kit_lib.py`) and imported by `Tools/Unreal/import_biomes.py`.

| Asset | Use |
|---|---|
| OathBrazier | Oath altar at every depth: stepped plinth, bronze bowl, iron cradle, blue crystal flame. Replaces the engine cone. |
| TVNestRoots / TVNestRib / TVNestHeart | Thornveil nest: briar tangle ring, thorn bracts that open with the nest, seed-pod heart |
| CENestBase / CENestRib / CENestHeart | Cinder Orchard nest: cracked basalt crust with ember seams and chains, iron-banded basalt teeth, ember core |
| TVElder / CEChimney | Distant skyline beyond the maze (52 instances at 1.5-3x, shadows off); the Cinder skyline also uses CETree |

- The nest heart keeps an `Emissive` parameter in its first slot because the game pulses it with the nest's heat.
- `M_DepthStone` now blends two macro layers and a second rotated floor sample, so the floor and the ember glow no longer repeat on the cell grid.
## Pipeline

- Blender: `Tools/Blender/depth_kits.py -- ArtSource/Depths`. It also writes `qa_sheet.png` and `DepthKits.blend`.
- Unreal: `Tools/Unreal/import_depths.py`. It builds `M_DepthStone`, a world box-projected scan material with crack fill, crack glow, up-facing cover and height soot, plus the instances and meshes in `/Game/GoblinDen/Depths`.
- `DenStone.cpp` `MakeDungeon()` picks these per level when they exist. Otherwise the earlier cathedral pieces remain as the fallback.

## QA

- `Tools/Validation/capture_depths.ps1 -Depths 0,1,2 -Out <dir>` captures each depth.
- Comparison sheet: `Documentation/VisualQA/Depths_before_after.png`
