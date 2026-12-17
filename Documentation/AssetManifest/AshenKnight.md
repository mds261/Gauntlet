# Ashen Knight: asset manifest

Status: complete for milestone 1 (December 2026). Rebuild with the two commands at the bottom.

| Unreal asset | Source | Tris | Material slots | Rig / attach |
|---|---|---|---|---|
| /Game/GoblinDen/Cathedral/RegentCrest0 | ArtSource/Characters/AshenKnight/RegentCrest0.fbx | 8,458 | AshenSteel, AshenBrass, AshenWool, AshenSinged | static, bone `head` |
| /Game/GoblinDen/Cathedral/DiademKnight | DiademKnight.fbx | 448 | AshenSteel, AshenBrass | static, bone `head` |
| /Game/GoblinDen/Cathedral/RegentCollar0 | RegentCollar0.fbx | 4,432 | Steel, Brass, Leather, Wool, Singed, Thread | static, `spine_03` + 5 |
| /Game/GoblinDen/Cathedral/AstraTrain0 | AstraTrain0.fbx | 10,928 | Wool, Singed, Brass, Thread | skinned to the existing AstraTrain0 skeleton (Root, Fold0-4) |
| /Game/GoblinDen/Forge/Knight/Darkplates/darkplates-knight | unchanged mesh | (as before) | slots now MI_AshenKnight_{Body,Gauntlet,Helmet,Longsword} | Darkplates rig |
| /Game/GoblinDen/Cathedral/PlatePauldron | unchanged mesh | (as before) | Steel -> MI_AshenSteel, Aurum -> MI_AshenBrass | shared with the Battlemage |
| /Game/GoblinDen/Forge/Knight/Ashen/M_AshenSurface | Tools/Unreal/import_ashen_knight.py | - | master: tint, grime, wear, up-facing ash, detail normal | static + skeletal |
| /Game/GoblinDen/Forge/Knight/Ashen/M_AshenPBR | same | - | master: BaseColor/Normal/ORM + the same weathering | skeletal |
| T_Ashen_Metal_N, T_Ashen_Weave_N (BC5), T_Ashen_Masks (masks: R scratches, G grime, B speckle) | ArtSource/.../textures, 512 px, tileable, procedural | - | - | - |

Licensing: all new geometry and textures are original procedural work. The Darkplates knight keeps its existing license (see GoblinDen-Credits.md).
Rollback: restore the four Cathedral assets, PlatePauldron and darkplates-knight.uasset from git. The original materials are untouched.

Rebuild:

    blender --background --factory-startup --python Tools/Blender/ashen_knight.py -- <work>/unreal-port/motion-source/darkplates-knight.glb ArtSource/Characters/AshenKnight
    UnrealEditor-Cmd MyProject2.uproject -run=pythonscript -script=Tools/Unreal/import_ashen_knight.py -unattended -nullrhi

QA: Tools/Validation/capture_window.ps1 and send_key.ps1 grab the running `-game` window. compare.ps1 builds Documentation/VisualQA/AshenKnight_before_after.png.
