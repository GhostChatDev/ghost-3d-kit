---
name: ghost-credit-gate
description: Enforce explicit cost and permission gates before any paid or live 3D generation job. Require verified pricing quotes, explicit user authorization, and reconciliation on timeouts instead of blind retries.
---

# Ghost credit gate

Installing this skill gives you no tool access and no authority to spend credits. It works with `ghost_3d_kit`.

## Purpose
Prevent unauthorized paid API calls, surprise credit charges, and duplicate spending from blind retries.

## Inputs
- A brief JSON file (`examples/treasure-chest.json` or custom brief).
- Any candidate live provider configuration or quote (when a live integration exists).

## Required tools
- `python -m ghost_3d_kit plan` (implemented; verifies `paid_calls: 0` for offline runs).
- `python -m ghost_3d_kit run` (implemented; rejects `allow_paid: true` and fails closed on `scenario`).

## Workflow
1. Inspect the brief's `generation` block (`provider` and `allow_paid`).
2. Run `python -m ghost_3d_kit plan <brief.json>` to confirm `paid_calls` and `executable` status without making network calls.
3. In this release, if `allow_paid` is `true` or `provider` is `scenario`, the CLI fails closed with exit code 2. Stop and report that paid/live execution is not implemented.
4. For any future live provider integration:
   - Discover the model schema and request an official cost quote before submitting a job.
   - Present the exact quote and payload summary to the user and wait for explicit authorization.
   - Never treat a static field in the brief (such as `"approved": true` or `"allow_paid": true`) as blanket permission for changed payloads.
   - If the prompt, resolution, or parameters change, invalidate the old quote and request fresh approval.
   - If a paid submission times out or returns an ambiguous network error, record the job identifier or state as `unknown` and reconcile before retrying. Never blindly retry a paid POST request.

## Stop conditions
- `allow_paid: true` or `provider: "scenario"` in this release (fails closed with exit code 2).
- Missing or unverified price quote for a paid provider.
- Payload modified after the user approved a quote.
- Network timeout on a paid job submission until job status is reconciled.

## Evidence to claim completion
- Output of `python -m ghost_3d_kit plan <brief.json>` showing `"paid_calls": 0`, or `manifest.json` showing `"pricing": {"status": "free_offline", "paid_calls": 0}`.

## Mocked or unavailable tools
- `mock` and local `blender` providers run with `paid_calls: 0` and require no credits.
- Live `scenario` provider is not implemented in this release and fails closed before any network call.
