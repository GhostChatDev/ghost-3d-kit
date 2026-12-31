# Ghost 3D Kit

> **Moved.** Its skills now live in [ghost-blender-lab](https://github.com/GhostChatDev/ghost-blender-lab), which also builds, imports, rigs
> and checks models. No new work happens here.

Offline-first 3D game-asset pipeline CLI and agent skills toolkit for AI coding agents.

`ghost-3d-kit` validates asset briefs, builds deterministic pipeline plans, runs an explicitly labeled offline mock workflow (or an optional local Blender procedural workflow when Blender is installed), writes cryptographic SHA-256 manifests, and validates artifact integrity without making network calls or paid API requests.

## Requirements

- Python 3.11 or newer
- Standard library only for core runtime
- `pytest` and `ruff` for development and testing
- Optional: local `blender` on `PATH` for real `.glb` generation (`--provider blender`)

## Installation

```bash
python -m pip install -e ".[dev]"
```

## Commands

Run all commands via `python -m ghost_3d_kit` (or the installed `ghost-3d-kit` entry point):

### 1. Check environment (`doctor`)

Shows Python and package versions, provider availability (`mock`, `blender`, `scenario`), and whether local Blender is on `PATH`. Missing Blender does not fail the command. Makes no network requests.

```bash
python -m ghost_3d_kit doctor
```

### 2. Validate brief and print deterministic plan (`plan`)

Strictly validates a game-asset brief JSON and prints a deterministic JSON execution plan without writing any files.

```bash
python -m ghost_3d_kit plan examples/treasure-chest.json
```

### 3. Run the offline mock pipeline (`run`)

Runs the offline mock workflow into `out/<asset_id>/` (another place: `--out FOLDER`). Writes `manifest.json`, `report.md`, and `mock-artifact.json`.

- **Never** creates a fake `.glb`.
- Refuses to overwrite an existing output directory (exits `2`).
- Marks geometric mesh checks as `skipped` and overall readiness as `unverified`.

```bash
python -m ghost_3d_kit run examples/treasure-chest.json --provider mock
```

With Blender on `PATH`, the same command builds a real chest, exports a `.glb` and measures it:

```bash
python -m ghost_3d_kit run examples/treasure-chest-blender.json --provider blender
```

It always builds this one example chest. It does not turn the description into a model.

No Blender app? On Linux x86_64 or an Apple Silicon Mac, use the official `bpy` package from PyPI (Python 3.13). CI does the same:

```bash
python3.13 -m venv .venv-blender
.venv-blender/bin/pip install --require-hashes -r requirements-blender.txt
export PATH="$PWD/scripts/blender-from-pypi:$PWD/.venv-blender/bin:$PATH"
```

Tested with Blender 5.3.0 (`bpy` from PyPI) on Linux. Not tested with an installed Blender app.

### 4. Validate a run manifest (`validate`)

Checks manifest structure, safe relative paths (rejecting traversal and symlink escapes), file existence, byte sizes, SHA-256 hashes, and consistency between recorded evidence and check statuses. It also opens each `.glb` itself and compares its triangles, UVs and materials with the recorded numbers.

```bash
python -m ghost_3d_kit validate out/treasure-chest/manifest.json
```

## Exit Codes

| Exit Code | Meaning |
| :--- | :--- |
| `0` | Requested operation completed successfully |
| `1` | An executed validation check failed (for example, a missing or tampered artifact, or dishonest status in a manifest) |
| `2` | Invalid input, unsafe path, existing output directory refusal, or unsupported operation |

> **Important:** Exit code `0` means the requested CLI command completed. It **does not** certify that an asset is production-ready. Check `readiness` (`pass`, `fail`, or `unverified`) inside `manifest.json`. Mock runs always have `readiness: "unverified"`.

## Development & Verification

```bash
# Lint with Ruff
python -m ruff check .

# Run test suite
python -m pytest -q

# Run isolated CLI smoke + tamper test
bash scripts/smoke.sh
```

## Repository Structure

- `src/ghost_3d_kit/` — Core Python package (`cli.py`, `brief.py`, `plan.py`, `run.py`, `manifest.py`, `glb.py`, `paths.py`, `errors.py`, and `blender/chest.py`).
- `examples/` — `treasure-chest.json` (offline mock) and `treasure-chest-blender.json` (real Blender).
- `scripts/` — `smoke.sh`, and `blender-from-pypi/`, a small `blender` command for computers without the app.
- `skills/` — Five Ghost agent skills:
  - `skills/ghost-sketch-to-mesh/SKILL.md`
  - `skills/ghost-game-ready/SKILL.md`
  - `skills/ghost-godot-drop/SKILL.md`
  - `skills/ghost-credit-gate/SKILL.md`
  - `skills/3d-world-look/SKILL.md`
- `docs/godot-handoff.md` — Manual Godot 4 `.glb` placement and verification checklist.
- `docs/integrations/scenario.md` — Honest boundary and credit/quote rules for future Scenario integration.
- `completebuildplan.md` — What comes next: 12 steps, each with a check and a text to give to a coding agent.
- `docs/upstream.md` — Primary documentation sources and provenance disclosure.
- `docs/starter-instructions.md` — The owner's first instructions for this repository (history).
- `tests/` — `pytest` suite covering brief validation, CLI runs, determinism, path traversal/symlinks, and manifest tampering.

---
<img src="https://ghostchat.tech/icons/ghost-code-dev.png" width="20" height="20" alt="" align="top"> Built by [Ghost Code Dev](https://ghostchat.tech)
