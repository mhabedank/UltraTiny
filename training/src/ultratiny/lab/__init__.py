"""Core lab (specs/011-kern-labor): candidate model cores compared on the PC and the board.

Nothing here is a product path: no UTNY format change, no runtime change. See
specs/011-kern-labor/plan.md for the layout and research.md for the decisions (R1-R15).
"""

CORES = ("T0", "T1", "G", "S", "R")
SIZES = {"60k": 60_000, "200k": 200_000, "600k": 600_000}
