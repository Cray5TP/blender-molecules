"""Pure-Python chemistry helpers: palettes, SDF reader, bond detection, overlap check.

No bpy and no third-party packages, so it runs (and is tested) outside Blender.
Atoms are [(element, (x, y, z))], bonds are [(i, j, order)] with 0-based indices.

Colors: Jmol CPK palette (public data), carbon toned darker for a cover-art look.
Radii: Cordero covalent (bond detection), Bondi/Alvarez van der Waals (display).
"""
from itertools import product
from math import floor, sqrt

CPK = {
    "H": (0.95, 0.95, 0.95), "C": (0.20, 0.20, 0.22), "N": (0.19, 0.31, 0.97), "O": (1.00, 0.05, 0.05),
    "F": (0.56, 0.88, 0.31), "P": (1.00, 0.50, 0.00), "S": (1.00, 0.85, 0.20), "Cl": (0.12, 0.94, 0.12),
    "Br": (0.65, 0.16, 0.16), "I": (0.58, 0.00, 0.58), "Na": (0.67, 0.36, 0.95), "K": (0.56, 0.25, 0.83),
    "Mg": (0.54, 1.00, 0.00), "Ca": (0.24, 1.00, 0.00), "Fe": (0.88, 0.40, 0.20), "Ti": (0.75, 0.76, 0.78),
    "Sr": (0.00, 1.00, 0.00), "Ba": (0.00, 0.79, 0.00), "Pb": (0.34, 0.35, 0.38), "Cs": (0.34, 0.09, 0.56),
    "Mo": (0.33, 0.71, 0.71), "W": (0.13, 0.58, 0.84), "Se": (1.00, 0.63, 0.00), "B": (1.00, 0.71, 0.71),
    "Si": (0.94, 0.78, 0.63), "Au": (1.00, 0.82, 0.14), "Ag": (0.75, 0.75, 0.75), "Cu": (0.78, 0.50, 0.20),
    "Zn": (0.49, 0.50, 0.69), "Ga": (0.76, 0.56, 0.56), "Sn": (0.40, 0.50, 0.50),
    "Li": (0.80, 0.50, 1.00), "Co": (0.94, 0.56, 0.63), "Ni": (0.31, 0.82, 0.31), "Al": (0.75, 0.65, 0.65),
}
COV = {"H": .31, "C": .76, "N": .71, "O": .66, "F": .57, "P": 1.07, "S": 1.05, "Cl": 1.02, "Br": 1.20,
       "I": 1.39, "Na": 1.66, "K": 2.03, "Mg": 1.41, "Ca": 1.76, "Fe": 1.32, "Ti": 1.60, "Sr": 1.95,
       "Ba": 2.15, "Pb": 1.46, "Cs": 2.44, "Mo": 1.54, "W": 1.62, "Se": 1.20, "B": .84, "Si": 1.11,
       "Au": 1.36, "Ag": 1.45, "Cu": 1.32, "Zn": 1.22, "Ga": 1.22, "Sn": 1.39, "Li": 1.28,
       "Co": 1.26, "Ni": 1.24, "Al": 1.21}
VDW = {"H": 1.10, "C": 1.70, "N": 1.55, "O": 1.52, "F": 1.47, "P": 1.80, "S": 1.80, "Cl": 1.75, "Br": 1.85,
       "I": 1.98, "Na": 2.27, "K": 2.75, "Mg": 1.73, "Ca": 2.31, "Fe": 2.0, "Ti": 2.0, "Sr": 2.49, "Ba": 2.68,
       "Pb": 2.02, "Cs": 3.43, "Mo": 2.1, "W": 2.1, "Se": 1.90, "B": 1.92, "Si": 2.10, "Au": 1.66,
       "Ag": 1.72, "Cu": 1.40, "Zn": 1.39, "Ga": 1.87, "Sn": 2.17, "Li": 1.82, "Co": 2.0,
       "Ni": 1.63, "Al": 1.84}


def srgb_to_lin(c):
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


