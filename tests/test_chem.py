"""Offline tests for the pure-Python part (no Blender, no network). Run: python -m pytest tests"""
import itertools
import os
import random
import sys
from math import dist

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from blender_molecules import chem, pubchem, structures  # noqa: E402


def to_sdf(atoms, bonds):
    """minimal V2000 writer used to round-trip the reader"""
    out = ["mol", "  test", "", f"{len(atoms):3d}{len(bonds):3d}  0  0  0  0  0  0  0  0999 V2000"]
    out += [f"{p[0]:10.4f}{p[1]:10.4f}{p[2]:10.4f} {e:<3s} 0  0  0  0  0  0  0  0  0  0  0  0" for e, p in atoms]
    out += [f"{i + 1:3d}{j + 1:3d}{o:3d}  0" for i, j, o in bonds]
    return "\n".join(out + ["M  END", "$$$$"])


def test_sdf_round_trip():
    atoms = structures.water()
    got_atoms, got_bonds = chem.parse_sdf(to_sdf(atoms, [(0, 1, 1), (0, 2, 2)]))
    assert [e for e, _ in got_atoms] == ["O", "H", "H"]
    assert all(dist(a[1], b[1]) < 1e-3 for a, b in zip(atoms, got_atoms))
    assert got_bonds == [(0, 1, 1), (0, 2, 2)]


def test_sdf_rejects_other_formats():
    with pytest.raises(ValueError):
        chem.parse_sdf("x\ny\n\n  1  0  0  0  0  0  0  0  0  0999 V3000\n")
    with pytest.raises(ValueError):
        chem.parse_sdf(to_sdf(structures.water(), [])[:60])


@pytest.mark.parametrize("name,atoms,bonds", [
    ("water", structures.water(), 2),
    ("benzene", structures.benzene(), 12),            # 6 C-C + 6 C-H
])
def test_known_bond_counts_molecules(name, atoms, bonds):
    assert len(chem.guess_bonds(atoms)) == bonds


def test_known_bond_counts_crystals():
    na, _ = structures.rocksalt(n=(2, 2, 2))
    assert len(na) == 125 and len(chem.guess_bonds(na, only={("Na", "Cl")})) == 300      # 3 axes x 5 x 5 lines x 4 links
    assert len(chem.guess_bonds(na, only={("Na", "Na")})) == 0
    pv, _ = structures.perovskite(n=(2, 2, 2))
    assert len(pv) == 71 and len(chem.guess_bonds(pv, only={("Ti", "O")})) == 48          # 8 TiO6 octahedra
    g, _ = structures.graphene(nx=1, ny=1)
    assert len(g) == 4 and len(chem.guess_bonds(g)) == 3


def test_graphene_bond_length_and_degree():
    g, _ = structures.graphene(nx=5, ny=4)
    b = chem.guess_bonds(g)
    assert all(abs(dist(g[i][1], g[j][1]) - 1.42) < 1e-6 for i, j, _ in b)
    deg = [0] * len(g)
    for i, j, _ in b:
        deg[i] += 1
        deg[j] += 1
    assert max(deg) == 3 and min(deg) >= 1


def test_grid_matches_brute_force():
    rnd = random.Random(7)
    atoms = [(rnd.choice("CNOH"), tuple(rnd.uniform(0, 12) for _ in range(3))) for _ in range(300)]
    brute = sorted((i, j, 1) for i, j in itertools.combinations(range(len(atoms)), 2)
                   if 0.4 <= dist(atoms[i][1], atoms[j][1]) < (chem.COV[atoms[i][0]] + chem.COV[atoms[j][0]]) * 1.15)
    assert brute and chem.guess_bonds(atoms) == brute


def test_guess_bonds_edge_cases():
    assert chem.guess_bonds([]) == []
    twins = [("C", (0, 0, 0)), ("C", (0, 0, 0.1))]
    assert chem.guess_bonds(twins) == []                        # duplicate atoms are not a bond
    assert chem.guess_bonds([("C", (0, 0, 0)), ("C", (-1.4, 0, 0))]) == [(0, 1, 1)]     # negative coordinates


