# Godot handoff

This guide is for moving a GLB made by Ghost 3D Kit (for example with
`--provider blender`) into a Godot 4 project. **Ghost 3D Kit has not run a
real Godot import.** Every step below is a manual check you do yourself.

A mock run (`--provider mock`) makes no GLB, so there is nothing to import.

## 1. Where to put the file

- Copy the `.glb` into your project, for example `res://assets/props/treasure-chest/treasure-chest.glb`.
- Keep `manifest.json` and `report.md` next to it (or in your asset log) so the hashes and checks travel with the file.
- Godot imports the file when the editor notices it and writes a `.import` file beside it. Commit both.

## 2. Scale and orientation

- glTF uses metres and +Y up. Godot also uses +Y up, so no axis swap should be needed.
- Drop the scene into a test level next to a 1 m reference cube (or a `CharacterBody3D` of known height). Check the size looks right.
- Compare with `bounds` in the manifest's Blender inspection. If they disagree, trust neither until you know why.
- Check which way the front faces. Godot's forward is -Z.
- In the Import dock, keep **Root Scale** at 1.0 unless you mean to change it, and write down any change.

## 3. Materials and textures

- Open the imported scene and check each `MeshInstance3D` has the materials listed in the manifest.
- The procedural Blender chest uses flat colours only: **it has no textures.** `texture_size` in the brief is not verified.
- For textured assets, check textures are embedded or sit next to the GLB, colour textures are sRGB, and normal maps are imported as normal maps.
- To edit materials in Godot, extract them in the Import dock (Materials → Extract), so a re-import doesn't wipe your changes.

## 4. Collision is a separate task

The GLB holds no collision. Add it yourself:

- Simple prop: a `StaticBody3D` with a `BoxShape3D` sized to the bounds.
- Or use Godot's import hints / *Mesh → Create Collision Shape* and check the result.
- Test it: drop a `RigidBody3D` on it or walk a character into it.

## 5. Rig and animation (only when the brief asks for them)

The example brief has `require_rig: false` and no `animation_clips`. When an
asset does have them:

- Check a `Skeleton3D` and an `AnimationPlayer` appear after import.
- Play every clip named in the brief. Check names, length and looping.
- Check the mesh deforms cleanly (no stretched or detached vertices).
- Ghost 3D Kit does not verify rigs or animation today. Treat them as unverified.

## 6. Manual import checklist

- [ ] `python -m ghost_3d_kit validate <run>/manifest.json` exits 0 (files are present and hashes match)
- [ ] The GLB imports with no errors in Godot's Output panel
- [ ] Size matches the reference cube and the manifest bounds
- [ ] Up is +Y and the front faces where you expect
- [ ] Materials appear and look right in the editor and in a running scene
- [ ] Triangle count in Godot's *Debug → Monitors* (or the mesh info) is under `max_triangles`
- [ ] Collision added and tested
- [ ] Rig and clips checked (if required)
- [ ] Record the Godot version you used and what you checked

Only after you've done these yourself can you call the asset imported into Godot.
