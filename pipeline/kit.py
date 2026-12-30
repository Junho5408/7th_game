"""Character kit: shapes, paint, skeleton and GLB export shared by every character.

Axes (rest pose): x = her left (screen right seen from the front), -y = the way she faces, z = up.
1 unit is about 1/4 of a head; the chin sits at z = -1.36 so that faces can be reused.
Everything is plain numpy, so a full build takes seconds; `Character.blend()` writes the same thing as a .blend.
"""
import json, math, struct, io, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

V = lambda *a: np.array(a, float)
def nrm(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def sm(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lin(c): return [((x / 255) / 12.92 if x / 255 <= .04045 else ((x / 255 + .055) / 1.055) ** 2.4) for x in c]

# ---------------------------------------------------------------- reading a turnaround sheet
class Sheet:
    """Pixel -> unit mapping. front/back share x, side gives y. px: pixels per unit, chin: pixel row of the chin."""
    def __init__(s, px, chin, front, side=None, side_sign=1): s.px, s.chin, s.cx, s.sx, s.ss = px, chin, front, side, side_sign
    def z(s, y): return -1.36 - (np.asarray(y, float) - s.chin) / s.px
    def x(s, x): return (np.asarray(x, float) - s.cx) / s.px
    def y(s, x): return -s.ss * (np.asarray(x, float) - s.sx) / s.px     # side view, she looks towards +px when side_sign = 1

# ---------------------------------------------------------------- curves
def spline(P, n):
    """Catmull-Rom through the points, n samples."""
    P = np.array(P, float); T = np.linspace(0, len(P) - 1, n); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for t in T:
        i = min(int(t), len(P) - 2); u = t - i; a, b, c, d = Q[i:i + 4]
        o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(o)
def even(P, n):
    """The same curve resampled at equal steps of length."""
    P = np.asarray(P, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, P[:, k]) for k in range(P.shape[1])], 1)
def mono(z, zs, vs):
    """Profile table: monotone cubic interpolation, never overshoots."""
    zs = np.array(zs, float); vs = np.array(vs, float); i = np.argsort(zs); zs, vs = zs[i], vs[i]
    d = np.diff(vs) / np.diff(zs); m = np.r_[d[0], [0 if a * b <= 0 else 2 * a * b / (a + b) for a, b in zip(d[:-1], d[1:])], d[-1]]
    z = np.clip(z, zs[0], zs[-1]); k = np.clip(np.searchsorted(zs, z) - 1, 0, len(d) - 1); h = zs[k + 1] - zs[k]; t = (z - zs[k]) / h
    return (2 * t**3 - 3 * t**2 + 1) * vs[k] + (t**3 - 2 * t**2 + t) * h * m[k] + (-2 * t**3 + 3 * t**2) * vs[k + 1] + (t**3 - t**2) * h * m[k + 1]
def table(rows):
    """[(z, a, b, ...)] -> function z -> array of the columns."""
    R = np.array(rows, float); return lambda z: np.stack([mono(z, R[:, 0], R[:, k]) for k in range(1, R.shape[1])], -1)
def ring(rx, ryf, ryb, cy, n, p=2., a0=0., a1=2 * math.pi, closed=True):
    """Superellipse outline; t = 0 is the front, t grows towards her left. Separate depth in front and behind."""
    t = np.linspace(a0, a1, n, endpoint=not closed); s, c = np.sin(t), np.cos(t); e = 2 / p
    sx = np.sign(s) * np.abs(s) ** e; cy_ = np.sign(c) * np.abs(c) ** e
    return np.c_[rx * sx, cy - np.where(c > 0, ryf, ryb) * cy_], t

# ---------------------------------------------------------------- faces
def grid(nu, nv, closed=False, flip=False, keep=None):
    f = []
    for j in range(nv - 1):
        for i in range(nu if closed else nu - 1):
            if keep is not None and not keep[j][i]: continue
            a = j * nu + i; b = j * nu + (i + 1) % nu; q = (a, b, b + nu, a + nu); f.append(q[::-1] if flip else q)
    return f
