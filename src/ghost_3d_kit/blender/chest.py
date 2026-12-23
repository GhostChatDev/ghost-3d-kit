"""Run inside Blender: blender --background --factory-startup --python chest.py -- OUT.glb INFO.json

Builds a simple procedural treasure chest, exports GLB, and writes measurements.
Uses only Blender's bundled bpy API. Never reads or executes brief content.
"""

import json
import sys

import bpy  # type: ignore[import-not-found]
from mathutils import Vector  # type: ignore[import-not-found]


def material(name, rgb, metallic=0.0, rough=0.8):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    return mat


def box(name, size, loc, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(scale=True)
    obj.data.materials.append(mat)
    return obj


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    wood = material("Wood", (0.42, 0.24, 0.11))
    iron = material("Iron", (0.25, 0.25, 0.27), metallic=0.9, rough=0.4)
    gold = material("Lock", (0.85, 0.65, 0.2), metallic=1.0, rough=0.3)
    box("Base", (1.0, 0.6, 0.5), (0, 0, 0.25), wood)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.3, depth=1.0,
                                        location=(0, 0, 0.5), rotation=(0, 1.5708, 0))
    lid = bpy.context.active_object
    lid.name = "Lid"
    lid.scale = (1, 1.0, 1)
    lid.data.materials.append(wood)
    for i, x in enumerate((-0.35, 0.35)):
        box(f"Band{i}", (0.06, 0.62, 0.52), (x, 0, 0.26), iron)  # 0.26: rests on the floor
    box("Lock", (0.16, 0.06, 0.2), (0, -0.31, 0.45), gold)


def measure():
    deps = bpy.context.evaluated_depsgraph_get()
    tris, meshes, with_uv, mats = 0, 0, 0, set()
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for obj in bpy.context.scene.objects:
        if obj.type != "MESH":
            continue
        ev = obj.evaluated_get(deps)
        mesh = ev.to_mesh()
        mesh.calc_loop_triangles()
        tris += len(mesh.loop_triangles)
        meshes += 1
        with_uv += 1 if len(mesh.uv_layers) else 0
        mats.update(m.name for m in obj.data.materials if m)
        for v in mesh.vertices:
            w = ev.matrix_world @ v.co
            lo = Vector(map(min, lo, w))
            hi = Vector(map(max, hi, w))
        ev.to_mesh_clear()
    return {"triangles_evaluated": tris, "mesh_count": meshes, "meshes_with_uvs": with_uv,
            "materials": sorted(mats), "bounds_min": [round(c, 4) for c in lo],
            "bounds_max": [round(c, 4) for c in hi],
            "dimensions": [round(hi[i] - lo[i], 4) for i in range(3)],
            "blender_api_version": ".".join(map(str, bpy.app.version))}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    out_glb, out_info = argv[0], argv[1]
    build()
    info = measure()
    bpy.ops.export_scene.gltf(filepath=out_glb, export_format="GLB")
    with open(out_info, "w", encoding="utf-8") as fh:
        json.dump(info, fh, indent=2, sort_keys=True)


main()
