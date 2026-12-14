"""Why bonds are built face by face: n cylinders into one bmesh, bmesh.ops.create_cone + transform vs blender_molecules.scene._cyl.
  blender -b --factory-startup -P analysis/bench_cyl.py -- analysis/cyl-<version>.json"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

from blender_molecules import scene  # noqa: E402


def with_ops(bm, a, b, r, seg=24):
    d = b - a
    ret = bmesh.ops.create_cone(bm, cap_ends=False, segments=seg, radius1=r, radius2=r, depth=d.length)
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    bmesh.ops.transform(bm, matrix=Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4(), verts=ret["verts"])
    return list({f for v in ret["verts"] for f in v.link_faces})


rows = []
for n in (100, 300, 600, 1200):
    t = {}
    for name, fn in (("bmesh_ops", with_ops), ("direct_faces", scene._cyl)):
        bm = bmesh.new()
        t0 = time.perf_counter()
        for i in range(n):
            fn(bm, Vector((i * 0.01, 0, 0)), Vector((i * 0.01 + 1.0, 0.3, 0.2)), 0.1)
        t[name] = round((time.perf_counter() - t0) * 1e3, 1)
        t[name + "_polys"] = len(bm.faces)
        bm.free()
    rows.append(dict(cylinders=n, **t))
    print(rows[-1])
json.dump({"blender": bpy.app.version_string, "rows": rows}, open(sys.argv[sys.argv.index("--") + 1], "w"), indent=1)
