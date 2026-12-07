"""Helpers and reference parts shared by the VerticalBuddy check and render scripts.

Frame (mm): x lateral, y depth from the front of the body, z height above the desk.
Wire helpers (tube, length, resample, min_bend_radius, chaikin, densify) are plain geometry. load() returns the
reference parts the scripts need, built here instead of read from files outside the repository:
  'Load cell'  a 12.7 x 12.7 x 75 mm bar (params of design 11) in the position the checks shift by B.CELL_Y;
  'Case body'  the repository's fused body, stl/Body_Merged.stl.
The wire bundle is a 1.8 mm tube (about 4 wires of 28 AWG silicone, assumed)."""
import os
import numpy as np, trimesh
HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.dirname(HERE)
WIRE_R = 0.9
def catmull(pts, per=6):
    p = np.array(pts, float); p = np.vstack([p[0], p, p[-1]]); out = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, per, endpoint=False):
            out.append(0.5 * ((2*p[i]) + (-p[i-1] + p[i+1]) * t + (2*p[i-1] - 5*p[i] + 4*p[i+1] - p[i+2]) * t**2 + (-p[i-1] + 3*p[i] - 3*p[i+1] + p[i+2]) * t**3))
    out.append(p[-2]); return np.array(out)
def tube(path, r=WIRE_R, sections=10):
    segs = []
    for a, b in zip(path[:-1], path[1:]):
        L = np.linalg.norm(b - a)
        if L < 1e-6: continue
        c = trimesh.creation.cylinder(radius=r, height=L, sections=sections)
        z = np.array([0, 0, 1.0]); d = (b - a) / L; ax = np.cross(z, d)
        if np.linalg.norm(ax) < 1e-9: T = np.eye(4) if d[2] > 0 else trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0])
        else: T = trimesh.transformations.rotation_matrix(np.arccos(np.clip(z @ d, -1, 1)), ax)
        T[:3, 3] = (a + b) / 2; c.apply_transform(T); segs.append(c)
    return trimesh.util.concatenate(segs)
def length(path): return float(np.linalg.norm(np.diff(path, axis=0), axis=1).sum())
def resample(path, step=3.0):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; t = np.arange(0, d[-1], step)
    return np.c_[[np.interp(t, d, path[:, k]) for k in range(3)]].T
def min_bend_radius(path, step=3.0):
    p = resample(path, step); best = 1e9; where = None
    for i in range(1, len(p) - 1):
        a, b, c = p[i-1], p[i], p[i+1]; ab, bc, ca = np.linalg.norm(a-b), np.linalg.norm(b-c), np.linalg.norm(c-a)
        area = np.linalg.norm(np.cross(b-a, c-a)) / 2
        if area > 1e-9 and ab*bc*ca / (4*area) < best: best = ab*bc*ca / (4*area); where = b
    return best, where
def chaikin(pts, it=2, keep_ends=True):
    p = np.array(pts, float)
    for _ in range(it):
        q = [p[0]]
        for a, b in zip(p[:-1], p[1:]): q += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
        q.append(p[-1]); p = np.array(q)
    return p
def densify(p, step=1.0):
    p = np.array(p, float); out = [p[0]]
    for a, b in zip(p[:-1], p[1:]):
        n = max(1, int(np.ceil(np.linalg.norm(b - a) / step)))
        for k in range(1, n + 1): out.append(a + (b - a) * k / n)
    return np.array(out)
def load(v='center'):
    cell = trimesh.creation.box(bounds=[[-6.35, 117.5, 10.5], [6.35, 192.5, 23.2]])
    body = trimesh.load(os.path.join(CAD, 'print', 'stl', 'Body_Merged.stl'))
    return {'Load cell': cell, 'Case body': body}, {}, {}