def tris(F):
    o = []
    for f in F:
        for i in range(1, len(f) - 1): o.append((f[0], f[i], f[i + 1]))
    return np.array(o, int).reshape(-1, 3)
def normals(P, T):
    """Smooth normals; points in the same place share one, so seams do not show."""
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); _, inv = np.unique(np.round(P, 4), axis=0, return_inverse=True); inv = inv.ravel(); N = np.zeros((inv.max() + 1, 3))
    for k in range(3): np.add.at(N, inv[T[:, k]], fn)
    return nrm(N)[inv]
def outward(P, T, c=None):
    """Flip the triangles when the surface is inside out."""
    c = P.mean(0) if c is None else c; m = P[T].mean(1); fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); return T if np.sum(fn * (m - c)) >= 0 else T[:, ::-1]

# ---------------------------------------------------------------- skeleton: every bone rests unrotated, so poses are plain rotations about x, y, z
class Rig:
    def __init__(s): s.names = []; s.head = {}; s.tail = {}; s.par = {}; s.chains = {}
    def bone(s, n, h, t, p=None): s.names.append(n); s.head[n] = V(*h); s.tail[n] = V(*t); s.par[n] = p; return n
    def chain(s, n, pts, parent, **kw):
        """A swinging chain (hair, cloth, tail). kw is handed to the game's spring solver: stiff, drag, hang, radius..."""
        L = []
        for i in range(len(pts) - 1): L.append(s.bone(f'{n}_{i}', pts[i], pts[i + 1], L[-1] if L else parent))
        s.chains[n] = dict(bones=L, **kw); return L
    def id(s, n): return s.names.index(n)

