"""Local file-based project storage for quilt projects.

All projects are stored as plain JSON files on disk. No network connectivity
is required for core storage operations.
"""

import json
import re
from pathlib import Path
from typing import Any, Optional

from .schema import load_project, save_project, ValidationError


class ProjectError(Exception):
    """Raised when a project operation fails."""
    pass


class ProjectStore:
    """Store quilt projects as plain local JSON files.

    Each project is a separate .json file in a user-specified directory,
    named after a slug of the project name. Operations are fully offline.
    """

    def __init__(self, directory: Optional[Path] = None):
        """Initialize the project store.

        Args:
            directory: Directory where project JSON files are stored.
                       Defaults to a ".quilts" subdirectory next to the module.
        """
        if directory is None:
            directory = Path(__file__).parent / ".quilts"
        self.directory = directory
        self.directory.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def slugify(name: str) -> str:
        """Convert a project name to a filesystem-safe slug.

        Args:
            name: Human-readable project name.

        Returns:
            Lowercase slug with non-alphanumeric characters collapsed to dashes.
        """
        slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        return slug or "project"

    def path_for(self, project_id: str) -> Path:
        """Return the file path for a project slug."""
        return self.directory / f"{self.slugify(project_id)}.json"

    def create(self, name: str) -> dict[str, Any]:
        """Create a new empty project.

        Args:
            name: Human-readable project name. Used to derive the file slug.

        Returns:
            The newly created validated project dict.

        Raises:
            ProjectError: If a project with this name already exists.
        """
        path = self.path_for(name)
        if path.exists():
            raise ProjectError(f"Project '{name}' already exists at {path}")
        project = {
            "name": name,
            "version": 1,
            "created_at": self._now_iso(),
            "blocks": [],
            "fabrics": {},
            "assembly_steps": []
        }
        try:
            save_project(project, path)
        except ValidationError as e:
            raise ProjectError(f"Cannot create project: {e}") from e
        return project

    def load(self, name: str) -> dict[str, Any]:
        """Load an existing project by name.

        Args:
            name: Project name (slugged to find the file).

        Returns:
            Validated project dict.

        Raises:
            ProjectError: If the project does not exist or fails validation.
        """
        path = self.path_for(name)
        if not path.exists():
            raise ProjectError(f"Project '{name}' not found at {path}")
        try:
            return load_project(path)
        except (ValidationError, json.JSONDecodeError) as e:
            raise ProjectError(f"Project '{name}' is invalid: {e}") from e

    def save(self, project: dict[str, Any]) -> dict[str, Any]:
        """Save a project back to disk under its name.

        Args:
            project: Project dict to save (must pass validation).

        Returns:
            The saved project dict.

        Raises:
            ProjectError: If save fails.
        """
        path = self.path_for(project["name"])
        try:
            save_project(project, path)
        except ValidationError as e:
            raise ProjectError(f"Cannot save project: {e}") from e
        return project

    def delete(self, name: str) -> None:
        """Delete a project file.

        Args:
            name: Project name (slugged to find the file).

        Raises:
            ProjectError: If the project does not exist.
        """
        path = self.path_for(name)
        if not path.exists():
            raise ProjectError(f"Project '{name}' not found at {path}")
        path.unlink()

    @staticmethod
    def _now_iso() -> str:
        """Return the current UTC time as an ISO 8601 formatted string."""
        from datetime import datetime, timezone
        return datetime.now(timezone.utc).isoformat()
