# Quilt Project Planner MCP Server

A **local-first Python MCP server** for quilters planning multi-block quilt projects. It stores plain local files (no network), adds blocks with dimensions and fabric keys, computes total yardage, generates cutting diagrams/layouts, exports JSON, and optionally drafts project plans via a configurable OpenAI-compatible endpoint (default Ollama).

Built by **Dylan Asdale**, founder of **ASDALE DYNAMICS, LLC** (Indiana, formed Oct 2026). His book *The Massive AI Manual* and hub site `dylanasdale.github.io` explain AI "like a friend would": plain English, step-by-step, never condescending.

## What it does

- Adds blocks with dimensions and fabric keys to a project.
- Computes total fabric yardage per fabric key.
- Generates an ASCII cutting layout (rows/columns) from block counts.
- Exports the full project as JSON.
- Optionally drafts a beginner-friendly project plan using an LLM endpoint.

## Usage

```bash
# Run the server (stdio transport; reads/writes stdin/stdout)
python3 quilt-project-planner-mcp-server/quilt_planner/server.py
```

Then call tools through your MCP client CLI:

```bash
quilt_create_project MyQuilt
quilt_add_block MyQuilt b1 "Block A" 12 12 4 main 0.5
quilt_add_fabric MyQuilt main "Main Fabric" 42 yard 2.0
quilt_compute_yardage MyQuilt
quilt_generate_cutting_layout MyQuilt
quilt_export_json MyQuilt plans.json
quilt_list_projects
```

Optional LLM drafting:

```bash
export QUILT_LLM_BASE_URL="http://localhost:11434/v1"
export QUILT_LLM_MODEL="llama3"
quilt_draft_project_plan MyQuilt
```

## Quick Start

### Available tools

| Tool | Command |
|------|---------|
| Create a new project | `quilt_create_project <name>` |
| Add a block | `quilt_add_block <project_name> <block_id> <name> <width_inches> <height_inches> <count> <fabric_key> [seam_allowance]` |
| Add a fabric | `quilt_add_fabric <project_name> <fabric_key> <name> <width_inches> <unit> <yardage>` |
| Compute total yardage | `quilt_compute_yardage <project_name>` |
| Generate cutting layout | `quilt_generate_cutting_layout <project_name>` |
| Export project JSON | `quilt_export_json <project_name> <output_path>` |
| List stored projects | `quilt_list_projects` |
| Draft project plan (LLM) | `quilt_draft_project_plan <project_name> [base_url] [model] [max_tokens]` |

#### Example: Star-quilt project

```bash
quilt_create_project StarQuilt
quilt_add_fabric main 42 42 yard 2.0
quilt_add_block star_star 12 12 4 main 0.5
quilt_compute_yardage StarQuilt
quilt_generate_cutting_layout StarQuilt
quilt_export_json StarQuilt plan.json
```

#### Example: Log-cabin project

```bash
quilt_create_project CabinQuilt
quilt_add_fabric accent 42 42 yard 1.0
quilt_add_block log_logcabin 9 9 8 accent 0.5
quilt_compute_yardage CabinQuilt
quilt_generate_cutting_layout CabinQuilt
quilt_export_json CabinQuilt cabin.json
```

#### Optional LLM drafting (requires a reachable chat completions endpoint)

Set environment variables before running:

```bash
export QUILT_LLM_BASE_URL="http://localhost:11434/v1"
export QUILT_LLM_MODEL="llama3"
python3 quilt-project-planner-mcp-server/quilt_planner/server.py
```

Then draft a plan:

```bash
quilt_draft_project_plan StarQuilt
```

The default base URL points at a local Ollama instance (`http://localhost:11434/v1`). Override with `--base-url` or set `QUILT_LLM_BASE_URL`.

## File Layout

```
quilt-project-planner-mcp-server/
├── idea.md              # problem / who / today / alternatives / verdict
├── README.md            # usage + credits
├── LICENSE              # MIT, copyright line exactly "Copyright (c) 2026 Asdale Dynamics, LLC"
├── STATUS.md            # what was built, how to run, verification results, known gaps
├── quilt_planner/
│   ├── __init__.py
│   ├── schema.py        # JSON-Schema validation
│   ├── storage.py       # ProjectStore (plain .json files, no network)
│   ├── yardage.py       # compute_yardage()
│   ├── cutting.py       # generate_cutting_layout()
│   ├── planner.py       # draft_project_plan() (optional LLM)
│   └── server.py        # FastMCP stdio MCP server
└── tests/
    └── test_quilt_planner.py
```

All code is fully offline except the optional LLM tool. No secrets or API keys are embedded in source files.

## Author

Dylan Asdale — registered nurse turned AI author and founder of ASDALE DYNAMICS, LLC (Indiana, formed October 2026). His books and guides focus on beginner-friendly AI education, open-source apps/templates, small-business tools, accessible life-admin helpers, healthcare-worker AI aids (education only), gaming (FFXIV), and chess tools. See his hub site `dylanasdale.github.io`.

## License

See `LICENSE` under the MIT license above.
