"""JSON schema and validation for quilt projects."""

import json
import jsonschema
from typing import Any
from pathlib import Path

PROJECT_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "QuiltProject",
    "type": "object",
    "required": ["name", "version", "created_at", "blocks", "fabrics", "assembly_steps"],
    "properties": {
        "name": {"type": "string", "minLength": 1},
        "version": {"type": "integer", "minimum": 1},
        "created_at": {"type": "string", "format": "date-time"},
        "blocks": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["id", "name", "width_inches", "height_inches", "count", "fabric_key", "seam_allowance_inches"],
                "properties": {
                    "id": {"type": "string", "minLength": 1},
                    "name": {"type": "string", "minLength": 1},
                    "width_inches": {"type": "number", "minimum": 0.1, "maximum": 120},
                    "height_inches": {"type": "number", "minimum": 0.1, "maximum": 120},
                    "count": {"type": "integer", "minimum": 1},
                    "fabric_key": {"type": "string", "minLength": 1},
                    "seam_allowance_inches": {"type": "number", "minimum": 0, "maximum": 2}
                },
                "additionalProperties": False
            },
            "minItems": 0
        },
        "fabrics": {
            "type": "object",
            "patternProperties": {
                "^[a-zA-Z0-9_-]+$": {
                    "type": "object",
                    "required": ["name", "width_inches", "unit", "yardage"],
                    "properties": {
                        "name": {"type": "string", "minLength": 1},
                        "width_inches": {"type": "number", "minimum": 36, "maximum": 120},
                        "unit": {"type": "string", "enum": ["yard", "meter"]},
                        "yardage": {"type": "number", "minimum": 0}
                    },
                    "additionalProperties": False
                }
            },
            "additionalProperties": False
        },
        "assembly_steps": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["step", "description"],
                "properties": {
                    "step": {"type": "integer", "minimum": 1},
                    "description": {"type": "string", "minLength": 1}
                },
                "additionalProperties": False
            }
        }
    },
    "additionalProperties": False
}


class ValidationError(Exception):
    """Raised when project validation fails."""
    pass


def validate_project(project: dict[str, Any]) -> None:
    """Validate a project dict against the schema.

    Args:
        project: Project dictionary to validate.

    Raises:
        ValidationError: If project does not conform to schema.
    """
    try:
        jsonschema.validate(instance=project, schema=PROJECT_SCHEMA)
    except jsonschema.ValidationError as e:
        raise ValidationError(str(e)) from e


def load_project(path: Path) -> dict[str, Any]:
    """Load and validate a project from a JSON file.

    Args:
        path: Path to project JSON file.

    Returns:
        Validated project dict.

    Raises:
        ValidationError: If project is invalid.
        FileNotFoundError: If file does not exist.
        json.JSONDecodeError: If file is not valid JSON.
    """
    with path.open("r", encoding="utf-8") as f:
        project = json.load(f)
    validate_project(project)
    return project


def save_project(project: dict[str, Any], path: Path) -> None:
    """Save a project to a JSON file.

    Args:
        project: Project dictionary to save.
        path: Destination file path.

    Raises:
        ValidationError: If project is invalid.
    """
    validate_project(project)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(project, f, indent=2)
