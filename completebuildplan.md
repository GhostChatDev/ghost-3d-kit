# Complete build plan: ghost-3d-kit

You write a short spec for a prop ("barrel, 0.9 m high, 3 hoops, for Godot"). The finished tool builds the real 3D file (`.glb`) on your own computer, checks it with other programs, and makes a folder you can drop into a game. It costs nothing, needs no internet to run, and never says "ready" when something was not checked.

Written 2026-12-23 from commit `245b091` (branch `main`). Every prompt below reads this file, `completebuildplan.md` in the main folder. This repo is public, so the plan is public too.

How to read it: section 1 is what is true today. Section 4 is the work, one pull request per step. Sizes are S (small), M (medium), L (large). This plan says "spec" for the small JSON file that the code calls "brief" (`brief.py`).

## Progress

The pull request of a step also ticks its box here.

- [ ] Step 1: Godot checks every chest (M)
- [ ] Step 2: The file itself is the proof (M)
- [ ] Step 3: The spec decides the model (L)
- [ ] Step 4: Four more recipes, with pictures (L)
- [ ] Step 5: Painted textures (L)
- [ ] Step 6: A folder you can drop into Godot (M)
- [ ] Step 7: Two more judges: Khronos and three.js (M)
- [ ] Step 8: Bring in an outside model, with its licence (M)
- [ ] Step 9: The chest opens (M)
- [ ] Step 10: Your own Blender app, and two Blender versions (M)
- [ ] Step 11: A first real release (M)
- [ ] Step 12: Optional: the paid Scenario step (L)

## 1. Where it is now
"Ran it" means: done on 2026-12-23 in a copy of the repo, on Linux x86_64 with 4 CPU cores and no graphics card.

