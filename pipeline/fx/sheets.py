"""Packs the pictures of bake.cjs into the sheets of the game, 6 x 6 each. python sheets.py folder game/img/fx"""
import sys, numpy as np
from PIL import Image
src, out = sys.argv[1:3]
for name, size in (('boom', 340), ('wisp', 256)):
    A = np.zeros((size * 6, size * 6, 3), np.float32)
    for i in range(36):
        p = np.asarray(Image.open(f'{src}/{name}{i:02d}.png').convert('RGBA')).astype(np.float32) / 255; a = p[..., 3:]
        s = lambda x: np.stack([np.asarray(Image.fromarray(x[..., k]).resize((size, size), Image.BOX)) for k in range(x.shape[-1])], -1)
        c, w = s(p[..., :3] * a), s(a); c[..., :2] /= np.maximum(w, 1e-3); y, x = divmod(i, 6); A[y * size:(y + 1) * size, x * size:(x + 1) * size] = c
    Image.fromarray((np.clip(A, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{out}/{name}.webp', quality=90, method=6)
