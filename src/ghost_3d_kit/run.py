"""Execute a run: offline mock provider, or explicitly selected local Blender."""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from .brief import canonical_json, load_brief
from .errors import KitError
from .glb import inspect_glb
from .manifest import artifact_entry, build_manifest
from .paths import resolve_inside
from .plan import build_plan, unsupported_requirements

MOCK_NOTE = ("MOCK OUTPUT - NOT A 3D ASSET. Written offline by the mock provider to exercise "
             "the pipeline. It contains no geometry and proves nothing about a real mesh.")
NO_PAID = {"status": "not_applicable", "paid_calls": 0, "estimated_cost": None,
           "note": "No paid provider was called."}
BLENDER_TIMEOUT_S = 300
GEO_SKIP = "no mesh exists in a mock run; geometry was not measured"


def _prepare_out_dir(out_root: Path, asset_id: str) -> Path:
    out_root = Path(out_root)
    if out_root.is_symlink():
        raise KitError(2, [f"output folder {out_root} is a symlink; refusing to write"])
    out_root.mkdir(parents=True, exist_ok=True)
    try:
        run_dir = resolve_inside(out_root, asset_id)
    except ValueError as exc:
        raise KitError(2, [str(exc)]) from None
    if run_dir.exists() or run_dir.is_symlink():
        raise KitError(2, [f"run folder {run_dir} already exists; refusing to overwrite. "
                           "Move or delete it first, or pass another --out."])
    return run_dir


