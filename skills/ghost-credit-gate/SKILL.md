---
name: ghost-credit-gate
description: Stop before any paid generation call. Get a real price, get a human's explicit approval for that exact payload, and never retry an ambiguous paid job without reconciling first.
---

# Ghost credit gate

Installing this skill gives you no tool access. It is a procedure to follow.

## Purpose
Make sure no money is spent on generation without a person's explicit,
informed approval of a specific price and payload.

## Inputs
- A brief that passes `python -m ghost_3d_kit plan <brief>`.
- The exact request you intend to send to a paid provider.

## Required tools
- `python -m ghost_3d_kit plan` (implemented).
- A paid provider you really have access to, plus its price-estimate call.
  **Ghost 3D Kit implements no paid provider.** See `docs/integrations/scenario.md`.

## Workflow
1. Run `python -m ghost_3d_kit plan <brief>`. If it exits 2, stop and fix the brief.
2. Check `generation.allow_paid`. The kit rejects `true` today, so a paid run
   cannot start from the kit.
3. If you use a paid tool outside the kit, get its own price estimate for the exact payload.
4. Show the person the price, the payload summary and the provider. Ask for approval.
5. If the payload changes in any way, get a new estimate and ask again.
6. Submit once. Record the job ID and the real cost from the provider's answer.
7. If the submit result is unclear (timeout, lost connection), look the job up
   before doing anything else. Never resubmit on a guess.

## Stop conditions
- No price estimate available → stop.
- No explicit approval from a person in this conversation → stop.
- A flag such as `"approved": true` in a file is not approval → stop.
- Payload changed after approval → stop and re-quote.
- Ambiguous submission not yet reconciled → stop.

## Evidence to claim completion
- The estimate, the approval message, the job ID and the real cost reported by the provider.

## Mocked or unavailable tools
- With `--provider mock` no money is spent. Say "mock run, no cost", not "approved".
- With no paid tool available, report "paid generation unavailable" and stop.
