"""Manifest validation: tampering, missing files, unsafe paths, dishonest statuses."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

import pytest

from ghost_3d_kit.cli import main
from ghost_3d_kit.paths import is_safe_relpath

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture()
def run_dir(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    brief = tmp_path / "brief.json"
    brief.write_text((ROOT / "examples" / "treasure-chest.json").read_text())
    assert main(["run", str(brief), "--provider", "mock"]) == 0
    return tmp_path / "out" / "treasure-chest"


def load(run_dir: Path) -> dict:
    return json.loads((run_dir / "manifest.json").read_text())


def save(run_dir: Path, m: dict) -> None:
    (run_dir / "manifest.json").write_text(json.dumps(m))


def validate(run_dir: Path) -> int:
    return main(["validate", str(run_dir / "manifest.json")])


def test_clean_run_validates(run_dir):
    assert validate(run_dir) == 0


def test_tampered_artifact_fails(run_dir, capsys):
    with open(run_dir / "mock-artifact.json", "a") as f:
        f.write("x")
    assert validate(run_dir) == 1
    assert "SHA-256 mismatch" in capsys.readouterr().err


def test_same_size_tamper_fails(run_dir):
    p = run_dir / "report.md"
    data = bytearray(p.read_bytes())
    data[0] = ord("X") if data[0] != ord("X") else ord("Y")
    p.write_bytes(bytes(data))
    assert validate(run_dir) == 1


def test_missing_artifact_fails(run_dir, capsys):
    (run_dir / "report.md").unlink()
    assert validate(run_dir) == 1
    assert "missing" in capsys.readouterr().err


@pytest.mark.parametrize("bad", ["../x", "/etc/passwd", "a/../../b", "", "a\\b", "C:/x"])
def test_unsafe_paths_rejected(bad):
    assert not is_safe_relpath(bad)


@pytest.mark.parametrize("good", ["report.md", "mesh/chest.glb"])
def test_safe_paths_allowed(good):
    assert is_safe_relpath(good)


def test_traversal_path_in_manifest_fails(run_dir, tmp_path):
    outside = tmp_path / "outside.txt"
    outside.write_text("secret")
    m = load(run_dir)
    m["artifacts"][0]["path"] = "../../outside.txt"
    m["artifacts"][0]["sha256"] = hashlib.sha256(b"secret").hexdigest()
    m["artifacts"][0]["bytes"] = 6
    save(run_dir, m)
    assert validate(run_dir) == 1


@pytest.mark.skipif(not hasattr(os, "symlink"), reason="no symlinks")
def test_symlink_escape_fails(run_dir, tmp_path):
    outside = tmp_path / "outside.txt"
    outside.write_bytes((run_dir / "mock-artifact.json").read_bytes())
    (run_dir / "mock-artifact.json").unlink()
    os.symlink(outside, run_dir / "mock-artifact.json")
    assert validate(run_dir) == 1


def test_mock_cannot_claim_ready(run_dir):
    m = load(run_dir)
    m["readiness"] = "pass"
    save(run_dir, m)
    assert validate(run_dir) == 1


def test_geometric_pass_without_evidence_fails(run_dir):
    m = load(run_dir)
    for c in m["checks"]:
        if c["id"] == "triangle_count":
            c["status"] = "passed"
            c.pop("skip_reason", None)
            c["evidence"] = {"triangles": 10}
    save(run_dir, m)
    assert validate(run_dir) == 1


def test_unknown_status_value_fails(run_dir):
    m = load(run_dir)
    m["checks"][0]["status"] = "ok"
    save(run_dir, m)
    assert validate(run_dir) == 1


def test_manifest_listing_itself_fails(run_dir):
    m = load(run_dir)
    m["artifacts"].append(dict(m["artifacts"][0], path="manifest.json"))
    save(run_dir, m)
    assert validate(run_dir) == 1


def test_broken_manifest_json_exit_2(run_dir):
    (run_dir / "manifest.json").write_text("{nope")
    assert validate(run_dir) == 2


def test_missing_manifest_exit_2(tmp_path):
    assert main(["validate", str(tmp_path / "manifest.json")]) == 2


def test_doctor_ok_without_blender(monkeypatch, capsys):
    monkeypatch.setenv("PATH", "")
    assert main(["doctor"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["blender"]["path"] is None
