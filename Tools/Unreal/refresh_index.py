"""Refresh Saved/GoblinAssets.json, the index the shared goblin_assets MCP reads.

Import scripts call refresh_index() as their last step, so the index follows every import. Run alone with
UnrealEditor-Cmd ... -run=pythonscript -script=Tools/Unreal/refresh_index.py (editor closed).
"""
import json
import pathlib
import unreal


def refresh_index():
    root = pathlib.Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
    assert (root / 'MyProject2.uproject').is_file()
    registry = unreal.AssetRegistryHelpers.get_asset_registry()
    registry.scan_paths_synchronous(['/Game/GoblinDen'], True)
    assets = registry.get_assets_by_path('/Game/GoblinDen', recursive=True)
    rows = sorted([[str(a.package_name), str(a.asset_class_path.asset_name)] for a in assets])
    assert any(r[0].endswith('/ThreeFires') for r in rows)
    out = root / 'Saved' / 'GoblinAssets.json'
    tmp = out.with_suffix('.tmp')
    tmp.write_text(json.dumps(rows), encoding='utf-8')
    tmp.replace(out)
    unreal.log('GOBLIN_INDEX_OK %d' % len(rows))
    return len(rows)


if __name__ == '__main__' or 'unreal' in globals():
    pass