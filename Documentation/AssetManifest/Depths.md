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

## Pipeline

- Blender: `Tools/Blender/depth_kits.py -- ArtSource/Depths`. It also writes `qa_sheet.png` and `DepthKits.blend`.
- Unreal: `Tools/Unreal/import_depths.py`. It builds `M_DepthStone`, a world box-projected scan material with crack fill, crack glow, up-facing cover and height soot, plus the instances and meshes in `/Game/GoblinDen/Depths`.
- `DenStone.cpp` `MakeDungeon()` picks these per level when they exist. Otherwise the earlier cathedral pieces remain as the fallback.

## QA

- `Tools/Validation/capture_depths.ps1 -Depths 0,1,2 -Out <dir>` captures each depth.
- Comparison sheet: `Documentation/VisualQA/Depths_before_after.png`
