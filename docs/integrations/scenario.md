# Scenario Integration Boundary

Live Scenario execution is **not implemented** in this release of `ghost-3d-kit`. Passing `--provider scenario` or setting `"provider": "scenario"` in a brief fails closed before any network request is made.

This document defines the safety, architectural, and verification rules that any future Scenario integration must follow.

## 1. Verified facts vs. unavailable details

- **No invented APIs:** Do not hardcode guessed Scenario REST endpoints, model identifiers, parameter schemas, or per-job pricing into Python code or tests.
- **Host MCP ≠ Python runtime access:** Even if an AI coding agent host has a Scenario MCP connector configured in its own chat environment, a standalone Python subprocess (`python -m ghost_3d_kit ...`) does **not** inherit that MCP channel automatically.
- **Documentation disclosure:** Live network fetches to external Scenario documentation were not required or executed inside the offline test suite. See `docs/upstream.md` for source provenance and verification boundaries.

## 2. Required architecture for a future Scenario adapter

Before enabling `--provider scenario`, the adapter must implement four distinct phases:

1. **Capability and schema discovery:**
   - Query the configured model or tool schema first to verify that requested brief settings (`output_format`, `texture_size`, `max_triangles`, `require_rig`) are supported by the target generator.
   - Check that required credentials exist in the environment without printing or logging them. Never ask a user to paste raw API keys into chat logs.
2. **Price estimation and quote binding:**
   - Request a cost quote for the exact normalized payload before starting generation.
   - Bind the quote to a SHA-256 digest of the normalized generation parameters (`brief_digest` + provider options).
3. **Explicit user authorization:**
   - Stop and present the quote, model ID, and payload digest to the user for approval.
   - **No cosmetic bypass:** Setting `"allow_paid": true` or adding `"approved": true` inside a brief JSON file is **never** sufficient authorization to spend money. If the brief or payload changes after a quote is approved, the adapter must invalidate the approval and request a new quote.
4. **Reconciliation on timeout or ambiguous error:**
   - Never assume a paid job failed merely because an HTTP response timed out or the connection dropped.
   - Record the pending job attempt in the run directory (`status: "unknown"`) and query job status / reconcile before retrying. Never auto-retry a paid job creation call in a loop.

## 3. Security and report hygiene

- **Secret and URL redaction:** Never write API keys, bearer tokens, or temporary signed asset download URLs (query strings containing signatures or tokens) into `manifest.json` or `report.md`.
- **Untrusted downloads:** Treat any downloaded mesh or texture archive as untrusted data. Verify file size limits, reject archive path traversal, and run geometric inspection in an isolated step before marking checks `passed`.
- **Fail closed:** Whenever credentials, quotes, or verification tools are missing, exit with code `2` and leave `readiness` as `unverified` or `fail`.
