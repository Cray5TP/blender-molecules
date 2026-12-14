"""Small structures generated in code (no data files): water, benzene, rock salt, perovskite, graphene.
Molecules return `atoms`; crystals return `(atoms, cell)` with cell = three vectors of the whole block."""
from math import cos, pi, radians, sin, sqrt


def water():
    d, a = 0.9572, radians(104.52) / 2
    return [("O", (0.0, 0.0, 0.0)), ("H", (d * sin(a), d * cos(a), 0.0)), ("H", (-d * sin(a), d * cos(a), 0.0))]


def benzene():
    """C6H6 in the xy plane: C-C 1.397 A, C-H 1.084 A"""
    rc, rh = 1.397, 1.397 + 1.084
    ring = [(cos(k * pi / 3), sin(k * pi / 3)) for k in range(6)]
    return ([("C", (rc * x, rc * y, 0.0)) for x, y in ring] + [("H", (rh * x, rh * y, 0.0)) for x, y in ring])


def _cluster(basis, a, n):
    """cubic cell basis (fractional coords) repeated n[0] x n[1] x n[2], closed on the far faces
    so the outer polyhedra are complete. Duplicates on shared faces are removed."""
    seen, atoms = set(), []
    for i in range(n[0] + 1):
        for j in range(n[1] + 1):
            for k in range(n[2] + 1):
                for e, f in basis:
                    p = (i + f[0], j + f[1], k + f[2])
                    if p[0] > n[0] or p[1] > n[1] or p[2] > n[2] or p in seen:
                        continue
                    seen.add(p)
                    atoms.append((e, (p[0] * a, p[1] * a, p[2] * a)))
    return atoms, ((n[0] * a, 0, 0), (0, n[1] * a, 0), (0, 0, n[2] * a))


def rocksalt(a=5.64, n=(2, 2, 2), cation="Na", anion="Cl"):
    """NaCl-type block of n cells, closed on the far faces (ions alternate on a half-cell grid).
    a = cubic lattice constant in angstrom (NaCl 5.64)"""
    atoms = [(cation if (i + j + k) % 2 == 0 else anion, (i * a / 2, j * a / 2, k * a / 2))
             for i in range(2 * n[0] + 1) for j in range(2 * n[1] + 1) for k in range(2 * n[2] + 1)]
    return atoms, ((n[0] * a, 0, 0), (0, n[1] * a, 0), (0, 0, n[2] * a))


def perovskite(a=3.9, n=(2, 2, 2), A="Ca", B="Ti", X="O"):
    """ideal cubic ABX3 block (CaTiO3 default; the real mineral is slightly tilted/orthorhombic)"""
    basis = [(A, (0, 0, 0)), (B, (.5, .5, .5)), (X, (.5, .5, 0)), (X, (.5, 0, .5)), (X, (0, .5, .5))]
    return _cluster(basis, a, n)


def graphene(nx=6, ny=4, acc=1.42):
    """flat honeycomb sheet from a rectangular 4-atom cell (sqrt(3)*acc by 3*acc), z = 0.
    Atoms are ordered row by row, so atoms[:N] is a clean partial sheet."""
    h = sqrt(3) / 2 * acc
    cell = [(0, 0), (h, .5 * acc), (h, 1.5 * acc), (0, 2 * acc)]
    atoms = [("C", (ix * 2 * h + x, iy * 3 * acc + y, 0.0)) for iy in range(ny) for ix in range(nx) for x, y in cell]
    return atoms, ((nx * 2 * h, 0, 0), (0, ny * 3 * acc, 0), (0, 0, 0))
