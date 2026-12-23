"""Read facts from a .glb file with the standard library only (no Blender, no network).

This is a second, independent look at what Blender exported. It reads the header and the JSON
part, not the vertex data, so it can count triangles but not judge how the mesh looks.
"""

from __future__ import annotations

import json
import struct
from pathlib import Path
from typing import Any

MAX_JSON_BYTES = 32 * 1024 * 1024
MAX_NODES = 100_000
TRIANGLES = 4


def _count(value: Any) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError("a count or index is not a whole number")
    return value


def _document(path: Path) -> dict[str, Any]:
    size = path.stat().st_size
    with open(path, "rb") as fh:
        head = fh.read(20)
        if len(head) < 20 or head[:4] != b"glTF":
            raise ValueError("not a GLB file")
        version, length, json_length, kind = struct.unpack("<4xIII4s", head)
        if version != 2 or kind != b"JSON":
            raise ValueError("not a glTF 2.0 binary file")
        if length != size:
            raise ValueError("the file is cut off or has extra data")
        if json_length > min(size - 20, MAX_JSON_BYTES):
            raise ValueError("the JSON part has a wrong size")
        data = json.loads(fh.read(json_length))
    if not isinstance(data, dict):
        raise ValueError("the JSON part is not an object")
    return data


def _primitive_triangles(doc: dict[str, Any], primitive: dict[str, Any]) -> int:
    if primitive.get("mode", TRIANGLES) != TRIANGLES:
        raise ValueError("only plain triangle meshes are supported")
    index = primitive.get("indices", primitive["attributes"]["POSITION"])
    return _count(doc["accessors"][_count(index)]["count"]) // 3


def inspect_glb(path: Path) -> dict[str, Any]:
    """Triangles, meshes, UVs and materials of the default scene. ValueError when unreadable."""
    try:
        doc = _document(path)
        nodes = doc.get("nodes", [])
        todo = list(doc["scenes"][_count(doc.get("scene", 0))].get("nodes", []))
        triangles = meshes = with_uvs = seen = 0
        materials: set[str] = set()
        while todo:
            seen += 1
            if seen > MAX_NODES:
                raise ValueError("too many nodes, or the nodes form a loop")
            node = nodes[_count(todo.pop())]
            todo.extend(node.get("children", []))
            if "mesh" not in node:
                continue
            primitives = doc["meshes"][_count(node["mesh"])]["primitives"]
            meshes += 1
            with_uvs += all("TEXCOORD_0" in p["attributes"] for p in primitives)
            for primitive in primitives:
                triangles += _primitive_triangles(doc, primitive)
                if "material" in primitive:
                    material = doc["materials"][_count(primitive["material"])]
                    materials.add(str(material.get("name", "unnamed")))
    except (OSError, KeyError, IndexError, TypeError, AttributeError, struct.error,
            RecursionError) as exc:
        raise ValueError("the GLB file is broken or incomplete") from exc
    except ValueError as exc:  # includes JSON and text decoding errors
        known = type(exc) is ValueError
        raise ValueError(str(exc) if known else "the JSON part is broken") from exc
    return {"triangles": triangles, "mesh_count": meshes, "meshes_with_uvs": with_uvs,
            "materials": sorted(materials)}
