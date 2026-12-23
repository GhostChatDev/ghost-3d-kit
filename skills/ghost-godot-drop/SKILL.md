---
name: ghost-godot-drop
description: Prepare an honest Godot 4 handoff for a validated GLB from Ghost 3D Kit, with a manual import checklist. Never claim a Godot import passed unless someone ran Godot and checked it.
---

# Ghost Godot drop

Installing this skill gives you no tool access. The kit does not run Godot.

## Purpose
Hand a validated GLB to a Godot project with clear steps and open questions.

## Inputs
- A run folder whose manifest lists a `.glb` artifact (only the Blender provider makes one).
- The path of the target Godot project, if known.

## Required tools
- `python -m ghost_3d_kit validate` (implemented).
- Godot 4 on the person's computer for the manual checks (not driven by the kit).

## Workflow
1. Run `python -m ghost_3d_kit validate <run>/manifest.json`. Continue only on exit 0.
2. Check the manifest lists a `.glb`. If not (a mock run), stop: there is nothing to import.
3. Tell the person where to copy the GLB, following `docs/godot-handoff.md`.
4. Give them the checklist from `docs/godot-handoff.md`, with the manifest's bounds,
   materials and triangle count filled in.
5. Mark collision, rig and animation as separate tasks unless they were checked.

## Stop conditions
- `validate` doesn't exit 0.
- No GLB in the manifest.

## Evidence to claim completion
- The handoff is delivered. A Godot import counts as passed only when the person (or
  an agent that really ran Godot) reports each checklist item as checked.

## Mocked or unavailable tools
- Mock run: say "no GLB to hand off".
- No Godot available: write "Godot import not checked".
