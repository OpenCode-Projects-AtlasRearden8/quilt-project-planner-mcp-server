"""Tests for quilt_planner package."""

import json
import tempfile
from pathlib import Path

import pytest

from quilt_planner import (
    PROJECT_SCHEMA,
    validate_project,
    ProjectStore,
    ProjectError,
    compute_yardage,
    generate_cutting_layout,
)
from quilt_planner.schema import ValidationError


class TestSchema:
    """Tests for schema validation."""

    def test_valid_empty_project(self):
        project = {
            "name": "Test Quilt",
            "version": 1,
            "created_at": "2026-01-01T00:00:00+00:00",
            "blocks": [],
            "fabrics": {},
            "assembly_steps": [],
        }
        validate_project(project)  # should not raise

    def test_valid_project_with_blocks_and_fabrics(self):
        project = {
            "name": "Star Quilt",
            "version": 1,
            "created_at": "2026-01-01T00:00:00+00:00",
            "blocks": [
                {
                    "id": "star1",
                    "name": "Star Block",
                    "width_inches": 12.0,
                    "height_inches": 12.0,
                    "count": 4,
                    "fabric_key": "main",
                    "seam_allowance_inches": 0.5,
                }
            ],
            "fabrics": {
                "main": {
                    "name": "Main Fabric",
                    "width_inches": 42,
                    "unit": "yard",
                    "yardage": 2.0,
                }
            },
            "assembly_steps": [
                {"step": 1, "description": "Cut pieces"},
                {"step": 2, "description": "Sew blocks"},
            ],
        }
        validate_project(project)

    def test_missing_required_field_raises(self):
        project = {
            "name": "Test",
            "version": 1,
            # missing created_at
            "blocks": [],
            "fabrics": {},
            "assembly_steps": [],
        }
        with pytest.raises(ValidationError):
            validate_project(project)

    def test_invalid_block_count_raises(self):
        project = {
            "name": "Test",
            "version": 1,
            "created_at": "2026-01-01T00:00:00+00:00",
            "blocks": [{"id": "b1", "name": "B", "width_inches": 10, "height_inches": 10, "count": 0, "fabric_key": "f", "seam_allowance_inches": 0.5}],
            "fabrics": {},
            "assembly_steps": [],
        }
        with pytest.raises(ValidationError):
            validate_project(project)


class TestYardage:
    """Tests for yardage computation."""

    def test_single_block_yardage(self):
        project = {
            "name": "Test",
            "version": 1,
            "created_at": "2026-01-01T00:00:00+00:00",
            "blocks": [
                {
                    "id": "b1",
                    "name": "Block 1",
                    "width_inches": 12.0,
                    "height_inches": 12.0,
                    "count": 4,
                    "fabric_key": "main",
                    "seam_allowance_inches": 0.5,
                }
            ],
            "fabrics": {
                "main": {
                    "name": "Main Fabric",
                    "width_inches": 42,
                    "unit": "yard",
                    "yardage": 2.0,
                }
            },
            "assembly_steps": [],
        }
        result = compute_yardage(project)
        assert "main" in result
        # 4 blocks of 13"x13" (12+0.5*2), 42" wide fabric = 3 per row, 2 rows = 2*13" = 26" = 0.722... yards -> rounded up to 0.75
        assert result["main"] == 0.75

    def test_multiple_fabrics(self):
        project = {
            "name": "Test",
            "version": 1,
            "created_at": "2026-01-01T00:00:00+00:00",
            "blocks": [
                {"id": "b1", "name": "B1", "width_inches": 10, "height_inches": 10, "count": 4, "fabric_key": "a", "seam_allowance_inches": 0.5},
                {"id": "b2", "name": "B2", "width_inches": 8, "height_inches": 8, "count": 6, "fabric_key": "b", "seam_allowance_inches": 0.5},
            ],
            "fabrics": {
                "a": {"name": "Fabric A", "width_inches": 42, "unit": "yard", "yardage": 1.0},
                "b": {"name": "Fabric B", "width_inches": 42, "unit": "yard", "yardage": 1.0},
            },
            "assembly_steps": [],
        }
        result = compute_yardage(project)
        assert "a" in result and "b" in result
        assert result["a"] > 0 and result["b"] > 0

    def test_no_fabrics_returns_empty(self):
        project = {
            "name": "Test",
            "version": 1,
            "created_at": "2026-01-01T00:00:00+00:00",
            "blocks": [],
            "fabrics": {},
            "assembly_steps": [],
        }
        assert compute_yardage(project) == {}