def test_find_overlaps():
    near = [("C", (0, 0, 0)), ("C", (0.5, 0, 0))]
    assert chem.find_overlaps(near, [])["spheres"][0][:2] == (0, 1)
    ok = [("C", (0, 0, 0)), ("C", (1.4, 0, 0))]
    assert chem.find_overlaps(ok, [(0, 1, 1)]) == {"spheres": [], "hidden_bonds": []}
    assert chem.find_overlaps(ok, [(0, 1, 1)], atom_scale=0.5)["hidden_bonds"] == [(0, 1)]   # spheres swallow the rod
    assert chem.find_overlaps(ok, [(0, 1, 1)], style="spacefill")["hidden_bonds"] == []      # touching is expected there
    assert chem.find_overlaps([])["spheres"] == []


def test_demo_structures_have_no_overlaps_in_their_demo_styles():
    for atoms, bonds, kw in [
        (structures.benzene(), None, dict(bond_r=0.14)),
        (structures.rocksalt()[0], {("Na", "Cl")}, dict(atom_scale=0.32, bond_r=0.14)),
        (structures.perovskite()[0], {("Ti", "O")}, dict(atom_scale=0.22, bond_r=0.09)),
        (structures.graphene()[0], None, dict(atom_scale=0.2, bond_r=0.1)),
    ]:
        b = chem.guess_bonds(atoms, only=bonds)
        assert chem.find_overlaps(atoms, b, **kw) == {"spheres": [], "hidden_bonds": []}


def test_structure_sizes():
    assert len(structures.rocksalt(n=(1, 1, 1))[0]) == 27
    assert len(structures.perovskite(n=(1, 1, 1))[0]) == 8 + 1 + 6
    assert sorted(e for e, _ in structures.benzene()) == ["C"] * 6 + ["H"] * 6
    assert dist(structures.water()[0][1], structures.water()[1][1]) == pytest.approx(0.9572)


def test_center_radius_colors():
    a = [("C", (0, 0, 0)), ("C", (2, 0, 0))]
    assert chem.center_of(a) == (1.0, 0.0, 0.0) and chem.bbox_radius(a) == 1.0
    assert chem.srgb_to_lin((0, 1, 0.5))[:2] == (0.0, 1.0)
    assert {"C", "N", "O", "Na", "Cl", "Ca", "Ti"} <= set(chem.CPK) & set(chem.COV) & set(chem.VDW)


def test_from_ase():
    ase = pytest.importorskip("ase")
    got = chem.from_ase(ase.Atoms("NaCl", positions=[(0, 0, 0), (2.8, 0, 0)]))
    assert got == [("Na", (0.0, 0.0, 0.0)), ("Cl", (2.8, 0.0, 0.0))]


def test_pubchem_cache_and_validation(tmp_path, monkeypatch):
    calls = []
    good = to_sdf(structures.water(), [(0, 1, 1), (0, 2, 1)]).encode()

    class R:
        def __init__(self, data): self.data = data
        def read(self): return self.data

    def fake(req, timeout=0):
        calls.append(req.full_url)
        return R(good if "/name/Water/" in req.full_url or "/cid/962/" in req.full_url else b"Status: 404")
    monkeypatch.setattr(pubchem.urllib.request, "urlopen", fake)
    monkeypatch.setattr(pubchem.time, "sleep", lambda s: None)
    p = pubchem.fetch("Water", str(tmp_path))
    assert pubchem.fetch("water", str(tmp_path)) == p and len(calls) == 1            # second call hits the cache
    assert "/name/Water/" in calls[0] and "record_type=3d" in calls[0]
    assert chem.read_sdf(p)[1] == [(0, 1, 1), (0, 2, 1)]
    monkeypatch.setattr(pubchem.urllib.request, "urlopen", lambda req, timeout=0: R(b"Status: 404"))
    with pytest.raises(ValueError):
        pubchem.fetch("nonsense", str(tmp_path))
    assert not (tmp_path / "nonsense.sdf").exists()
    monkeypatch.setattr(pubchem.urllib.request, "urlopen", fake)
    pubchem.fetch(962, str(tmp_path))
    assert "/cid/962/" in calls[-1]
