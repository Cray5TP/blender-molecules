"""Bond-detection correctness: distance bonds vs the bond table of PubChem's own 3D records.
  python analysis/bench_bonds.py analysis/bonds.json [cache_dir]
12 requests to PubChem (public domain data), >= 0.25 s apart. Orders are ignored: a bond counts if the pair is bonded."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from blender_molecules import chem, pubchem  # noqa: E402

NAMES = ["water", "methane", "ammonia", "ethanol", "benzene", "caffeine", "paracetamol", "aspirin",
         "ibuprofen", "glucose", "cholesterol", "nicotine"]
KNOWN = {"water": 2, "methane": 4, "ammonia": 3, "ethanol": 8, "benzene": 12, "caffeine": 25}   # counted by hand from the formula
out = sys.argv[1]
cache = sys.argv[2] if len(sys.argv) > 2 else os.path.join("out", "pubchem")
mols = {n: chem.read_sdf(pubchem.fetch(n, cache)) for n in NAMES}
res = {"tolerances": {}, "molecules": []}
for tol in (1.05, 1.10, 1.15, 1.20, 1.30, 1.50, 1.70):
    tp = fp = fn = 0
    for n, (atoms, bonds) in mols.items():
        truth = {(min(i, j), max(i, j)) for i, j, _ in bonds}
        got = {(i, j) for i, j, _ in chem.guess_bonds(atoms, tol=tol)}
        tp += len(truth & got)
        fp += len(got - truth)
        fn += len(truth - got)
        if tol == 1.15:
            res["molecules"].append(dict(name=n, atoms=len(atoms), sdf_bonds=len(truth), found=len(got),
                                         missing=len(truth - got), extra=len(got - truth), known_count=KNOWN.get(n),
                                         sdf_matches_known=(len(truth) == KNOWN[n]) if n in KNOWN else None))
    res["tolerances"][str(tol)] = dict(true_positive=tp, false_positive=fp, false_negative=fn,
                                       precision=round(tp / max(tp + fp, 1), 4), recall=round(tp / max(tp + fn, 1), 4))
json.dump(res, open(out, "w"), indent=1)
for m in res["molecules"]:
    print(m)
for t, v in res["tolerances"].items():
    print(t, v)
