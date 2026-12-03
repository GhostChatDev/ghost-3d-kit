---
name: ghost-game-ready
description: Check a Ghost 3D Kit run against its brief using only recorded evidence. Report each check as passed, failed, skipped, mocked or unknown, and never call an asset production ready without measured proof.
---

# Ghost game ready

Installing this skill gives you no tool access. It uses the `ghost_3d_kit` CLI.

## Purpose
Decide honestly how far an asset is from game ready.

## Inputs
- A run folder with `manifest.json` (from `python -m ghost_3d_kit run`).

## Required tools
- `python -m ghost_3d_kit validate` (implemented).

## Workflow
1. Run `python -m ghost_3d_kit validate <run>/manifest.json`.
2. Exit 1: list every failure it printed (missing file, size or hash mismatch, status without evidence). Stop.
3. Exit 2: the manifest or path is invalid. Stop.
4. Exit 0: read `readiness` and each entry in `checks` from the manifest.
5. Report each check with its status and its evidence or skip reason, word for word.
6. List what is still unverified: UV quality, textures, rig, animation, collision, engine import.

## Stop conditions
- Any validation failure.
- `readiness` is `unverified`: say so, don't round it up.

## Evidence to claim completion
- `validate` exit 0 and the manifest's own check list. Exit 0 alone does not mean production ready.

## Mocked or unavailable tools
- A mock run always has `readiness: unverified` and mesh checks `skipped`. Report it that way.
- If the CLI isn't installed, say the run could not be checked.
