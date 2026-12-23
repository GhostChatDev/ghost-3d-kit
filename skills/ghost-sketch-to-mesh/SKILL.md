---
name: ghost-sketch-to-mesh
description: Turn an idea or sketch for a game prop into a strict Ghost 3D Kit brief, plan it, and run it with the mock or local Blender provider. Never claim a mesh exists unless a real GLB was recorded.
---

# Ghost sketch to mesh

Installing this skill gives you no tool access. You need the `ghost_3d_kit`
package installed and, for real meshes, Blender on your own computer.

## Purpose
Go from a described or sketched prop to a validated brief and a recorded run.

## Inputs
- A short description of one game asset (and optionally a sketch to read by eye).
- Limits: triangle budget, texture size, whether UVs, a rig or animation clips are needed.

## Required tools
- `python -m ghost_3d_kit plan`, `run`, `validate` (implemented).
- Optional: Blender on `PATH` for `--provider blender`. Check with `python -m ghost_3d_kit doctor`.

## Workflow
1. Write a brief JSON in the format of `examples/treasure-chest.json`. Only those fields are allowed.
2. Run `python -m ghost_3d_kit plan <brief>`. Fix every error (exit 2) and read `unsupported`.
3. Run `python -m ghost_3d_kit doctor` to see which providers are available.
4. Run `python -m ghost_3d_kit run <brief> --provider <mock|blender>` (it must match `generation.provider`).
5. Run `python -m ghost_3d_kit validate out/<asset_id>/manifest.json`.
6. Report the readiness and every check status as written in the manifest.

## Stop conditions
- `plan` exits 2 or reports anything in `unsupported`.
- The output folder already exists (the kit refuses to overwrite; pick a new `--out`).
- The brief asks for a paid provider: switch to `ghost-credit-gate`.

## Evidence to claim completion
- `validate` exit 0 on the run's manifest, and a `.glb` listed in its artifacts with a SHA-256.
- For geometry claims, the `triangle_count` and `bounds` checks with Blender evidence.

## Mocked or unavailable tools
- `--provider mock` writes `mock-artifact.json`, not a mesh. Say "mock run, no mesh made".
- No Blender: say "Blender unavailable, no real GLB". Do not describe a model that wasn't made.
- The Blender provider only builds a simple procedural chest, whatever the description says.
