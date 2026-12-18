Problem: Quilters planning multi-block projects must manually compute total fabric yardage and cutting layouts, which is error-prone; for example, a quilt with two 12-inch star blocks plus four 9-inch log-cabin blocks requires adding up strips, rectangles, and seam allowances by hand, and a single miscalculation leaves them short on fabric.
Who: Hobby quilters and small craft-business owners who sew multi-block quilts and want exact yardage before buying fabric.
Today: They sketch layouts on paper, total dimensions with a calculator, and order extra fabric "just in case," wasting money or running short mid-project.
Alternatives: QuiltCalc (a general yardage calculator that lacks block-level assembly tracking) and PreQuilt (a design tool focused on coloring/layouts rather than cutting diagrams and JSON export).
Why this wins: A local stdio MCP server that stores plain files, adds blocks with dimensions and fabric keys, computes total yardage, generates cutting layouts, exports JSON, and optionally drafts project plans via a local OpenAI-compatible endpoint (default Ollama) with no keys and no network.
VERDICT: BUILD
