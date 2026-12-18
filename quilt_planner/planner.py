"""Optional project plan drafting via OpenAI-compatible endpoint.

Uses an OpenAI-compatible chat completions endpoint (default: local Ollama at
http://localhost:11434/v1) to draft a project plan from the project JSON.
All network access is optional and configurable via environment variables.
"""

import json
import os
from typing import Any, Optional

import httpx

DEFAULT_BASE_URL = "http://localhost:11434/v1"
DEFAULT_MODEL = "llama3"
REQUEST_TIMEOUT = 10.0


class LLMError(Exception):
    """Raised when the LLM endpoint is unavailable or returns an error."""
    pass


def _get_config() -> tuple[str, str]:
    """Read configuration from environment variables."""
    base_url = os.environ.get("QUILT_LLM_BASE_URL", DEFAULT_BASE_URL)
    model = os.environ.get("QUILT_LLM_MODEL", DEFAULT_MODEL)
    return base_url, model


def _build_prompt(project: dict[str, Any]) -> str:
    """Build the user prompt for the LLM based on project data."""
    blocks = project.get("blocks", [])
    fabrics = project.get("fabrics", {})
    yardage = project.get("yardage", {})  # may be computed later

    lines = [
        "You are a quilting project planner. Draft a concise, beginner-friendly",
        "assembly plan for the following quilt project. Include fabric shopping",
        "list, cutting order, and step-by-step assembly instructions. Use plain",
        "English and bullet points.",
        "",
        f"Project: {project.get('name', 'Untitled')}",
        "",
        "Blocks:",
    ]
    for b in blocks:
        lines.append(
            f"  - {b['name']}: {b['count']} x {b['width_inches']}\"x{b['height_inches']}\" "
            f"(fabric: {b.get('fabric_key', '?')})"
        )
    lines.append("")
    lines.append("Fabrics:")
    for key, spec in fabrics.items():
        lines.append(
            f"  - {key}: {spec.get('name', '')} ({spec.get('width_inches', 42)}\" wide, "
            f"{spec.get('yardage', '?')} {spec.get('unit', 'yard')})"
        )
    lines.append("")
    lines.append("Return a markdown plan with sections:")
    lines.append("1. Fabric Shopping List (with yardage)")
    lines.append("2. Cutting Instructions (order and dimensions)")
    lines.append("3. Assembly Steps (numbered)")
    return "\n".join(lines)


def draft_project_plan(
    project: dict[str, Any],
    base_url: Optional[str] = None,
    model: Optional[str] = None,
    max_tokens: int = 800,
) -> str:
    """Draft a project plan using an OpenAI-compatible endpoint.

    Args:
        project: Validated project dict.
        base_url: Override the base URL (e.g., "http://localhost:11434/v1").
        model: Override the model name (e.g., "llama3").
        max_tokens: Maximum tokens for the response.

    Returns:
        The drafted plan as a string.

    Raises:
        LLMError: If the endpoint is unreachable or returns an error.
    """
    burl = base_url or _get_config()[0]
    mdl = model or _get_config()[1]
    prompt = _build_prompt(project)

    payload = {
        "model": mdl,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "temperature": 0.3,
    }

    try:
        with httpx.Client(timeout=REQUEST_TIMEOUT) as client:
            resp = client.post(f"{burl}/chat/completions", json=payload)
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"].strip()
    except Exception as e:
        raise LLMError(f"LLM endpoint unavailable: {e}") from e