class Weights:
    """Weight recipes: each returns {bone: weight per point}."""
    def __init__(s, rig): s.r = rig
    def one(s, n): return lambda P: {n: np.ones(len(P))}
    def ladder(s, axis, stops):
        """stops: [(value, bone)...] along an axis vector; soft steps between neighbours. ((value_from, value_to), bone) for every following bone."""
        axis = nrm(axis)
        def f(P):
            x = np.asarray(P) @ axis; W = {stops[0]: np.ones(len(P))}
            for (a, b), n in stops[1:]:
                k = sm(a, b, x)
                for q in W: W[q] = W[q] * (1 - k)
                W[n] = W.get(n, 0) + k
            return W
        return f
    def along(s, u, L):
        """Blend along a chain; u counts bones from the root (u = .5 is the middle of the first)."""
        W = {n: np.zeros(len(u)) for n in L}
        if len(L) == 1: return {L[0]: np.ones(len(u))}
        x = np.clip(u - .5, 0, len(L) - 1); i = np.minimum(x.astype(int), len(L) - 2); f = x - i; f = f * f * (3 - 2 * f)
        for k, n in enumerate(L): W[n] = np.where(i == k, 1 - f, 0) + np.where(i + 1 == k, f, 0)
        return W
    def poly(s, P, C):
        """Position along a polyline, counted in its segments."""
        C = np.array(C); best = np.full(len(P), 1e9); u = np.zeros(len(P))
        for i in range(len(C) - 1):
            a, b = C[i], C[i + 1]; t = np.clip((P - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); d = np.linalg.norm(P - a - t[:, None] * (b - a), axis=1); k = d < best; best[k] = d[k]; u[k] = i + t[k]
        return u
    def chain(s, n, start=None, base=None):
        """Follow a swinging chain; before `start` (in bones) stay with `base`."""
        def f(P):
            L = s.r.chains[n]['bones']; C = [s.r.head[b] for b in L] + [s.r.tail[L[-1]]]; u = s.poly(np.asarray(P), C); W = s.along(u, L)
            if base: k = sm(*start, u); W = mixw(base(P), W, k)
            return W
        return f
def mixw(A, B, k):
    W = {n: w * (1 - k) for n, w in A.items()}
    for n, w in B.items(): W[n] = W.get(n, 0) + w * k
    return W

# ---------------------------------------------------------------- the character: parts, materials, export
class Character:
    def __init__(s): s.parts = []; s.mats = {}; s.lines = {}; s.tex = {}; s.rig = Rig(); s.w = Weights(s.rig); s.anims = {}; s.extras = {}
    def mat(s, n, base=(255, 255, 255), shade=(200, 190, 210), thr=.05, soft=.03, spec=None, cast=.35, fill=True, proxy=False, tex=None, q=90, wrap=False):
        """Two-tone toon paint. base/shade in sRGB; with tex the shade multiplies the picture. spec: (colour, threshold)."""
        s.mats[n] = dict(name=n, type='toon', base=lin(base), shade=lin(shade), lo=thr - soft, hi=thr + soft, spec=(lin(spec[0]), spec[1]) if spec else None, cast=cast, fill=fill and not proxy, proxy=proxy); 
        if tex is not None: s.mats[n]['tex'] = n; s.tex[n] = (tex, q, wrap)
    def line(s, n, c): s.lines[n] = lin(c)
    def add(s, name, P, F, mat, w, uv=None, line=None, lw=.03, nor=None, morph=None, fix=True, centre=None, flip=False):
        """w: bone name, recipe or {bone: weights}. line: ink colour name, lw: its width in units (may be per point)."""
        P = np.asarray(P, float); T = tris(F) if not isinstance(F, np.ndarray) else F
        if fix: T = outward(P, T, centre)
        if flip: T = T[:, ::-1]
        N = normals(P, T) if nor is None else nrm(nor)
        W = {w: np.ones(len(P))} if isinstance(w, str) else w(P) if callable(w) else w
        s.parts.append(dict(name=name, P=P, T=T, N=N, uv=np.zeros((len(P), 2)) if uv is None else np.asarray(uv, float), mat=mat, W=W, line=line, lw=np.broadcast_to(np.asarray(lw, float), (len(P),)).copy(), morph=morph or {})); return s.parts[-1]
    # --- common solids
    def tube(s, name, C, rx, ry, mat, w, n=16, side=None, caps=True, p=2., **k):
        """A swept closed section. C: centre line, rx/ry: radii along it (rx along `side`)."""
        C = np.asarray(C, float); m = len(C); T = nrm(np.gradient(C, axis=0)); rx = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(np.atleast_1d(rx))), np.atleast_1d(rx)); ry = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(np.atleast_1d(ry))), np.atleast_1d(ry))
        S = np.tile(nrm(V(1, 0, 0) if side is None else side), (m, 1)) if side is None or np.ndim(side) == 1 else side; S = nrm(S - T * np.sum(S * T, 1, keepdims=True)); B = np.cross(T, S)
        t = np.linspace(0, 2 * np.pi, n + 1); e = 2 / p; c, q = np.cos(t), np.sin(t); c = np.sign(c) * np.abs(c) ** e; q = np.sign(q) * np.abs(q) ** e
        P = (C[:, None] + S[:, None] * (rx[:, None] * c)[..., None] + B[:, None] * (ry[:, None] * q)[..., None]).reshape(-1, 3); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
        uv = np.c_[np.tile(t / (2 * np.pi), m), np.repeat(L / L[-1], n + 1)]; F = grid(n + 1, m)
        if caps: F += [tuple(range(n)), tuple(range((m - 1) * (n + 1), (m - 1) * (n + 1) + n))[::-1]]
        T_ = tris(F); P0 = P; 
        body = np.cross(P[T_[:, 1]] - P[T_[:, 0]], P[T_[:, 2]] - P[T_[:, 0]]); out = P[T_].mean(1) - np.repeat(C, n + 1, 0)[T_[:, 0]]; 
        if np.sum(body * out) < 0: T_ = T_[:, ::-1]
        return s.add(name, P0, T_, mat, w, k.pop('uv', uv), fix=False, **k)
    def ball(s, name, c, r, mat, w, n=14, m=9, M=None, **k):
        r = np.broadcast_to(r, (3,)); a = np.linspace(0, 2 * np.pi, n + 1); b = np.linspace(0, np.pi, m); P = np.array([(math.cos(q) * math.sin(e), math.sin(q) * math.sin(e), math.cos(e)) for e in b for q in a]) * r
        k.setdefault('nor', nrm(P / r ** 2) if M is None else nrm(P / r ** 2) @ np.asarray(M).T)      # a ball is lit as a ball, at its poles too
        if M is not None: P = P @ np.asarray(M).T
        return s.add(name, P + c, grid(n + 1, m), mat, w, np.c_[np.tile(a / 2 / np.pi, m), np.repeat(b / np.pi, n + 1)], **k)
    def slab(s, name, outline, M, o, d, mat, w, **k):
        """A flat shape cut from a plane: outline (a, b) pairs, M: columns are the plane's two axes and its normal, d: half thickness."""
        A = np.array(outline, float); n = len(A); M = np.asarray(M, float); f = o + A @ M[:, :2].T; P = np.vstack([f + M[:, 2] * d, f - M[:, 2] * d]); T = earclip(A); T = np.vstack([T, T[:, ::-1] + n, tris([(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)])]); return s.add(name, P, T, mat, w, k.pop('uv', None), **k)
    # --- export
    def glb(s, path, texdir=None):
        R = s.rig; bones = R.names; ID = {n: i for i, n in enumerate(bones)}; mids = list(s.mats); lids = list(s.lines); G = {}
        for p in s.parts:
            m = s.mats[p['mat']]; key = p['mat'] if 'tex' in m else 'Solid'; g = G.setdefault(key, dict(P=[], N=[], UV=[], J=[], W=[], MA=[], OL=[], I=[], IL=[], M={}, n=0)); n = len(p['P']); W = np.zeros((n, len(bones)))
            for b, w in p['W'].items(): W[:, ID[b]] += w
            j = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, j, 1); assert w.sum(1).min() > 1e-6, p['name']; w /= w.sum(1, keepdims=True); wi = np.floor(w * 255).astype(int); wi[:, 0] += 255 - wi.sum(1); j = np.where(wi > 0, j, 0)
            g['P'].append(p['P']); g['N'].append(p['N']); g['UV'].append(np.c_[p['uv'][:, 0], 1 - p['uv'][:, 1]]); g['J'].append(j); g['W'].append(wi); g['MA'].append(np.tile([mids.index(p['mat']), lids.index(p['line']) if p['line'] else 0, 4 if p['name'] == 'Crown' else 0, 0], (n, 1)) + (np.outer(p['sink'], [0, 0, 1, 0]).astype(int) if 'sink' in p else 0)); g['OL'].append(np.c_[p.get('ON', p['N']) * 127, np.minimum(p['lw'] / .06, 1) * 127]); g['I'].append(p['T'] + g['n'])
            if p['line']: g['IL'].append(p['T'] + g['n'])
            for k, q in p['morph'].items(): d = np.asarray(q) - p['P']; g['M'].setdefault(k, []).append((g['n'], d, (normals(np.asarray(q), p['T']) - p['N']) * (0 if m['proxy'] else 1)))
            g['n'] += n
        bin_ = bytearray(); BV = []; AC = []
        def acc(a, ct, ty, norm=False, target=None, mm=False):
            while len(bin_) % 4: bin_.append(0)
            dt = {5120: '<i1', 5121: '<u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[ct]; a = np.asarray(a); d = a.astype(dt).tobytes(); BV.append({'buffer': 0, 'byteOffset': len(bin_), 'byteLength': len(d), **({'target': target} if target else {})}); bin_.extend(d); q = {'bufferView': len(BV) - 1, 'componentType': ct, 'count': len(a), 'type': ty}
            if norm: q['normalized'] = True
            if mm: f = a.astype('f4').reshape(len(a), -1); q['min'] = f.min(0).tolist(); q['max'] = f.max(0).tolist()
            AC.append(q); return len(AC) - 1
        def few(a, mm=False):      # a face movement touches few points: only those are stored
            a = a.astype('f4'); ix = np.where(np.abs(a).max(1) > 1e-7)[0]
            if len(ix) > .7 * len(a): return acc(a, 5126, 'VEC3', mm=mm)
            q = {'componentType': 5126, 'count': len(a), 'type': 'VEC3', **({'min': a.min(0).tolist(), 'max': a.max(0).tolist()} if mm else {})}
            if len(ix): i = acc(ix, 5125, 'SCALAR'); v = acc(a[ix], 5126, 'VEC3'); q['sparse'] = {'count': len(ix), 'indices': {'bufferView': AC[i]['bufferView'], 'componentType': 5125}, 'values': {'bufferView': AC[v]['bufferView']}}; del AC[-2:]
            AC.append(q); return len(AC) - 1
        images, textures, mats, meshes, nodes = [], [], [], [], []; tx = {}
        for n, (im, q, wrap) in s.tex.items():
            f = io.BytesIO(); im.save(f, 'WEBP', quality=q, method=4); d = f.getvalue()
            while len(bin_) % 4: bin_.append(0)
            BV.append({'buffer': 0, 'byteOffset': len(bin_), 'byteLength': len(d)}); bin_.extend(d); images.append({'bufferView': len(BV) - 1, 'mimeType': 'image/webp', 'name': n}); textures.append({'sampler': 1 if wrap else 0, 'extensions': {'EXT_texture_webp': {'source': len(images) - 1}}}); tx[n] = len(textures) - 1
        for n in bones: p = R.par[n]; nodes.append({'name': n, 'translation': (R.head[n] - (R.head[p] if p else 0)).tolist()})
        for i, n in enumerate(bones):
            if R.par[n]: nodes[ID[R.par[n]]].setdefault('children', []).append(i)
        IB = np.stack([np.block([[np.eye(3), np.zeros((3, 1))], [-R.head[n][None], np.ones((1, 1))]]) for n in bones]).reshape(-1, 16); mn = []; tot = 0
        for gn, g in G.items():
            C = np.concatenate; n = g['n']; I = C(g['I']); at = {'POSITION': acc(C(g['P']), 5126, 'VEC3', mm=True, target=34962), 'NORMAL': acc(np.c_[np.round(C(g['N']) * 127), np.zeros(n)], 5120, 'VEC3', True, 34962)}; BV[AC[at['NORMAL']]['bufferView']]['byteStride'] = 4
            at.update(TEXCOORD_0=acc(C(g['UV']), 5126, 'VEC2', target=34962), JOINTS_0=acc(C(g['J']), 5121, 'VEC4', target=34962), WEIGHTS_0=acc(C(g['W']), 5121, 'VEC4', True, 34962), _MAT=acc(C(g['MA']), 5121, 'VEC4', target=34962), _OL=acc(np.round(C(g['OL'])), 5120, 'VEC4', True, 34962)); ct = 5123 if n < 65536 else 5125; ks = list(g['M']); tg = []
            for k in ks:
                dp = np.zeros((n, 3)); dn = np.zeros((n, 3))
                for a, p, q in g['M'][k]: dp[a:a + len(p)] = p; dn[a:a + len(p)] = q
                tg.append({'POSITION': few(dp, True), 'NORMAL': few(dn)})
            m = {'name': gn, 'doubleSided': True, 'pbrMetallicRoughness': {'metallicFactor': 0, 'roughnessFactor': 1}}
            if gn in tx: m['pbrMetallicRoughness']['baseColorTexture'] = {'index': tx[gn]}
            mats.append(m); pr = {'attributes': at, 'indices': acc(I.ravel(), ct, 'SCALAR', target=34963), 'material': len(mats) - 1}; ex = {}
            if tg: pr['targets'] = tg; ex['targetNames'] = ks
            if g['IL']: ex['line'] = acc(C(g['IL']).ravel(), ct, 'SCALAR', target=34963)
            meshes.append({'name': gn, 'primitives': [pr], 'extras': ex, **({'weights': [0] * len(ks)} if ks else {})}); nodes.append({'name': gn, 'mesh': len(meshes) - 1, 'skin': 0}); mn.append(len(nodes) - 1); tot += len(I)
        nodes.append({'name': 'Character', 'rotation': [-math.sqrt(.5), 0, 0, math.sqrt(.5)], 'children': [ID[n] for n in bones if not R.par[n]] + mn}); root = len(nodes) - 1; anims = []
        for an, A in s.anims.items():
            F = len(A['t']); ti = acc(np.arange(F) / A.get('fps', 30), 5126, 'SCALAR', mm=True); sp = []; ch = []
            def tr(node, path, a): sp.append({'input': ti, 'output': a, 'interpolation': 'LINEAR'}); ch.append({'sampler': len(sp) - 1, 'target': {'node': node, 'path': path}})
            for n, q in A['q'].items(): tr(ID[n], 'rotation', acc(np.round(np.clip(q, -1, 1) * 32767), 5122, 'VEC4', True))
            for n, x in A.get('x', {}).items(): tr(ID[n], 'translation', acc(x + R.head[n] - R.head[R.par[n]], 5126, 'VEC3'))      # a bone that slides in its parent (a weapon in the hand)
            tr(ID['hips'], 'translation', acc(A['t'] + R.head['hips'] - R.head[R.par['hips']], 5126, 'VEC3')); anims.append({'name': an, 'samplers': sp, 'channels': ch, 'extras': dict(props=A.get('props', {}), cyclic=A['cyclic'], marks=A.get('marks', {}), duration=(F - 1) / A.get('fps', 30))})
        pal = [{k: ([list(m['spec'][0]), m['spec'][1]] if k == 'spec' and v else v) for k, v in m.items()} for m in s.mats.values()]
        rig = {'bones': {n: [R.head[n].round(4).tolist(), R.tail[n].round(4).tolist(), R.par[n]] for n in bones}, 'chains': R.chains}
        while len(bin_) % 4: bin_.append(0)
        J = {'asset': {'version': '2.0', 'generator': '7th_game kit'}, 'scene': 0, 'scenes': [{'nodes': [root]}], 'nodes': nodes, 'meshes': meshes, 'skins': [{'joints': list(range(len(bones))), 'inverseBindMatrices': acc(IB, 5126, 'MAT4'), 'skeleton': 0}], 'materials': mats, 'textures': textures, 'images': images, 'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': w, 'wrapT': w} for w in (33071, 10497)], 'accessors': AC, 'bufferViews': BV, 'buffers': [{'byteLength': len(bin_)}], 'extensionsUsed': ['EXT_texture_webp'], 'extensionsRequired': ['EXT_texture_webp'], 'extras': {'palette': pal, 'lines': list(s.lines.values()), 'rig': rig, **s.extras}}
        if anims: J['animations'] = anims
        for k in ('textures', 'images'):
            if not J[k]: del J[k]
        j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(bin_)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(bin_), b'BIN\0') + bytes(bin_))
        print(f'{path}: {tot} tris, {sum(g["n"] for g in G.values())} verts, {len(G)} groups, {len(bones)} bones, {(28 + len(j) + len(bin_)) / 1e6:.2f} MB', {k: len(np.concatenate(g['I'])) for k, g in G.items()})
    def blend(s, path):
        """The same character as a Blender file: meshes, pictures, armature, weights and shape keys (needs the bpy module)."""
        import bpy, os, tempfile
        bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; ad = bpy.data.armatures.new('Rig'); arm = bpy.data.objects.new('Rig', ad); S.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
        for n in s.rig.names:
            e = ad.edit_bones.new(n); e.head = s.rig.head[n]; e.tail = s.rig.tail[n]
            if s.rig.par[n]: e.parent = ad.edit_bones[s.rig.par[n]]
        bpy.ops.object.mode_set(mode='OBJECT'); M = {}; tmp = tempfile.mkdtemp()
        for n, m in s.mats.items():
            b = M[n] = bpy.data.materials.new(n); b.diffuse_color = (*m['base'], 1); b.use_nodes = True; nt = b.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(e.outputs[0], o.inputs[0]); e.inputs[0].default_value = (*m['base'], 1)
            if n in s.tex: f = os.path.join(tmp, n + '.png'); s.tex[n][0].save(f); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f); t.image.pack(); nt.links.new(t.outputs[0], e.inputs[0])
        for p in s.parts:
            me = bpy.data.meshes.new(p['name']); me.from_pydata([tuple(v) for v in p['P']], [], [tuple(int(i) for i in t) for t in p['T']]); me.materials.append(M[p['mat']]); me.shade_smooth(); l = me.uv_layers.new(name='UV'); vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); l.data.foreach_set('uv', p['uv'][vi].astype('f').ravel()); o = bpy.data.objects.new(p['name'], me); S.collection.objects.link(o); o.parent = arm
            for b, w in p['W'].items():
                g = o.vertex_groups.new(name=b); w = np.round(w, 2); [g.add(np.nonzero(w == q)[0].tolist(), float(q), 'REPLACE') for q in np.unique(w[w > 0])]
            if p['morph']: o.shape_key_add(name='Basis'); [o.shape_key_add(name=k, from_mix=False).data.foreach_set('co', np.asarray(q).astype('f').ravel()) for k, q in p['morph'].items()]
            o.modifiers.new('Rig', 'ARMATURE').object = arm
        bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)

