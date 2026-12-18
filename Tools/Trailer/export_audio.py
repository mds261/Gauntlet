"""Export the game's SoundWaves to WAV for the trailer mix (read-only; writes Saved/Trailer/audio).
UnrealEditor-Cmd <uproject> -run=pythonscript -script=Tools/Trailer/export_audio.py
"""
import unreal as u
from pathlib import Path

out = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir())) / 'Trailer' / 'audio'
out.mkdir(parents=True, exist_ok=True)
done = 0
for path in u.EditorAssetLibrary.list_assets('/Game/GoblinDen/Audio', recursive=False):
    wave = u.load_asset(path)
    if not isinstance(wave, u.SoundWave):
        continue
    task = u.AssetExportTask()
    task.object, task.automated, task.prompt, task.replace_identical = wave, True, False, True
    task.filename = str(out / (wave.get_name() + '.wav'))
    task.exporter = u.SoundExporterWAV()
    done += bool(u.Exporter.run_asset_export_task(task))
(out / 'done.txt').write_text('exported %d' % done)
