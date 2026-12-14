"""Atoms, bonds and polyhedra in Blender from SDF/MOL files, ASE crystals and 2D sheets.
chem / structures / pubchem are pure Python; scene needs Blender (bpy)."""
from . import chem, pubchem, structures
from .chem import find_overlaps, from_ase, guess_bonds, parse_sdf, read_sdf

try:
    import bpy  # noqa: F401
except ImportError:
    pass
else:
    from . import scene
    from .scene import (bond_objects, build, cell_edges, mat_atom, mat_flat, mat_glass, polyhedra, stage)

__version__ = "0.1.0"
