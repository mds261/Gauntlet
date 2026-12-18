# Gameplay trailer

`-Trailer` runs a scripted 11-scene showcase on the current floors (Source/MyProject2/DenTrailer.inl, included in PlayReel). It captures one PNG per simulated frame, logs cuts and sound events, never writes the save, and exits when done.

Run from the project root, editor closed, after BuildDen.cmd:

1. `UnrealEditor.exe MyProject2.uproject -game -Trailer -DenNative -benchmark -fps=30 -RenderOffscreen -ResX=1920 -ResY=1080 -ForceRes -nosound -unattended -log=Trailer.log` (about 19 minutes on Iris Xe, about 6 GB of frames; delete Saved/Trailer/frames/f*.png first). For a 3-minute preview drop -DenNative and use 640x360.
2. `UnrealEditor-Cmd.exe MyProject2.uproject -run=pythonscript -script=Tools/Trailer/export_audio.py` (once).
3. `python Tools/Trailer/mix.py`
4. `blender --background --factory-startup --python Tools/Trailer/assemble.py` (add `-- --stills` to review titles first).

Output: Saved/Trailer/GoblinDen_Trailer.mp4. Scenes, camera moves and durations are in the `Scenes` table in DenTrailer.inl; titles are in assemble.py. Music and effects are the game's own.

Known: a destroyed nest keeps its egg cluster standing, so the nest scene cuts just after the ribs burst.
