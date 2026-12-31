"""End-to-end tests through the real CLI entry point (offline, no Blender needed)."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from ghost_3d_kit.cli import main

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = json.loads((ROOT / "examples" / "treasure-chest.json").read_text())


@pytest.fixture()
def ws(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    return tmp_path


def write_brief(ws: Path, data, name: str = "brief.json") -> str:
    p = ws / name
    p.write_text(data if isinstance(data, str) else json.dumps(data))
    return str(p)


def brief(**changes):
    b = copy.deepcopy(EXAMPLE)
    for k, v in changes.items():
        if v is _DROP:
            b.pop(k)
        else:
            b[k] = v
    return b


_DROP = object()


def run_mock(ws: Path) -> Path:
    assert main(["run", write_brief(ws, EXAMPLE), "--provider", "mock"]) == 0
    return ws / "out" / "treasure-chest"


# ---- brief validation -------------------------------------------------------

def test_example_plan_ok_and_deterministic(ws, capsys):
    path = write_brief(ws, EXAMPLE)
    assert main(["plan", path]) == 0
    first = capsys.readouterr().out
    assert main(["plan", path]) == 0
    assert capsys.readouterr().out == first
    plan = json.loads(first)
    assert plan["executable"] is True
    assert plan["readiness_if_run"] == "unverified"
    assert plan["paid_calls"] == 0


def test_plan_writes_nothing(ws):
    main(["plan", write_brief(ws, EXAMPLE)])
    assert sorted(p.name for p in ws.iterdir()) == ["brief.json"]


@pytest.mark.parametrize(
    "bad",
    [
        brief(extra_field=1),
        brief(max_triangles=_DROP),
        brief(require_uvs=1),
        brief(max_triangles=True),
        brief(max_triangles="15000"),
        brief(max_triangles=0),
        brief(max_triangles=-5),
        brief(max_triangles=10**9),
        brief(texture_size=1000),
        brief(texture_size=128),
        brief(texture_size=8192),
        brief(schema_version=2),
        brief(output_format="fbx"),
        brief(target_engine="source2"),
        brief(asset_id="../escape"),
        brief(asset_id="Treasure Chest"),
        brief(asset_id="/abs"),
        brief(asset_id=""),
        brief(description=""),
        brief(animation_clips=["idle"]),
        brief(generation={"provider": "nope", "allow_paid": False}),
        brief(generation={"provider": "mock", "allow_paid": 0}),
        brief(generation={"provider": "mock"}),
        brief(generation={"provider": "mock", "allow_paid": False, "x": 1}),
        brief(generation={"provider": "mock", "allow_paid": True}),
        [1, 2],
    ],
)
def test_invalid_briefs_exit_2(ws, capsys, bad):
    assert main(["plan", write_brief(ws, bad)]) == 2
    err = capsys.readouterr().err
    assert "error" in err.lower()
    assert "Traceback" not in err


def test_invalid_json_exit_2(ws, capsys):
    assert main(["plan", write_brief(ws, "{bad")]) == 2
    assert "not valid JSON" in capsys.readouterr().err


def test_missing_brief_exit_2(ws):
    assert main(["plan", str(ws / "nope.json")]) == 2


# ---- runs ---------------------------------------------------------------------

def test_mock_run_is_labeled_and_unverified(ws):
    run_dir = run_mock(ws)
    names = sorted(p.name for p in run_dir.iterdir())
    assert names == ["manifest.json", "mock-artifact.json", "report.md"]
    assert not list(run_dir.rglob("*.glb"))
    m = json.loads((run_dir / "manifest.json").read_text())
    assert m["execution_mode"] == "mock"
    assert m["readiness"] == "unverified"
    assert m["pricing"]["paid_calls"] == 0
    geo = [c for c in m["checks"] if c["id"] in ("triangle_count", "bounds", "uv_layers")]
    assert geo and all(c["status"] == "skipped" and c["skip_reason"] for c in geo)
    assert all(c["status"] != "passed" or c["id"] not in ("triangle_count",) for c in m["checks"])
    assert "manifest.json" not in [a["path"] for a in m["artifacts"]]
    assert "MOCK" in (run_dir / "report.md").read_text()


def test_mock_run_is_deterministic(tmp_path, monkeypatch):
    outs = []
    for name in ("a", "b"):
        d = tmp_path / name
        d.mkdir()
        monkeypatch.chdir(d)
        run_dir = run_mock(d)
        outs.append({p.name: p.read_bytes() for p in run_dir.iterdir()})
    assert outs[0] == outs[1]


def test_hashes_are_correct(ws):
    import hashlib

    run_dir = run_mock(ws)
    m = json.loads((run_dir / "manifest.json").read_text())
    for a in m["artifacts"]:
        data = (run_dir / a["path"]).read_bytes()
        assert hashlib.sha256(data).hexdigest() == a["sha256"]
        assert len(data) == a["bytes"]


def test_refuses_to_overwrite(ws, capsys):
    run_dir = run_mock(ws)
    before = (run_dir / "manifest.json").read_bytes()
    assert main(["run", write_brief(ws, EXAMPLE), "--provider", "mock"]) == 2
    assert "refusing to overwrite" in capsys.readouterr().err
    assert (run_dir / "manifest.json").read_bytes() == before


def test_provider_mismatch_rejected(ws):
    assert main(["run", write_brief(ws, EXAMPLE), "--provider", "scenario"]) == 2
    assert not (ws / "out").exists()


def test_scenario_live_fails_closed(ws):
    b = brief(generation={"provider": "scenario", "allow_paid": False})
    path = write_brief(ws, b)
    assert main(["run", path, "--provider", "scenario"]) == 2
    assert not (ws / "out" / "treasure-chest" / "manifest.json").exists()


def test_non_godot_engines_valid_brief_but_unsupported_run(ws, capsys):
    for eng in ("unity", "unreal", "generic"):
        b = brief(target_engine=eng)
        p = write_brief(ws, b, f"{eng}.json")
        assert main(["plan", p]) == 0
        plan = json.loads(capsys.readouterr().out)
        assert plan["executable"] is False
        assert any("target_engine" in u for u in plan["unsupported"])
        assert main(["run", p, "--provider", "mock"]) == 2
        capsys.readouterr()



def test_failed_readiness_exits_1(ws, capsys, monkeypatch):
    """The README promises exit 1 when a check fails, for `run` and `validate`."""
    from ghost_3d_kit import cli

    failed = {"readiness": "fail", "readiness_reason": "too many triangles", "artifacts": []}
    monkeypatch.setattr(cli, "execute_run", lambda *a: (ws, failed))
    monkeypatch.setattr(cli, "validate_manifest", lambda *a: failed)
    assert main(["run", "brief.json", "--provider", "mock"]) == 1
    assert main(["validate", "manifest.json"]) == 1
