# Upstream Sources and Provenance

This repository (`ghost-3d-kit`) is an original, standalone Python toolkit and set of Ghost agent skills. It does **not** vendor, copy, or auto-install any upstream skills repository.

## 1. Primary documentation referenced

| Topic | Source URL | Verification Status & Notes |
| :--- | :--- | :--- |
| glTF 2.0 Specification | `https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html` | Standard specification for `.glb` binary containers and coordinate conventions (`+Y` up). |
| Blender Python (`bpy`) GLTF exporter & Depsgraph | `https://docs.blender.org/api/current/bpy.ops.export_scene.html` / `https://docs.blender.org/api/current/bpy.types.Depsgraph.html` | Used in `src/ghost_3d_kit/blender/chest.py` (`bpy.ops.export_scene.gltf`, `evaluated_depsgraph_get`, `calc_loop_triangles`). |
| Godot 4 3D Import Documentation | `https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/index.html` | Referenced for `docs/godot-handoff.md` conventions (`res://`, `.glb.import`, scale/axis, collision separation). |
| Scenario Documentation & MCP concepts | `https://docs.scenario.com/` | Architectural boundary only (`docs/integrations/scenario.md`). Live API endpoints, model IDs, and upstream skill repositories were **not** fetched or vendored during this offline build; therefore no upstream commit SHA is claimed or invented. |

## 2. Verification disclosure

- **Review date:** 2026-12-03
- **Reviewed upstream commit SHAs:** None (`none` — no external repository was cloned or vendored into this repository; per `AGENTS.md`, commit SHAs must never be invented).
- **Blender version tested:** 5.3.0, the `bpy` package from PyPI, on Linux x86_64 (2026-12-23). `requirements-blender.txt` pins it by hash and is the same file as in `GhostChatDev/ghost-blender-lab`.
- **Godot import, checked once by hand:** the exported chest was imported by Godot 4.7.2 without a window on 2026-12-23: 108 triangles, 3 materials, resting on the floor (lowest point 0.0). CI does not run Godot, and nobody has looked at it in the editor.
- **External live checks:** No paid or live external API calls were made during implementation or CI.

## 3. Licensing note

- No upstream third-party code or skill files were copied into this repository.
- Per project instructions, the coding agent did not select or modify a repository license. Any existing `LICENSE` file in the repository was left untouched for the repository owner to review.
