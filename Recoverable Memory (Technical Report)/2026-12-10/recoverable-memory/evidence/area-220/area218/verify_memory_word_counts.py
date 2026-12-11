"""Check the empty-word and duplicate-word bridge for the area-218 receipts.

Run with the standard library from this review folder or any working directory.
This validates the premise of the existing exact-cardinality refutations for
twenty-word multisets. The signed classification and forced-slice join proofs
are separate checks.
"""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RECEIPT = ROOT / "round-next-2026-11-26/results/memory-completions.json"
EXPECTED = "d02be10f3fe5291507272c8aa378c15a11d9b2dd9ce9b716f9fdd6f8a13a66c0"


def ordered_targets(word):
    fibers = [[point for point, label in enumerate(word) if label == role] for role in range(3)]
    return list(product(*fibers))


def main():
    areas = Counter()
    for word in product(range(3), repeat=7):
        targets = ordered_targets(word)
        triangles = {tuple(sorted(target)) for target in targets}
        assert len(triangles) == len(targets)
        areas[len(targets)] += 1
    min_positive = min(area for area in areas if area)
    max_area = max(areas)
    assert sum(areas.values()) == 3**7
    assert min_positive == 5 and max_area == 12
    max_occupied_triangles = (218 - 210) // 2
    assert max_occupied_triangles < min_positive

    receipt_path = Path(sys.argv[1]) if len(sys.argv) > 1 else RECEIPT
    receipt = receipt_path.read_bytes()
    assert sha256(receipt).hexdigest() == EXPECTED
    records = json.loads(receipt)["records"]
    assert len(records) == 22
    identifiers = {(record["block"], record["join_index"]) for record in records}
    assert len(identifiers) == len(records)
    for record in records:
        rows = record["fixed_rows"]
        slots = record["slots"]
        remaining = record["remaining"]
        assert slots == 20 - len(rows) == 9
        assert len(remaining) == 210 and min(remaining) >= 0
        assert sum(remaining) + sum(len(ordered_targets(row)) for row in rows) == 218
        assert sum(remaining) == 100 > max_area * (slots - 1)
        assert all(ordered_targets(row) for row in record["candidate_rows"])
        assert len({tuple(row) for row in record["candidate_rows"]}) == len(record["candidate_rows"])

    print(json.dumps({
        "area_histogram": areas,
        "max_balanced_218_triangles": max_occupied_triangles,
        "min_useful_word_area": min_positive,
        "max_word_area": max_area,
        "residual_cases": len(records),
        "each_residual_demand": 100,
        "eight_nonempty_fillers_capacity": 96,
        "receipt_sha256": EXPECTED,
    }, indent=2))


if __name__ == "__main__":
    main()
