"""The GLB reader, `validate` on GLB files, and a real Blender run when `blender` is on PATH."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import struct
from pathlib import Path

import pytest

from ghost_3d_kit import run as run_module
from ghost_3d_kit.cli import main
from ghost_3d_kit.glb import inspect_glb

ROOT = Path(__file__).resolve().parents[1]
BRIEF = ROOT / "examples" / "treasure-chest-blender.json"


def document(triangles: int = 2) -> dict:
    return {
        "asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}],
        "nodes": [{"children": [1]}, {"mesh": 0}],
        "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "TEXCOORD_0": 0},
                                    "indices": 1, "material": 0}]}],
        "accessors": [{"count": 4}, {"count": triangles * 3}],
        "materials": [{"name": "Wood"}],
    }


def glb(doc) -> bytes:
    body = doc if isinstance(doc, bytes) else json.dumps(doc).encode()
    body += b" " * (-len(body) % 4)
    return struct.pack("<4sIIII", b"glTF", 2, 20 + len(body), len(body), 0x4E4F534A) + body


def test_reader_counts_what_is_in_the_file(tmp_path):
    path = tmp_path / "a.glb"
    path.write_bytes(glb(document(7)))
    assert inspect_glb(path) == {"triangles": 7, "mesh_count": 1, "meshes_with_uvs": 1,
                                 "materials": ["Wood"]}


def loop() -> dict:
    doc = document()
    doc["nodes"][1]["children"] = [0]
    return doc


@pytest.mark.parametrize("data", [
    b"", b"I am a chest, trust me", glb(document())[:-4], glb(document()) + b"more",
    glb(b"{broken"), glb(b"[]"), glb(b"\xff\xfe\xff\xfe"), glb({}), glb(loop()),
    glb({**document(), "accessors": []}), glb({**document(), "accessors": [{"count": -3}] * 2}),
    glb({**document(), "nodes": [{"mesh": 9}]}), glb(b"[" * 200_000),
    struct.pack("<4sIIII", b"glTF", 2, 20, 4_000_000_000, 0x4E4F534A),
])
def test_reader_refuses_broken_files(tmp_path, data):
    path = tmp_path / "a.glb"
    path.write_bytes(data)
    with pytest.raises(ValueError):
        inspect_glb(path)


@pytest.fixture()
def fake_blender(monkeypatch, tmp_path):
    """Replace only the Blender process, so the code around it is tested without Blender."""
    info = {"triangles_evaluated": 2, "mesh_count": 1, "meshes_with_uvs": 1,
            "materials": ["Wood"], "dimensions": [1, 1, 1], "bounds_min": [0, 0, 0],
            "bounds_max": [1, 1, 1]}
    result = {"glb": glb(document()), "info": info}

    class Done:
        returncode, stdout, stderr = 0, "Blender 0.0 (fake)", ""

    def process(cmd, **_):
        if "--version" not in cmd:
            Path(cmd[-2]).write_bytes(result["glb"])
            Path(cmd[-1]).write_text(json.dumps(result["info"]))
        return Done()

    monkeypatch.setattr(run_module, "find_blender", lambda: "blender")
    monkeypatch.setattr(run_module.subprocess, "run", process)
    monkeypatch.chdir(tmp_path)
    return result


def build() -> int:
    return main(["run", str(BRIEF), "--provider", "blender"])


RUN = Path("out/treasure-chest-blender")


def validate(change=None) -> int:
    path = RUN / "manifest.json"
    if change:
        manifest = json.loads(path.read_text())
        change(manifest)
        path.write_text(json.dumps(manifest))
    return main(["validate", str(path)])


def check(manifest: dict, name: str) -> dict:
    return next(c for c in manifest["checks"] if c["id"] == name)


def test_a_run_and_its_manifest_agree(fake_blender):
    assert build() == 0
    assert validate() == 0


def test_a_text_file_named_glb_is_refused(fake_blender, capsys):
    fake_blender["glb"] = b"I am a chest, trust me"
    assert build() == 1
    assert not RUN.exists()
    fake_blender["glb"] = glb(document())
    assert build() == 0

    def swap(manifest):  # even with a correct hash and size
        data = b"I am a chest, trust me"
        (RUN / "treasure-chest-blender.glb").write_bytes(data)
        entry = next(a for a in manifest["artifacts"] if a["kind"] == "glb")
        entry.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())

    assert validate(swap) == 1
    assert "not a usable GLB" in capsys.readouterr().err


def test_a_wrong_count_from_blender_is_refused(fake_blender):
    fake_blender["info"]["triangles_evaluated"] = 1
    assert build() == 1
    assert not RUN.exists()


@pytest.mark.parametrize("change", [
    lambda m: check(m, "triangle_count")["evidence"].update(triangles=1),
    lambda m: check(m, "triangle_count").update(status="failed"),
    lambda m: check(m, "uv_layers")["evidence"].update(meshes_with_uvs=5),
    lambda m: check(m, "materials")["evidence"].update(materials=["Gold"]),
    lambda m: check(m, "materials")["evidence"].update(measured_from=["x"]),
    lambda m: next(a for a in m["artifacts"] if a["kind"] == "glb").update(kind="mock"),
])
def test_numbers_that_do_not_match_the_file_are_refused(fake_blender, change):
    assert build() == 0
    assert validate(change) == 1


def test_real_blender(tmp_path, monkeypatch):
    if not shutil.which("blender"):
        assert not os.environ.get("REQUIRE_BLENDER"), "blender is not on PATH"
        pytest.skip("no blender on PATH")
    monkeypatch.chdir(tmp_path)
    assert build() == 0
    assert validate() == 0
    info = json.loads((RUN / "blender-inspection.json").read_text())
    assert info["bounds_min"][2] == 0  # it stands on the floor
    found = inspect_glb(RUN / "treasure-chest-blender.glb")
    assert found["triangles"] == info["triangles_evaluated"] > 50
    assert found["mesh_count"] == found["meshes_with_uvs"] == 5
    assert found["materials"] == ["Iron", "Lock", "Wood"]
