<p align="center"><img src="assets/hero.png" alt="Molecules and crystals in Blender, bonds checked. 256 of 256 bonds found, measured." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/Blender-5.2.4_LTS_%7C_5.3.0-e76624?style=flat-square" alt="Blender 5.2.4 LTS and 5.3.0">
  <img src="https://img.shields.io/badge/tests-14_pytest_%2B_8_Blender_checks-00a888?style=flat-square" alt="14 pytest tests and 8 Blender self-test checks pass">
  <img src="https://img.shields.io/badge/bonds_found-256%2F256-338ced?style=flat-square" alt="256 of 256 bonds found">
</p>

<h1 align="center">🧪 256 of 256 bonds found in 12 PubChem molecules,<br>and 5,000 atoms build in 1.5 s.</h1>

<h3 align="center">blender-molecules builds atoms, bonds and polyhedra in Blender 5.x from SDF/MOL files, ASE crystals and 2D sheets.<br>Measured on Blender 5.3.0 and 5.2.4 LTS, same PC, no estimates.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>🎯 256 / 256</h2><b>bonds found, 0 missing, 0 extra</b><br><sub>12 molecules, checked against PubChem's own bond tables</sub></td>
<td align="center" width="33%"><h2>⚡ 1.5 s</h2><b>for 5,000 atoms + 7,399 bonds</b><br><sub>Blender 5.3.0 (1.4 s on 5.2.4), median of 3, no render</sub></td>
<td align="center" width="33%"><h2>🚀 209x</h2><b>faster bond meshes than a <code>bmesh.ops</code> loop</b><br><sub>1,200 rods: 48 ms instead of 10.1 s</sub></td>
</tr></table>

<p align="center"><a href="#-install">🚀 Install</a> · <a href="#-results">📊 Results</a> · <a href="#%EF%B8%8F-how-it-works">⚙️ How it works</a> · <a href="#%EF%B8%8F-limits">⚠️ Limits</a> · <a href="README.ko.md">🇰🇷 한국어</a></p>

<p align="center"><img src="assets/results.png" alt="Five demos rendered with Eevee: caffeine, benzene, NaCl, graphene and CaTiO3, 0 overlapping spheres" width="100%"></p>

<p align="center"><img src="assets/growth.gif" alt="Caffeine grows atom by atom, bonds extend from each atom, then the molecule turns once" width="40%"></p>

## 🌱 New here?

Chemists draw molecules as balls (atoms) joined by sticks (bonds). To get that look in Blender, a free 3D program, you normally need a large add-on or hours of hand work. This repo is a small set of Python functions: give it a molecule file, a crystal or a flat sheet like graphene, and it finds the bonds, builds the 3D objects and sets up a camera and lights. It is for students, teachers and designers who want clean molecule pictures or animations. The headline "256 of 256 bonds" means we compared the bonds it found in 12 real molecules with the official bond lists from PubChem, a public chemistry database, and nothing was missing or extra.

## Before → After

<p align="center"><img src="assets/before-after.png" alt="Before and after" width="100%"></p>

Left: benzene as a bare list of element and xyz coordinates. Right: the ball-and-stick scene `blender_molecules` builds from the same atoms (12 bonds found from distances), rendered with Eevee. Made with `BLENDER=<blender> python analysis/before_after.py`.

## 🤔 Why

Getting a molecule into Blender usually means a big add-on or a hand-made ball-and-stick. This is a small set of functions you call from a script: read a structure, find the bonds, build clean geometry, put a camera and lights around it. Every demo above is rendered by [`examples/render_demos.py`](examples/render_demos.py), and the bond detection is checked against real PubChem records, not eyeballed.

