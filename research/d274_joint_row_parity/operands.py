"""Literal C and one neutral-shell transport of the retained D273 B donor."""

from research.d273_shared_row_parity.operands import B


C = (
    ("H8", 22), ("H1", 28), ("H7", 21), ("H4", 23), ("H9", 17),
    ("H5", 20), ("L8", 1), ("L8", 2), ("L4", 7), ("L12", 0),
    ("L9", 4), ("L6", 8), ("L6", 9), ("L1", 15), ("L12", 5),
    ("L7", 11), ("L7", 12), ("L6", 14), ("L8", 13), ("L12", 10),
    ("L7", 16), ("L5", 19), ("H2", 6), ("L2", 24), ("H3", 3),
    ("L3", 25), ("L11", 18), ("L4", 26), ("L4", 27), ("L3", 29),
    ("L3", 30),
)

ROWS = {"shell-B": (("L3", 0), *((role, w + 1) for role, w in B), ("L3", 26)), "C": C}
