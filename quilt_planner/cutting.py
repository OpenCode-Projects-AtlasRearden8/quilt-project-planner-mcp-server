"""Cutting layout generation for quilt blocks.

Produces a simple ASCII cutting diagram and reports the number of strips/rows
needed per fabric, plus total yardage.
"""

import math
from typing import List

from .yardage import SEAM_ALLOWANCE_INCHES


def generate_cutting_layout(project: dict) -> str:
    """Generate an ASCII cutting layout for the given project dict.

    For each block, the output shows the block name, count, dimensions,
    and a simple row layout across a standard 42-inch wide fabric.

    Args:
        project: Validated project dict with blocks and fabrics.

    Returns:
        A multi-line ASCII cutting layout string.
    """
    blocks = project.get("blocks", [])
    fabrics = project.get("fabrics", {})
    lines: List[str] = []

    lines.append("=== Cutting Layout ===")
    lines.append(f"Fabric width: 42 in (default)")
    lines.append("")

    for block in blocks:
        name = block["name"]
        count = block["count"]
        pw, ph = _piece_dimensions_including(block)
        fk = block.get("fabric_key", "unknown")
        lines.append(f"Block: {name} ({count} x {pw}\"x{ph}\") fabric: {fk}")
        lines.append(f"  Cut count: {count}")

        # Determine rows needed
        fk_spec = fabrics.get(fk, {})
        fabric_width = fk_spec.get("width_inches", 42)
        pieces_per_row = max(1, int(fabric_width // pw))
        rows = max(1, int(math.ceil(count / pieces_per_row)))
        lines.append(f"  Layout: {rows} row(s), {pieces_per_row} piece(s) per row")

        # ASCII line preview
        lines.append(f"  Row preview: {' '.join([' ' * int(pw)] * min(pieces_per_row, count))}")
        count_after = count - pieces_per_row
        if count_after > 0:
            lines.append(f"  Next rows: similar pattern")

        lines.append("")

    lines.append("=== Yardage Summary ===")
    from .yardage import compute_yardage
    yardage = compute_yardage(project)
    for fk, yards in yardage.items():
        lines.append(f"  {fk}: {yards} yards needed")

    return "\n".join(lines)


def _piece_dimensions_including(block: dict) -> tuple[float, float]:
    """Width and height of cut piece including seam allowance."""
    w = round(block["width_inches"] + SEAM_ALLOWANCE_INCHES * 2, 4)
    h = round(block["height_inches"] + SEAM_ALLOWANCE_INCHES * 2, 4)
    return w, h
