"""Print a short public Blendkit model shortlist in an isolated Blender session.

Run with the shared Blender executable, --python this_file -- "search terms".
Never run this helper in an interactive scene. It exits its own test process.
"""
import json
import sys
import time
from pathlib import Path

import bpy
from bl_ext.user_default.blenderkit import search

if ("--" not in sys.argv or "--python" not in sys.argv or bpy.data.filepath
        or Path(sys.argv[sys.argv.index("--python") + 1]).resolve() != Path(__file__).resolve()):
    raise RuntimeError("Start a fresh Blender process with --python and -- followed by a query")
query = " ".join(sys.argv[sys.argv.index("--") + 1:]).strip()
if not query or len(query) > 100:
    raise ValueError("Provide 1 to 100 characters of public model search terms")

deadline = time.monotonic() + 35
started = False


def poll():
    global started
    try:
        if time.monotonic() > deadline:
            raise TimeoutError("No Blendkit results in 35 seconds")
        if not started:
            ui = bpy.context.window_manager.blenderkitUI
            ui.asset_type = "MODEL"
            ui.free_only = True
            bpy.ops.view3d.blenderkit_search(keywords=query)
            started = True
            return 2.0
        results = search.get_search_results()
        if not results or search.get_active_history_step().get("is_searching"):
            return 0.5
        items = [
            {k: x.get(k) for k in ("displayName", "assetBaseId", "license", "isFree")}
            for x in results if x.get("isFree") is True
        ]
        print("BLENDKIT_RESULTS", json.dumps(items[:5]), flush=True)
    except Exception as exc:
        print("BLENDKIT_ERROR", str(exc), flush=True)
    if not bpy.data.filepath:
        bpy.ops.wm.quit_blender()
    return None


bpy.app.timers.register(poll, first_interval=4.0)
