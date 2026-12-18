"""Yardage computation for quilt blocks.

Computes total fabric needed per fabric key and linear yardage in yards,
converted from inches using the standard 36-inch inch-per-yard conversion.
Cuts pieces at a default seam allowance of 0.5 inches on each side (total +1.0).
"""

import math
from typing import Dict, List

INCH_PER_YARD = 36.0
SEAM_ALLOWANCE_INCHES = 0.5
DEFAULT_FABRIC_WIDTH_INCHES = 42.0


def piece_dimensions(block: dict) -> tuple[float, float]:
    """Return cut piece width and height including seam allowance."""
    w = round(block["width_inches"] + SEAM_ALLOWANCE_INCHES * 2, 4)
    h = round(block["height_inches"] + SEAM_ALLOWANCE_INCHES * 2, 4)
    return w, h


def compute_yardage(project: dict) -> Dict[str, float]:
    """Compute required yards per fabric key for the project.

    For each fabric, sum the linear inches needed across all blocks using that
    fabric, assuming pieces are cut in rows across the fabric width (default
    42 inches). Convert linear inches to yards and round up to the nearest
    quarter yard (0.25 yd = 9 inches), which is the standard quilting increment.

    Args:
        project: Validated project dict with blocks and fabrics.

    Returns:
        Dict mapping fabric_key -> required yards (float).
    """
    blocks = project.get("blocks", [])
    fabrics = project.get("fabrics", {})
    results: Dict[str, float] = {}

    for fabric_key, fabric_spec in fabrics.items():
        fabric_width = fabric_spec.get("width_inches", DEFAULT_FABRIC_WIDTH_INCHES)
        total_linear_inches = 0.0

        for block in blocks:
            if block.get("fabric_key") != fabric_key:
                continue
            count = block.get("count", 1)
            pw, ph = piece_dimensions(block)
            pieces_per_row = max(1, int(fabric_width // pw))
            rows = math.ceil(count / pieces_per_row)
            total_linear_inches += rows * ph

        yards = total_linear_inches / INCH_PER_YARD
        # Round up to nearest 0.25 yard
        required = math.ceil(yards * 4) / 4
        results[fabric_key] = round(required, 3)

    return results