def earclip(A):
    """Triangles of a simple polygon."""
    A = np.asarray(A, float); idx = list(range(len(A))); area = np.sum(A[:, 0] * np.roll(A[:, 1], -1) - np.roll(A[:, 0], -1) * A[:, 1]); rev = area < 0
    if rev: idx.reverse()
    cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); o = []; guard = 0
    while len(idx) > 3 and guard < 5000:
        guard += 1; ok = False
        for i in range(len(idx)):
            a, b, c = idx[i - 1], idx[i], idx[(i + 1) % len(idx)]
            if cr(A[a], A[b], A[c]) <= 1e-12: continue
            if any(cr(A[a], A[b], A[k]) >= 0 and cr(A[b], A[c], A[k]) >= 0 and cr(A[c], A[a], A[k]) >= 0 for k in idx if k not in (a, b, c)): continue
            o.append((a, b, c)); idx.pop(i); ok = True; break
        if not ok: idx.pop(0)
    o.append(tuple(idx)); return np.array(o, int)

# ---------------------------------------------------------------- hair
def strand(C, w, th, out, prof=None, k=8, back=.35):
    """A lock of hair along C. w, th: half width and thickness; out: outward direction at each point (or function); prof: width along it.
    Returns points, faces, uv (u across, v along)."""
    C = np.asarray(C, float); n = len(C); T = nrm(np.gradient(C, axis=0)); s = np.linspace(0, 1, n); pr = np.interp(s, np.linspace(0, 1, len(prof)), prof) if prof is not None else np.maximum(.02, 1 - np.clip((s - .5) / .5, 0, 1) ** 1.8)
    O = np.array([out(p, q) for p, q in zip(C, s)]) if callable(out) else np.broadcast_to(np.asarray(out, float), C.shape); O = nrm(O - T * np.sum(O * T, 1, keepdims=True)); B = np.cross(T, O); g = np.linspace(0, 2 * np.pi, k + 1); h = np.sin(g); P = C[:, None] + B[:, None] * (np.cos(g) * w * pr[:, None])[..., None] + O[:, None] * (np.where(h > 0, h, h * back) * th * pr[:, None] ** .6)[..., None]
    uv = np.stack(np.broadcast_arrays(.5 + .5 * np.cos(g)[None], s[:, None]), -1); return P.reshape(-1, 3), grid(k + 1, n), uv.reshape(-1, 2)

