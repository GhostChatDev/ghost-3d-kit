"""Deterministic pipeline plan. Pure function of the brief: no files, no probing."""

from __future__ import annotations

from typing import Any

from . import __version__
from .brief import brief_sha256

PLAN_VERSION = 1


def unsupported_requirements(brief: dict[str, Any]) -> list[str]:
    provider = brief["generation"]["provider"]
    out: list[str] = []
    if brief["target_engine"] != "godot":
        out.append(f"target_engine {brief['target_engine']!r}: only 'godot' handoff is "
                   "implemented in this release")
    if provider == "scenario":
        out.append("generation.provider 'scenario': live Scenario execution is not "
                   "implemented in this release (see docs/integrations/scenario.md)")
    if brief["generation"]["allow_paid"]:
        out.append("generation.allow_paid: paid generation is not supported by this release")
    if brief["require_rig"]:
        out.append("require_rig: no built-in provider can create or verify a rig")
    if brief["animation_clips"]:
        out.append("animation_clips: no built-in provider can create or verify animation")
    return out


def build_plan(brief: dict[str, Any]) -> dict[str, Any]:
    provider = brief["generation"]["provider"]
    asset_id = brief["asset_id"]
    unsupported = unsupported_requirements(brief)
    tools = {"mock": [], "blender": ["blender"], "scenario": ["scenario-api"]}[provider]
    steps = [
        {"id": "validate_brief", "description": "Strictly validate the brief (done)."},
    ]
    if provider == "mock":
        steps.append({"id": "mock_generate", "description":
                      "Write a labeled mock artifact (JSON, not a mesh). No GLB is created."})
    elif provider == "blender":
        steps += [
            {"id": "blender_generate", "description":
             "Run local Blender in background mode to build a procedural prop and export GLB."},
            {"id": "blender_inspect", "description":
             "Measure evaluated triangles, bounds, materials and UV layers in Blender."},
        ]
    else:
        steps.append({"id": "scenario_generate", "description":
                      "Not implemented: fails closed."})
    steps += [
        {"id": "write_report", "description": "Write report.md with honest check statuses."},
        {"id": "write_manifest", "description":
         "Write manifest.json with artifact sizes and SHA-256 hashes."},
        {"id": "validate_manifest", "description":
         f"Run: python -m ghost_3d_kit validate out/{asset_id}/manifest.json"},
    ]
    return {
        "plan_version": PLAN_VERSION,
        "tool_version": __version__,
        "asset_id": asset_id,
        "brief_sha256": brief_sha256(brief),
        "provider": provider,
        "execution_mode": "mock" if provider == "mock" else "live",
        "required_tools": tools,
        "unsupported": unsupported,
        "executable": not unsupported,
        "executable_note": (
            "executable means the plan has no unsupported requirements; required tools "
            "are not probed here (run doctor)."),
        "output_dir": f"out/{asset_id}",
        "paid_calls": 0,
        "steps": steps,
        "readiness_if_run": "unverified" if provider == "mock" else "depends on measured checks",
    }