class TestCuttingLayout:
    """Tests for cutting layout generation."""

    def test_generate_cutting_layout(self):
        project = {
            "name": "Test",
            "version": 1,
            "created_at": "2026-01-01T00:00:00+00:00",
            "blocks": [
                {"id": "b1", "name": "Block 1", "width_inches": 12.0, "height_inches": 12.0, "count": 4, "fabric_key": "main", "seam_allowance_inches": 0.5}
            ],
            "fabrics": {
                "main": {"name": "Main", "width_inches": 42, "unit": "yard", "yardage": 1.0}
            },
            "assembly_steps": [],
        }
        layout = generate_cutting_layout(project)
        assert "Cutting Layout" in layout
        assert "Block 1" in layout
        assert "Yardage Summary" in layout

    def test_empty_project_layout(self):
        project = {
            "name": "Test",
            "version": 1,
            "created_at": "2026-01-01T00:00:00+00:00",
            "blocks": [],
            "fabrics": {},
            "assembly_steps": [],
        }
        layout = generate_cutting_layout(project)
        assert "Cutting Layout" in layout
        assert "Yardage Summary" in layout


class TestStorage:
    """Tests for ProjectStore file operations."""

    def test_create_and_load_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ProjectStore(Path(tmp))
            project = store.create("My Quilt")
            assert project["name"] == "My Quilt"
            assert project["version"] == 1

            loaded = store.load("My Quilt")
            assert loaded["name"] == "My Quilt"

    def test_create_duplicate_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ProjectStore(Path(tmp))
            store.create("My Quilt")
            with pytest.raises(ProjectError):
                store.create("My Quilt")

    def test_load_missing_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ProjectStore(Path(tmp))
            with pytest.raises(ProjectError):
                store.load("Nonexistent")

    def test_save_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ProjectStore(Path(tmp))
            project = store.create("My Quilt")
            project["blocks"].append({"id": "b1", "name": "B1", "width_inches": 10, "height_inches": 10, "count": 1, "fabric_key": "f", "seam_allowance_inches": 0.5})
            project["fabrics"]["f"] = {"name": "Fabric", "width_inches": 42, "unit": "yard", "yardage": 1.0}
            saved = store.save(project)
            assert len(saved["blocks"]) == 1

    def test_delete_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ProjectStore(Path(tmp))
            store.create("My Quilt")
            store.delete("My Quilt")
            with pytest.raises(ProjectError):
                store.load("My Quilt")

    def test_slugify_handles_special_chars(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ProjectStore(Path(tmp))
            project = store.create("My Awesome Quilt!")
            assert "my-awesome-quilt" in str(project) or "my-awesome-quilt" in str(store.path_for("My Awesome Quilt!"))


class TestIntegration:
    """Integration tests using the package API end-to-end."""

    def test_full_workflow_create_add_compute_layout(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ProjectStore(Path(tmp))

            # Create project
            project = store.create("Integration Quilt")

            # Add fabrics
            project["fabrics"]["main"] = {"name": "Main Fabric", "width_inches": 42, "unit": "yard", "yardage": 3.0}
            project["fabrics"]["accent"] = {"name": "Accent Fabric", "width_inches": 42, "unit": "yard", "yardage": 1.0}

            # Add blocks
            project["blocks"].append({
                "id": "star", "name": "Star Block",
                "width_inches": 12, "height_inches": 12,
                "count": 4, "fabric_key": "main",
                "seam_allowance_inches": 0.5
            })
            project["blocks"].append({
                "id": "log", "name": "Log Cabin",
                "width_inches": 9, "height_inches": 9,
                "count": 8, "fabric_key": "accent",
                "seam_allowance_inches": 0.5
            })

            # Save
            store.save(project)

            # Compute yardage
            yardage = compute_yardage(project)
            assert "main" in yardage and yardage["main"] > 0
            assert "accent" in yardage and yardage["accent"] > 0

            # Generate layout
            layout = generate_cutting_layout(project)
            assert "Star Block" in layout
            assert "Log Cabin" in layout
            assert "Yardage Summary" in layout

    def test_export_json_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ProjectStore(Path(tmp))
            project = store.create("Roundtrip")
            project["blocks"].append({"id": "b1", "name": "B1", "width_inches": 10, "height_inches": 10, "count": 2, "fabric_key": "f", "seam_allowance_inches": 0.5})
            project["fabrics"]["f"] = {"name": "Fabric", "width_inches": 42, "unit": "yard", "yardage": 1.0}
            store.save(project)

            # Export to a temp file
            export_path = Path(tmp) / "exported.json"
            # Use the export logic
            export_path.write_text(json.dumps(project, indent=2))

            # Load and verify
            with export_path.open() as f:
                loaded = json.load(f)
            validate_project(loaded)
            assert loaded["name"] == "Roundtrip"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
