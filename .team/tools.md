# Local tools

Use paths relative to MyProject2 unless absolute. In PowerShell set

    $t="$HOME\Documents\Codex\tools\GoblinDen"
    $w="$HOME\Documents\Codex\2026-11-28\i-x20\work"
    $b="$w\blender-den"

- Claude and Codex both read AGENTS.md. The user can open either from the game launchers. The claim is cooperative, enforced by team.cmd only. After a crash verify the owner has stopped before recovering the ID from .team/active.lock and running finish with an interrupted-work note.
- C++ is in Source/MyProject2. Start with GoblinDen.cpp and .h for gameplay, DenHUD.cpp for UI, DenHazards.cpp and DenCollapse.cpp for hazards, DenStone.cpp and DenLayout.inl for environment. Unreal Python is enabled. Use C:\Program Files\Epic Games\UE_5.5\Engine\Binaries\Win64\UnrealEditor.exe and MyProject2.uproject.
- Use the Blender launcher for Blender 4.5.10, MCP localhost 9876, Poly Haven and Unreal Assets Exporter. One Blender session at a time. The shared MCP configuration uses safe mode. For repeatable jobs use "$b\blender-4.5.10-windows-x64\blender.exe" --background with a reviewed script. Original .blend files, scripts, models and import_*.py are under $b. Check hardcoded paths before running, especially staging outputs. Store new project scripts in Tools and source art in ArtSource. Keep the existing originals.
- Blender Python includes NumPy. For Pillow add "$b\trailer\lib" to sys.path. Three.js and motion processing live at "$w\arcade\dist\vendor\three.min.js" and "$w\unreal-port\den_mocap.cjs". Geometry tools are "$w\graphics-pass\meshopt-nmake5\gltfpack.exe" and "$w\graphics-pass\jolt-nmake4\jolt\Jolt.lib". Jolt is experimental.
- Load one relevant SKILL.md as needed. Blender skills are in "$HOME\.codex\skills\<name>". Game skills are in "$w\graphics-pass\skill-zips\expanded\gamedev\awesome-gamedev-agent-skills-main\skills\unreal\<name>". Scenario guides are in "$w\graphics-pass\scenario-skills\skills-main\skills" under dcc/blender and game-engines/unreal. Search .team/skills.tsv for full paths. Treat examples as references and check against UE 5.5.4.
- $t\repos has sparse reference checkouts. Use ActionRoguelike/Source for interaction and AI, GASDocumentation for abilities, ALS-Refactored 4.15 for locomotion, CommonValidators for validation and ue5-style-guide for naming. Check licenses before copying. No sample Content required. EngineWire development files are under Unreal_mcp, separate from project dependencies.
- ccusage.cmd daily --offline gives estimated usage. rtk gain gives RTK statistics. Keep full diagnostic output in Saved/Logs. Query only relevant errors. Never store secrets or raw conversations in the log.

## Shared read-only MCP

Use goblin_status for recent handoffs, goblin_guides for skill paths and goblin_assets for counts or a short query. The Studio launchers connect the correct project. No EngineWire runtime is loaded. UE 5.5 compilation hit C2280 in McpEGraph.h with the standalone toolchain. The native Unreal Python registry script is the tested alternative. After asset changes claim the project, close the editor normally and refresh the snapshot from the root with PowerShell.

    $t="$HOME\Documents\Codex\tools\GoblinDen"
    & "C:\Program Files\Epic Games\UE_5.5\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "$PWD\MyProject2.uproject" -run=pythonscript "-script=$t\registry.py" -unattended -nop4 -nosplash -nullrhi -nosound -stdout *> "$t\registry-run.log"

Check the exit code and Saved/GoblinAssets.json timestamp. The index is on disk, not live editor state. If MCP is unavailable, use team.cmd status and .team/skills.tsv directly.

Build the editor module with .\BuildDen.cmd from the project root with the editor closed. This selects the private UE 5.5 AutoSDK. Tools\Build\RestoreSDK.ps1 reconstructs it from matching local MSVC components.
