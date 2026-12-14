"""Blender side: materials, atoms, bonds, polyhedra, unit-cell lines, and a tiny render stage.
Atoms are [(element, (x, y, z))] and bonds [(i, j, order)], as produced by blender_molecules.chem."""
from math import cos, pi, sin

import bmesh
import bpy
from mathutils import Matrix, Vector

from .chem import CPK, bbox_radius, center_of, display_radius, srgb_to_lin


# ---------------------------------------------------------------- materials
def _material(name):
    """existing material by name, else a new Principled one (found by node type, not by name)"""
    m = bpy.data.materials.get(name)
    if m:
        return m, next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), False
    m = bpy.data.materials.new(name)
    if not m.node_tree:                 # Blender < 5 needs this; 5.x always has a node tree
        m.use_nodes = True
    return m, next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), True


def mat_atom(elem, color=None, rough=0.32, coat=0.6, name=None):
    """glossy 'cover art' plastic: low roughness plus a clearcoat"""
    m, b, new = _material(name or f"atom_{elem}")
    if new:
        b.inputs["Base Color"].default_value = (*srgb_to_lin(color or CPK.get(elem, (0.8, 0.4, 0.8))), 1)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.08
    return m


def mat_glass(name, color=(0.6, 0.85, 1.0), alpha=0.35, rough=0.1):
    """see-through polyhedra: alpha blend (works in Eevee and Cycles)"""
    m, b, new = _material(name)
    if new:
        b.inputs["Base Color"].default_value = (*srgb_to_lin(color), 1)
        b.inputs["Alpha"].default_value = alpha
        b.inputs["Roughness"].default_value = rough
        try:
            m.surface_render_method = "BLENDED"   # Eevee in 4.2+; ignored where missing
        except (AttributeError, TypeError):
            pass
    return m


def mat_flat(name, color, rough=0.45, metal=0.0):
    m, b, new = _material(name)
    if new:
        b.inputs["Base Color"].default_value = (*srgb_to_lin(color), 1)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
    return m


# ---------------------------------------------------------------- geometry
def _link(obj, coll=None):
    (coll or bpy.context.collection).objects.link(obj)
    return obj


def _sphere_mesh(name, seg=48):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1.0)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(None)
    return me


def _cyl(bm, a, b, r, seg=24):
    """open cylinder a->b built face by face (bmesh.ops calls slow down as the mesh grows); returns its faces"""
    d = b - a
    if d.length < 1e-6:
        return []
    u = d.cross(Vector((0, 0, 1)))
    if u.length < 1e-3:
        u = d.cross(Vector((0, 1, 0)))
    u = u.normalized() * r
    v = d.normalized().cross(u)
    ring = [u * cos(2 * pi * k / seg) + v * sin(2 * pi * k / seg) for k in range(seg)]
    lo = [bm.verts.new(a + o) for o in ring]
    hi = [bm.verts.new(b + o) for o in ring]
    return [bm.faces.new((lo[k], lo[(k + 1) % seg], hi[(k + 1) % seg], hi[k])) for k in range(seg)]


def build(atoms, bonds=(), style="ball_stick", atom_scale=0.3, bond_r=0.12, coll=None,
          mat_fn=None, name="mol", seg=48, double_gap=0.2):
    """style: ball_stick | spacefill | stick. One shared sphere mesh, material per object.
    Returns {element: [objects], 'bonds': object}."""
    coll = coll or bpy.context.collection
    mat_fn = mat_fn or mat_atom
    sph = _sphere_mesh(f"{name}_sph", seg)
    objs = {}
    for i, (e, p) in enumerate(atoms):
        r = display_radius(e, style, atom_scale, bond_r)
        o = _link(bpy.data.objects.new(f"{name}_{e}{i}", sph), coll)
        o.location = Vector(p)
        o.scale = (r, r, r)
        o.material_slots[0].link = "OBJECT"
        o.material_slots[0].material = mat_fn(e)
        objs.setdefault(e, []).append(o)
    if style != "spacefill" and bonds:
        objs["bonds"] = build_bonds(atoms, bonds, bond_r, coll, mat_fn, name, double_gap)
    return objs


def _perp(atoms, bonds, i, j):
    """unit vector perpendicular to bond i-j, in the plane of a neighbour (double-bond offset)"""
    a, b = Vector(atoms[i][1]), Vector(atoms[j][1])
    d = (b - a).normalized()
    for (x, y, _) in bonds:
        k = None
        if x in (i, j) and y not in (i, j):
            k = y
        elif y in (i, j) and x not in (i, j):
            k = x
        if k is not None:
            v = Vector(atoms[k][1]) - a
            n = v - d * v.dot(d)
            if n.length > 1e-3:
                return n.normalized()
    n = d.cross(Vector((0, 0, 1)))
    return (n if n.length > 1e-3 else d.cross(Vector((0, 1, 0)))).normalized()


def _rods(atoms, bonds, r, gap):
    """yield (a, b, rod_radius, offset) per drawn rod; order 2/3 -> parallel thinner rods"""
    for (i, j, order) in bonds:
        a, b = Vector(atoms[i][1]), Vector(atoms[j][1])
        offs, rr = [Vector()], r
        if order in (2, 3):
            n = _perp(atoms, bonds, i, j) * gap
            offs = [n * 0.5, -n * 0.5] if order == 2 else [n, Vector(), -n]
            rr = r * 0.6
        for o in offs:
            yield i, j, a, b, rr, o


