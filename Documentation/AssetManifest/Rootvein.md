# Rootvein Grotto · creature and environment pass

## Visual direction
The first depth is a brood colony in a damp abbey. The Stalker's ivory listening vanes and exposed ribs, Spitter's teal gills and pressure sacs, and Cyclops's shale yoke distinguish attack roles without changing hit boxes. The Matron's amber clutch and overlapping shell plates echo the seven moving ribs of the nest. Bright amber marks brood organs. Cool fungal lights mark the wall line.

## Pipeline
- Close Unreal before building. Run BuildDen.cmd at the project root for MyProject2Editor Win64 Development. It selects a private SDK for this process. Restore it on this PC with Tools/Build/RestoreSDK.ps1 if deleted. VS 14.43.34810 builds with a preferred-version warning. System Visual Studio and EngineWire remain outside this fix.
- ArtSource/Rootvein/Rootvein.blend contains the 16 editable mesh assemblies in centimeters. Tools/Blender/rootvein.py deterministically recreates the blend and FBX files with Blender 4.5.10. Save hand edits separately before regenerating. The source scene uses preview colors. Unreal supplies final materials.
- Tools/Unreal/import_rootvein.py runs via the Unreal 5.5 Python commandlet with project MyProject2.uproject. Set DEN_MESH_ONLY=1 for geometry-only iterations. Existing textures are reused. Refresh Saved/GoblinAssets.json with the shared registry script after imports.
- Content/GoblinDen/Rootvein contains the generated assets. DenStone.cpp binds the pieces and sets up the lighting and instanced dressing. DenHazards.cpp selects the new nest geometry only in depth one. The floor uses XY world-space sampling. Its three 2K maps are kept resident to prevent blurred opening frames.
- Vinish skeletons and motions are unchanged. Stalker, Spitter and Cyclops kits use measured bind-pose dimensions times the existing height ratio. The Matron uses an absolute-size face and egg case. Her two repeated leg meshes align to the a–b and b–c vectors of all eight legs. The distal feet remain the original smooth mesh. Ironjaw retains its separate equipment.
- New geometry uses existing non-colliding fixtures. Wall and debris variants use instancing and deterministic placement. The kit adds around 65k triangles to a close Matron and 12k per wall cluster before culling. Profile draw calls, LODs and memory on target machines before scaling to other levels.

## Validation
Run UnrealEditor.exe with the project and -game -windowed -nosound -RootveinQA for five development review frames under Saved. This mode stages idle creatures in a fixed location and exits. Use -DenShot separately to capture the charge warning and nest collapse from the gameplay camera. See Documentation/VisualQA for matched comparisons. These are visual smoke tests, not an extended playthrough or performance benchmark. The engine reports missing Roboto-Regular.ttf on this installation even in baseline captures. The game HUD uses its own Windows fonts.
