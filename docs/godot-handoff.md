# Godot 4 Handoff Guide (`glb`)

This guide explains how to bring a `.glb` asset into Godot 4 and verify it by hand.

**Important:** Having this document or passing `python -m ghost_3d_kit validate` does **not** prove that Godot imported the asset cleanly. CI does not run Godot. The example chest was imported once by hand (see [upstream.md](upstream.md)); every other asset needs its own check.

## 1. When you have a real `.glb` vs. a mock run

- **Mock run (`--provider mock`):** Produces `mock-artifact.json`, `report.md`, and `manifest.json`. It **never** creates a `.glb`. Do not copy mock files into Godot.
- **Local Blender run (`--provider blender`):** Produces `out/<asset_id>/<asset_id>.glb` along with `blender-inspection.json`, `report.md`, and `manifest.json`. Verify the manifest first:
  ```bash
  python -m ghost_3d_kit validate out/<asset_id>/manifest.json
  ```

## 2. Where to place the `.glb` in a Godot project

Place exported `.glb` files under a dedicated asset folder inside your Godot project root (`res://`), matching the `asset_id`:

```text
res://assets/props/<asset_id>/<asset_id>.glb
```

For example, `treasure-chest.glb` goes in:

```text
res://assets/props/treasure-chest/treasure-chest.glb
```

When the editor focuses or runs `godot --headless --import`, Godot generates `treasure-chest.glb.import` alongside the file. Commit both the `.glb` and `.glb.import` files to version control.

## 3. Scale and orientation checks

- **Units:** 1 Blender unit = 1 meter = 1 Godot unit. Check `blender-inspection.json` (or `report.md`) for `dimensions` and `bounds_min` / `bounds_max`.
- **Up axis:** glTF/GLB uses `+Y` up (`-Z` forward), which matches Godot 4's coordinate system. Blender converts `+Z` up to `+Y` up on glTF export automatically.
- **Pivot / origin:** Place the asset in a test 3D scene at `(0, 0, 0)`. Confirm the bottom of a floor prop rests on the `Y = 0` plane (`bounds_min` Z in Blender ≈ `0.0`) rather than floating or sinking halfway through the floor.
- **Transform:** Ensure the root node in Godot has scale `(1, 1, 1)` and rotation `(0, 0, 0)`.

## 4. Materials and textures

- **PBR channels:** GLB exports Principled BSDF Base Color, Metallic, and Roughness into Godot's `StandardMaterial3D`.
- **Texture size limit:** Check that any embedded or external textures do not exceed the brief's `texture_size` (for example `1024x1024`).
- **UV layout:** Automated checks in `ghost_3d_kit` only record whether UV layers exist (`meshes_with_uvs == mesh_count`). They do **not** verify UV stretching, texel density, or overlapping islands. Inspect textured surfaces in Godot's 3D viewport under neutral directional lighting.

## 5. Collision is a separate task

- Neither the `mock` provider nor the procedural `blender` script generates physics collision shapes (`StaticBody3D` / `CollisionShape3D`).
- Do **not** use a high-triangle visual mesh as a concave trimesh collider for dynamic props unless intended.
- In Godot, choose one of:
  1. Create an inherited scene from the `.glb` and add a `StaticBody3D` with a simple `BoxShape3D` or `ConvexPolygonShape3D`.
  2. Use Godot's Scene Import dock (`Advanced...`) to generate simple box or convex collision shapes on import.

## 6. Rig and animation checks (when applicable)

- For static props (`"require_rig": false`, `"animation_clips": []`), verify no stray `Skeleton3D` or `AnimationPlayer` nodes were imported.
- When rigged assets are supported in future workflows (`"require_rig": true`), verify in Godot's Advanced Import dialog:
  - `Skeleton3D` bone hierarchy and rest pose.
  - Each clip listed in `animation_clips` exists on the `AnimationPlayer`, plays at the expected frame rate, and loops cleanly if required.

## 7. Manual import verification checklist

Only mark Godot handoff as **passed** after a human or a verified Godot runner completes every item below:

- [ ] `python -m ghost_3d_kit validate out/<asset_id>/manifest.json` exited with `0` and `execution_mode` is `live` (not `mock`).
- [ ] `<asset_id>.glb` copied into `res://assets/props/<asset_id>/` and imported without errors in the Godot Output panel.
- [ ] Asset placed at `(0, 0, 0)` next to a 1m × 1m × 1m reference `MeshInstance3D` box; proportions and ground contact match expectations.
- [ ] Materials appear intact under a `DirectionalLight3D` and `WorldEnvironment` (no missing-texture magenta, inverted normals, or unintended backface culling).
- [ ] Triangle count in Godot's Viewport `View Information` matches the budget (`max_triangles`).
- [ ] Collision shape added and tested against a character or raycast in a test scene.
