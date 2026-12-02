# Scenario integration boundary

**Status: not implemented.** Ghost 3D Kit has no live Scenario provider.
`--provider scenario` is not offered by the CLI, and a brief with
`generation.provider` other than `mock` or `blender`, or with
`allow_paid: true`, is rejected (exit 2). This fails closed on purpose.

## What was checked (2026-12-02)

From Scenario's official docs (read on 2026-12-02):

- 3D and other "custom" generations start with
  `POST https://api.cloud.scenario.com/v1/generate/custom/{modelId}`,
  then the job is polled until it finishes
  (docs.scenario.com → Generation → 3D Model Generation).
- The REST API uses HTTP Basic auth with an API key and secret
  (docs.scenario.com → Key capabilities).
- Scenario publishes Agent Skills that work through the **Scenario MCP
  server** (github.com/scenario-labs/skills; revision in `docs/upstream.md`).

Not checked, so not written here: exact model IDs, request and response
schemas for each model, prices, credit rules, and MCP tool names. Look them
up in the current docs before building anything.

## Rules for a future integration

1. **An MCP connector is not Python access.** A Scenario MCP server added to
   an agent host (Ghost Code, an IDE, a chat app) gives tools to *that agent*.
   It does not give this Python package any access. A Python provider would
   need its own credentials, read from the environment, never from a brief.
2. **Discover before running.** List the models and read each model's input
   schema and required permissions from the API at run time. Never hard-code
   a guessed model ID or parameter.
3. **Paid calls need explicit authorization.** Get a price estimate first and
   show it to the person. A human approves that exact estimate.
4. **A changed payload needs a new estimate and a new approval.** Store a hash
   of the payload with the approval and refuse to submit if it differs.
5. **No cosmetic bypass.** A field such as `"approved": true` in a brief or a
   config file is not approval. The kit must not accept one.
6. **Never retry an ambiguous paid submission blindly.** If a submit times
   out or the answer is lost, look up the job first (reconcile). Retry only
   when it is certain no job was created.
7. **Record real cost** from the provider's own response, never an estimate
   left in place.
8. **No secrets in output.** API keys and signed download URLs must never be
   written to `manifest.json`, `report.md` or logs.
9. **No automatic downloads.** Fetching a result is an explicit step, with
   the destination checked by the same safe-path rules as the run folder.
10. **Unsupported means refused.** Anything the kit cannot do for real exits
    2 with a clear message, never a pretend success.

## Until then

Use the Scenario MCP tools in your agent host by hand, then bring the
resulting GLB to the `ghost-game-ready` and `ghost-godot-drop` skills for
checks. The kit cannot verify where such a file came from.
