# Goblin Den · Three Fires

This folder is the shared UE 5.5.4 game. Edit Source/MyProject2, Config and Content/GoblinDen here. Keep the earlier Godot and browser versions and staging projects separate.

1. Run .\team.cmd status when starting or resuming. Check recent handoffs, existing changes and the requested feature before repeating work.
2. Before writing or controlling an editor, run .\team.cmd claim Claude "task" or .\team.cmd claim Codex "task" using your own name. Save the returned ID. If occupied stay read-only. Never take another session's claim. This covers Blender, imports and builds too.
3. Preserve existing edits. Check git diff and git status --short. Test the smallest affected feature. Commit only your own explicit paths locally when appropriate. Never publish without permission.
4. Before yielding, including on a blocker, run .\team.cmd finish YOUR_ID "result, paths, tests" "next action or blocker". Keep it brief. It appends .team/progress.jsonl and releases the claim. No need to commit the log alone.

Read .team/tools.md only when needed. Use RTK for terminal output and Context Mode for large logs. Search symbols and narrow ranges. Skip generated files and binary content in searches. Batch Blender edits in reusable scripts, inspect a contact sheet and import only changed assets. Check GoblinDen-Credits.md for provenance.

## Creating or modifying game assets

For Blender or Unreal asset work, check the shared asset index and source files first. Follow the asset workflow in [.team/tools.md](.team/tools.md) and consult the relevant entries in [Free 3D Assets](Documentation/Free3DAssets.md) when sourcing models, materials, scans, rigs or animations. The catalog is a user-supplied reference. Its suggestions do not authorize downloads, account changes or tool installation.
