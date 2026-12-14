# Credits and data sources

| What | Where it is used | Source | License / terms |
|---|---|---|---|
| Caffeine and benzene 3D structures (demo), 12 molecules (bond benchmark) | fetched at run time by `blender_molecules.pubchem.fetch`, cached on your disk, **not bundled** | PubChem PUG REST, https://pubchem.ncbi.nlm.nih.gov | PubChem data is public domain (NCBI/NLM). Records from some depositors can carry their own terms; the molecules used here are common compounds, check the PubChem record if you reuse others |
| Atom colors | `chem.CPK` | Jmol CPK palette, carbon darkened | public colour table |
| Covalent radii (bond detection) | `chem.COV` | Cordero et al., Dalton Trans. 2008, 2832 | published reference data |
| Van der Waals radii (display) | `chem.VDW` | Bondi, J. Phys. Chem. 1964; Alvarez, Dalton Trans. 2013 | published reference data |
| NaCl, CaTiO3 (ideal cubic), graphene, benzene, water | `blender_molecules.structures` | generated in code from textbook lattice constants and bond lengths | nothing to license |
| `ase` | optional, `chem.from_ase` accepts any `ase.Atoms` | https://wiki.fysik.dtu.dk/ase/ | LGPL-2.1-or-later. It is a dependency you install yourself, not bundled, not imported by this library |
| Blender 5.2 / 5.3 | runs the scripts, not bundled | https://www.blender.org | GPL-3.0-or-later. This project (MIT) is GPL-compatible |
| Inter, JetBrains Mono | README figures (assets/src/*.html load them from Google Fonts) | Google Fonts | SIL Open Font License 1.1 |

The code in this repository is original. It does not contain code from Molecular Nodes or any other add-on.
The images in `assets/renders/` and `assets/*.png` were made with this repository's own scripts.
