"""Command line: doctor, plan, run, validate. Exit 0 ok, 1 validation failed, 2 bad input."""

from __future__ import annotations

import argparse
import json
import platform
import sys
from pathlib import Path

from . import __version__
from .brief import PROVIDERS, load_brief
from .errors import KitError
from .manifest import validate_manifest
from .plan import build_plan
from .run import blender_version, execute_run, find_blender

DISCLAIMER = ("Note: exit code 0 means the requested operation completed. "
              "It does not certify that an asset is production-ready.")


def _dump(obj) -> None:
    print(json.dumps(obj, indent=2, sort_keys=True))


def cmd_doctor(args) -> int:
    exe = find_blender()
    info = {
        "python": platform.python_version(),
        "ghost_3d_kit": __version__,
        "providers": {
            "mock": "available (offline, labeled mock output only)",
            "blender": "available (local)" if exe else "unavailable (no 'blender' on PATH)",
            "scenario": "not implemented in this release (fails closed)",
        },
        "blender": {"path": exe, "version": blender_version(exe) if exe else None},
        "network": "not used",
    }
    _dump(info)
    return 0


def cmd_plan(args) -> int:
    _dump(build_plan(load_brief(Path(args.brief))))
    return 0


def cmd_run(args) -> int:
    run_dir, manifest = execute_run(Path(args.brief), args.provider, Path(args.out))
    print(f"Run written to {run_dir}")
    print(f"Readiness: {manifest['readiness']} ({manifest['readiness_reason']})")
    print(f"Next: python -m ghost_3d_kit validate {run_dir / 'manifest.json'}")
    print(DISCLAIMER)
    return 1 if manifest["readiness"] == "fail" else 0


def cmd_validate(args) -> int:
    m = validate_manifest(Path(args.manifest))
    print(f"Manifest valid: {len(m['artifacts'])} artifacts match their SHA-256 hashes.")
    print(f"Readiness: {m['readiness']} ({m['readiness_reason']})")
    print(DISCLAIMER)
    return 1 if m["readiness"] == "fail" else 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="ghost_3d_kit", description=DISCLAIMER)
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor", help="show versions and available providers")
    sp = sub.add_parser("plan", help="validate a brief and print a JSON plan")
    sp.add_argument("brief")
    sr = sub.add_parser("run", help="execute a run and write a manifest")
    sr.add_argument("brief")
    sr.add_argument("--provider", required=True, choices=PROVIDERS)
    sr.add_argument("--out", default="out", help="output root (default: out)")
    sv = sub.add_parser("validate", help="validate a run manifest")
    sv.add_argument("manifest")
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:  # argparse uses 2 for usage errors already
        return int(exc.code or 0)
    handlers = {"doctor": cmd_doctor, "plan": cmd_plan, "run": cmd_run,
                "validate": cmd_validate}
    try:
        return handlers[args.command](args)
    except KitError as exc:
        label = "validation failed" if exc.exit_code == 1 else "error"
        print(f"{label}:", file=sys.stderr)
        for msg in exc.messages:
            print(f"  - {msg}", file=sys.stderr)
        return exc.exit_code
