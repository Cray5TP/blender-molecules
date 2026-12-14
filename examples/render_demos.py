"""Build and render the demo molecules with Eevee, timing each step.
  blender -b --factory-startup -P examples/render_demos.py -- --out out [--only caffeine,nacl] [--offline] [--size 960]
Writes <out>/<name>.png and <out>/demos.json."""
import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import bpy  # noqa: E402

import blender_molecules as bm  # noqa: E402
from blender_molecules import chem, pubchem, structures  # noqa: E402


def sdf(name, args):
    return chem.read_sdf(pubchem.fetch(name, args.cache))


def demo_caffeine(args):
    atoms, bonds = sdf("caffeine", args)
    return dict(atoms=atoms, bonds=bonds, style="ball_stick", bond_r=0.14, direction=(0.35, -0.35, 1.0))


def demo_benzene(args):
    if args.offline:
        atoms = structures.benzene()
        bonds = chem.guess_bonds(atoms)
    else:
        atoms, bonds = sdf("benzene", args)
    return dict(atoms=atoms, bonds=bonds, style="ball_stick", bond_r=0.14, direction=(0.3, -0.45, 1.0))


def demo_nacl(args):
    atoms, cell = structures.rocksalt(n=(2, 2, 2))
    bonds = chem.guess_bonds(atoms, only={("Na", "Cl")})
    return dict(atoms=atoms, bonds=bonds, style="ball_stick", cell=cell, bond_r=0.14, atom_scale=0.32,
                direction=(0.8, -1.0, 0.65))


def demo_graphene(args):
    atoms, _ = structures.graphene(nx=7, ny=5)
    bonds = chem.guess_bonds(atoms)
    deg = [0] * len(atoms)
    for i, j, _ in bonds:
        deg[i] += 1
        deg[j] += 1
    keep = [i for i in range(len(atoms)) if deg[i] >= 2]          # drop the single-bond stubs at the corners
    new = {old: n for n, old in enumerate(keep)}
    atoms = [atoms[i] for i in keep]
    bonds = [(new[i], new[j], o) for i, j, o in bonds if i in new and j in new]
    return dict(atoms=atoms, bonds=bonds, style="ball_stick", atom_scale=0.2, bond_r=0.1,
                direction=(0.12, -0.35, 1.0))


def demo_catio3(args):
    atoms, cell = structures.perovskite(n=(2, 2, 2))
    bonds = chem.guess_bonds(atoms, only={("Ti", "O")})
    return dict(atoms=atoms, bonds=bonds, style="ball_stick", cell=cell, atom_scale=0.22, bond_r=0.09,
                poly=("Ti", "O", 2.3), direction=(0.8, -1.0, 0.65))


DEMOS = {"caffeine": demo_caffeine, "benzene": demo_benzene, "nacl": demo_nacl,
         "graphene": demo_graphene, "catio3": demo_catio3}


def render_one(name, args):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    t0 = time.perf_counter()
    d = DEMOS[name](args)
    atoms, bonds = d["atoms"], d["bonds"]
    style, sc = d["style"], dict(atom_scale=d.get("atom_scale", 0.3), bond_r=d.get("bond_r", 0.12))
    ov = chem.find_overlaps(atoms, bonds, style, **sc)
    t1 = time.perf_counter()
    if d.get("poly"):
        bm.mat_atom("Ti", color=(0.35, 0.4, 0.85))        # materials are looked up by name, so this recolors Ti
    bm.build(atoms, bonds, style=style, name=name, **sc)
    if d.get("poly"):
        bm.polyhedra(atoms, *d["poly"], bm.mat_glass("poly", (0.55, 0.8, 1.0), 0.3), name="poly")
    if d.get("cell"):
        bm.cell_edges(d["cell"], r=0.05, mat=bm.mat_flat("cell_line", (0.35, 0.37, 0.42)))
    bm.stage(atoms, (args.size, args.size), d["direction"], samples=args.samples)
    t2 = time.perf_counter()
    out = os.path.join(args.out, name + ".png")
    bpy.context.scene.render.filepath = out
    bpy.ops.render.render(write_still=True)
    t3 = time.perf_counter()
    return dict(name=name, atoms=len(atoms), bonds=len(bonds), style=style,
                sphere_overlaps=len(ov["spheres"]), hidden_bonds=len(ov["hidden_bonds"]),
                prepare_s=round(t1 - t0, 3), build_s=round(t2 - t1, 3), render_s=round(t3 - t2, 3), png=os.path.basename(out))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out")
    ap.add_argument("--only", default="")
    ap.add_argument("--offline", action="store_true", help="no PubChem; benzene from code, caffeine skipped")
    ap.add_argument("--size", type=int, default=960)
    ap.add_argument("--samples", type=int, default=32)
    ap.add_argument("--cache", default=None, help="PubChem cache folder")
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    args.out = os.path.abspath(args.out)
    os.makedirs(args.out, exist_ok=True)
    names = [n for n in (args.only.split(",") if args.only else DEMOS) if not (args.offline and n == "caffeine")]
    # warm-up so the first timed render does not include Eevee shader compilation
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bm.build(structures.water(), [(0, 1, 1), (0, 2, 1)], name="warm")
    bm.stage(structures.water(), (64, 64), samples=1)
    bpy.context.scene.render.filepath = os.path.join(args.out, "_warm.png")
    bpy.ops.render.render(write_still=True)
    os.remove(os.path.join(args.out, "_warm.png"))
    res = [render_one(n, args) for n in names]
    for r in res:
        print(f"{r['name']:<9} {r['atoms']:>4} atoms {r['bonds']:>4} bonds  overlaps {r['sphere_overlaps']}  "
              f"build {r['build_s']:.2f} s  render {r['render_s']:.2f} s -> {r['png']}")
    with open(os.path.join(args.out, "demos.json"), "w") as f:
        json.dump({"blender": bpy.app.version_string, "size": args.size, "samples": args.samples, "demos": res}, f, indent=1)


main()
