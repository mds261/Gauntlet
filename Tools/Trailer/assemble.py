"""Cut the trailer: frames + titles + fades + mix.wav -> Saved/Trailer/GoblinDen_Trailer.mp4 (H.264 + AAC).

blender --background --factory-startup --python Tools/Trailer/assemble.py [-- --stills]
Run after the -Trailer capture and Tools/Trailer/mix.py. --stills writes one titled frame per scene to
Saved/Trailer/stills for review instead of encoding the video.
"""
import bpy, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'Saved' / 'Trailer'
BONE, GOLD = (.93, .89, .80, 1), (1.0, .76, .34, 1)
# scene: (heading, subline, placement)
TITLES = {
    'hall': ('GOBLIN DEN', 'T H R E E    F I R E S', 'center'),
    'abbey': ('THE FORGOTTEN ABBEY', 'Cloisters, catacombs and a chasm below', 'low'),
    'move': ('DASH THE DEEP', 'Dodge.  Cross.  Press on.', 'low'),
    'knight': ('ASHEN KNIGHT', 'Greatsword   /   Guard Cut   /   Sundering', 'left'),
    'blade': ('GRAVE BLADE', 'Twin knives   /   Shadow Step   /   Requiem', 'left'),
    'archer': ('THORN ARCHER', 'Longbow   /   Arrow Fan   /   Briar Rain', 'left'),
    'mage': ('HOLLOW MAGE', 'Hex Lance   /   Eclipse', 'left'),
    'nest': ('BURN OUT THE NESTS', None, 'low'),
    'treasure': ('CLAIM THE HOARD', None, 'low'),
    'boss': ('FACE THE KEEPER', None, 'low'),
    'outro': ('GOBLIN DEN', 'T H R E E    F I R E S', 'center'),
}

log = (ROOT / 'Saved' / 'Logs' / 'Trailer.log').read_text(encoding='utf-8', errors='replace')
scenes = [(n, int(f)) for n, f in re.findall(r'TRAILERSCENE (\w+) (\d+)', log)]
frames = sorted(p.name for p in (BASE / 'frames').glob('f*.png'))
total = len(frames)
assert scenes and re.search(r'TRAILEREND', log) and total > scenes[-1][1], 'capture is incomplete'
ends = [s[1] for s in scenes[1:]] + [total]

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
seq = scene.sequence_editor_create()
video = seq.sequences.new_image('video', str(BASE / 'frames' / frames[0]), 1, 1)
for name in frames[1:]: video.elements.append(name)
video.frame_final_duration = total
width, height = bpy.data.images.load(str(BASE / 'frames' / frames[0])).size
k = height / 1080

def keys(strip, points):
    for frame, value in points:
        strip.blend_alpha = value
        strip.keyframe_insert('blend_alpha', frame=frame)

# Dip to black between scenes.
black = seq.sequences.new_effect('black', 'COLOR', 3, frame_start=1, frame_end=total + 1)
black.color = (0, 0, 0)
black.blend_type = 'ALPHA_OVER'
points = [(1, 1.0), (16, 0.0)]
for _, start in scenes[1:]:
    points += [(start - 5, 0.0), (start + 1, 1.0), (start + 9, 0.0)]
points += [(total - 34, 0.0), (total, 1.0)]
keys(black, points)

bold = bpy.data.fonts.load('C:/Windows/Fonts/georgiab.ttf')

def text(name, channel, a, b, body, font, size, color, x, y, anchor):
    s = seq.sequences.new_effect(name, 'TEXT', channel, frame_start=a, frame_end=b)
    s.text, s.font, s.font_size, s.color = body, font, size * k, color
    s.location = (x, y)
    s.anchor_x = anchor
    s.anchor_y = 'BOTTOM'
    s.use_shadow = True
    s.shadow_color = (0, 0, 0, .9)
    s.use_outline = True
    s.outline_color = (0, 0, 0, .85)
    s.outline_width = .07
    s.wrap_width = 0
    s.blend_type = 'ALPHA_OVER'
    keys(s, [(a, 0.0), (a + 10, 1.0), (b - 10, 1.0), (b - 1, 0.0)])
    return s

for index, ((name, start), end) in enumerate(zip(scenes, ends)):
    head, sub, place = TITLES[name]
    a = start + (45 if name == 'outro' else 10) + 1
    b = end + 1 if name == 'outro' else end - 4
    ch = 4 + (index % 2) * 2
    if place == 'center':
        text(name + '_h', ch, a, b, head, bold, 150, BONE, .5, .56, 'CENTER')
        text(name + '_s', ch + 1, a, b, sub, bold, 62, GOLD, .5, .46, 'CENTER')
    else:
        x, anchor = (.06, 'LEFT') if place == 'left' else (.5, 'CENTER')
        text(name + '_h', ch, a, b, head, bold, 76, BONE, x, .125 if sub else .09, anchor)
        if sub: text(name + '_s', ch + 1, a, b, sub, bold, 44, GOLD, x, .055, anchor)

r = scene.render
r.resolution_x, r.resolution_y, r.resolution_percentage = width, height, 100
r.fps = 30
r.use_sequencer = True
scene.frame_start, scene.frame_end = 1, total
scene.view_settings.view_transform = 'Standard'

if '--stills' in sys.argv:
    (BASE / 'stills').mkdir(exist_ok=True)
    r.image_settings.file_format = 'JPEG'
    r.resolution_percentage = 33
    for (name, start), end in zip(scenes, ends):
        scene.frame_set(start + int((end - start) * .62))
        r.filepath = str(BASE / 'stills' / (name + '.jpg'))
        bpy.ops.render.render(write_still=True)
    print('STILLS DONE')
else:
    seq.sequences.new_sound('audio', str(BASE / 'mix.wav'), 2, 1)
    r.image_settings.file_format = 'FFMPEG'
    r.ffmpeg.format = 'MPEG4'
    r.ffmpeg.codec = 'H264'
    r.ffmpeg.constant_rate_factor = 'HIGH'
    r.ffmpeg.ffmpeg_preset = 'GOOD'
    r.ffmpeg.audio_codec = 'AAC'
    r.ffmpeg.audio_bitrate = 192
    r.filepath = str(BASE / 'GoblinDen_Trailer.mp4')
    bpy.ops.render.render(animation=True)
    print('TRAILER DONE', total)