| Part | State | How it was checked |
|---|---|---|
| Tests without Blender | works | Ran it on Python 3.11 and 3.13: `python -m pytest -q` gives 82 passed, 1 skipped (the skipped one needs Blender). Ruff: "All checks passed!" |
| Smoke test | works | Ran it: `bash scripts/smoke.sh` ends with `SMOKE OK` |
| CI on GitHub | works | The CI run for `245b091` on `main` is green: [run 51269743574](https://github.com/GhostChatDev/ghost-3d-kit/actions/runs/51269743574) |
| `doctor`, `plan`, `run`, `validate` | works | Ran all four |
| Mock run (no model) | works | Ran it. It is marked `mock` and `unverified`, and makes no `.glb` |
| Real chest with Blender | works | Ran it with Blender 5.3.0 (`bpy` from PyPI): 25 tests passed. 108 triangles, 3 materials, 10,872 bytes, the same bytes twice |
| Other Blender versions | works, but not in CI | Ran `chest.py` with `bpy` 4.5.18, 5.2.6 and 5.3.1: 108 triangles each time. A normal installed Blender app was **not** tested |
| The spec decides the model | **missing** | Ran it: a spec that says "a tall wooden barrel" still makes the chest. The README says so |
| Chest quality | partly | Loaded it in three.js and looked: the lock and the iron bands are nearly black, and the round lid shows through the flat sides |
| Textures | missing | No image is made. `texture_size` in the spec does nothing yet |
| Collision, animation, preview picture | missing | Read the code |
| `validate` finds changed files | works | Tests: size, SHA-256, path tricks, symlinks, wrong triangle count |
| `validate` finds false sizes | **missing** | Ran it: I wrote "99 m" as the size in a manifest. `validate` still exits 0 |
| "Ready" is honest | **partly** | Ran it: a hand-edited `readiness: pass` is accepted while Godot and textures are `skipped`. The tool itself never writes `pass` today |
| Exit code 1 when a check fails | **missing** | Ran it: a chest with a limit of 50 triangles gives `Readiness: fail`, but `run` and `validate` both exit 0. The README promises 1 |
| Godot import | by hand only | Ran it with a small script in Godot 4.7.2 and 4.4.1: correct numbers. CI does not do it |
| Khronos glTF validator | by hand only | Ran it: 0 errors, 0 warnings on the chest |
| three.js | by hand only | Ran it: the chest loads in three.js 0.187.0 in Chromium |
| Outside models (downloads, AI) | missing | Read the code |
| Paid Scenario step | refused on purpose | Ran it: `--provider scenario` exits 2 before any network use. Only rules exist, in `docs/integrations/scenario.md` |
| Package | partly | Ran it: the wheel builds, installs in an empty Python 3.11 and `doctor` works. There is no version tag, and the name is not on PyPI |
| Skills for agents | works | Read the five files. Four use this tool. `3d-world-look` is a general checklist for scenes |
| Texts that disagree with the code | small errors | (a) `skills/ghost-credit-gate/SKILL.md` says pricing is `free_offline`, the code writes `not_applicable`. (b) `SPEC.md` wants the schema version, the full spec and a pricing status in `plan`: not there. (c) `SPEC.md` wants skipped checks in `doctor`: not there. (d) `SPEC.md` says `schema_version` for the manifest, the code says `manifest_version` |
| macOS, Windows, an installed Blender app, every new CI job in this plan | **not tested** | Only Linux with `bpy` was used |

**The risky ideas were tried first, in a scratch copy. They worked:**
- Godot 4.7.2 and 4.4.1 as an automatic judge, about 4 to 9 seconds for each file.
- A chest with painted (baked) textures, made on the CPU only: about 12 to 19 seconds in total at 512 px, 23 seconds at 1024 px.
- A lid that opens as an animation, seen by both Godot and three.js (0.6 s, 105 degrees).
- A Godot scene with a collision box: a test ray hits it at the right height.
- A barrel from numbers in a table, and a UV overlap check.

## 2. What "finished" means
Each line can be answered yes or no.

1. **True now.** `python -m ruff check .`, `python -m pytest -q` and `bash scripts/smoke.sh` pass on Python 3.11 and 3.13 without Blender.
2. **True now.** `run` with `--provider scenario` exits 2 and makes no network call, unless you decided to build step 12.
3. `python -m ghost_3d_kit recipes` lists five recipes: chest, crate, barrel, fence, pillar. CI builds each one. (Steps 3, 4)
4. `README.md` shows one picture for each recipe, and you have looked at them. (Step 4)
5. A manifest with one false number (size, triangles, texture, clip) makes `validate` exit 1. A failed check makes `run` exit 1. (Step 2)
6. The CI step "Import in Godot" passes for each recipe. It fails when Godot drops a part of the model. (Steps 1, 4)
7. CI runs the Khronos validator (0 errors) and loads each recipe in three.js. (Step 7)
8. A spec with `"textures": "painted"` gives images not larger than `texture_size`, with less than 0.5 % UV overlap. (Step 5)
9. `python -m ghost_3d_kit handoff <manifest> --to <folder>` makes a Godot scene with collision, or a three.js file, as the spec's `target_engine` says. (Steps 6, 7)
10. An outside model without a licence record is refused. With a good record it passes and gets a line in `CREDITS.txt`. (Step 8)
11. The chest opens: a clip named `Open` is found by Godot and by three.js. (Step 9)
12. The wheel from a GitHub Release, installed on a computer with Blender and Godot, builds a barrel that ends with `readiness: pass`. (Steps 10, 11)

## 3. Rules while building
From this repo's `AGENTS.md` and `SPEC.md`:
- One branch and one draft pull request for each step. Never merge. Only the owner merges.
- Python 3.11 or newer, standard library only for the tool itself. Blender, Godot, the validator and Node are only looked for and started. The tool never downloads them.
- Never `shell=True`. Program arguments are lists. Every outside program has a time limit.
- Text in a spec is data. Never run it, never open a link from it.
- Use the words `passed`, `failed`, `skipped`, `mocked`, `unknown` exactly. A check that did not run is never `passed`.
- No paid call in development or tests. Never ask for a key in chat.
- A version 1 spec and its old manifests must keep working after every step. Version 2 (step 3) may still change until the release in step 11.
- Never loosen a test to make it pass. If a step really changes a result, write the old and the new number in the pull request.
- Each step also updates `README.md` and the matching part of `SPEC.md`.

**Which repo does what** (this stops double work):

| Repo | Its job | Not its job |
|---|---|---|
| `ghost-3d-kit` | A tool you install. Spec in, checked `.glb` and hand-off folder out. Props from fixed recipes. Judge for outside models | Levels, characters, playable games, repairing models |
| `ghost-blender-lab` | The workshop. One-off models with their own `build.py`, rigged characters, level plans and the level editor, and **repairing outside models** (size, triangles, ground) | A tool other repos install |
| `ghost-game-template` | The browser game. It loads a finished `.glb` only when its `PRODUCT.md` says so | Making or checking models |

The lab is a private repo and this one is public. Naming the lab here is fine; do not copy its files here without the owner's yes.

So a downloaded model goes: kit judges it, and if it is too big, the lab repairs it, then the kit judges it again. The kit may also judge a character made in the lab: I ran the lab's `scout.glb` through the Godot script and it found 1 skeleton and the clips Idle, Walk and Run.

Never build here: a website or dashboard, a level editor, a chat bot, an automatic "yes" for paid calls, a check that says `passed` without running.
- The pull request of a step also ticks its box under "Progress" at the top of `completebuildplan.md`.

## 4. Build steps
### Step 1: Godot checks every chest (size M)
**Why** The promise is "ready for a game", but no game engine runs in CI. This was done by hand once. A small script can do it every time. **Needs** nothing.

**Build**
- Add `src/ghost_3d_kit/judges/import_check.gd`. This text was run in Godot 4.7.2 and 4.4.1:
```gdscript
extends SceneTree
# Args: RES_PATH OUT_JSON. Measures what Godot really imported.
func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var packed := load(args[0]) as PackedScene
	if packed == null:
		quit(3); return
	var root := packed.instantiate()
	var tris := 0; var meshes := 0
	var materials := {}; var sizes := []; var clips := {}
	var lo := Vector3.INF; var hi := -Vector3.INF
	for m: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		meshes += 1
		var xf := Transform3D.IDENTITY; var n: Node = m
		while n is Node3D:
			xf = (n as Node3D).transform * xf; n = n.get_parent()
		for i in m.mesh.get_surface_count():
			var arrays := m.mesh.surface_get_arrays(i)
			var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var index: Variant = arrays[Mesh.ARRAY_INDEX]
			tris += (index.size() if index else verts.size()) / 3
			for v in verts:
				lo = lo.min(xf * v); hi = hi.max(xf * v)
			var mat := m.mesh.surface_get_material(i) as BaseMaterial3D
			if mat and not materials.has(mat.resource_name):
				materials[mat.resource_name] = true
				var t := mat.get_texture(BaseMaterial3D.TEXTURE_ALBEDO)
				if t: sizes.append([t.get_width(), t.get_height()])
	for p: AnimationPlayer in root.find_children("*", "AnimationPlayer", true, false):
		for a in p.get_animation_list(): clips[a] = snappedf(p.get_animation(a).length, 0.0001)
	var f := FileAccess.open(args[1], FileAccess.WRITE)
	f.store_string(JSON.stringify({"godot": Engine.get_version_info()["string"], "triangles": tris,
		"mesh_count": meshes, "materials": materials.keys(), "texture_sizes": sizes, "clips": clips,
		"skeletons": root.find_children("*", "Skeleton3D", true, false).size(),
		"bounds_min": [lo.x, lo.y, lo.z], "bounds_max": [hi.x, hi.y, hi.z]}))
	f.close(); root.free(); quit(0)
```
- Add `src/ghost_3d_kit/godot.py`:
  - `find_godot()`: the path in `GHOST_GODOT`, else `godot` on `PATH`, else `None`.
  - `measure(glb, exe) -> dict`: makes a temporary folder with `project.godot` (first line `config_version=5`), copies the `.glb` as `asset.glb` and the script, then runs two commands: `[exe, "--headless", "--path", P, "--import"]` and `[exe, "--headless", "--path", P, "--script", "res://import_check.gd", "--", "res://asset.glb", OUT]`. Time limit 120 s each. Set `HOME`, `XDG_DATA_HOME`, `XDG_CONFIG_HOME` and `XDG_CACHE_HOME` to the temporary folder.
  - `differences(expected, seen) -> list[str]`: triangles, `mesh_count` and sorted materials must be equal; bounds within 0.002 m. Blender (x, y, z) is Godot (x, z, -y).
- **Trap, seen in both versions:** `--import` exits 0 even for a file that is cut off. Never trust that exit code. Trust only the JSON and exit code 3 of the script. No JSON, JSON that cannot be read, or 0 meshes means `failed`.
- `cli.py`: `run` gets `--verify godot` (can be given more than once later). If Godot is asked for and not found: exit 2 before anything is built. Without `--verify`, `godot_import` stays `skipped` as today.
- `run.py`: `godot_import` becomes `passed` or `failed`, with evidence: Godot version, triangles, meshes, materials, bounds. No times in the evidence, so runs stay repeatable. `readiness_reason` must no longer say that Godot is unverified when it ran. Mock runs refuse `--verify` (exit 2).
- `manifest.py`: a `passed` `godot_import` needs a live run, and its triangles, meshes and materials must match the listed `.glb` (the size follows in step 2). `doctor` shows the Godot path and version. `pyproject.toml` package data: add `judges/*`.
- `.github/workflows/ci.yml`, job `blender`: download `https://github.com/godotengine/godot-builds/releases/download/4.7.2-stable/Godot_v4.7.2-stable_linux.x86_64.zip`, check SHA-256 `cadd3204e728a35d3f13adb7fd0d7902636b79f6b95c40c265eb73b6c35329e4` with `sha256sum -c`, unzip, set `GHOST_GODOT` to the program inside. Name the test step "Import in Godot" and set `REQUIRE_GODOT: "1"` (same idea as `REQUIRE_BLENDER`).
- Add `CLAUDE.md` with the one line `@AGENTS.md`, and put the "Which repo does what" table in `AGENTS.md`. In `docs/godot-handoff.md` and `skills/ghost-godot-drop/SKILL.md`, say what is now automatic and what is still a person's job (the look).

**Check**
- `python -m pytest -q` passes without Godot. Use a fake Godot process, like `fake_blender` in `tests/test_blender.py`. Trap: that fixture replaces `subprocess.run` for the whole test, so the fake must look at `cmd[0]` to know which program is asked for.
- With both tools: `python -m ghost_3d_kit run examples/treasure-chest-blender.json --provider blender --verify godot` shows `godot_import | passed` in `report.md`.
- Must fail 1: a `.glb` cut to 5,000 bytes gives `failed`. Call the Godot code directly for this test, because `run` already refuses such a file before Godot starts.
- Must fail 2: rename the node `Base` to `Base-colonly` inside the `.glb`. The file is still valid glTF, but Godot removes that part: I saw 96 triangles and 4 meshes instead of 108 and 5. The check must say `failed`.
- `--verify godot` without Godot on the computer exits 2 and makes no `out/` folder.

**Done when** CI imports the chest in Godot 4.7.2 and both "must fail" tests are in the test files.
**Prompt to paste**
```text
Read AGENTS.md, SPEC.md and completebuildplan.md. Build only Step 1 (Godot checks every chest).
Files: godot.py, judges/import_check.gd, run.py, cli.py, manifest.py, pyproject.toml, ci.yml, CLAUDE.md, tests, README.md, SPEC.md.
Copy import_check.gd from the plan. Godot's --import exits 0 for broken files: trust only the JSON the script writes.
Add both "must fail" tests: a cut file, and a node renamed to Base-colonly.
Run: python -m ruff check . ; python -m pytest -q ; bash scripts/smoke.sh. Then read the CI result.
If a check fails and you cannot fix the cause, stop and report. Never loosen a check. Draft pull request, do not merge.
```

### Step 2: The file itself is the proof (size M)
**Why** Today a false size, or "pass" with skipped checks, gets through `validate`. A failed asset also exits 0. The tool's main promise is honesty, so fix this before adding more models. **Needs** step 1.

**Build**
- `src/ghost_3d_kit/glb.py`, `inspect_glb()` also returns, with the standard library only:
  - `bounds_min`, `bounds_max`: read each POSITION value from the binary part and apply the node transforms (matrix, or translation, rotation, scale, with parents). A prototype gave the same numbers as Blender on the chest and the right sizes for the lab's five models.
  - `images`: name, type, width, height, read from the PNG or JPEG header.
  - `clips`: name and seconds (largest time in the clip).
  - `skins`, `node_names`, `primitives`.
  - Raise `ValueError` for: a data range outside the file, positions that are not 32-bit floats, sparse positions, an image or buffer outside the file, more than 2,000,000 vertices, an unknown image type, any name in `extensionsRequired` that the reader does not know (for example compressed meshes).
- `manifest.py`: compare bounds (0.001 m), images and clips in the evidence with the file. Keep every old rule.
- New function `required_checks(brief)`: `brief_valid`, `triangle_count`, `bounds`, `uv_layers`, `materials`, `textures`, a new check `on_floor` (lowest point of the file within 0.001 m of 0), plus the engine check (`godot_import` for `godot`). `readiness: pass` is allowed only when each required check is `passed`. The reason must be: "all required checks passed; nobody has judged how it looks". Each later step adds its own checks to this list. Until step 5 the `textures` check is `skipped`, so no run can end with `pass` yet. That is correct.
- `godot.py`: compare with the numbers from the file, not from Blender.
- `run` and `validate` exit 1 when readiness is `fail`. The run folder is kept, so you can read the report.
- Correct the text errors (a) to (d) from section 1. For (b) add `schema_version`, `brief` and `"pricing": {"status": "not_applicable"}` to the output of `plan`. For (c) add `skipped_checks` with a reason to `doctor`. For (a) and (d) correct the text, not the code.
- Say this in the README: `validate` proves that the numbers fit the file. It cannot prove that Godot really ran, and it is not a signature.
- `tests/test_blender.py`: the helper `document()` makes a `.glb` without a binary part. Give it a real one.

**Check**
- Must fail: tests that write a wrong size, a wrong image size, a wrong clip length, or `readiness: pass` with `godot_import: skipped` must each get exit 1.
- `python -m ghost_3d_kit run` with a spec of `"max_triangles": 50` exits 1, and so does `validate` on that run. Both exit 0 today.
- A manifest made before this step (version 1, `unverified`) still gives exit 0.

**Done when** no number about the model can be changed in a manifest without `validate` exiting 1.
**Prompt to paste**
```text
Read AGENTS.md, SPEC.md and completebuildplan.md. Build only Step 2 (The file itself is the proof).
Files: glb.py, manifest.py, godot.py, run.py, cli.py, plan.py, tests, the credit-gate skill, README.md, SPEC.md.
First write the tests that must fail (false size, image or clip; "pass" with a skipped Godot check; exit 0 on a failed asset).
See them fail, then fix the code. Standard library only. If a file cannot be read safely, raise an error, do not guess.
Run: python -m ruff check . ; python -m pytest -q ; bash scripts/smoke.sh. Then read the CI result.
If a check fails and you cannot fix the cause, stop and report. Never loosen a check. Draft pull request, do not merge.
```

### Step 3: The spec decides the model (size L)
**Why** Now every spec makes the same chest. After this step the spec has a recipe and numbers, and the tool obeys them. **Needs** step 2.

**Build**
- Spec version 2 in `brief.py`. Version 1 stays valid and means "chest, default numbers". Version 2 has all fields of version 1, plus:
```json
"recipe": {"name": "chest", "params": {"width_m": 1.2, "bands": 3},
           "colors": {"main": "#6b3d1c", "trim": "#404045", "accent": "#d9a633"}},
"textures": "flat",
"collision": "box"
```
- `recipe` is needed when the provider is `blender` or `mock`. `textures` is `flat` or `painted` (`painted` exits 2 until step 5). `collision` is `none`, `box` or `cylinder` (used in step 6). These two may be left out: then `flat` and the recipe's own shape. Colours must match `^#[0-9a-f]{6}$`.
- Add `three` to the engines for version 2 (it stays refused in `run` until step 7). `unity` and `unreal` stay refused as today.
- Add `src/ghost_3d_kit/recipes.py`, without any Blender code: a table `RECIPES` with, for each parameter, type, smallest, largest, default and one line of help. Unknown names, wrong types and values out of range exit 2 with the allowed range in the message.
- Chest parameters: `width_m` 0.4-2.0 (1.0), `depth_m` 0.3-1.2 (0.6), `height_m` 0.3-1.5 (0.8), `bands` 0-4 (2), `lock` true/false (true).
- New command `python -m ghost_3d_kit recipes`: prints the table as JSON, so an agent can choose without reading code. `recipes --example barrel` prints one complete spec with default numbers. The `examples/` folder is not in the installed package, so a user needs this.
- Replace `blender/chest.py` by `blender/build.py`. It reads a small JSON file with the checked recipe, calls the recipe function, measures and exports. Never pass spec text as code. `README.md` and `docs/upstream.md` name `chest.py`: update them.
- Repair the chest: the lid is a half round arc, not a full cylinder that shows through the sides. The lid is 3/8 of the height (0.3 of 0.8 m today) and as deep as the base, so it stays correct for a low, deep chest. Two mesh objects only: `Base` and `Lid`, with the lid's zero point on the hinge (back edge). `test_real_blender` in `tests/test_blender.py` expects 5 meshes today; it must expect 2 after this. Metallic at most 0.3 for every material: with 0.9 and 1.0 the metal is nearly black in a game without a reflection picture, and `ghost-game-template` has none.
- Each recipe in `recipes.py` also has `expected_size(params)`: width, depth and height from the numbers alone, with lock and bands included. New check `size` (required for recipes): the measured size must match it within 0.02 m. For round parts calculate the real corners, not a circle: with 6 sides one direction is 13 % smaller.
- `mock` writes the recipe into `mock-artifact.json`. Add `examples/chest-wide.json`. Update `skills/ghost-sketch-to-mesh/SKILL.md`: first run `recipes`, then write the spec; if no recipe fits, say so and point to the lab.

**Check**
- `python -m pytest -q` passes. Old version 1 examples still run.
- With Blender and Godot: a chest with `width_m` 1.2 measures 1.2 m wide in Godot.
- Must fail: `"bands": 40`, `"bands": true`, an unknown parameter and `"main": "red"` each exit 2. A test that makes the builder ignore `width_m` must fail the `size` check.

**Done when** two different specs give two different chests, and a spec that cannot be obeyed is refused.
**Prompt to paste**
```text
Read AGENTS.md, SPEC.md and completebuildplan.md. Build only Step 3 (The spec decides the model).
Files: brief.py, recipes.py, blender/build.py, run.py, cli.py, manifest.py, examples, tests, the sketch-to-mesh skill, README.md, SPEC.md.
Spec version 1 must keep working. Check every parameter in Python before Blender starts. Metallic at most 0.3.
If chest numbers in old tests change, write old and new numbers in the pull request.
Run: python -m ruff check . ; python -m pytest -q ; bash scripts/smoke.sh. Then read the CI result.
If a check fails and you cannot fix the cause, stop and report. Never loosen a check. Draft pull request, do not merge.
```

### Step 4: Four more recipes, with pictures (size L)
**Why** One prop is a demo. Five props are useful for a level. You also need to see them on your phone, because no check can judge if a barrel looks nice. GitHub shows `README.md` with its pictures on a phone; GitHub Pages is off for this repo. **Needs** step 3.

**Build**
- In `recipes.py` and `blender/build.py` (or one file per recipe in `blender/`):

| Recipe | Parameters: smallest-largest (default) | Default collision |
|---|---|---|
| `crate` | `size_m` 0.3-2.0 (0.8), `planks` 2-6 (4), `braces` true/false (true) | box |
| `barrel` | `height_m` 0.3-2.0 (0.9), `radius_m` 0.1-1.0 (0.33), `sides` 6-32 (14), `bulge` 0-0.4 (0.2), `hoops` 0-5 (3) | cylinder |
| `fence` | `width_m` 1-4 (2), `height_m` 0.5-2.5 (1.1), `posts` 2-6 (3), `rails` 1-4 (2) | box |
| `pillar` | `height_m` 1-8 (3), `radius_m` 0.15-1.0 (0.3), `sides` 6-32 (12), `base` true/false (true) | cylinder |

- Every recipe: lowest point 0, centre in the middle, one mesh object per part that can move, at most 3 materials, no two flat faces in the same place. The fence is exactly `width_m` wide, so pieces join without a gap. The barrel was tried: 16 sides and 3 hoops gave 444 triangles and 0 validator errors.
- `preview.png` in each run folder: 640 x 480, Cycles on the CPU, 24 samples, grey sky, one sun. Load the finished `.glb` into an empty scene and photograph that, so the picture shows the real file. This took 3 to 5 seconds here and needs no graphics card. Artifact kind `preview`. New check `look`: always `skipped`, reason "a person must look at preview.png".
- One example spec for each recipe in `examples/`. Copy the five preview pictures (default numbers) to `docs/gallery/` and show them in `README.md` and `docs/index.html` with the recipe name and size.
- CI builds all example specs with provider `blender` in a loop, with `--verify godot`, and uploads the `out/` folder with `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2`. Raise the job's `timeout-minutes` from 15 to 25.

**Check**
- For each example: `run ... --verify godot`, then `validate`, both exit 0.
- Smallest and largest values of each parameter build without error and stay under the triangle limit.
- Must fail: shift one recipe up by 0.05 m. `on_floor` must be `failed`.
- Look at `README.md` on GitHub: five pictures, five different props.

**Done when** CI builds five recipes and you have said yes to the five pictures.
**Prompt to paste**
```text
Read AGENTS.md, SPEC.md and completebuildplan.md. Build only Step 4 (Four more recipes, with pictures).
Files: recipes.py, blender/, run.py, examples, docs/gallery, README.md, docs/index.html, ci.yml, tests, SPEC.md.
Recipes: crate, barrel, fence, pillar, with the ranges in the plan. Add preview.png to each run.
Open every preview yourself and say what you see. Never mark the "look" check as passed. Put the pictures in the pull request.
Run: python -m ruff check . ; python -m pytest -q ; bash scripts/smoke.sh. Then read the CI result.
If a check fails and you cannot fix the cause, stop and report. Never loosen a check. Draft pull request, do not merge.
```

### Step 5: Painted textures (size L)
**Why** Flat colours look like a test. The spec already has `texture_size`, but nothing uses it. Wood grain and soft shadows in the corners make the prop look finished. **Needs** step 4.

**Build**
- `"textures": "painted"` in the spec. New file `src/ghost_3d_kit/blender/paint.py`. This order worked in the trial:
  1. All objects together: `uv.smart_project` (66 degrees), `uv.average_islands_scale`, `uv.pack_islands(margin=0.02, margin_method="FRACTION", rotate=True)`.
  2. Cycles on the CPU, seed 0, no denoising. Bake AO (soft shadow) with 32 samples, border `texture_size / 128` pixels.
  3. Bake the colour and the roughness/metal values through an Emission shader (`type="EMIT"`, 1 sample).
  4. Multiply the colour by `0.45 + 0.55 * AO`. Store roughness in green and metal in blue.
  5. One final material with two images, packed into the `.glb`.
- **Traps, all seen in the trial:**
  - Baking `DIFFUSE` colour makes metal parts darker, and fully black at metal 1.0. Use `EMIT`.
  - Margin 0.01 with an 8 px border gave dark stripes on the thin bands. With the settings above it was clean. I changed several settings together, so the exact cause is not known.
  - The export prints "Draco is not available" and a sampler warning. Both are harmless.
- UV check inside Blender with `numpy` (it comes with Blender): draw all UV triangles on a 512 x 512 grid and count pixels used more than once. Put `uv_overlap` and `uv_used` in `blender-inspection.json`. In the trial `cube_project` gave 100 % overlap and `smart_project` gave 0 %.
- Checks: `textures` is `passed` when every image in the file is at most `texture_size` and there is at least one image. For `flat`, zero images is `passed`. New check `uv_quality`: overlap under 0.5 %, all UVs between 0 and 1. Both `uv_quality` and `file_size` are required for `painted`.
- New spec field `max_file_kb` (version 2, default 2000) with a check `file_size`. The trial chest was 314 KB at 512 px and 1,052 KB at 1024 px. `ghost-game-template` allows about 1.5 MB for the whole game, so the examples use 512.
- Do not compare file hashes between computers. The same computer gave the same bytes twice; other computers were not tested.

**Check**
- Painted chest and barrel at 512: Godot reports one texture of 512 x 512, `validate` exits 0.
- A test paints a small prop with one part at **metal 1.0** and measures, inside Blender, the average brightness of the colour picture on that part. It must be above 0.1. I measured 0.45 to 0.63 with `EMIT` and 0.0 with `DIFFUSE`. Do not test this with the normal metal value of 0.2 or 0.3: there `DIFFUSE` still gives 0.40 to 0.56 and the test would never fail.
- Must fail: replace `smart_project` with `cube_project`; `uv_quality` must be `failed`.
- Open `preview.png` for each painted example.

**Done when** all five recipes can be painted, and the two "must fail" tests are in the suite.
**Prompt to paste**
```text
Read AGENTS.md, SPEC.md and completebuildplan.md. Build only Step 5 (Painted textures).
Files: blender/paint.py, blender/build.py, brief.py, run.py, manifest.py, examples, tests, README.md, SPEC.md.
Follow the bake order and the traps in the plan. Bake colour through EMIT, never DIFFUSE (metal turns black).
Show that the UV check and the brightness test fail when the feature is broken. Look at every preview.
Run: python -m ruff check . ; python -m pytest -q ; bash scripts/smoke.sh. Then read the CI result.
If a check fails and you cannot fix the cause, stop and report. Never loosen a check. Draft pull request, do not merge.
```

### Step 6: A folder you can drop into Godot (size M)
**Why** A `.glb` alone has no collision, so the player walks through the chest. The tool knows the size, so it can write a ready scene. **Needs** steps 3 and 4.

**Build**
- New command `python -m ghost_3d_kit handoff <manifest.json> --to <folder>`, in `src/ghost_3d_kit/handoff.py`. It runs `validate` first and stops on any error or on `readiness: fail`. `unverified` is allowed, and `HANDOFF.md` must say so in its first lines. A mock run exits 2, because it has no model. It never overwrites a file. It refuses symlinks, like `run`.
- For `target_engine: godot` it writes `assets/props/<asset_id>/<asset_id>.glb`, `<asset_id>.tscn` and `HANDOFF.md`. The `.tscn` is plain text. This form worked in Godot 4.7.2 and 4.4.1 (`ID` is the asset id, `NAME` is the same in the form `TreasureChest`):
```text
[gd_scene load_steps=3 format=3]
[ext_resource type="PackedScene" path="res://assets/props/ID/ID.glb" id="1"]
[sub_resource type="BoxShape3D" id="shape"]
size = Vector3(1, 0.8, 0.65)
[node name="NAME" type="StaticBody3D"]
[node name="Model" parent="." instance=ExtResource("1")]
[node name="Shape" type="CollisionShape3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.4, 0.015)
shape = SubResource("shape")
```
- Size and centre come from the bounds in the file. `cylinder` uses `CylinderShape3D` with `height` and `radius` = half of the wider side (tried with the barrel: the ray hit at 0.9 m and 0.336 m). With `none`, the top node is a `Node3D` and there is no shape.
- Why a scene and not Godot's name endings (`-colonly`): those need an extra mesh in the `.glb`, and that mesh would be visible in three.js.
- `HANDOFF.md`: size, triangles, texture sizes, clips, licence, what was checked and what was not. Note: on import Godot writes the pictures and `.import` files next to the `.glb`; commit them too.
- `--verify godot` now also loads the `.tscn` and shoots test rays: one from above must hit at the top height, one from the side at the side, one above the prop must miss. In the trial the numbers were exactly 0.8 and 0.5. Start the ray code after three `physics_frame` waits. New check `collision`, required when the shape is not `none`, with evidence `type`, `hit_top`, `hit_side`.

**Check**
- `handoff` into an empty folder exits 0. `validate` on the run folder still exits 0 after it.
- A second `handoff` to the same folder exits 2 and changes nothing.
- Must fail: write the shape with half the height. The ray check must be `failed`.

**Done when** the Godot step in CI proves that a ray hits the collision of each recipe.
**Prompt to paste**
```text
Read AGENTS.md, SPEC.md and completebuildplan.md. Build only Step 6 (A folder you can drop into Godot).
Files: handoff.py, cli.py, godot.py, judges/, tests, docs/godot-handoff.md, the godot-drop skill, README.md, SPEC.md.
Use the .tscn text from the plan. Take the numbers from the .glb file. Never overwrite a file or follow a symlink.
Add the test with a shape of half height: the ray check must fail.
Run: python -m ruff check . ; python -m pytest -q ; bash scripts/smoke.sh. Then read the CI result.
If a check fails and you cannot fix the cause, stop and report. Never loosen a check. Draft pull request, do not merge.
```

### Step 7: Two more judges: Khronos and three.js (size M)
**Why** Your browser games use three.js, not Godot. The Khronos validator checks the file against the official rules. **Needs** steps 5 and 6, and the owner decision about Node (section 5, line 1).

**Build**
- `--verify gltf-validator`: finds the program in `GHOST_GLTF_VALIDATOR` or `gltf_validator` on `PATH`. It is a single program, no Node. Run `[exe, "-o", file.glb]`, read the JSON, `passed` when `issues.numErrors` is 0. Record errors, warnings and the version.
- CI: `https://github.com/KhronosGroup/glTF-Validator/releases/download/2.0.0-dev.3.10/gltf_validator-2.0.0-dev.3.10-linux64.tar.xz`, SHA-256 `168eba887964125abe17ae97899b38d0b3cfd73c266c78424c194929ddcbc522`.
- `--verify three`: runs `node <package>/judges/three_load.mjs FILE OUT.json PICTURE.png`, time limit 120 s. `GHOST_THREE` is a folder outside the repo that was prepared with these two lines. If it is not set: exit 2 and print them.
```sh
npm install --prefix "$GHOST_THREE" --no-save --no-package-lock --ignore-scripts three@0.187.0 playwright@1.58.2
(cd "$GHOST_THREE" && npx playwright install --with-deps chromium)
```
- **Traps, both seen:** without the second line there is no browser ("Executable doesn't exist"). The second line itself was not run here; it is the one that the CI of `ghost-game-template` uses. A normal `import "playwright"` in `three_load.mjs` fails, because Node looks next to the script and not in `GHOST_THREE`. Use `createRequire(process.env.GHOST_THREE + "/x.js")("playwright")`, with a full path in `GHOST_THREE`.
- The script starts a small web server on `127.0.0.1` only, with a free port, and closes it at the end. It gives out only the page, the model and the files of `three` in `GHOST_THREE`. The page loads the model with `GLTFLoader`; every other address is blocked. The scene has a sky light and a sun but no reflection picture, like `ghost-game-template`, which also uses three.js 0.187.0. Save the picture as `three.png` in the run folder.
- In `three_load.mjs` also measure the average brightness of each material (hide the other parts, count only covered pixels) and write it in the evidence.
- CI: `actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7.2.0` with Node 22, then the two lines above.
- Compare triangles, bounds, material names, picture sizes, clips. Do **not** compare the number of meshes: three.js makes one mesh for each material part (the lab's scout is 1 mesh in the file and 3 in three.js).
- `run` now accepts `target_engine: three` and `generic`, **only for spec version 2**. Version 1 with `generic` stays refused (`tests/test_cli.py` checks it). Required checks: `three_load` for `three`, `gltf_validator` for `generic`.
- `handoff` for `three` writes the folder `assets/<asset_id>/` with `<asset_id>.glb`, `<asset_id>.js` and `HANDOFF.md`, so a second prop does not collide with the first. The `.js` file exports `SIZE`, `COLLIDER` (type, size, centre) and `async function load()`. `HANDOFF.md` says: add `"three/addons/loaders/GLTFLoader.js"` as its own line in the import map, with the full file address. A folder line (`three/addons/`) breaks the template's `tools/package.mjs`. It also says to run the template's own checks after adding the file.
- `AGENTS.md`: change "no Node dependency" to "Node is never needed to install or run the kit; only the optional three.js judge uses it".

**Check**
- All five examples: `--verify godot --verify gltf-validator --verify three`, all `passed`, and each run ends with `readiness: pass`. This is the first step where that is possible for every engine.
- Must fail: the `.glb` cut to 5,000 bytes fails in both judges (seen: validator exit 1, three.js "Invalid typed array length").
- Must fail: a test on the flat chest wants a brightness above 0.1 for each material. Give the lock metal 1.0 and it must fail. I measured 0.05 for the lock with metal 1.0 and 0.59 with 0.3.

**Done when** CI runs three different programs on each recipe and all agree with the numbers in the manifest.
**Prompt to paste**
```text
Read AGENTS.md, SPEC.md and completebuildplan.md. Build only Step 7 (Khronos and three.js judges).
Files: judges/three_load.mjs, judges/three_page.html, run.py, cli.py, manifest.py, handoff.py, ci.yml, AGENTS.md, tests, README.md, SPEC.md.
The kit must still install and run without Node. No package.json in this repo. Do not compare mesh counts with three.js.
Add the "must fail" tests. Look at three.png for every recipe and say what you see.
Run: python -m ruff check . ; python -m pytest -q ; bash scripts/smoke.sh. Then read the CI result.
If a check fails and you cannot fix the cause, stop and report. Never loosen a check. Draft pull request, do not merge.
```

### Step 8: Bring in an outside model, with its licence (size M)
**Why** Many good models are free to use, but only with a record of who made them. This step also takes models from an AI service, so you do not need the paid step 12 for that. **Needs** steps 2, 6 and 7.

**Build**
- Provider `import` (spec version 2 only; version 1 refuses it) with a new object. `SPEC.md` section 2 says that a spec has no file paths and no links: change that sentence for version 2, with the limits below.
```json
"source": {"file": "barrel.glb", "sha256": "...", "author": "Name", "licence": "CC-BY-4.0",
           "url": "https://example.com/page", "made_with": "Blender", "height_m": 0.9}
```
- `file` is a plain name in the same folder as the spec: no folders, no `..`, no symlink, only `.glb`, at most 200 MB. `url` is only text and is never opened.
- `height_m` is the real height you want. The check `size` allows 2 % difference, because downloads often have a wrong scale. If `sha256` is missing: exit 2 and print the correct value to paste.
- `recipe` and `textures` are not used here, and `collision` is `box` when it is left out. The check `textures` is `passed` when no image is larger than `texture_size`. The check `file_size` from step 5 is required here too.
- Allowed licences: `CC0-1.0`, `CC-BY-3.0`, `CC-BY-4.0`, `MIT`, `Apache-2.0`, `own-work`, `vendor-terms`. For `vendor-terms`, `made_with` must name the service. Anything with `NC` or `ND`, an empty value or "unknown" exits 2.
- The kit does **not** change the model. It copies it, measures it with `glb.py` and runs the judges. No Blender is needed. If it is too big or not on the floor, the check fails and the message says: "repair it with an `import` asset in ghost-blender-lab, then try again".
- `require_rig: true` is allowed here: `skins` must be 1, and each name in `animation_clips` must be in the file. (In the recipes it stays refused.)
- Warn when a node name ends with `-col`, `-convcol`, `-colonly`, `-convcolonly`, `-occ`, `-occonly`, `-navmesh`, `-noimp`, `-rigid`, `-vehicle` or `-wheel`, or the same with `_` or `$`: Godot changes or removes such parts.
- Godot also changes clip names. Seen in 4.7.2: `Walk-loop` becomes `Walk` and `Run.fast` becomes `Run_fast`. When a clip is missing for this reason, the message must say so and ask for a new name in the model.
- `handoff` writes one line to `CREDITS.txt` in the target folder: file, author, licence, link, changes. If the file exists, add the line only when it is not there. It is `.txt` because the packing tool of `ghost-game-template` leaves `.md` files out of the finished game. `HANDOFF.md` must say: also show these names inside the game.
- Use a small model that the repo's own recipe makes as the test file. Do not add a stranger's model.

**Check**
- By hand, once: copy `assets/scout.glb` from `ghost-blender-lab` to a temporary folder and import it with `require_rig: true`, height 1.2 and the clips Idle, Walk, Run: passes. The lab is private. If you cannot open it, write "not checked" in the pull request.
- An automatic test does the same without the lab: a very small `.glb` with one skin and one clip, written by the test itself.
- Must fail: (1) licence `CC-BY-NC-4.0`, (2) a wrong SHA-256, (3) `"file": "../x.glb"`: each exits 2. (4) A model 0.2 m above the floor and (5) one with the wrong height: each exits 1.

**Done when** an outside model can end with `readiness: pass` only together with author, licence and a credits line.
**Prompt to paste**
```text
Read AGENTS.md, SPEC.md and completebuildplan.md. Build only Step 8 (Bring in an outside model).
Files: brief.py, run.py, plan.py, manifest.py, handoff.py, examples, tests, the game-ready skill, README.md, SPEC.md.
The kit only judges the model, it never repairs it. Never open the url. Never follow a path outside the spec's folder.
Add the five "must fail" tests from the plan.
Run: python -m ruff check . ; python -m pytest -q ; bash scripts/smoke.sh. Then read the CI result.
If a check fails and you cannot fix the cause, stop and report. Never loosen a check. Draft pull request, do not merge.
```

### Step 9: The chest opens (size M)
**Why** A treasure chest that cannot open is not much use in a game. The spec already has `animation_clips`, but every use is refused. **Needs** steps 6 and 7.

**Build**
- `recipes.py`: each recipe lists its clips. Chest: `Open`, 0.6 s, lid turns 105 degrees on the hinge. The other recipes have none.
- `brief.py`, version 2: with a recipe, `animation_clips` may name only clips of that recipe. With `import`, it may name any clip, and the file must have it (step 8). The old rule "clips need `require_rig: true`" stays only for version 1.
- `blender/build.py`: 30 frames per second, first key at **frame 0**, last at frame 18, action name `Open`. The model is measured closed (frame 0).
- Checks: `animation` (required when the spec names clips) compares name and length (0.01 s) in the file, in Godot and in three.js. The Godot script also plays the clip to the end and checks that `Lid` turned more than 90 degrees. In the trial: 0 before, -105 after.
- `handoff`: how to play it in Godot (`AnimationPlayer`, clip `Open`) and in three.js (`AnimationMixer`, play once, stay on the last frame). To close, play it backwards. Say in `HANDOFF.md` that the collision stays the closed box.

**Check**
- `examples/chest-opens.json` passes all three judges.
- Must fail: keys from frame 1 to 19 (wrong length), and a clip with no movement.
- Must fail: `"animation_clips": ["Dance"]` for a chest exits 2.

**Done when** Godot and three.js both report the clip `Open` with 0.6 s, and the lid really moves.
**Prompt to paste**
```text
Read AGENTS.md, SPEC.md and completebuildplan.md. Build only Step 9 (The chest opens).
Files: recipes.py, brief.py, run.py, manifest.py, blender/build.py, judges/, handoff.py, examples, tests, README.md, SPEC.md.
First key at frame 0. The lid's zero point is on the hinge. No armature and no rig.
Check the movement in Godot, not only the clip name. Add the three "must fail" tests.
Run: python -m ruff check . ; python -m pytest -q ; bash scripts/smoke.sh. Then read the CI result.
If a check fails and you cannot fix the cause, stop and report. Never loosen a check. Draft pull request, do not merge.
```

### Step 10: Your own Blender app, and two Blender versions (size M)
**Why** On a Mac, Blender is an app and is not on `PATH`, so the kit says "unavailable". And only one Blender version is tested. **Needs** step 5.

**Build**
- `find_blender()` order: `GHOST_BLENDER` (full path), `blender` on `PATH`, `/Applications/Blender.app/Contents/MacOS/Blender` (the path the lab uses). `doctor` shows which one and why. Do the same for Godot on a Mac: `/Applications/Godot.app/Contents/MacOS/Godot` (from general knowledge, check first). The test `test_doctor_ok_without_blender` must not find a real app on a Mac: replace the app path in the test.
- Smallest version: 4.5. Older, or a version that cannot be read: exit 2 with a clear message. Newer than the tested ones: run, but write `blender_tested: false` in the evidence.
- Add `--python-exit-code 1` to the Blender command, before `--python`. Update `scripts/blender-from-pypi/blender` to accept it.
- Add `requirements-blender-lts.txt` with `bpy==5.2.6` and hashes, made with `pip download` and `pip hash`. `requirements-blender.txt` is the same file as in the lab: change it in both repos or in none.
- CI: the `blender` job runs for both files (matrix). The trial ran the old chest and the texture trial with 5.2.6 and 4.5.18, so this should work.
- New job `blender-app` in `ci.yml` with `if: github.event_name == 'workflow_dispatch'`, so it runs only when a person starts it: download the official Linux app of the LTS version, check its SHA-256 against the official list, run one recipe. The download page was blocked here. Search results say that a file like `blender-5.0.0.sha256` lies next to the download: check this first.
- Blender warns that `Material.use_nodes` goes away in 6.0. Set it only when the new material has no node tree. Add a short "On a Mac" part to the README.

**Check**
- CI passes for both versions, with the same triangles, bounds and materials. Do not compare hashes between versions.
- `blender-app` job was started once by hand and passed; put its link in the pull request.
- Must fail: a fake Blender that prints `Blender 3.6.0` exits 2. A script error inside Blender makes `run` exit 1.

**Done when** the README table of tested versions has at least one real app and two `bpy` versions, each with a link to its run.
**Prompt to paste**
```text
Read AGENTS.md, SPEC.md and completebuildplan.md. Build only Step 10 (Blender app and two versions).
Files: run.py, cli.py, scripts/blender-from-pypi/blender, requirements-blender-lts.txt, ci.yml, tests, docs/upstream.md, README.md, SPEC.md.
Take hashes from files you downloaded yourself. Never invent a hash, a version or a download address.
If the official Blender download cannot be checked, leave the blender-app job out and say so.
Run: python -m ruff check . ; python -m pytest -q ; bash scripts/smoke.sh. Then read the CI result.
If a check fails and you cannot fix the cause, stop and report. Never loosen a check. Draft pull request, do not merge.
```

### Step 11: A first real release (size M)
**Why** Other repos and agents should install a fixed version, not copy the source. **Needs** steps 1 to 10, and the owner decisions 2 and 3 in section 5.

**Build**
- Version `0.2.0`, kept in one place (`__version__`, read by `pyproject.toml`). Add `CHANGELOG.md`.
- `scripts/release_check.sh`: build the wheel, install it in a new empty environment **outside** the repo, run `doctor`, `recipes`, a mock run (spec from `recipes --example barrel`, provider changed to `mock`) and `validate`. Then list the wheel and require these files: `judges/import_check.gd`, `judges/three_load.mjs`, each file in `blender/`.
- CI runs it on Python 3.11 and 3.13 for each push. On 3.13 with Blender and Godot it also builds a barrel and requires `readiness: pass`.
- The small `blender` command in `scripts/blender-from-pypi/` is not in the wheel. The README must say plainly: use the Blender app, or take this command from the repo.
- `.github/workflows/release.yml`: starts only on a tag `v*`, checks that the tag equals the version, runs the release check, then makes a GitHub Release with the wheel and a `SHA256SUMS` file. Only this job gets `contents: write`.
- Add `.github/dependabot.yml` and `.github/workflows/workflow-security.yml`, the same as in the public repo `ghost-game-template`. The second one runs zizmor, a security check for workflows. I ran zizmor 1.33.1 here: `ci.yml` is clean, `ghost-screenshots.yml` has 6 high and 2 medium findings.
- Repair `ghost-screenshots.yml` in place. Do **not** replace it with the copy from `ghost-game-template`: that copy is shorter and misses the browser tests from `ghost-checks.json`. Change only this: add `permissions: contents: read` at the top. Pin the actions: `checkout` and `setup-node` as in `ci.yml`, `upload-artifact` as in step 4, `cache/restore` and `cache/save` at `55cc8345863c7cc4c66a329aec7e433d2d1c52a9 # v6.1.0`. Give `default_branch` and `before` to the script through `env:`, and copy the `artipacked` note, as the template does.
- README: install line with the release address, a 5-line quick start that begins with `recipes --example barrel`, the table of recipes, and the licence notes as decided by the owner.

**Check**
- `bash scripts/release_check.sh` ends with `RELEASE OK`.
- Must fail: remove `judges/*` from the package data. The release check must stop.
- After the owner makes the tag: install from the release address in an empty folder and run the quick start.

**Done when** a person with Python, Blender and Godot can follow the README and get `readiness: pass` for a barrel.
**Prompt to paste**
```text
Read AGENTS.md, SPEC.md and completebuildplan.md. Build only Step 11 (A first real release).
Files: pyproject.toml, CHANGELOG.md, scripts/release_check.sh, .github/ (release.yml, ci.yml and the three others), tests, README.md, SPEC.md.
The owner's answers for licence and PyPI are: <write them here>. If this is empty, stop and ask.
Do not create the tag and do not publish. Show that the release check fails when judges/* is missing from the wheel.
Run: python -m ruff check . ; python -m pytest -q ; bash scripts/smoke.sh ; bash scripts/release_check.sh. Then read the CI result.
If a check fails and you cannot fix the cause, stop and report. Never loosen a check. Draft pull request, do not merge.
```

### Step 12: Optional: the paid Scenario step (size L)
**Why** It can make shapes that no recipe can. But it costs money, and step 8 already accepts a model you made on the service's own website. My advice: do not build this until you have used step 8 with such models a few times and it feels slow. **Needs** steps 8 and 11, and a clear yes from the owner with a money limit (section 5, line 4).

**Build**
- Now there is only the refusal (exit 2) and the rules in `docs/integrations/scenario.md`. There is no network code. First read the official API pages. They could not be opened while writing this plan. Search results say: a price check with `?dryRun=true` that costs nothing. Key plus secret, and a job you ask about later, are from general knowledge. Treat all names and addresses as unproven until read.
- `src/ghost_3d_kit/scenario.py`, standard library only (`urllib`), three commands:
  - `quote <spec>`: price check only. Writes `quote.json`: model ID, price and unit, time, end time (15 minutes), and the SHA-256 of the exact request.
  - `generate <spec> --quote quote.json --max-cost N`: refuses when the request changed, the quote is old or used, or the price is above N. Then a **person** must type the price. If there is no real keyboard session (`isatty()` is false), it refuses. No option turns this off.
  - `reconcile <run>`: asks what happened to a job.
- Keys: only from `SCENARIO_API_KEY` and `SCENARIO_API_SECRET`. Never in a file, a log, an error or a manifest. `doctor` says only "set" or "not set".
- Before sending, write `job.json` with `submitting`. On a time-out write `unknown`, and refuse a new `generate` until `reconcile` gives an answer. Never repeat a paid request on its own.
- Network: one fixed host, HTTPS, no redirects for the paid call, time limits, download at most 200 MB. Remove the query part of every address before saving it.
- The downloaded file goes through step 8: `licence: vendor-terms`, `made_with` with service, model and job ID. The price goes into `pricing`. `validate` allows `paid_calls: 1` only for this provider and only with the used quote in the artifacts.
- Say this plainly in the docs: the limit stops accidents. It is not a wall. The real limit is a small credit balance on the account.

**Check**
- All tests use a fake local server. A test blocks every other address.
- Must fail: changed spec after the quote, old quote, second use, price above the limit, no keyboard, time-out followed by a new `generate`. Each exits 2 and the fake server counts **zero** new paid requests.
- A fake key is put in the environment; no file and no output may contain it.

**Done when** the fake-server tests pass and the owner made one real model by hand with a small limit.
**Prompt to paste**
```text
Read AGENTS.md, SPEC.md, docs/integrations/scenario.md and completebuildplan.md. Build only Step 12 (Paid Scenario step).
Files: scenario.py, cli.py, manifest.py, brief.py, tests with a fake local server, docs, the credit-gate skill, README.md, SPEC.md.
My answer: <yes or no>, limit for one model: <number and unit>. If this is empty, stop.
First read the official API pages and list every fact with its link. If you cannot open them, stop and report.
Never make a real or paid call. Never ask for a key. A person types the price; no option may skip this.
Run: python -m ruff check . ; python -m pytest -q ; bash scripts/smoke.sh. Then read the CI result.
If a check fails and you cannot fix the cause, stop and report. Never loosen a check. Draft pull request, do not merge.
```

## 5. What only the owner can do
| # | Decision | My advice | Cost |
|---|---|---|---|
| 1 | May the optional three.js judge use Node? Today `AGENTS.md` says no Node | Yes. Only this judge. The tool still works without it. Your browser games need this check | free |
| 2 | Licence. `LICENSE` is MIT. Search results of Blender's own FAQ say that published scripts that use Blender's Python must be GNU GPL; for add-ons, Blender's manual asks for GPL 3.0 or later | Mark only the files in `src/ghost_3d_kit/blender/` as `GPL-3.0-or-later`, keep MIT for the rest. The models you make stay yours. This is not legal advice | free |
| 3 | Where to publish | GitHub Release first. PyPI later: the name `ghost-3d-kit` was free on 2026-12-23, but it is not reserved for you. PyPI needs your own account | free |
| 4 | Paid Scenario step | Not now. Use step 8 with models made on their website. If yes: set a small credit balance and a limit for each model | Not confirmed. Search results show plans at $15 and $45 a month. They do not agree if the $15 plan may use the API. No price for one 3D model was found. Check their price page |
| 5 | Look at the pictures (steps 4 and 5) | Open `README.md` on GitHub and say yes or no for each prop. No program can do this for you | free |
| 6 | Agree with "Which repo does what" (section 3) | Yes. It keeps repair and characters in the lab, and judging and hand-off here | free |
| 7 | Merge each pull request, start the `blender-app` job, make the tag `v0.2.0` | One step at a time, in this order | free |

## 6. Not in this plan
- **LOD (simpler copies for far away):** Godot makes them by itself on import, and these props have only some hundred triangles.
- **Normal maps:** the props looked good without them, and they make the file bigger.
- **Rigs and characters:** the lab does this well already.
- **Levels, level editor, repairing outside models:** the lab has them, with tests. Two copies would drift apart.
- **Text to 3D on your own computer:** TRELLIS.2, the model in your notes, asks for an NVIDIA card with at least 24 GB.
- **Unity, Unreal, FBX, USD:** none of the repos I could see uses them, so nobody would test them.
- **File compression (Draco, meshopt):** the `bpy` package cannot write it, and the props are small.
- **Physics data inside the glTF file:** the Khronos list still calls that extension a "Review Draft".
- **Free text to recipe inside the tool:** your coding agent does this better by reading `recipes`.
- **A website or dashboard:** `SPEC.md` and `AGENTS.md` say no.

## 7. Risks
| Risk | Sign that it is happening |
|---|---|
| Godot says "fine" for a broken file, because `--import` exits 0 | The check passes, but the evidence has no triangle number |
| A "must fail" test never fails, so it proves nothing | The pull request does not show the red result. Ask for it before you merge |
| Checks agree with each other but the prop is ugly | All green, but `preview.png` or `three.png` shows black, striped or floating parts |
| Baked pictures differ between computers | A test that compares hashes fails only in CI. Fix: compare sizes and brightness, not hashes |
| CI gets slow (Blender is about 1 GB, plus Godot and Chromium) | The `blender` job goes over 10 minutes. Fix: cache the downloads, paint only two recipes in CI |
| The kit and the lab grow into each other | A pull request here adds a rig, a level or a repair function |
| A Blender update changes the result | The LTS job and the newest job give different triangles or sizes |
| A download disappears or changes | The SHA-256 step fails. Never remove that step |
| An agent makes a check weaker to get green | The pull request changes a number in `tests/` and does not explain it |
| Wrong licence for an outside model | The licence in the spec is `vendor-terms` or `own-work`, but the author is a stranger |
| Money is lost in step 12 | More than one job for one quote, or a run with status `unknown` that nobody looked at |

## 8. Research
"Read" means the page or file was opened on 2026-12-23. "Search text only" means the page itself was blocked here, so check it first. "Ran" means tried on this computer.

| Source | What we learned | How sure |
|---|---|---|
| [Godot 4.7.2 checksums](https://github.com/godotengine/godot-builds/releases/download/4.7.2-stable/SHA512-SUMS.txt) | The official SHA-512 is the same as for the file used here. The SHA-256 in step 1 was made from this file | read, ran |
| [Godot command line docs](https://raw.githubusercontent.com/godotengine/godot-docs/4.7/tutorials/editor/command_line_tutorial.rst) | `--import` imports and quits; `--headless` is for computers without a screen | read |
| [Forum: things that exit 0 although they failed](https://forum.godotengine.org/t/things-that-exit-0-in-godot-4-headless-even-though-they-failed-measured-reproducible/145990) | Others saw the same exit 0 problem. I saw it with a cut file in 4.7.2 and 4.4.1 | search text only, ran |
| [Godot node name endings](https://raw.githubusercontent.com/godotengine/godot-docs/4.7/tutorials/assets_pipeline/importing_3d_scenes/node_type_customization.rst) | `-colonly` removes the visible mesh; `-`, `$` and `_` all work; a few simple shapes are advised for collision. The list in step 8 is from this page | read, ran `-colonly` and `-loop` |
| [Godot mesh LOD](https://raw.githubusercontent.com/godotengine/godot-docs/4.7/tutorials/3d/mesh_lod.rst) | Godot makes simpler meshes on import by itself | read |
| [glTF Validator](https://raw.githubusercontent.com/KhronosGroup/glTF-Validator/main/README.md) | Exit code is not 0 when there is an error; `-o` prints JSON; Apache-2.0. Version 2.0.0-dev.3.10 has a ready Linux program without Node; the SHA-256 in step 7 is from this download. It is still the newest [on npm](https://registry.npmjs.org/gltf-validator), from October 2024 | read, ran |
| [three on npm](https://registry.npmjs.org/three) | Newest is 0.188.0. The game template uses 0.187.0, so the judge does too | read, ran 0.187.0 |
| [three.js forum: metal looks dark](https://discourse.threejs.org/t/metal-objects-appear-dark/41852) | Metal without a reflection picture is black. I measured it with the chest | search text only, ran |
| [Playwright on npm](https://registry.npmjs.org/playwright) | Version 1.58.2 exists and has no install script. The browser is a separate download, seen here | read, ran |
| [bpy on PyPI](https://pypi.org/pypi/bpy/json) | Newest 5.3.1 and 5.2.6 (both need Python 3.13), 4.5.18 (Python 3.11). Licence GPL-3.0 | read, ran all three |
| [Blender 5.2 LTS](https://www.blender.org/releases/5-2/) | 5.2 is the long-support version, until July 2028. 5.3 is not | search text only |
| [Blender FAQ](https://www.blender.org/support/faq/) and [extension licences](https://docs.blender.org/manual/en/dev/extensions/licenses.html) | Published scripts that use Blender's Python: GNU GPL. Add-ons: GPL 3.0 or later | search text only |
| Blender: what you make with it is yours | Used in section 5, line 2 | from general knowledge, check first |
| [Khronos extension list](https://raw.githubusercontent.com/KhronosGroup/glTF/main/extensions/README.md) | `KHR_physics_rigid_bodies` is a "Review Draft" | read |
| [PyPI: first release from GitHub](https://raw.githubusercontent.com/pypi/warehouse/main/docs/user/trusted-publishers/creating-a-project-through-oidc.md) | A "pending publisher" works without a stored password, but does not reserve the name | read |
| [Scenario API usage](https://help.scenario.com/en/articles/api-usage-and-credits-creative-units/) | `?dryRun=true` gives the price without using credits. This page says API only for "Pro & above" | search text only |
| Scenario prices: [price page](https://www.scenario.com/pricing), [help page](https://help.scenario.com/en/articles/pricing-plans/) | $15 and $45 a month appear in all results. The name of the $15 plan (Starter or Creator) and its API access differ between pages. No price for one 3D model was found | search text only, sources disagree |
| [Scenario agent tool `model_run`](https://mcp.scenario.com/docs/tools/model-run) | It makes a paid job unless `dry_run=true` | search text only |
| `ghost-blender-lab` (private): `ingest.py`, `check_app.mjs`, `make_asset.py` | Repair of outside models, three.js check and rig checks exist there, with 23 test cases | read |
| `ghost-game-template`: `index.html`, `tools/package.mjs`, `AGENTS.md` | three.js 0.187.0; a folder line in the import map cannot be packed; `.md` files are not packed; 1.5 MB size limit; no reflection picture | read |
| Python `isatty()`, `urllib`, GitHub Release steps | Used in steps 11 and 12 | from general knowledge, check first |
