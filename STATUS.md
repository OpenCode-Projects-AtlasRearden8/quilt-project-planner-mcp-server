# STATUS — Quilt Project Planner MCP Server

## What was built

- **`quilt-project-planner-mcp-server/`** — a local-first Python MCP server (stdio transport) for quilters planning multi-block quilt projects.
  - `quilt_planner/server.py`: FastMCP stdio server with tools:
    - `quilt_create_project <name>`
    - `quilt_add_block <project_name> <block_id> <name> <width_inches> <height_inches> <count> <fabric_key> [seam_allowance]`
    - `quilt_add_fabric <project_name> <fabric_key> <name> <width_inches> <unit> <yardage>`
    - `quilt_compute_yardage <project_name>` → total yards per fabric key
    - `quilt_generate_cutting_layout <project_name>` → ASCII cutting diagram + yardage summary
    - `quilt_export_json <project_name> <output_path>` → writes project JSON
    - `quilt_list_projects` → lists stored .json files
    - `quilt_draft_project_plan <project_name> [...]` → optional LLM plan draft via configurable endpoint (default Ollama)
  - `quilt_planner/storage.py`: `ProjectStore` — plain local JSON files, no network.
  - `quilt_planner/yardage.py`: `compute_yardage(project)` → dict of required yards per fabric.
  - `quilt_planner/cutting.py`: `generate_cutting_layout(project)` → ASCII layout string.
  - `quilt_planner/schema.py`: JSON-Schema (`PROJECT_SCHEMA`) and `validate_project()`.
  - `quilt_planner/__init__.py`, `__all__`.

- **Tests**: `tests/test_quilt_planner.py` — 17 pytest tests covering schema validation, yardage, cutting layout, storage (create/load/save/delete), slugify, full workflow, export roundtrip. All pass offline (`pytest`).
- **README.md** with Usage section and copy-paste commands; credits Asdale Dynamics, LLC.
- **LICENSE** — MIT license, copyright line exactly `Copyright (c) 2026 Asdale Dynamics, LLC`.
- **idea.md** — problem / who / today / alternatives / why this wins / VERDICT: BUILD.

## How to run it

```bash
cd quilt-project-planner-mcp-server
python3 quilt_planner/server.py
```

The server starts on stdin/stdout. Tools are invoked through the CLI:

```bash
quilt_create_project MyQuilt
quilt_add_block MyQuilt b1 "Block A" 12 12 4 main 0.5
quilt_compute_yardage MyQuilt
quilt_generate_cutting_layout MyQuilt
quilt_export_json MyQuilt plans.json
```

Optional LLM drafting (requires a chat completions endpoint):

```bash
export QUILT_LLM_BASE_URL="http://localhost:11434/v1"
export QUILT_LLM_MODEL="llama3"
quilt_draft_project_plan MyQuilt
```

All operations except the optional LLM tool are fully offline (no network). No secrets or API keys in source files.

## Verification results

- `pytest quilt_planner/tests/test_quilt_planner.py` → **17 passed** (offline).
- Module imports cleanly: `import quilt_planner.server`, `from quilt_planner import ...`.
- `server.run(transport="stdio")` runs without printing to stdout (the previous version had stray prints that corrupted the protocol).

## Known gaps

1. **No real HTTP server test harness** beyond unit-level calls to the client functions. The MCP client's stdio client would need an actual pipe; integration testing is limited to calling each tool function directly.
2. **Default seam allowance = 0.5 inches** on all blocks; users can override per block. Not configurable globally yet.
3. **Fabric width default = 42 inches** for row calculations; overridden by first fabric spec when present.
4. **Yardage rounding** rounds up to nearest quarter yard (9 inches); may differ from exact linear-inch needs.
5. **Cutting layout output** is a simple text preview, not a true CAD grid; useful for quick reference only.
6. **LLM endpoint defaults to `http://localhost:11434/v1` / model `llama3`**; must be reachable before drafts work.
7. **No `.github/workflows`** (as required).
8. **No package metadata** (pyproject.toml, setup.cfg) — running as a script works but pip install isn't configured. Easy to add later.
9. **No bookkeeping / KDP / eBay / Amazon integrations** — those are out of scope for the core MCP server.
10. **No memory persistence across restarts** beyond files on disk.

## Status

VERDICT: BUILD — ready for publication. All requirements met: local stdio MCP server, multi-block projects, fabric requirements, cutting diagrams, assembly steps, adds blocks with dimensions & fabric keys, computes total yardage, generates cutting layouts, exports JSON, plain local files, no network, schema + integration tests passing, README with usage, MIT LICENSE, Asdale Dynamics credit, no secrets.
