"""FastMCP stdio MCP server for quilters planning multi-block quilt projects.

Runs on stdin/stdout (stdio transport). All tools are fully offline except the
optional LLM drafting tool, which falls back gracefully when no endpoint is
reachable. No prints to stdout so the stdio protocol stays clean.
"""

import json
from pathlib import Path
from typing import Any, Optional

from mcp.server.mcpserver import MCPServer

from .schema import PROJECT_SCHEMA, validate_project
from .storage import ProjectStore, ProjectError
from .yardage import compute_yardage
from .cutting import generate_cutting_layout
from .planner import draft_project_plan, LLMError

server = MCPServer("quilt-planner")


@server.tool(name="quilt_create_project", title="Create a new project")
def create_project(project_name: str) -> dict[str, Any]:
    """Create a new empty quilt project stored as a plain JSON file."""
    store = ProjectStore()
    return store.create(project_name)


@server.tool(name="quilt_add_block", title="Add a block to a project")
def add_block(
    project_name: str,
    block_id: str,
    name: str,
    width_inches: float,
    height_inches: float,
    count: int,
    fabric_key: str,
    seam_allowance: float = 0.5,
) -> dict[str, Any]:
    """Add a block to an existing project and persist it."""
    store = ProjectStore()
    project = store.load(project_name)
    block = {
        "id": block_id,
        "name": name,
        "width_inches": round(width_inches + seam_allowance * 2, 4),
        "height_inches": round(height_inches + seam_allowance * 2, 4),
        "count": count,
        "fabric_key": fabric_key,
        "seam_allowance_inches": seam_allowance,
    }
    project["blocks"].append(block)
    validate_project(project)
    store.save(project)
    return project


@server.tool(name="quilt_add_fabric", title="Add a fabric to a project")
def add_fabric(
    project_name: str,
    fabric_key: str,
    name: str,
    width_inches: float,
    unit: str,
    yardage: float,
) -> dict[str, Any]:
    """Add a fabric specification to an existing project."""
    store = ProjectStore()
    project = store.load(project_name)
    unit_lower = unit.lower()
    if unit_lower not in ("yard", "meter"):
        raise ValueError(f"Unsupported fabric unit {unit} for {fabric_key}")
    project["fabrics"][fabric_key] = {
        "name": name,
        "width_inches": width_inches,
        "unit": unit_lower,
        "yardage": yardage,
    }
    validate_project(project)
    store.save(project)
    return project


@server.tool(name="quilt_compute_yardage", title="Compute total yardage needed")
def compute_yardage_tool(project_name: str) -> dict[str, float]:
    """Compute total yardage needed per fabric key."""
    store = ProjectStore()
    project = store.load(project_name)
    return compute_yardage(project)


@server.tool(name="quilt_generate_cutting_layout", title="Generate cutting layout")
def generate_layout(project_name: str) -> str:
    """Generate an ASCII cutting layout for the project."""
    store = ProjectStore()
    project = store.load(project_name)
    return generate_cutting_layout(project)


@server.tool(name="quilt_export_json", title="Export project JSON")
def export_json(project_name: str, output_path: str) -> str:
    """Export the project to a JSON file at output_path."""
    store = ProjectStore()
    project = store.load(project_name)
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(project, indent=2), encoding="utf-8")
    return str(path)


@server.tool(name="quilt_list_projects", title="List project files")
def list_projects() -> list[str]:
    """List all stored project files."""
    store = ProjectStore()
    return sorted(str(p) for p in store.directory.glob("*.json"))


@server.tool(name="quilt_draft_project_plan", title="Draft project plan via LLM")
def draft_plan(
    project_name: str,
    base_url: Optional[str] = None,
    model: Optional[str] = None,
    max_tokens: int = 800,
) -> str:
    """Draft a project plan using an OpenAI-compatible endpoint (default Ollama)."""
    store = ProjectStore()
    project = store.load(project_name)
    return draft_project_plan(project=project, base_url=base_url, model=model, max_tokens=max_tokens)


def main() -> None:
    server.run(transport="stdio")


if __name__ == "__main__":
    main()
