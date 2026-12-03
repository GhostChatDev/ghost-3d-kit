# Ghost 3D Kit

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

Runs the offline mock workflow into `out/<asset_id>/` (customizable via `--out-root`). Writes `manifest.json`, `report.md`, and `mock-artifact.json`.

- **Never** creates a fake `.glb`.
- Refuses to overwrite an existing output directory (exits `2`).
- Marks geometric mesh checks as `skipped` and overall readiness as `unverified`.

```bash
python -m ghost_3d_kit run examples/treasure-chest.json --provider mock
```

If local Blender is installed and the brief sets `"provider": "blender"`, you can run the real procedural chest generator:

```bash
python -m ghost_3d_kit run <blender-brief.json> --provider blender
```

### 4. Validate a run manifest (`validate`)

Checks manifest structure, safe relative paths (rejecting traversal and symlink escapes), file existence, byte sizes, SHA-256 hashes, and consistency between recorded evidence and check statuses.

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

- `src/ghost_3d_kit/` — Core Python package (`cli.py`, `brief.py`, `plan.py`, `run.py`, `manifest.py`, `paths.py`, `errors.py`, and `blender/chest.py`).
- `examples/treasure-chest.json` — Canonical static prop brief.
- `skills/` — Four original Ghost agent skills:
  - `skills/ghost-sketch-to-mesh/SKILL.md`
  - `skills/ghost-game-ready/SKILL.md`
  - `skills/ghost-godot-drop/SKILL.md`
  - `skills/ghost-credit-gate/SKILL.md`
- `docs/godot-handoff.md` — Manual Godot 4 `.glb` placement and verification checklist.
- `docs/integrations/scenario.md` — Honest boundary and credit/quote rules for future Scenario integration.
- `docs/upstream.md` — Primary documentation sources and provenance disclosure.
- `tests/` — `pytest` suite covering brief validation, CLI runs, determinism, path traversal/symlinks, and manifest tampering.

---
<img src="https://ghostchat.tech/icons/ghost-code-dev.png" width="20" height="20" alt="" align="top"> Built by [Ghost Code Dev](https://ghostchat.tech)
