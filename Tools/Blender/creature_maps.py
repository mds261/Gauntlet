"""Tileable creature detail maps for M_CreatureSkin (original, procedural).

blender --background --factory-startup --python Tools/Blender/creature_maps.py -- <out_dir>
Writes 1024px PNGs:
  T_Creature_Skin_N   pores, fine creases and wrinkle folds (tangent-space normal)
  T_Creature_Scale_N  domed overlapping scales with grooves
  T_Creature_Horn_N   long keratin striations and growth rings (claws, horn, antler, tooth)
  T_Creature_Masks    R mottling, G grime clouds, B vein network (linear)
All noise is FFT-filtered or wrapped so every map tiles.
"""
import sys, zlib, struct
from pathlib import Path
import numpy as np

N = 1024
rng = np.random.default_rng(1771)
fy, fx = np.meshgrid(np.fft.fftfreq(N), np.fft.fftfreq(N), indexing='ij')
FR = np.hypot(fx, fy)

def band(lo, hi, aniso=(1, 1)):
    """Periodic noise with energy between frequencies lo and hi (cycles per pixel)."""
    r = np.hypot(fx * aniso[0], fy * aniso[1])
    f = np.exp(-((np.log(r + 1e-9) - np.log((lo * hi) ** .5)) / np.log(hi / lo + 1.0001)) ** 2 * 2)
    f[0, 0] = 0
    n = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((N, N))) * f))
    return (n - n.mean()) / (n.std() + 1e-9)

def fbm(base, octaves=5, gain=.5):
    out, amp = np.zeros((N, N)), 1.0
    for o in range(octaves):
        out += band(base * 2 ** o, base * 2 ** (o + 1)) * amp; amp *= gain
    return (out - out.mean()) / out.std()

def norm01(a): return (a - a.min()) / (a.max() - a.min() + 1e-9)

def voronoi(cells, jitter=.8):
    """Wrapped F1/F2 distance for a cells x cells grid of points."""
    g = N / cells
    pts = (np.stack(np.meshgrid(np.arange(cells), np.arange(cells), indexing='ij'), -1) + .5 + (rng.random((cells, cells, 2)) - .5) * jitter) * g
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    f1 = np.full((N, N), 1e9, np.float32); f2 = f1.copy(); idx = np.zeros((N, N), np.int32)
    for i in range(cells):
        for j in range(cells):
            py, px = pts[i, j]
            dy = np.abs(yy - py); dy = np.minimum(dy, N - dy)
            dx = np.abs(xx - px); dx = np.minimum(dx, N - dx)
            d = np.hypot(dx, dy)
            closer = d < f1
            f2 = np.where(closer, f1, np.minimum(f2, d)); idx = np.where(closer, i * cells + j, idx); f1 = np.where(closer, d, f1)
    return f1 / g, f2 / g, idx

def to_normal(h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5 * strength
    n = np.stack([-dx, dy, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return (n * .5 + .5)

def png(path, rgb):
    a = (np.clip(rgb, 0, 1) * 255 + .5).astype(np.uint8)
    raw = b''.join(b'\x00' + a[y].tobytes() for y in range(a.shape[0]))
    chunk = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    Path(path).write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', a.shape[1], a.shape[0], 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))
    print('MAP', Path(path).name, a.shape)

out = Path(sys.argv[sys.argv.index('--') + 1]); out.mkdir(parents=True, exist_ok=True)

# Skin: sparse pores, cross-hatched fine creases, a few deep wrinkle folds.
pores = np.zeros((N, N)); k = rng.integers(0, N, (9000, 2))
pores[k[:, 0], k[:, 1]] = rng.random(9000) * .8 + .2
pores = np.real(np.fft.ifft2(np.fft.fft2(pores) * np.exp(-(FR * N / 2.2) ** 2 / 2)))
creases = -np.abs(band(1 / 40, 1 / 14, (1, .35))) - np.abs(band(1 / 40, 1 / 14, (.35, 1))) * .7
folds = -np.abs(band(1 / 200, 1 / 90, (1, .25))) ** .7
skin = norm01(fbm(1 / 64, 4)) * .35 + norm01(creases) * .5 + norm01(folds) * .9 - norm01(pores) * 1.1
png(out / 'T_Creature_Skin_N.png', to_normal(skin, 9.0))

# Scales: 32x32 domed cells, raised centres, dark grooves, slight per-scale tilt.
f1, f2, idx = voronoi(32, .55)
dome = np.clip(1 - f1 * 1.6, 0, 1) ** .6
groove = np.clip((f2 - f1) * 5, 0, 1)
tilt = (rng.random(32 * 32)[idx] - .5) * .25
scale = dome * groove + tilt * dome + norm01(band(1 / 30, 1 / 8)) * .08
png(out / 'T_Creature_Scale_N.png', to_normal(scale, 22.0))

# Horn and claw: long striations along V, growth rings across it, pitting.
stri = band(1 / 40, 1 / 8, (1, .06))
rings = band(1 / 90, 1 / 30, (.08, 1))
pits = -np.clip(band(1 / 20, 1 / 6) - 1.8, 0, None)
horn = stri * .6 + rings * .35 + pits * .8
png(out / 'T_Creature_Horn_N.png', to_normal(norm01(horn), 45.0))

# Masks: R large mottling, G mid grime clouds, B thin vein network (ridged).
mottle = norm01(fbm(1 / 300, 4, .55))
grime = norm01(fbm(1 / 120, 5, .6))
vein = 1 - np.abs(band(1 / 180, 1 / 60)); vein2 = 1 - np.abs(band(1 / 90, 1 / 30))
veins = np.clip((vein - .9) * 10, 0, 1) + np.clip((vein2 - .93) * 14, 0, 1) * .6
png(out / 'T_Creature_Masks.png', np.stack([mottle, grime, np.clip(veins, 0, 1)], -1))
print('MAPS DONE', out)