def build_bonds(atoms, bonds, r, coll, mat_fn, name, gap=0.2):
    """one mesh; each half-bond takes its atom's material"""
    me = bpy.data.meshes.new(f"{name}_bonds")
    bm = bmesh.new()
    elems = sorted({atoms[i][0] for b in bonds for i in b[:2]})
    idx = {e: k for k, e in enumerate(elems)}
    for i, j, a, b, rr, o in _rods(atoms, bonds, r, gap):
        m = (a + b) / 2
        for p, q, e in ((a, m, atoms[i][0]), (m, b, atoms[j][0])):
            for f in _cyl(bm, p + o, q + o, rr):
                f.material_index = idx[e]
                f.smooth = True
    bm.to_mesh(me)
    bm.free()
    for e in elems:
        me.materials.append(mat_fn(e))
    return _link(bpy.data.objects.new(f"{name}_bonds", me), coll)


def bond_objects(atoms, bonds, r, coll=None, mat_fn=None, name="b", gap=0.2, seg=24):
    """one object per half-bond, origin at its atom, local +Z along the bond, scale.z = length.
    Animate growth by keying scale.z from 0 to length. Returns [(obj, atom_index, length)]."""
    coll = coll or bpy.context.collection
    mat_fn = mat_fn or mat_atom
    me = bpy.data.meshes.new(f"{name}_unitcyl")
    bm = bmesh.new()
    ret = bmesh.ops.create_cone(bm, cap_ends=False, segments=seg, radius1=1, radius2=1, depth=1)
    bmesh.ops.translate(bm, vec=(0, 0, 0.5), verts=ret["verts"])
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(None)
    out = []
    for i, j, a, b, rr, o in _rods(atoms, bonds, r, gap):
        m = (a + b) / 2
        for (p, q, k) in ((a, m, i), (b, m, j)):
            d = q - p
            ob = _link(bpy.data.objects.new(f"{name}_{i}_{j}", me), coll)
            ob.location = p + o
            ob.rotation_mode = "QUATERNION"
            ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
            ob.scale = (rr, rr, d.length)
            ob.material_slots[0].link = "OBJECT"
            ob.material_slots[0].material = mat_fn(atoms[k][0])
            out.append((ob, k, d.length))
    return out


def polyhedra(atoms, center_elem, ligand_elem, cutoff, mat, coll=None, name="poly"):
    """convex hull of the ligands around each center atom (e.g. TiO6 octahedra)"""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for e, p in atoms:
        if e != center_elem:
            continue
        c = Vector(p)
        pts = [Vector(q) for (f, q) in atoms if f == ligand_elem and (Vector(q) - c).length < cutoff]
        if len(pts) >= 4:
            bmesh.ops.convex_hull(bm, input=[bm.verts.new(q) for q in pts])
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    return _link(bpy.data.objects.new(name, me), coll)


def cell_edges(cell, r=0.04, mat=None, coll=None, name="cell", origin=(0, 0, 0)):
    """unit cell wireframe as thin rods. cell = 3 lattice vectors"""
    a, b, c = (Vector(v) for v in cell)
    o = Vector(origin)
    P = [o + v for v in (Vector(), a, b, c, a + b, a + c, b + c, a + b + c)]
    E = [(0, 1), (0, 2), (0, 3), (1, 4), (1, 5), (2, 4), (2, 6), (3, 5), (3, 6), (4, 7), (5, 7), (6, 7)]
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for i, j in E:
        for f in _cyl(bm, P[i], P[j], r, 12):
            f.smooth = True
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat or mat_flat("cell_line", (0.85, 0.85, 0.85), 0.5))
    return _link(bpy.data.objects.new(name, me), coll)


# ---------------------------------------------------------------- render stage
def stage(atoms, size=(960, 960), direction=(0.9, -1.0, 0.7), samples=32, bg=(0.93, 0.94, 0.96), margin=1.05):
    """camera, lights, background and Eevee settings, framed around `atoms`. Returns the camera."""
    sc = bpy.context.scene
    engines = [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    sc.render.engine = next(e for e in engines if "EEVEE" in e)
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = size[0], size[1], 100
    sc.eevee.taa_render_samples = samples
    sc.view_settings.view_transform = "Standard"
    if sc.world is None:
        sc.world = bpy.data.worlds.new("World")
    w = sc.world
    if not w.node_tree:
        w.use_nodes = True
    bg_node = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg_node.inputs["Color"].default_value = (*srgb_to_lin(bg), 1)
    bg_node.inputs["Strength"].default_value = 1.0

    c = Vector(center_of(atoms))
    R = bbox_radius(atoms, tuple(c)) + 1.0          # + largest atom radius, roughly
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 70
    sc.collection.objects.link(cam)
    d = Vector(direction).normalized()
    half_fov = cam.data.sensor_width / (2 * cam.data.lens)    # tan of the half field of view
    cam.location = c + d * (R * margin * (1 + half_fov ** 2) ** 0.5 / half_fov)
    cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam

    def light(name, kind, energy, pos, size_):
        L = bpy.data.lights.new(name, kind)
        L.energy, L.size = energy, size_
        o = bpy.data.objects.new(name, L)
        o.location = pos
        o.rotation_euler = (c - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(o)
    light("key", "AREA", 1500 * R, c + Vector((-1, -1, 1.4)) * R * 2, R * 2)
    light("fill", "AREA", 500 * R, c + Vector((1.5, -0.5, 0.3)) * R * 2, R * 3)
    light("rim", "AREA", 900 * R, c + Vector((0.3, 1.5, 1.0)) * R * 2, R * 2)
    return cam
