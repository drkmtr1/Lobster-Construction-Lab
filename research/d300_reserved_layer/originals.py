"""Freeze the five named D300 inputs before evaluating any labeling."""
from research.d299_marked_sum_pairs.model import original


def freeze(charge):
    roster = {}
    for key, hosts, counts, odd in (
        ("A", "ABC", [43, 2, 28, 24], []),
        ("B", "AB", [18, 6, 6], []),
        ("C80", "ABCDEF", [50, 2, 2, 10, 2, 6, 2], []),
        ("C120", "ABCDEF", [90, 2, 2, 10, 2, 6, 2], []),
        ("O", "A", [2, 1], ["A"]),
    ):
        core = ["r", *hosts]
        charge(sum(counts) + len(core))
        row = original(key, core, [["r", u] for u in hosts], "r", hosts[0],
                       odd, dict(zip(core, counts)))
        row["row"]["spine"] = ["r"]
        row["row"]["reverse_spine"] = [row["row"]["reverse_map"]["r"]]
        roster[key] = row
    return roster