# ---------------------------------------------------------------- readers
def parse_sdf(text):
    """V2000 molfile / first SDF record -> (atoms, bonds). Raises ValueError on anything else."""
    L = text.splitlines()
    if len(L) < 4 or "V2000" not in L[3]:
        raise ValueError("only V2000 mol/SDF is supported")
    na, nb = int(L[3][0:3]), int(L[3][3:6])
    if len(L) < 4 + na + nb:
        raise ValueError("truncated mol/SDF")
    atoms = [(L[4 + k][31:34].strip(),
              (float(L[4 + k][0:10]), float(L[4 + k][10:20]), float(L[4 + k][20:30])))
             for k in range(na)]
    bonds = [(int(L[4 + na + k][0:3]) - 1, int(L[4 + na + k][3:6]) - 1, int(L[4 + na + k][6:9]))
             for k in range(nb)]
    return atoms, bonds


def read_sdf(path):
    with open(path, encoding="utf-8", errors="ignore") as f:
        return parse_sdf(f.read())


def from_ase(a):
    """ase.Atoms -> atoms list (ase is only needed by the caller, never imported here)"""
    return [(s, tuple(map(float, p))) for s, p in zip(a.get_chemical_symbols(), a.get_positions())]


# ---------------------------------------------------------------- neighbours
def _pairs(atoms, cutoff):
    """all (i, j, d) with i < j and d <= cutoff, via a uniform grid (about O(n))"""
    grid = {}
    for i, (_, p) in enumerate(atoms):
        grid.setdefault(tuple(floor(c / cutoff) for c in p), []).append(i)
    for i, (_, p) in enumerate(atoms):
        k = tuple(floor(c / cutoff) for c in p)
        for off in product((-1, 0, 1), repeat=3):
            for j in grid.get((k[0] + off[0], k[1] + off[1], k[2] + off[2]), ()):
                if j > i:
                    q = atoms[j][1]
                    d = sqrt((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2)
                    if d <= cutoff:
                        yield i, j, d


def guess_bonds(atoms, tol=1.15, only=None, min_dist=0.4):
    """distance bonds: d < (cov_i + cov_j) * tol. only = allowed element pairs e.g. {('Ti', 'O')}.
    Pairs closer than min_dist (duplicate atoms) are ignored. Returns sorted [(i, j, 1)]."""
    if not atoms:
        return []
    allowed = {frozenset(p) for p in only} if only else None
    cut = 2 * max(COV.get(e, 1.5) for e, _ in atoms) * tol
    out = []
    for i, j, d in _pairs(atoms, cut):
        e, f = atoms[i][0], atoms[j][0]
        if allowed is not None and frozenset((e, f)) not in allowed:
            continue
        if min_dist <= d < (COV.get(e, 1.5) + COV.get(f, 1.5)) * tol:
            out.append((i, j, 1))
    return sorted(out)


def display_radius(e, style="ball_stick", atom_scale=0.3, bond_r=0.12):
    if style == "spacefill":
        return VDW.get(e, 1.8)
    if style == "stick":
        return bond_r
    r = atom_scale * VDW.get(e, 1.8)
    return r * 0.75 if e == "H" else r


def find_overlaps(atoms, bonds=(), style="ball_stick", atom_scale=0.3, bond_r=0.12, min_stick=0.05):
    """Look for what ruins a render, before rendering.
    spheres: non-bonded pairs whose drawn spheres intersect -> [(i, j, depth)]
    hidden_bonds: bonded pairs whose spheres leave less than min_stick of bond visible -> [(i, j)]
    (spacefill spheres overlap on purpose, so only non-bonded pairs are reported there)."""
    if not atoms:
        return {"spheres": [], "hidden_bonds": []}
    R = [display_radius(e, style, atom_scale, bond_r) for e, _ in atoms]
    bonded = {(min(b[0], b[1]), max(b[0], b[1])) for b in bonds}
    spheres, hidden = [], []
    for i, j, d in _pairs(atoms, 2 * max(R)):
        if (i, j) in bonded:
            if style != "spacefill" and R[i] + R[j] > d - min_stick:
                hidden.append((i, j))
        elif R[i] + R[j] > d:
            spheres.append((i, j, round(R[i] + R[j] - d, 4)))
    return {"spheres": spheres, "hidden_bonds": hidden}


def center_of(atoms):
    n = max(len(atoms), 1)
    return tuple(sum(p[k] for _, p in atoms) / n for k in range(3))


def bbox_radius(atoms, c=None):
    c = c if c is not None else center_of(atoms)
    return max((sqrt(sum((p[k] - c[k]) ** 2 for k in range(3))) for _, p in atoms), default=0.0)
