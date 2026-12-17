# Bramble Crown and The Last Ember — boss kits

Both kits are original work with no third-party assets. Each piece is fitted to the Vinish boss rest pose (the arcade glbs `boss-bramble.glb` and `boss-ember.glb`) by `Tools/Blender/boss_kits.py`, using the shared `den_fit.py`. Pieces are in bone frames: centimeters, +X forward. In game they are scaled by the body's Ratio.

| Boss | Piece | Bone | Content |
|---|---|---|---|
| Bramble Crown | BCWreath | Head | Briar crown around the antler roots, five thorn spires, glowing seed pods, dead ivy, bone charms |
| | BCYoke | Chest | Twisted briar collar, crossed chest vines, bone reliquary, moss clumps and drips, pods |
| | BCGirdle | Hips | Root girdle, six tattered shroud strips, bone charms |
| | BCWrist / BCShin | Forearm_L/R, Shin_L/R | Thorned vine helices (one asset per pair) |
| The Last Ember | LECrown | Head | Charred iron crown, three flame tines with ember cores, nape chain |
| | LEYoke | Chest | Riveted collar, ember seam, broken front chain, side swags, five obsidian dorsal shards |
| | LEGirdle | Hips | Iron belt, six hanging plates with ember seams, chain swags |
| | LEShackle / LEFetter | Forearm_L/R, Shin_L/R | Riveted shackles with broken chains |
| | LECrust | Arm_L/R | Basalt and obsidian shoulder crust with shards |

Pipeline:
- Build the meshes: `blender --background --factory-startup --python Tools/Blender/boss_kits.py -- {bramble|ember} <glb> ArtSource/Bosses/{BrambleCrown|LastEmber}`
- Import: run `Tools/Unreal/import_bosses.py` through the UE Python commandlet. It writes the meshes and MI_BC* / MI_LE* (on M_AshenSurface) to /Game/GoblinDen/Bosses.
- Glow: pods and ember seams reuse each boss's own Glow_White and Glow_Lava materials.

Code:
- `DenStone.cpp` loads the pieces into Shapes and binds them in Body() when they are present.
- When a kit is bound, the boss drops DiademCrown/DiademEmber and WardenPauldron. Without the kit, the old pieces remain as the fallback.

QA:
- `-RootveinQA -QAStage=N` now reviews depth N. Phase 4 frames the boss at 1.8× distance and saves `Saved/Screenshots/.../DepthN_P.png`.
- Comparison sheet: `Documentation/VisualQA/Bosses_before_after.png`
