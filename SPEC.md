# Ghost 3D Kit — Implementation Specification

## 1. Product definition

An offline-first CLI that turns a validated asset brief into a pipeline
plan, runs supported local stages, and writes an auditable handoff report.

The first deliverable is a tested offline MVP.

## 2. Brief format

The example in examples/treasure-chest.json is the canonical starting shape.

Required fields:

- schema_version: exactly 1
- asset_id: lowercase safe slug, maximum 64 characters
- description: nonempty string
- target_engine: godot, unity, unreal, or generic
- output_format: glb for the MVP
- max_triangles: positive integer, not a boolean
- texture_size: one of 256, 512, 1024, 2048, 4096
- require_uvs: boolean
- require_rig: boolean
- animation_clips: list of strings
- generation: object containing provider and allow_paid

MVP provider: mock only.
MVP allow_paid: must be false.

Reject unknown keys, invalid types, unsupported schema versions,
and incompatible settings with actionable messages.

No file paths, executable code, URLs, secrets, or arbitrary command
arguments belong in this initial brief format.

## 3. CLI

### doctor

    python -m ghost_3d_kit doctor

Report:

- Python version.
- Toolkit version.
- Whether Blender is available.
- Blender version if discoverable safely.
- Available providers.
- Which checks were skipped and why.

Missing optional Blender is not an overall failure.

Do not start network requests.

### plan

    python -m ghost_3d_kit plan examples/treasure-chest.json

Validate the brief and print a deterministic JSON plan.

Include:

- Schema version.
- Normalized brief.
- Ordered steps.
- Required tools.
- Unsupported requirements.
- Pricing status: not_applicable, unknown, or quoted.
- Whether the plan is executable by the selected provider.

Do not write files, upload anything, or start generation.

### run

    python -m ghost_3d_kit run examples/treasure-chest.json --provider mock

For the mock provider:

- Work entirely offline.
- Write under out/<asset_id>/.
- Refuse to overwrite an existing run.
- Produce manifest.json and report.md.
- Optionally produce a clearly named mock-artifact.json.
- Do not create a fake .glb file.
- Mark generation as mocked and mesh checks as skipped.
- Mark production readiness as unverified.

A successful mock command means the orchestration worked.
It does not mean a real asset passed validation.

Use deterministic fixture data rather than fabricated current timestamps.

### validate

    python -m ghost_3d_kit validate out/treasure-chest/manifest.json

Check manifest structure and referenced files.

Verify applicable file hashes, file existence, safe relative paths,
and consistency between evidence and reported status.

When no real mesh exists:
report geometric checks as skipped, not passed.

Exit codes:

- 0: requested orchestration or applicable validation completed
- 1: executed validation failed
- 2: invalid input or unsupported operation

Document that exit 0 does not certify production readiness.

## 4. Manifest

Use a versioned JSON format containing:

- schema_version
- asset_id
- provider
- execution_mode
- brief
- artifacts
- checks
- pricing
- readiness

Artifact records must contain:

- relative path
- artifact kind
- byte size
- SHA-256 hash

Check records must contain:

- check name
- status
- evidence or reason

Readiness must be pass, fail, or unverified.

A mocked execution must always have readiness unverified.

Do not store credentials or expiring signed download URLs.

## 5. Optional local Blender milestone

Implement only after the offline MVP passes.

Provide a documented, explicitly selected local operation that:

- Uses an installed Blender executable.
- Creates one simple procedural treasure chest.
- Exports a real GLB.
- Measures triangles using evaluated triangulated geometry.
- Reports UV availability, texture evidence, bounds, and materials.
- Does not claim that UV existence proves UV quality.
- Does not fabricate a rig or animation.

Use an isolated background process and a bounded timeout.
Do not load arbitrary user .blend files in the MVP.

Document the Blender version actually tested.

If Blender is unavailable in the coding environment:
add scripts and tests that can run without it,
but mark the real Blender integration as unverified.

## 6. Scenario integration boundary

Version 1 does not require a live Scenario MCP client.

Provide docs/integrations/scenario.md explaining:

- Authentication belongs in the user's MCP host or secure environment.
- The host must actually expose the necessary tools.
- Model IDs and schemas must be discovered, not guessed.
- Team and project scope must be confirmed.
- Plan access for downstream stages must be checked.
- A price estimate is not the same as a final quote on real inputs.
- Changed payloads require new quotes and approvals.
- A timed-out submission must be reconciled before any retry.
- A copied approval flag is not a security boundary.

Do not implement a cosmetic "approved": true bypass.

If live paid execution is not implemented:
state that clearly and reject attempts to use it.

Future paid execution must enforce authorization at the dispatch boundary,
binding a single-use, expiring approval to the provider, scope, exact
canonical payload hash, quote, currency/unit, and maximum authorized cost.

If the provider cannot enforce a hard cost cap, do not promise one.

## 7. Godot handoff

Create docs/godot-handoff.md covering:

- Where a GLB can be placed inside a Godot project.
- Scale and orientation checks.
- Materials and texture checks.
- Collision as a separate concern.
- Animation and rig checks when relevant.
- Manual verification checklist.

Do not claim that documentation alone tests an actual Godot import.

## 8. Original agent skills

Create:

skills/ghost-sketch-to-mesh/SKILL.md
skills/ghost-game-ready/SKILL.md
skills/ghost-godot-drop/SKILL.md
skills/ghost-credit-gate/SKILL.md

Each needs YAML frontmatter with name and description, then:

- Purpose.
- Required inputs.
- Tools and environment prerequisites.
- Ordered workflow.
- Stop conditions.
- Evidence required for completion.
- Explicit mocked/unverified behavior.

These are original instructions for this toolkit.
They must not imply that installing Markdown grants access to tools.

The sketch workflow may be an integration handoff in version 1.
It must not invent an implemented image-to-3D command.

## 9. Tests

Cover at least:

- Valid brief.
- Invalid JSON.
- Missing and unknown fields.
- Wrong types, including booleans passed as integers.
- Unsupported provider and schema version.
- Unsafe asset identifiers.
- Path traversal and symlink escapes.
- Existing-output refusal.
- Deterministic plan and mock output.
- Correct manifest hashes.
- Missing and tampered artifacts.
- No paid execution path.
- Mock output never marked production-ready.
- No network or Blender required by the default test suite.

## 10. CI

Create .github/workflows/ci.yml.

Run:

- Package installation.
- Ruff checks.
- pytest.
- CLI smoke tests.

Use Python 3.11 and one newer supported version.

Set minimal workflow permissions.
Do not require secrets, API keys, Blender, or paid services.
Do not enable privileged pull_request_target execution.

## 11. Documentation and provenance

Create docs/upstream.md containing verified primary-source links,
review dates, and reviewed commit identifiers when available.

If a source cannot be verified, say so.

Do not choose a project license or copy an upstream license automatically.
Ask the repository owner to choose before public release.
Preserve notices for any incorporated third-party material.

## 12. Done means

Offline MVP:

- Clean installation works.
- Tests and lint pass.
- All four CLI commands work as documented.
- Mock example runs without network or credentials.
- No fake mesh or fake integration success.
- CI exists.
- README accurately describes shipped functionality.
- Draft PR contains test evidence and known limitations.

Optional milestones are reported separately.
