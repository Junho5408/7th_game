"""Packs the smoke and explosion simulations of Unity Labs (CC0) into two sheets for the game.
Source: https://unity.com/blog/engine-platform/free-vfx-image-sequences-flipbooks ("we release some of these sequences under CC0").
python sheets.py folder-with-unpacked-sequences game/img/fx     red: heat, green: how the smoke is lit, blue: cover. 6 x 6 pictures each."""
import sys, glob, numpy as np
from PIL import Image
src, out = sys.argv[1:3]
def seq(n): return sorted(glob.glob(f'{src}/{n}-seq/*.tga'))
def rd(f): return np.asarray(Image.open(f).convert('RGBA')).astype(np.float32) / 255
def pack(cells, size, name):
    A = np.zeros((size * 6, size * 6, 3), np.float32)
    for i, c in enumerate(cells):
        im = np.stack([np.asarray(Image.fromarray(c[..., k]).resize((size, size), Image.LANCZOS)) for k in range(3)], -1); y, x = divmod(i, 6)
        e = np.minimum(np.arange(size), np.arange(size)[::-1]) / 6; e = np.clip(np.minimum.outer(e, e), 0, 1); A[y * size:(y + 1) * size, x * size:(x + 1) * size] = im * e[..., None]
    Image.fromarray((np.clip(A, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{out}/{name}.webp', quality=82, method=6)
def lit(p, lo, hi):
    a = p[..., 3]; l = p[..., :3].mean(-1); return np.clip((l - lo) / (hi - lo), 0, 1), a
fire, smoke = seq('Explosion01'), seq('Explosion01-light-nofire'); C = []
for i in range(36):
    k = min(99, int(round(1 + 92 * (i / 35) ** 1.45))); f, s = rd(fire[k]), rd(smoke[k]); g, a = lit(s, .0, .75); h = np.clip((f[..., 0] - f[..., 2]) * .75 + np.clip(f[..., :3].mean(-1) - .45, 0, 1) * .9, 0, 1); C.append(np.stack([h, g, np.maximum(a, f[..., 3])], -1))
pack(C, 340, 'boom')
w = seq('WispySmoke03'); C = []
for i in range(36):
    g, a = lit(rd(w[i * 4]), .0, .5); C.append(np.stack([g * 0, g, a], -1))
pack(C, 256, 'wisp')