| Piece | What it does | Needs Blender |
|---|---|:-:|
| `chem.read_sdf` / `parse_sdf` | V2000 mol/SDF to `atoms`, `bonds` | no |
| `chem.guess_bonds` | distance bonds (covalent radii x tolerance), optional element-pair filter, grid search | no |
| `chem.find_overlaps` | spheres that intersect, bonds hidden by their own atoms, before you render | no |
| `chem.from_ase` | any `ase.Atoms` to `atoms` | no |
| `structures` | water, benzene, rock salt, ideal perovskite, graphene, generated in code | no |
| `pubchem.fetch` | 3D SDF by name or CID, cached, 0.25 s between downloads | no |
| `build` | atoms (one shared sphere mesh) + bonds (one mesh), styles `ball_stick`, `spacefill`, `stick`; double/triple bonds as parallel rods | yes |
| `bond_objects` | one object per half-bond, so bonds can grow from their atom | yes |
| `polyhedra`, `cell_edges` | convex hull of ligands (TiO6 etc.), unit-cell wireframe | yes |
| `stage` | Eevee settings, camera framed on the molecule, three area lights, background | yes |

## 🚀 Install

<p align="center"><img src="assets/terminal.gif" alt="pytest, the Blender self-test and render_demos.py with their real output" width="88%"></p>

```sh
git clone https://github.com/Cray5TP/blender-molecules
cd blender-molecules
python -m pytest tests -q                                            # pure-Python part, offline
blender -b --factory-startup --python selftest.py                     # Blender part, needs a GPU for Eevee
blender -b --factory-startup -P examples/render_demos.py -- --out out # the five demos (PubChem for caffeine, benzene)
```

No package to install: put the folder on `sys.path` inside Blender.

```python
import sys; sys.path.insert(0, "/path/to/blender-molecules")
import blender_molecules as bm
from blender_molecules import chem, pubchem

atoms, bonds = chem.read_sdf(pubchem.fetch("caffeine"))      # downloads once, then cached
print(chem.find_overlaps(atoms, bonds))                      # {'spheres': [], 'hidden_bonds': []}
bm.build(atoms, bonds, style="ball_stick")
bm.stage(atoms, size=(960, 960))                              # camera + lights + Eevee
```

Crystals from ASE (ASE is LGPL and not bundled; Blender does not ship it). Install it next to Blender's numpy, not over it: `pip install ase --no-deps --target <folder>` and add the folder to `sys.path`. I checked that import and `from_ase` work on both Blender builds; `ase.build` needs scipy as well.

```python
from ase import Atoms
cu = Atoms("Cu4", scaled_positions=[(0, 0, 0), (0, .5, .5), (.5, 0, .5), (.5, .5, 0)], cell=[3.61] * 3, pbc=True) * (3, 3, 3)
atoms = chem.from_ase(cu); bm.build(atoms, chem.guess_bonds(atoms))
```

Ionic crystals and polyhedra: restrict the bonds to the pairs you mean (`only={("Ti", "O")}`), then `bm.polyhedra(atoms, "Ti", "O", 2.3, bm.mat_glass("poly"))`. Colors live in materials looked up by name, so `bm.mat_atom("Ti", color=(...))` before `build` recolors an element.

## 📊 Results

**How to read the numbers:** for bonds found, the target is every bond with nothing missing (a missed bond is a stick that is not drawn) and nothing extra (a false stick), so 256 / 256 with 0 and 0 is the best possible result. The tolerance chart shows the safe zone: 1.05 to 1.30 gave no false bonds, and the default 1.15 sits inside it, while 1.70 invents a third of all bonds. For times, lower is better: 1.5 s for 5,000 atoms is quick enough to feel instant, and 209x means the same job took about 48 ms instead of 10 seconds. These numbers are only for small organic molecules (see Limits), so do not assume the same score on metals or crystals.

<table>
<tr>
<td width="50%"><img src="assets/fig2-bonds.png" alt="256 of 256 bonds found in 12 molecules"><br><sub><b>Fig. 1</b> 256 of 256 bonds found, 0 missing, 0 extra, in 12 PubChem molecules from water to cholesterol (74 atoms).</sub></td>
<td width="50%"><img src="assets/fig4-tolerance.png" alt="Precision of bond detection by tolerance"><br><sub><b>Fig. 2</b> No false bonds from tolerance 1.05 to 1.30; 3 false bonds at 1.50 and 137 (a third of all) at 1.70. Default 1.15.</sub></td>
</tr>
<tr>
<td width="50%"><img src="assets/fig1-build.png" alt="Build time versus atom count"><br><sub><b>Fig. 3</b> 5,000 atoms and 7,399 bonds build in 1,469 ms (5.3.0) and 1,362 ms (5.2.4); space-filling, with no bonds, takes 341 ms.</sub></td>
<td width="50%"><img src="assets/fig3-render.png" alt="Eevee render time per demo"><br><sub><b>Fig. 4</b> A 960 px Eevee still: 0.18 to 0.49 s in 9 of 10 runs, one run at 1.08 s.</sub></td>
</tr>
</table>

