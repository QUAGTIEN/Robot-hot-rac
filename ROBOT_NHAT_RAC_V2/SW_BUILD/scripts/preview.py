"""Ve anh xem truoc bo tri robot (khong can SolidWorks) va sinh file STL cho cac khoi prim_."""
import os, sys, struct, glob
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
import layout

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
PRIM_DIR = os.path.join(ROOT, "SW_BUILD", "prim_stl")


def stl_path(name):
    if name.startswith("prim_"):
        return os.path.join(PRIM_DIR, name + ".STL")
    if name == "2xservo-laivitri1":
        return os.path.join(ROOT, "STL_2", "STL_2", name + ".STL")
    g = glob.glob(os.path.join(ROOT, "TOTAL", "TOTAL", name + ".*"))
    return g[0] if g else os.path.join(ROOT, name + ".STL")


def load(f):
    alts = [f, f.replace(os.path.join('TOTAL', 'TOTAL'), os.path.join('STL_PRINT', 'STL_PRINT')),
            os.path.join(ROOT, os.path.basename(f))]
    d = None
    for p in alts:
        try:
            d = open(p, 'rb').read(); break
        except (PermissionError, FileNotFoundError):
            continue
    n = struct.unpack('<I', d[80:84])[0]
    a = np.frombuffer(d[84:84 + n * 50], dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))
    return a['v'].reshape(-1, 3, 3).astype(float)


def save_stl(f, tris):
    with open(f, 'wb') as fh:
        fh.write(b'prim'.ljust(80, b' ')); fh.write(struct.pack('<I', len(tris)))
        for t in tris:
            nrm = np.cross(t[1] - t[0], t[2] - t[0]); nn = np.linalg.norm(nrm)
            nrm = nrm / nn if nn else nrm
            fh.write(struct.pack('<12fH', *nrm, *t.ravel(), 0))


def make_prim(kind, dims):
    if kind == 'box':
        lx, ly, lz = dims
        v = np.array([[x, y, z] for x in (0, lx) for y in (0, ly) for z in (0, lz)], float)
        faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        tris = []
        for a, b, c, d in faces:
            tris += [[v[a], v[b], v[c]], [v[a], v[c], v[d]]]
        return np.array(tris)
    d, L = dims; r = d / 2; N = 36
    ang = np.linspace(0, 2 * np.pi, N, endpoint=False)
    ring = np.column_stack([r * np.cos(ang), r * np.sin(ang)])
    tris = []
    for i in range(N):
        a, b = ring[i], ring[(i + 1) % N]
        A0, B0, A1, B1 = [*a, 0], [*b, 0], [*a, L], [*b, L]
        tris += [[A0, B0, B1], [A0, B1, A1], [[0, 0, 0], B0, A0], [[0, 0, L], A1, B1]]
    return np.array(tris, float)


def ensure_prims(prims):
    os.makedirs(PRIM_DIR, exist_ok=True)
    for name, (kind, dims) in prims.items():
        f = os.path.join(PRIM_DIR, name + ".STL")
        if not os.path.exists(f):
            save_stl(f, make_prim(kind, dims))


def world_tris(inst, max_tris=4000):
    cache = {}
    out, cols = [], []
    for name, R, t, color in inst:
        if name not in cache:
            T = load(stl_path(name))
            if len(T) > max_tris:
                T = T[np.random.default_rng(0).choice(len(T), max_tris, replace=False)]
            cache[name] = T
        T = cache[name] @ R.T + t
        out.append(T); cols += [layout.COL.get(color, (0.5, 0.5, 0.5))] * len(T)
    return np.concatenate(out), np.array(cols)


def draw(ax, T, C, view, title):
    if view == 'iso':
        az, el = np.radians(-50), np.radians(25)
        Rv = np.array([[np.cos(az), -np.sin(az), 0], [np.sin(az) * np.sin(el), np.cos(az) * np.sin(el), np.cos(el)],
                       [np.sin(az) * np.cos(el), np.cos(az) * np.cos(el), -np.sin(el)]])
        Rv = np.array([[-np.sin(az), np.cos(az), 0],
                       [-np.cos(az) * np.sin(el), -np.sin(az) * np.sin(el), np.cos(el)],
                       [np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el)]])
        P = T @ Rv.T; i, j, dep = 0, 1, -P[..., 2]
        P2 = P[..., :2]; depth = P[..., 2].mean(1)
    else:
        i, j, k, sgn = {'side': (0, 2, 1, 1), 'front': (1, 2, 0, -1), 'top': (0, 1, 2, -1)}[view]
        P2 = T[..., [i, j]]; depth = sgn * T[..., k].mean(1)
        if view == 'front':
            P2 = P2 * [-1, 1]
    order = np.argsort(-depth)
    nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); nn = np.linalg.norm(nrm, axis=1) + 1e-9
    light = np.abs(nrm @ np.array([0.3, -0.5, 0.8])) / nn
    shade = C * (0.45 + 0.55 * light[:, None])
    ax.add_collection(PolyCollection(P2[order], facecolors=np.clip(shade[order], 0, 1), edgecolors='none'))
    ax.set_xlim(P2[..., 0].min() - 20, P2[..., 0].max() + 20); ax.set_ylim(P2[..., 1].min() - 20, P2[..., 1].max() + 20)
    ax.set_aspect('equal'); ax.set_title(title); ax.grid(alpha=.25)


if __name__ == '__main__':
    out = sys.argv[1]
    inst, prims = layout.build()
    ensure_prims(prims)
    T, C = world_tris(inst)
    fig, axs = plt.subplots(2, 2, figsize=(16, 12))
    draw(axs[0, 0], T, C, 'side', 'Nhin ben trai (x tien, z len)')
    draw(axs[0, 1], T, C, 'iso', 'Isometric')
    draw(axs[1, 0], T, C, 'top', 'Nhin tu tren (x tien, y trai)')
    draw(axs[1, 1], T, C, 'front', 'Nhin tu truoc')
    plt.tight_layout(); plt.savefig(out, dpi=90)
    print('saved', out, len(T), 'tris')
