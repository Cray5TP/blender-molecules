"""Build time vs atom count inside Blender (graphene sheet, first N atoms, ball_stick and spacefill).
  blender -b --factory-startup -P analysis/bench_build.py -- analysis/build-<version>.json
Each size is built 3 times in a fresh scene; the median is reported. Rendering is not included."""
import json
import os
import statistics
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy  # noqa: E402

import blender_molecules as bm  # noqa: E402
from blender_molecules import chem, structures  # noqa: E402

out = sys.argv[sys.argv.index("--") + 1]
extra, _ = structures.graphene(nx=45, ny=30)
SIZES = [20, 50, 100, 200, 500, 1000, 2000, 5000]
rows = []
for n in SIZES:
    atoms = extra[:n]
    runs = []
    for _ in range(3):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        t0 = time.perf_counter()
        bonds = chem.guess_bonds(atoms)
        t1 = time.perf_counter()
        bm.build(atoms, bonds, name="m")
        t2 = time.perf_counter()
        bpy.ops.wm.read_factory_settings(use_empty=True)
        t3 = time.perf_counter()
        bm.build(atoms, bonds, style="spacefill", name="m")
        t4 = time.perf_counter()
        runs.append((t1 - t0, t2 - t1, t4 - t3))
    med = [statistics.median(r[k] for r in runs) for k in range(3)]
    rows.append(dict(atoms=n, bonds=len(bonds), bond_detect_ms=round(med[0] * 1e3, 1),
                     ball_stick_build_ms=round(med[1] * 1e3, 1), spacefill_build_ms=round(med[2] * 1e3, 1)))
    print(rows[-1])
json.dump({"blender": bpy.app.version_string, "shape": "graphene sheet, first N atoms", "repeats": 3, "rows": rows},
          open(out, "w"), indent=1)