# ---------------------------------------------------------------- painting
class Paint:
    """A picture addressed in its own units (x right, y up). ss: drawn larger and scaled down for clean edges."""
    def __init__(s, w, h, box, bg=(255, 255, 255), ss=2): s.W, s.H, s.box, s.ss = w, h, box, ss; s.im = Image.new('RGB', (w * ss, h * ss), tuple(bg)); x0, x1, y0, y1 = box; s.kx = w * ss / (x1 - x0); s.ky = h * ss / (y1 - y0)
    def p(s, P): P = np.asarray(P, float).reshape(-1, 2); return [tuple(q) for q in np.c_[(P[:, 0] - s.box[0]) * s.kx, (s.box[3] - P[:, 1]) * s.ky]]
    def layer(s, fn, blur=0, alpha=1., mode=None, mask=None):
        """fn draws on a mask; colour via mode=(r, g, b)."""
        if not blur and mask is None and alpha >= 1:      # a plain shape goes straight on the picture
            D = ImageDraw.Draw(s.im); c = tuple(int(v) for v in mode); fn(type('Ink', (), dict(ellipse=lambda _, b, fill: D.ellipse(b, fill=c), polygon=lambda _, b, fill: D.polygon(b, fill=c)))()); return
        L = Image.new('L', s.im.size, 0); fn(ImageDraw.Draw(L)); bb = L.getbbox()
        if bb is None: return
        if mask is None:      # only the part that is touched
            g = int(blur * s.ky * 3.2) + 2; bb = (max(0, bb[0] - g), max(0, bb[1] - g), min(L.width, bb[2] + g), min(L.height, bb[3] + g)); L = L.crop(bb); L = L.filter(ImageFilter.GaussianBlur(blur * s.ky)) if blur else L; L = L.point(lambda v: int(v * alpha)) if alpha < 1 else L; s.im.paste(Image.new('RGB', L.size, tuple(int(v) for v in mode)), bb[:2], L); return
        if blur: L = L.filter(ImageFilter.GaussianBlur(blur * s.ky))
        if mask is not None: L = Image.fromarray((np.asarray(L).astype(float) * np.asarray(mask) / 255).astype('uint8'))
        if alpha < 1: L = L.point(lambda v: int(v * alpha))
        s.im.paste(Image.new('RGB', s.im.size, tuple(mode)), (0, 0), L)
    def poly(s, P, c, smooth=0, **k): P = spline(list(P) + [P[0]], smooth * len(P)) if smooth else P; s.layer(lambda d: d.polygon(s.p(P), fill=255), mode=c, **k)
    def pen(s, P, w, c, smooth=16, **k):
        """Brush stroke through the points; w: half width along it, in units of y."""
        B = spline(P, smooth * len(P)) if smooth and len(P) > 1 else np.asarray(P, float); B = even(B * [s.kx, s.ky], max(8, int(np.sum(np.linalg.norm(np.diff(B * [s.kx, s.ky], axis=0), axis=1)) / 2))) / [s.kx, s.ky]; W = np.interp(np.linspace(0, 1, len(B)), np.linspace(0, 1, len(np.atleast_1d(w))), np.atleast_1d(w)) * s.ky
        def f(d):
            for (x, y), r in zip(s.p(B), W): d.ellipse((x - r, y - r, x + r, y + r), fill=255)
        s.layer(f, mode=c, **k)
    def disc(s, x, y, a, b, c, **k): X, Y = s.p([(x, y)])[0]; s.layer(lambda d: d.ellipse((X - a * s.kx, Y - b * s.ky, X + a * s.kx, Y + b * s.ky), fill=255), mode=c, **k)
    def field(s, fn):
        """Per-pixel paint: fn(x, y, rgb float) -> rgb."""
        H, W = s.im.size[1], s.im.size[0]; x = s.box[0] + (np.arange(W) + .5) / s.kx; y = s.box[3] - (np.arange(H) + .5) / s.ky; X, Y = np.meshgrid(x, y); s.im = Image.fromarray(np.clip(fn(X, Y, np.asarray(s.im).astype(float)), 0, 255).astype('uint8'))
    def done(s): return s.im.resize((s.W, s.H), Image.LANCZOS)
    def uv(s, P): P = np.asarray(P, float); return np.c_[(P[:, 0] - s.box[0]) / (s.box[1] - s.box[0]), (P[:, 1] - s.box[2]) / (s.box[3] - s.box[2])]
