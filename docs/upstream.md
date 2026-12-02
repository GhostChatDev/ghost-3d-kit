# Upstream sources

Sources read while writing this kit. Nothing from them is copied or vendored.

| Source | What was used | Revision / date checked |
| --- | --- | --- |
| https://github.com/scenario-labs/skills | The idea of agent skills that check price before spending and work through the Scenario MCP server. No files copied. | `main` at commit `90a863e445c8db41c580fd489842c4e905474efe` (2026-12-02) |
| https://docs.scenario.com/get-started/generation/3d-model-generation/ | Custom-endpoint plus polling pattern for 3D jobs | read 2026-12-02 |
| https://docs.scenario.com/get-started/documentation/key-capabilities-at-a-glance | Basic auth with API key and secret | seen in search results 2026-12-02 |

## Limits

- Scenario model IDs, schemas, prices and MCP tool names were **not** checked
  and are not used anywhere in this repository.
- The Blender script uses Blender's standard `bpy` API and its built-in glTF
  exporter. It was **not** run with a real Blender during this task (no Blender
  in the build environment).
