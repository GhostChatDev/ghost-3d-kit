"""Strict validation of game-asset briefs (schema_version 1)."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from .errors import KitError

SCHEMA_VERSION = 1
ASSET_ID_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?$")
CLIP_RE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_-]{0,63}$")
ENGINES = ("godot",)
FORMATS = ("glb",)
PROVIDERS = ("mock", "blender", "scenario")
MAX_TRIANGLES_LIMIT = 2_000_000
TEXTURE_MIN, TEXTURE_MAX = 64, 8192

TOP_FIELDS = {
    "schema_version": int,
    "asset_id": str,
    "description": str,
    "target_engine": str,
    "output_format": str,
    "max_triangles": int,
    "texture_size": int,
    "require_uvs": bool,
    "require_rig": bool,
    "animation_clips": list,
    "generation": dict,
}
GENERATION_FIELDS = {"provider": str, "allow_paid": bool}
TYPE_NAMES = {int: "integer", str: "string", bool: "boolean", list: "array", dict: "object"}


def _type_ok(value: Any, expected: type) -> bool:
    # bool is a subclass of int in Python: reject True/False where an integer is expected
    # and reject 0/1 where a boolean is expected.
    if expected is int:
        return isinstance(value, int) and not isinstance(value, bool)
    if expected is bool:
        return isinstance(value, bool)
    return isinstance(value, expected)


def _no_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key, value in pairs:
        if key in out:
            raise ValueError(f"duplicate key {key!r}")
        out[key] = value
    return out


def load_json(path: Path, what: str) -> Any:
    try:
        text = Path(path).read_text(encoding="utf-8")
    except FileNotFoundError:
        raise KitError(2, [f"{what} not found: {path}"]) from None
    except (OSError, UnicodeDecodeError) as exc:
        raise KitError(2, [f"cannot read {what} {path}: {exc.__class__.__name__}"]) from None
    try:
        return json.loads(text, object_pairs_hook=_no_duplicates)
    except json.JSONDecodeError as exc:
        raise KitError(
            2, [f"{what} is not valid JSON: {exc.msg} (line {exc.lineno}, column {exc.colno})"]
        ) from None
    except ValueError as exc:
        raise KitError(2, [f"{what} is not valid JSON: {exc}"]) from None


def _check_fields(obj: dict, spec: dict, prefix: str, errors: list[str]) -> None:
    for key in sorted(set(obj) - set(spec)):
        errors.append(f"{prefix}{key}: unknown field (allowed: {', '.join(spec)})")
    for key, expected in spec.items():
        if key not in obj:
            errors.append(f"{prefix}{key}: missing required field")
        elif not _type_ok(obj[key], expected):
            got = type(obj[key]).__name__
            errors.append(f"{prefix}{key}: must be a {TYPE_NAMES[expected]}, got {got}")


def validate_brief(data: Any) -> dict[str, Any]:
    """Return a normalized copy of the brief or raise KitError(2, errors)."""
    if not isinstance(data, dict):
        raise KitError(2, ["brief must be a JSON object"])
    errors: list[str] = []
    _check_fields(data, TOP_FIELDS, "", errors)
    gen = data.get("generation")
    if isinstance(gen, dict):
        _check_fields(gen, GENERATION_FIELDS, "generation.", errors)

    def ok(key: str) -> bool:
        return key in data and _type_ok(data[key], TOP_FIELDS[key])

    if ok("schema_version") and data["schema_version"] != SCHEMA_VERSION:
        errors.append(f"schema_version: unsupported version {data['schema_version']} "
                      f"(supported: {SCHEMA_VERSION})")
    if ok("asset_id") and not ASSET_ID_RE.match(data["asset_id"]):
        errors.append("asset_id: must be 1-64 chars of lowercase letters, digits and inner "
                      "hyphens (no dots, slashes, spaces or leading/trailing hyphen)")
    if ok("description"):
        n = len(data["description"].strip())
        if n < 10 or n > 2000:
            errors.append("description: must be 10-2000 characters of text")
    if ok("target_engine") and data["target_engine"] not in ENGINES:
        errors.append(f"target_engine: unsupported {data['target_engine']!r} "
                      f"(supported: {', '.join(ENGINES)})")
    if ok("output_format") and data["output_format"] not in FORMATS:
        errors.append(f"output_format: unsupported {data['output_format']!r} "
                      f"(supported: {', '.join(FORMATS)})")
    if ok("max_triangles") and not 1 <= data["max_triangles"] <= MAX_TRIANGLES_LIMIT:
        errors.append(f"max_triangles: must be between 1 and {MAX_TRIANGLES_LIMIT}")
    if ok("texture_size"):
        t = data["texture_size"]
        if not (TEXTURE_MIN <= t <= TEXTURE_MAX and t & (t - 1) == 0):
            errors.append(f"texture_size: must be a power of two from {TEXTURE_MIN} "
                          f"to {TEXTURE_MAX}")
    if ok("animation_clips"):
        clips = data["animation_clips"]
        for i, clip in enumerate(clips):
            if not isinstance(clip, str) or not CLIP_RE.match(clip):
                errors.append(f"animation_clips[{i}]: must be a name of 1-64 letters, "
                              "digits, '_' or '-'")
        if len(clips) > 64:
            errors.append("animation_clips: at most 64 clips")
        if len({c for c in clips if isinstance(c, str)}) != len(clips):
            errors.append("animation_clips: clip names must be unique")
        if clips and ok("require_rig") and data["require_rig"] is False:
            errors.append("animation_clips: animation clips need require_rig: true")
    if isinstance(gen, dict):
        prov = gen.get("provider")
        if isinstance(prov, str) and prov not in PROVIDERS:
            errors.append(f"generation.provider: unknown provider {prov!r} "
                          f"(known: {', '.join(PROVIDERS)})")
        if prov in ("mock", "blender") and gen.get("allow_paid") is True:
            errors.append(f"generation.allow_paid: provider {prov!r} is local and never "
                          "paid; set allow_paid to false")
    if errors:
        raise KitError(2, errors)
    return normalize(data)


def normalize(data: dict[str, Any]) -> dict[str, Any]:
    out = {k: data[k] for k in TOP_FIELDS}
    out["description"] = data["description"].strip()
    out["animation_clips"] = list(data["animation_clips"])
    out["generation"] = {k: data["generation"][k] for k in GENERATION_FIELDS}
    return out


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def brief_sha256(brief: dict[str, Any]) -> str:
    return hashlib.sha256(canonical_json(brief).encode("utf-8")).hexdigest()


def load_brief(path: Path) -> dict[str, Any]:
    return validate_brief(load_json(path, "brief"))
