"""Mix the trailer soundtrack: the game's music plus the sound effects the capture logged.

python Tools/Trailer/mix.py     (after the -Trailer capture and export_audio.py)
Reads Saved/Logs/Trailer.log and Saved/Trailer/audio; writes Saved/Trailer/mix.wav.
"""
import re, wave
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'Saved' / 'Trailer'
FPS, RATE = 30, 44100

def read_wav(p):
    with wave.open(str(p), 'rb') as w:
        ch, rate, n, width = w.getnchannels(), w.getframerate(), w.getnframes(), w.getsampwidth()
        assert width == 2, (p, width)
        a = np.frombuffer(w.readframes(n), np.int16).astype(np.float32).reshape(-1, ch) / 32768
    if ch == 1: a = np.repeat(a, 2, 1)
    a = a[:, :2]
    if rate != RATE:
        t = np.arange(int(len(a) * RATE / rate)) * rate / RATE
        a = np.stack([np.interp(t, np.arange(len(a)), a[:, c]) for c in range(2)], 1).astype(np.float32)
    return a

def main():
    log = (ROOT / 'Saved' / 'Logs' / 'Trailer.log').read_text(encoding='utf-8', errors='replace')
    scenes = [(n, int(f)) for n, f in re.findall(r'TRAILERSCENE (\w+) (\d+)', log)]
    end = re.search(r'TRAILEREND (\d+)', log)
    assert scenes and end, 'capture is incomplete'
    total = int(end.group(1))
    seconds = total / FPS
    mix = np.zeros((int(seconds * RATE) + RATE, 2), np.float32)
    clips = {p.stem: read_wav(p) for p in (BASE / 'audio').glob('*.wav')}
    music = clips['music_descent']
    loop = np.tile(music, (int(len(mix) / len(music)) + 1, 1))[:len(mix)]
    env = np.ones(len(mix), np.float32)
    env[:RATE] = np.linspace(0, 1, RATE)
    tail = int(3 * RATE); end_i = int(seconds * RATE)
    env[end_i - tail:end_i] = np.linspace(1, 0, tail); env[end_i:] = 0
    peak = np.abs(music).max() or 1
    mix += loop * env[:, None] * (.55 / peak)
    recent = {}
    for f, key, vol in re.findall(r'TRAILERSFX (\d+) (\w+) ([\d.]+)', log):
        f = int(f)
        # Dozens of identical hits can land on one frame; keep the mix clear.
        if f - recent.get(key, -99) < 3 or key not in clips: continue
        recent[key] = f
        at = int(f / FPS * RATE); clip = clips[key][:max(0, len(mix) - at)]
        mix[at:at + len(clip)] += clip * min(1.0, float(vol)) * .7
    for name, start in scenes:  # a low stinger on each cut to a hero or the boss
        if name in ('knight', 'blade', 'archer', 'mage', 'boss') and 'boss' in clips:
            at = int(start / FPS * RATE); clip = clips['boss'][:len(mix) - at]
            mix[at:at + len(clip)] += clip * .5
    mix = np.tanh(mix[:end_i])  # soft limiter
    with wave.open(str(BASE / 'mix.wav'), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes((mix * 32000).astype(np.int16).tobytes())
    print('frames %d (%.1fs), scenes %s' % (total, seconds, [s[0] for s in scenes]))

if __name__ == '__main__': main()
