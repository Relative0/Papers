"""Second implementation: literal labelled tables and all binary words.

No mass-vector quotient, canonical relabeling, or imports from exact_frontier.
Bounded to 4096 clocked two-state controllers and fixed N=3.
"""
from fractions import Fraction
from itertools import product
from pathlib import Path
import argparse
import json


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    data = json.loads(args.results.read_text(encoding="utf-8"))
    tables = list(product((0, 1), repeat=4))
    best_error = Fraction(1)
    best_brier = Fraction(1)
    count = 0
    for sequence in product(tables, repeat=3):
        count += 1
        masses = [[Fraction(0), Fraction(0)] for _ in range(2)]
        for truth, word in product((0, 1), product((0, 1), repeat=3)):
            probability = Fraction(1, 2)
            state = 0
            for table, y in zip(sequence, word):
                state = table[2*state+y]
                probability *= Fraction(4 if truth == y else 1, 5)
            masses[state][truth] += probability
        error = sum(min(pair) for pair in masses)
        brier = sum((a*b/(a+b) for a, b in masses if a+b), Fraction())
        best_error = min(best_error, error)
        best_brier = min(best_brier, brier)
    expected = data["clocked"][1]["optima"]
    assert count == 4096
    assert best_error == Fraction(expected["classification"]["risk"]["fraction"]) == Fraction(19, 125)
    assert best_brier == Fraction(expected["brier_exact_readout"]["risk"]["fraction"]) == Fraction(22, 175)
    # Direct cap-at-threshold implementation checks the matching upper bound.
    word_count = 0
    for n in (1, 3, 5, 7, 9, 11):
        threshold = n//2+1
        for word in product((0, 1), repeat=n):
            state = 0
            for y in word:
                state = min(threshold, state+y)
            assert (state == threshold) == (sum(word) >= threshold)
            word_count += 1
    summary = {"status": "passed", "clocked_two_state_triples": count,
               "literal_hypothesis_word_paths": 4096*2*8,
               "classification_minimum": str(best_error), "brier_minimum": str(best_brier),
               "capped_counter_words_checked": word_count,
               "caveat": "Separate implementation and AI review; not external peer review."}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(summary, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
