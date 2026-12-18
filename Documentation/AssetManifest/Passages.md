# Dungeon passages and crowd detail

The six new meshes in `Content/GoblinDen/Passages` were made in Blender for this game. They reuse the Realm and Abbey material slots. Existing scan credits are in [Scans](Scans.md) and [the game credits](../../GoblinDen-Credits.md).

- CloisterBays, ThornPalisade and KilnVents face the open side of a solid dungeon wall.
- VaultSpring forms either side of a cutaway arch. The centre stays open to the camera.
- Cooperage and PilgrimHoard replace PBarrel and PGold at runtime. The old files remain available.
- [Blender contact sheet](../../ArtSource/Passages/qa_sheet.png)
- [Abbey gameplay comparison](../VisualQA/Passages_before_after.png)

Rebuild with Blender in background mode using `Tools/Blender/passage_kit.py -- ArtSource/Passages` from the project root. Run `Tools/Unreal/import_passages.py` with Unreal's Python commandlet. Use `-VerifyOnly` to check existing imports.

`Tools/Unreal/build_crowd.py` uses the full editor's `-ExecutePythonScript` option with `-nullrhi -unattended`. It creates separate assets under `Content/GoblinDen/Crowd` from the project's Vinish.Dev [Monsters](https://vinish.dev/free-3d-models/monsters) rigs ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), geometry reduced) and original Rootvein armor. The imported sources remain unchanged. The script also builds a soft unlit contact patch. Both scripts refresh the shared asset index.

The standalone Iris profile selects the lighter meshes in expeditions. `-DenFast` enables it manually and `-DenNative` bypasses it. Use `-ExpeditionQA` to test routes, `-FloorQA=0` for the Abbey, or `-MotionQA -HordeQA=36` for a moving combat test with 30 warm-up frames and 300 timed frames. Use the same output resolution and renderer for comparisons.

## Playtest notes

The UE 5.5 development game passed ExpeditionQA across 15 floors and 50 seeded plans. Gameplay captures were reviewed on floors 0, 5 and 13. Attack warning rings now use a single dashed mesh. The horde test adds a stationary example for a screenshot only after the timing interval.

On Intel Iris Xe, DX12, 1280 × 720 output, offscreen with audio off, the 36-enemy test averaged 17.8 FPS after adding walls and before tuning. The selected version used 72% internal resolution, contact patches and reduced meshes. The last run averaged 42.6 FPS with 23.25 ms median and 26.49 ms 95th percentile. 296 of 300 frames exceeded 16.7 ms. The 12-enemy test averaged 49.2 FPS. The steady 60 FPS target remains open.

Keep the original imported assets. The selected crowd meshes use 5,821, 6,781 and 11,444 vertices at LOD 2. A test with another level of reduction showed no consistent benefit in the 36-enemy fight.