def _write(run_dir: Path, rel: str, text: str) -> None:
    path = resolve_inside(run_dir, rel)
    with open(path, "x", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def _report(manifest: dict[str, Any]) -> str:
    lines = [f"# Ghost 3D Kit run report: {manifest['asset_id']}", "",
             f"- Provider: `{manifest['provider']}` ({manifest['execution_mode']} mode)",
             f"- Readiness: **{manifest['readiness']}** - {manifest['readiness_reason']}",
             f"- Paid calls: {manifest['pricing']['paid_calls']}", ""]
    if manifest["execution_mode"] == "mock":
        lines += ["> This is a MOCK run. No 3D mesh or GLB was created. Nothing here is "
                  "production-ready.", ""]
    lines += ["## Checks", "", "| Check | Status | Evidence or reason |", "|---|---|---|"]
    for c in manifest["checks"]:
        detail = c.get("skip_reason") or canonical_json(c.get("evidence", {}))
        lines.append(f"| {c['id']} | {c['status']} | {detail.replace('|', '/')} |")
    lines += ["", "## Artifacts", ""]
    for a in manifest["artifacts"]:
        lines.append(f"- `{a['path']}` ({a['kind']}, {a['bytes']} bytes, "
                     f"sha256 `{a['sha256']}`) - {a['label']}")
    lines += ["", "Exit code 0 means the run completed. It does not certify that the asset "
              "is production-ready. Import and inspect it in Godot yourself "
              "(docs/godot-handoff.md).", ""]
    return "\n".join(lines)


def _common_checks(brief: dict) -> list[dict]:
    return [{"id": "brief_valid", "status": "passed",
             "evidence": {"validator": "ghost_3d_kit.brief", "schema_version": 1}}]


def _mock(brief: dict, run_dir: Path) -> dict:
    rel = "mock-artifact.json"
    payload = {"mock": True, "label": MOCK_NOTE, "asset_id": brief["asset_id"],
               "provider": "mock", "requested_format": brief["output_format"],
               "contains_geometry": False}
    _write(run_dir, rel, json.dumps(payload, indent=2, sort_keys=True) + "\n")
    checks = _common_checks(brief) + [
        {"id": "mock_generation", "status": "mocked",
         "evidence": {"artifact": rel, "contains_geometry": False}},
    ] + [{"id": g, "status": "skipped", "skip_reason": GEO_SKIP}
         for g in ("triangle_count", "bounds", "uv_layers", "materials")] + [
        {"id": "godot_import", "status": "skipped",
         "skip_reason": "Godot was not run; import must be checked by hand"},
    ]
    arts = [artifact_entry(run_dir, rel, "mock", "MOCK - not a 3D asset")]
    return build_manifest(brief, "mock", "mock", arts, checks, NO_PAID, "unverified",
                          "mock run: no real asset was generated or measured")


def find_blender() -> str | None:
    return shutil.which("blender")


def blender_version(exe: str) -> str | None:
    try:
        out = subprocess.run([exe, "--version"], capture_output=True, text=True,
                             timeout=60, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None
    first = out.stdout.strip().splitlines()[:1]
    return first[0].strip() if first and out.returncode == 0 else None


def _blender(brief: dict, run_dir: Path) -> dict:
    exe = find_blender()
    if not exe:
        raise KitError(2, ["provider 'blender' selected but no 'blender' executable is on "
                           "PATH. Install Blender yourself or use --provider mock."])
    version = blender_version(exe) or "unknown"
    script = Path(__file__).with_name("blender") / "chest.py"
    rel, info_rel = f"{brief['asset_id']}.glb", "blender-inspection.json"
    with tempfile.TemporaryDirectory() as tmp:
        glb_tmp, info_tmp = Path(tmp) / "out.glb", Path(tmp) / "info.json"
        cmd = [exe, "--background", "--factory-startup", "--python", str(script), "--",
               str(glb_tmp), str(info_tmp)]
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True,
                                  timeout=BLENDER_TIMEOUT_S, check=False)
        except subprocess.TimeoutExpired:
            raise KitError(1, [f"Blender timed out after {BLENDER_TIMEOUT_S}s"]) from None
        if proc.returncode != 0 or not glb_tmp.exists() or not info_tmp.exists():
            tail = (proc.stderr or proc.stdout)[-800:]
            raise KitError(1, [f"Blender run failed (exit {proc.returncode}): {tail}"])
        info = json.loads(info_tmp.read_text(encoding="utf-8"))
        try:
            exported = inspect_glb(glb_tmp)
        except ValueError as exc:
            raise KitError(1, [f"Blender wrote an unusable GLB: {exc}"]) from None
        if exported["triangles"] != info["triangles_evaluated"]:
            raise KitError(1, [f"the GLB has {exported['triangles']} triangles but Blender "
                               f"measured {info['triangles_evaluated']}"])
        run_dir.mkdir()
        shutil.copyfile(glb_tmp, resolve_inside(run_dir, rel))
    info["blender_version"] = version
    _write(run_dir, info_rel, json.dumps(info, indent=2, sort_keys=True) + "\n")
    tris = info["triangles_evaluated"]
    geo_ev = {"measured_from": rel, "blender_version": version}
    checks = _common_checks(brief) + [
        {"id": "triangle_count", "status": "passed" if tris <= brief["max_triangles"]
         else "failed", "evidence": {**geo_ev, "triangles": tris,
                                     "max_triangles": brief["max_triangles"]}},
        {"id": "bounds", "status": "passed" if all(d > 0 for d in info["dimensions"])
         else "failed", "evidence": {**geo_ev, "dimensions_m": info["dimensions"],
                                     "bounds_min": info["bounds_min"],
                                     "bounds_max": info["bounds_max"]}},
        {"id": "uv_layers", "status": "passed" if (info["meshes_with_uvs"] ==
                                                   info["mesh_count"] or
                                                   not brief["require_uvs"]) else "failed",
         "evidence": {**geo_ev, "mesh_count": info["mesh_count"],
                      "meshes_with_uvs": info["meshes_with_uvs"],
                      "note": "UV layers exist; UV quality was not judged"}},
        {"id": "materials", "status": "passed" if info["materials"] else "failed",
         "evidence": {**geo_ev, "materials": info["materials"]}},
        {"id": "textures", "status": "skipped",
         "skip_reason": f"no image textures are made; texture_size {brief['texture_size']} "
                        "is unverified"},
        {"id": "godot_import", "status": "skipped",
         "skip_reason": "Godot was not run; import must be checked by hand"},
    ]
    failed = any(c["status"] == "failed" for c in checks)
    arts = [artifact_entry(run_dir, rel, "glb", "procedural mesh exported by local Blender"),
            artifact_entry(run_dir, info_rel, "inspection", "measurements taken in Blender")]
    return build_manifest(brief, "blender", "live", arts, checks, NO_PAID,
                          "fail" if failed else "unverified",
                          "a measured check failed" if failed else
                          "measured checks passed; textures and Godot import are unverified")


def execute_run(brief_path: Path, provider: str, out_root: Path) -> tuple[Path, dict]:
    brief = load_brief(brief_path)
    if provider != brief["generation"]["provider"]:
        raise KitError(2, [f"--provider {provider} does not match the brief's "
                           f"generation.provider {brief['generation']['provider']!r}"])
    problems = unsupported_requirements(brief)
    if problems:
        raise KitError(2, ["unsupported operation, nothing was run:"] + problems)
    build_plan(brief)
    run_dir = _prepare_out_dir(out_root, brief["asset_id"])
    if provider == "mock":
        run_dir.mkdir()
        manifest = _mock(brief, run_dir)
    elif provider == "blender":
        manifest = _blender(brief, run_dir)
    else:  # unreachable: unsupported_requirements rejects scenario
        raise KitError(2, [f"provider {provider!r} cannot execute"])
    _write(run_dir, "report.md", _report(manifest))
    manifest["artifacts"].append(artifact_entry(run_dir, "report.md", "report",
                                                "human-readable run report"))
    _write(run_dir, "manifest.json", json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    return run_dir, manifest
