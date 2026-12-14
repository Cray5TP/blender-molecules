"""Headless self test (Eevee needs a GPU/OpenGL context, nothing else):
  blender -b --factory-startup --python selftest.py
Checks geometry, materials, bond orientation, polyhedra and a real 64 px Eevee render of each style."""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import blender_molecules as bm  # noqa: E402
from blender_molecules import chem, structures  # noqa: E402

PASSED = []


def ok(name):
    PASSED.append(name)
    print("PASS", name)


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)


d = tempfile.mkdtemp(prefix="bmol_self_")
SEG = 24                      # cylinder segments per rod

# 1. bond detection (pure Python, same code the pytest suite covers)
benz = structures.benzene()
bonds = chem.guess_bonds(benz)
assert len(bonds) == 12
ok("bond count benzene = 12")

# 2. ball and stick: object counts, one shared sphere mesh, shared materials
fresh()
objs = bm.build(benz, bonds, name="b")
assert len(objs["C"]) == 6 and len(objs["H"]) == 6 and "bonds" in objs
assert len({o.data for e in "CH" for o in objs[e]}) == 1, "one shared sphere mesh"
assert objs["C"][0].material_slots[0].material is objs["C"][5].material_slots[0].material
bo = objs["bonds"]
assert len(bo.data.polygons) == 12 * 2 * SEG, len(bo.data.polygons)        # 12 bonds x 2 halves x 24 quads
assert {m.name for m in bo.data.materials} == {"atom_C", "atom_H"}
ok("ball_stick geometry + materials")

# 3. radii by style
r = objs["C"][0].scale.x
assert abs(r - 0.3 * chem.VDW["C"]) < 1e-6 and abs(objs["H"][0].scale.x - 0.75 * 0.3 * chem.VDW["H"]) < 1e-6
fresh()
sf = bm.build(benz, bonds, style="spacefill", name="s")
assert "bonds" not in sf and abs(sf["C"][0].scale.x - chem.VDW["C"]) < 1e-6
fresh()
st = bm.build(benz, bonds, style="stick", name="t")
assert abs(st["C"][0].scale.x - 0.12) < 1e-6 and "bonds" in st
ok("style radii (ball_stick / spacefill / stick)")

# 4. double and triple bonds draw parallel thinner rods
fresh()
co = [("C", (0, 0, 0)), ("O", (1.2, 0, 0))]
for order, rods in ((1, 1), (2, 2), (3, 3)):
    o = bm.build(co, [(0, 1, order)], name=f"o{order}")["bonds"]
    assert len(o.data.polygons) == rods * 2 * SEG, (order, len(o.data.polygons))
ok("bond orders 1/2/3 -> 1/2/3 rods")

# 5. bond_objects: one object per half bond, +Z points along the bond, scale.z is the length
fresh()
pair = [("C", (0, 0, 0)), ("N", (1.0, 1.0, 0.5))]
bos = bm.bond_objects(pair, [(0, 1, 1)], 0.1, name="g")
assert len(bos) == 2
bpy.context.view_layer.update()
a, b = Vector(pair[0][1]), Vector(pair[1][1])
for ob, k, L in bos:
    axis = (ob.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    want = ((b - a) if k == 0 else (a - b)).normalized()
    assert (axis - want).length < 1e-4 and abs(L - (b - a).length / 2) < 1e-6 and abs(ob.scale.z - L) < 1e-6
    assert (ob.location - (a if k == 0 else b)).length < 1e-6
assert len(bm.bond_objects(benz, bonds, 0.1)) == 24
ok("bond_objects orientation + length")

# 6. polyhedra: TiO6 octahedra are 8 triangles each; unit cell is 12 rods
fresh()
pv, cell = structures.perovskite(n=(2, 2, 2))
p = bm.polyhedra(pv, "Ti", "O", 2.3, bm.mat_glass("g"))
assert len(p.data.polygons) == 8 * 8 and len(p.data.vertices) == 8 * 6
ce = bm.cell_edges(cell)
assert len(ce.data.polygons) == 12 * 12          # 12 edges, 12-sided rods
ok("polyhedra (8 octahedra) + cell edges")

# 7. materials: reused by name, still valid after the scene is reset
m1 = bm.mat_atom("C")
assert bm.mat_atom("C") is m1
fresh()
m2 = bm.mat_atom("C")
assert m2.node_tree and bm.mat_atom("C") is m2
ok("materials reused, no stale cache after reset")

# 8. real Eevee renders at 64 px: every style produces a non-blank picture
for name, style, atoms, bnds in (("ball_stick", "ball_stick", benz, bonds), ("spacefill", "spacefill", benz, bonds),
                                 ("stick", "stick", benz, bonds)):
    fresh()
    bm.build(atoms, bnds, style=style, name=name)
    bm.stage(atoms, (64, 64), samples=4)
    path = os.path.join(d, name + ".png")
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(path)
    px = list(img.pixels)
    corner = px[:3]
    lit = sum(1 for k in range(0, len(px), 4) if max(abs(px[k + c] - corner[c]) for c in range(3)) > 0.05)
    assert lit > 60, (name, lit)                       # molecule pixels differ from the background
    bpy.data.images.remove(img)
ok("Eevee render x3 (ball_stick, spacefill, stick)")

print("SELFTEST_OK", len(PASSED), "checks", bpy.app.version_string)
