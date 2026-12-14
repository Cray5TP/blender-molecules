"""Caffeine grows atom by atom, bonds extend from each atom, then it turns once. Renders PNG frames with Eevee.
  blender -b --factory-startup -P examples/render_growth.py -- --out out/growth [--size 480]
Then: ffmpeg -framerate 24 -i out/growth/f%04d.png -vf "split[a][b];[a]palettegen[p];[b][p]paletteuse" growth.gif"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import blender_molecules as bm  # noqa: E402
from blender_molecules import chem, pubchem  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--out", default="out/growth")
ap.add_argument("--size", type=int, default=480)
ap.add_argument("--cache", default=None)
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
args.out = os.path.abspath(args.out)
os.makedirs(args.out, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
atoms, bonds = chem.read_sdf(pubchem.fetch("caffeine", args.cache))
c = chem.center_of(atoms)
atoms = [(e, tuple(p[k] - c[k] for k in range(3))) for e, p in atoms]          # center on the origin
FIRST, GROW, TURN = 1, 36, 48                                                    # frames: start, grown, turn length
objs = bm.build(atoms, [], name="caf", bond_r=0.14)
pivot = bpy.data.objects.new("pivot", None)
bpy.context.collection.objects.link(pivot)
order = sorted(range(len(atoms)), key=lambda i: Vector(atoms[i][1]).length)    # grow from the middle outwards
t_atom = {i: FIRST + 12 * n / len(atoms) for n, i in enumerate(order)}
flat = [o for e, lst in objs.items() for o in lst]
by_name = {o.name: o for o in flat}
for i, (e, p) in enumerate(atoms):
    o = by_name[f"caf_{e}{i}"]
    o.parent = pivot
    s = o.scale.x
    o.scale = (0.001,) * 3
    o.keyframe_insert("scale", frame=int(t_atom[i]))
    o.scale = (s,) * 3
    o.keyframe_insert("scale", frame=int(t_atom[i]) + 8)
for ob, k, L in bm.bond_objects(atoms, bonds, 0.14, name="bd"):
    ob.parent = pivot
    z, (rr, _, _) = L, ob.scale
    ob.scale = (rr, rr, 0.001)
    ob.keyframe_insert("scale", frame=int(t_atom[k]) + 6)
    ob.scale = (rr, rr, z)
    ob.keyframe_insert("scale", frame=GROW)
pivot.rotation_euler = (0, 0, 0)
pivot.keyframe_insert("rotation_euler", frame=GROW)
pivot.rotation_euler = (0, 0, 6.2832)
pivot.keyframe_insert("rotation_euler", frame=GROW + TURN)
for fc_obj in [pivot]:
    for fc in fc_obj.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
bm.stage(atoms, (args.size, args.size), (0.35, -0.5, 0.9), samples=16)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = FIRST, GROW + TURN - 1
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = os.path.join(args.out, "f")
t = time.perf_counter()
bpy.ops.render.render(animation=True)
print("RENDERED", sc.frame_end - sc.frame_start + 1, "frames in", round(time.perf_counter() - t, 1), "s")
