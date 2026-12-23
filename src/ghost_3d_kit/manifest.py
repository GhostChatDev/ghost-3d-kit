"""Versioned run manifest: build it and validate it (structure, files, hashes, honesty)."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

from . import __version__
from .brief import brief_sha256, load_json, validate_brief
from .errors import KitError
from .glb import inspect_glb
from .paths import is_safe_relpath, resolve_inside

MANIFEST_VERSION = 1
STATUSES = ("passed", "failed", "skipped", "mocked", "unknown")
READINESS = ("pass", "fail", "unverified")
MODES = ("mock", "live")
GEOMETRIC_CHECKS = ("triangle_count", "bounds", "uv_layers", "materials")
TOP_KEYS = ("manifest_version", "tool", "asset_id", "brief", "brief_sha256", "provider",
            "execution_mode", "artifacts", "checks", "pricing", "readiness", "readiness_reason")
ARTIFACT_KEYS = ("path", "kind", "label", "bytes", "sha256")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def artifact_entry(run_dir: Path, rel: str, kind: str, label: str) -> dict[str, Any]:
    path = resolve_inside(run_dir, rel)
    return {"path": rel, "kind": kind, "label": label,
            "bytes": path.stat().st_size, "sha256": sha256_file(path)}


def build_manifest(brief: dict, provider: str, mode: str, artifacts: list[dict],
                   checks: list[dict], pricing: dict, readiness: str, reason: str) -> dict:
    return {
        "manifest_version": MANIFEST_VERSION,
        "tool": {"name": "ghost-3d-kit", "version": __version__},
        "asset_id": brief["asset_id"],
        "brief": brief,
        "brief_sha256": brief_sha256(brief),
        "provider": provider,
        "execution_mode": mode,
        "artifacts": artifacts,
        "checks": checks,
        "pricing": pricing,
        "readiness": readiness,
        "readiness_reason": reason,
    }


def _validate_artifacts(m: dict, run_dir: Path, errors: list[str]) -> dict[str, dict]:
    """Check every listed file. Returns what each GLB file itself says, by path."""
    kinds: dict[str, str] = {}
    arts = m.get("artifacts")
    if not isinstance(arts, list) or not arts:
        errors.append("artifacts: must be a non-empty list")
        return {}
    glbs: dict[str, dict] = {}
    for i, a in enumerate(arts):
        where = f"artifacts[{i}]"
        if not isinstance(a, dict) or set(a) != set(ARTIFACT_KEYS):
            errors.append(f"{where}: must have exactly the keys {', '.join(ARTIFACT_KEYS)}")
            continue
        rel = a["path"]
        if not is_safe_relpath(rel):
            errors.append(f"{where}.path: unsafe path {rel!r}")
            continue
        if rel in kinds:
            errors.append(f"{where}.path: duplicate artifact {rel!r}")
            continue
        if rel == "manifest.json":
            errors.append(f"{where}.path: the manifest must not list itself")
            continue
        kinds[rel] = a["kind"]
        try:
            path = resolve_inside(run_dir, rel)
        except ValueError as exc:
            errors.append(f"{where}.path: {exc}")
            continue
        if not path.exists():
            errors.append(f"{where}: missing artifact {rel!r}")
            continue
        if not path.is_file():
            errors.append(f"{where}: {rel!r} is not a regular file")
            continue
        size = path.stat().st_size
        if a["bytes"] != size:
            errors.append(f"{where}: size mismatch for {rel!r} "
                          f"(manifest {a['bytes']}, file {size})")
        if a["sha256"] != sha256_file(path):
            errors.append(f"{where}: SHA-256 mismatch for {rel!r} (file was changed)")
        if a["kind"] == "glb":
            glbs[rel] = {}
            try:
                glbs[rel] = inspect_glb(path)
            except ValueError as exc:
                errors.append(f"{where}: {rel!r} is not a usable GLB: {exc}")
        elif rel.lower().endswith((".glb", ".gltf")):
            errors.append(f"{where}: {rel!r} looks like a 3D file but its kind is {a['kind']!r}")
    return glbs


def _compare_with_glb(cid: str, status: str, evidence: dict, brief: dict, glb: dict) -> str | None:
    """Do the numbers in a geometric check match the file? Returns the problem, if any."""
    if cid == "triangle_count":
        if evidence.get("triangles") != glb["triangles"]:
            return f"evidence says {evidence.get('triangles')!r} triangles, the file has " \
                   f"{glb['triangles']}"
        limit = brief.get("max_triangles")
        fits = isinstance(limit, int) and glb["triangles"] <= limit
        if (status == "passed") != fits:
            return f"status {status!r} does not match {glb['triangles']} triangles with a " \
                   f"limit of {limit!r}"
    if cid == "uv_layers":
        for key in ("mesh_count", "meshes_with_uvs"):
            if evidence.get(key) != glb[key]:
                return f"evidence says {key} {evidence.get(key)!r}, the file has {glb[key]}"
    if cid == "materials" and evidence.get("materials") != glb["materials"]:
        return "the materials in the evidence are not the ones in the file"
    return None


def _validate_checks(m: dict, glbs: dict[str, dict], errors: list[str]) -> list[dict]:
    checks = m.get("checks")
    if not isinstance(checks, list) or not checks:
        errors.append("checks: must be a non-empty list")
        return []
    seen: set[str] = set()
    good: list[dict] = []
    for i, c in enumerate(checks):
        where = f"checks[{i}]"
        if not isinstance(c, dict) or not isinstance(c.get("id"), str):
            errors.append(f"{where}: must be an object with a string id")
            continue
        cid, status = c["id"], c.get("status")
        if cid in seen:
            errors.append(f"{where}: duplicate check id {cid!r}")
        seen.add(cid)
        if status not in STATUSES:
            errors.append(f"{where} ({cid}): status must be one of {', '.join(STATUSES)}")
            continue
        evidence = c.get("evidence")
        if status in ("passed", "failed", "mocked") and not (isinstance(evidence, dict)
                                                             and evidence):
            errors.append(f"{where} ({cid}): status {status!r} needs non-empty evidence")
        if status == "skipped" and not (isinstance(c.get("skip_reason"), str)
                                        and c["skip_reason"].strip()):
            errors.append(f"{where} ({cid}): skipped checks need a skip_reason")
        if cid in GEOMETRIC_CHECKS and status in ("passed", "failed"):
            src = evidence.get("measured_from") if isinstance(evidence, dict) else None
            src = src if isinstance(src, str) else None
            if m.get("execution_mode") != "live" or src not in glbs:
                errors.append(f"{where} ({cid}): geometric check marked {status!r} without "
                              "measurements from a listed GLB artifact in a live run")
            elif glbs[src] and (problem := _compare_with_glb(
                    cid, status, evidence, m.get("brief") or {}, glbs[src])):
                errors.append(f"{where} ({cid}): {problem}")
        good.append(c)
    return good


def _validate_readiness(m: dict, checks: list[dict], glbs: dict[str, dict],
                        errors: list[str]) -> None:
    readiness, mode = m.get("readiness"), m.get("execution_mode")
    if readiness not in READINESS:
        errors.append(f"readiness: must be one of {', '.join(READINESS)}")
        return
    statuses = [c["status"] for c in checks]
    if mode == "mock":
        if readiness != "unverified":
            errors.append("readiness: a mock run must be 'unverified'")
        if glbs:
            errors.append("artifacts: a mock run must not contain a GLB")
        if "passed" in statuses and any(c["status"] == "passed" and c["id"] != "brief_valid"
                                        for c in checks):
            errors.append("checks: a mock run may only pass brief_valid")
    if readiness == "pass":
        geo = {c["id"]: c["status"] for c in checks if c["id"] in GEOMETRIC_CHECKS}
        if (mode != "live" or any(s in ("failed", "mocked", "unknown") for s in statuses)
                or any(geo.get(g) != "passed" for g in GEOMETRIC_CHECKS)):
            errors.append("readiness: 'pass' needs a live run with every geometric check "
                          "passed and no failed, mocked or unknown checks")
    if readiness == "fail" and "failed" not in statuses:
        errors.append("readiness: 'fail' but no check failed")
    if readiness != "fail" and "failed" in statuses:
        errors.append("readiness: a check failed, so readiness must be 'fail'")


def validate_manifest_data(m: Any, run_dir: Path) -> list[str]:
    if not isinstance(m, dict):
        return ["manifest must be a JSON object"]
    errors: list[str] = []
    missing = [k for k in TOP_KEYS if k not in m]
    extra = sorted(set(m) - set(TOP_KEYS))
    if missing:
        errors.append(f"missing keys: {', '.join(missing)}")
    if extra:
        errors.append(f"unknown keys: {', '.join(extra)}")
    if m.get("manifest_version") != MANIFEST_VERSION:
        errors.append(f"manifest_version: unsupported (expected {MANIFEST_VERSION})")
    if m.get("execution_mode") not in MODES:
        errors.append(f"execution_mode: must be one of {', '.join(MODES)}")
    try:
        brief = validate_brief(m.get("brief"))
        if m.get("brief_sha256") != brief_sha256(brief):
            errors.append("brief_sha256: does not match the brief (brief was changed)")
        if m.get("asset_id") != brief["asset_id"]:
            errors.append("asset_id: does not match the brief")
        if m.get("provider") != brief["generation"]["provider"]:
            errors.append("provider: does not match the brief")
    except KitError as exc:
        errors += [f"brief: {msg}" for msg in exc.messages]
    if m.get("provider") == "mock" and m.get("execution_mode") != "mock":
        errors.append("execution_mode: the mock provider must run in 'mock' mode")
    pricing = m.get("pricing")
    if not isinstance(pricing, dict) or pricing.get("paid_calls") != 0:
        errors.append("pricing: this release makes no paid calls; paid_calls must be 0")
    glbs = _validate_artifacts(m, run_dir, errors)
    checks = _validate_checks(m, glbs, errors)
    _validate_readiness(m, checks, glbs, errors)
    return errors


def validate_manifest(path: Path) -> dict:
    path = Path(path)
    if path.is_symlink():
        raise KitError(1, [f"manifest {path} is a symlink; refusing to follow it"])
    data = load_json(path, "manifest")
    errors = validate_manifest_data(data, path.parent)
    if errors:
        raise KitError(1, errors)
    return data