**How it was measured** (Windows 11, Ryzen 9 7950X3D, RTX 4070 SUPER, Python 3.12.8 for the pure part, Blender's own Python 3.13 inside Blender, 2026-12-14):

| Number | Command | Raw result |
|---|---|---|
| bonds vs PubChem, tolerance sweep | `python analysis/bench_bonds.py analysis/bonds.json` | [`analysis/bonds.json`](analysis/bonds.json) |
| build time vs atoms (20 to 5,000) | `blender -b --factory-startup -P analysis/bench_build.py -- analysis/build-5.3.0.json` | [`build-5.3.0.json`](analysis/build-5.3.0.json), [`build-5.2.4.json`](analysis/build-5.2.4.json) |
| 209x rod meshing | `blender -b --factory-startup -P analysis/bench_cyl.py -- analysis/cyl-5.3.0.json` | [`cyl-5.3.0.json`](analysis/cyl-5.3.0.json), [`cyl-5.2.4.json`](analysis/cyl-5.2.4.json) |
| render time, overlaps per demo | `blender -b --factory-startup -P examples/render_demos.py -- --out out` | [`render-5.3.0.json`](analysis/render-5.3.0.json), [`render-5.2.4.json`](analysis/render-5.2.4.json) |
| self-test | `blender -b --factory-startup --python selftest.py` | [`selftest-5.3.0.log`](analysis/selftest-5.3.0.log), [`selftest-5.2.4.log`](analysis/selftest-5.2.4.log) |

The 209x is the 5.3.0 figure at 1,200 rods (10,064.7 ms vs 48.1 ms); on 5.2.4 it is 12,363 ms vs 40.9 ms. The two methods produce the same 28,800 faces.

## ⚙️ How it works

- **Bonds** are found with a uniform grid (cell size = the largest possible bond cutoff), so a 5,000-atom sheet takes about 100 ms in pure Python. A pair is bonded when `distance < (cov_i + cov_j) * 1.15`. Pairs closer than 0.4 A (duplicate atoms) are ignored.
- **Geometry**: all atoms share one UV-sphere mesh and carry their material on the object; all bonds go into one mesh with one material slot per element, so each half-bond takes its atom's color. Rods are built face by face, because `bmesh.ops.create_cone` in a loop gets slower with every rod already in the mesh (the 209x row in the table above).
- **Look**: Principled BSDF with a clearcoat ("cover art plastic"); polyhedra use alpha blending so they work in Eevee and Cycles.
- **Overlap check**: `find_overlaps` compares the drawn sphere radii of every close pair. In the five demos it reports 0 intersecting spheres and 0 bonds hidden by their atoms; I also looked at every render by eye.
- **Tests**: 14 pytest tests for the pure part (SDF round trip, bond counts, grid search against brute force on 300 random atoms, overlaps, PubChem cache with a mocked download) and 8 Blender self-test checks (geometry counts, radii by style, bond orders, `bond_objects` direction, octahedra, material reuse, three real Eevee renders).

## ⚠️ Limits

- **Distance bonds only.** All guessed bonds have order 1; there is no aromaticity or valence perception. Orders come from the SDF when you have one (PubChem records have them: the benzene and caffeine demos show double bonds).
- **The 256/256 is for 12 small organic molecules** (C, H, N, O) from PubChem. It does not say much about metals, hypervalent compounds, hydrogen bonds, ions or disordered structures. For crystals use `only=` and check `find_overlaps`.
- **Finite clusters.** Periodic images are not wrapped: bonds across a cell boundary appear only if both atoms are in the list.
- **V2000 mol/SDF only** (first record). V3000 raises `ValueError`.
- **One object per atom.** 5,000 atoms is 5,000 objects; I measured build time, not viewport frame rate.
- **`find_overlaps` is geometric, not visual.** In the caffeine still a hydrogen sits in front of a carbon from this camera angle; the spheres do not intersect.
- **The CaTiO3 demo is an ideal cubic cell** (a = 3.9 A). The real mineral is tilted and orthorhombic.
- **Render times are single runs** on one machine with a warm-up render first; expect a few tenths of a second of spread. Eevee only; Cycles, Blender older than 5.2, Linux and macOS were not tested.
- **The self-test render check only asks that the picture is not blank.** Visual quality was judged by looking at the five demos.
- **Colors and radii** cover 35 elements; others fall back to purple and 1.5 A covalent / 1.8 A van der Waals.
- **Independent code.** It contains no Molecular Nodes code and no code from other add-ons. See [CREDITS.md](CREDITS.md) for data sources (PubChem is public domain; nothing from PubChem is bundled).

## 📖 Words used here

- **Blender:** a free 3D program for modelling and rendering.
- **Atom / bond / molecule:** an atom is one particle such as carbon; a bond is the link between two atoms; a molecule is a group of bonded atoms, for example caffeine.
- **Ball-and-stick / space-filling / stick:** three drawing styles. Ball-and-stick shows small balls and thin rods; space-filling shows big touching balls; stick shows only the rods.
- **Double / triple bond:** a stronger link between two atoms, drawn here as two or three parallel rods.
- **Covalent radius / van der Waals radius:** two ways to measure an atom's size. The first is used to decide whether two atoms are close enough to be bonded; the second is the size of the atom's "cloud" for space-filling pictures.
- **Tolerance:** how much farther apart than the textbook distance two atoms may be and still count as bonded. 1.15 means 15% extra.
- **Å (angstrom, written A):** a tiny length: one ten-billionth of a metre. Typical bonds are 1 to 2 Å long.
- **PubChem / CID:** a free public database of molecules, where each has a number called a CID.
- **SDF / MOL / V2000:** a plain text file format for a molecule's atoms and bonds. V2000 is the older of its two versions.
- **ASE / crystal / unit cell / perovskite / rock salt / graphene:** ASE is a Python toolkit for atoms. A crystal repeats a small block (the unit cell) in all directions. Rock salt (NaCl) and perovskite (CaTiO3) are two crystal patterns; graphene is a one-atom-thick sheet of carbon.
- **Polyhedron / convex hull / ligand / octahedron:** a solid shape drawn around a central atom and its neighbours (the ligands); an octahedron has eight faces, like TiO6.
- **Mesh / geometry:** the 3D surface made of connected points and faces that Blender draws.
- **Eevee / Cycles / render / still:** Blender's fast and realistic renderers, rendering means making a picture from the 3D scene, and a still is one picture.
- **UV sphere / BSDF / clearcoat / alpha blending:** a ball made of rings, a material type that behaves like real surfaces, a glossy top layer like on plastic, and see-through blending.
- **`bmesh.ops`:** Blender's built-in tools for editing meshes with code. Calling them in a loop was slow here.
- **`sys.path`:** the list of folders Python looks in when you `import` something.
- **Precision / false bond:** precision is how many of the bonds the tool reports are real; a false bond is one that is not.
- **Median:** the middle value of several runs.
- **pytest / self-test:** pytest runs automatic checks in plain Python; the self-test runs checks inside Blender.
- **Pure Python / grid search / brute force:** code with no extra libraries; a trick that only compares nearby atoms; and checking every possible pair, the slow but simple way.
- **Aromaticity / valence:** chemistry rules (ring-shaped stable bonding and how many bonds an atom can have) that the tool does not use.
- **ms / s:** milliseconds (a thousandth of a second) and seconds.
- **MIT / GPL / LGPL / public domain:** licences. MIT is very free to reuse; GPL and LGPL are about sharing code changes; public domain means no owner restrictions.

## ⭐ If this helped

A star helps others find it. Issues with a molecule that comes out wrong are the most useful kind: attach the SDF.

## 📄 License

MIT, see [LICENSE](LICENSE). Blender is GPL-3.0-or-later and not bundled; `ase` is LGPL and optional.
