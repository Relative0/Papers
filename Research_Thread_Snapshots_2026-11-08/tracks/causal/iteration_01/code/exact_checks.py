"""Bounded exact CPU corroboration; standard library only, no network.

Run from any directory. Outputs stay inside this iteration's checks directory.
The analytic all-horizon proofs are in report.txt; finite checks do not replace them.
"""
from collections import defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from pathlib import Path
import json
import time

ROOT = Path(__file__).resolve().parents[1]
STATES = ("A", "B", "C", "G", "D")
ORIGINS = STATES[:3]
ACTUATOR = {"A": 1, "B": 1, "C": 0, "G": 0, "D": 1}
INITIAL = (1, 1, 0)
CF_V = (0, 1, 0)
FULL = (0, 1, 2)


def transition(x, action):
    if action == "s":
        return x, x
    if action == "r":
        return "pass", "G"
    if x in ("G", "D"):
        return ("pass" if x == "G" else "fail"), x
    successful_origin = "A" if action == "u" else "B"
    return ("pass", "G") if x == successful_origin else ("fail", "D")


def bayes_error(masses, labels):
    """Each key (origin index, observation cell) carries an unnormalized mass."""
    cells = defaultdict(lambda: defaultdict(Q))
    for (h, cell), mass in masses.items():
        cells[cell][labels[h]] += mass
    return sum(masses.values()) - sum(max(by_label.values()) for by_label in cells.values())


def one_action_metrics(action, prior):
    joint = {}
    observed = {}
    current = {}
    for h, x in enumerate(ORIGINS):
        y, nxt = transition(x, action)
        joint[h, (y, nxt)] = prior[h]
        observed[h, y] = prior[h]
        current[h, y] = prior[h]
    return {
        "initial_actuator_error": str(bayes_error(observed, INITIAL)),
        "origin_cf_v_error": str(bayes_error(observed, CF_V)),
        "full_origin_error": str(bayes_error(observed, FULL)),
        "initial_oracle_floor": str(bayes_error(joint, INITIAL)),
        "current_actuator_error": str(bayes_error(current, tuple(
            ACTUATOR[transition(x, action)[1]] for x in ORIGINS))),
    }


def solve(prior, costs, depth, exact_initial=False, exact_cf=False, soft=(Q(0), Q(0))):
    """Finite-horizon evaluator over joint origin/current distributions.

    Hard terminal condition: current state G at every supported origin.
    Optional hard identification conditions and additive binary-report losses.
    """
    start = tuple((h, x, prior[h]) for h, x in enumerate(ORIGINS))

    @lru_cache(None)
    def visit(belief, left):
        total = sum(p for _, _, p in belief)
        assert total == 1
        labels_i = {INITIAL[h] for h, _, _ in belief}
        labels_q = {CF_V[h] for h, _, _ in belief}
        best = None
        chosen = None
        if all(x == "G" for _, x, _ in belief):
            if (not exact_initial or len(labels_i) == 1) and (not exact_cf or len(labels_q) == 1):
                bi = sum(p for h, _, p in belief if INITIAL[h] == 1)
                bq = sum(p for h, _, p in belief if CF_V[h] == 1)
                best = soft[0] * min(bi, 1-bi) + soft[1] * min(bq, 1-bq)
                chosen = "stop"
        if left:
            for action, cost in costs.items():
                branches = defaultdict(list)
                for h, x, p in belief:
                    y, nxt = transition(x, action)
                    branches[y].append((h, nxt, p))
                value = cost
                possible = True
                for branch in branches.values():
                    mass = sum(p for _, _, p in branch)
                    child = tuple((h, x, p/mass) for h, x, p in branch)
                    child_value, _ = visit(child, left-1)
                    if child_value is None:
                        possible = False
                        break
                    value += mass * child_value
                if possible and (best is None or value < best):
                    best, chosen = value, action
        return best, chosen

    result = visit(start, depth)
    return result, visit.cache_info().currsize


def exhaustive_erasure_check():
    # 3 origins -> 6 transcript/current cells; all 8 binary targets.
    # Every deterministic garbling of these cells into 2 cells is considered.
    prior = (Q(1, 3),) * 3
    n_fibers = n_inequalities = 0
    garblings = tuple(product(range(2), repeat=6))
    for mapping in product(range(6), repeat=3):
        for labels in product(range(2), repeat=3):
            joint = {(h, mapping[h]): prior[h] for h in range(3)}
            risk = bayes_error(joint, labels)
            constant = all(labels[h] == labels[g] for h in range(3) for g in range(3)
                           if mapping[h] == mapping[g])
            assert (risk == 0) == constant
            n_fibers += 1
            for garble in garblings:
                later = {(h, garble[mapping[h]]): prior[h] for h in range(3)}
                assert bayes_error(later, labels) >= risk
                n_inequalities += 1
    return {"fiber_equivalences": n_fibers, "data_processing_inequalities": n_inequalities}


def main():
    started = time.perf_counter()
    prior = (Q(1, 3),) * 3
    costs = {"u": Q(1, 10), "v": Q(1, 5), "r": Q(1), "s": Q(1, 2)}
    out = {"model": {"states": STATES, "origins": ORIGINS,
                      "transitions": {e: {x: transition(x, e) for x in STATES} for e in costs},
                      "initial_actuator": INITIAL, "origin_cf_v": CF_V,
                      "costs": {e: str(c) for e, c in costs.items()}},
           "one_action": {e: one_action_metrics(e, prior) for e in costs}}
    out["exhaustive_erasure"] = exhaustive_erasure_check()
    result_table = {}
    for name, args in [("restore", {}), ("restore_exact_initial", {"exact_initial": True}),
                       ("restore_exact_cf_v", {"exact_cf": True}),
                       ("restore_exact_both", {"exact_initial": True, "exact_cf": True})]:
        result, count = solve(prior, costs, 4, **args)
        result_table[name] = {"value": str(result[0]), "first": result[1], "memo_states": count}
    assert result_table["restore"]["value"] == "23/30"
    assert result_table["restore_exact_initial"]["value"] == "14/15"
    assert result_table["restore_exact_cf_v"]["value"] == "13/15"
    out["hard_objectives"] = result_table

    # Broad rational parameter grid, all strictly positive and a,b<r.
    formula_checks = 0
    for weights in [(1, 1, 1), (1, 2, 3), (3, 2, 1), (2, 7, 1)]:
        ps = tuple(Q(i, sum(weights)) for i in weights)
        for a, b, r in [(Q(1,10), Q(1,5), Q(1)), (Q(2,5), Q(1,10), Q(3,2))]:
            for k in [Q(1,4), Q(1,3), Q(13,30), Q(1,2), Q(4,5)]:
                cs = {"u": a, "v": b, "r": r, "s": k}
                clair = ps[0]*a + ps[1]*b + ps[2]*r
                expected = [min(r, a+(1-ps[0])*r, b+(1-ps[1])*r, k+clair),
                            k+clair, min(b+(1-ps[1])*r, k+clair)]
                for target, flags in enumerate([{}, {"exact_initial": True}, {"exact_cf": True}]):
                    (value, _), _ = solve(ps, cs, 4, **flags)
                    assert value == expected[target], (weights, cs, flags, value, expected[target])
                    formula_checks += 1
    out["closed_form_checks"] = formula_checks

    # Soft-loss envelope, exact fractions, restoration required at every origin.
    soft_checks = 0
    for li, lq in product([Q(0), Q(1,10), Q(1,5), Q(3,10), Q(1,2), Q(1)], repeat=2):
        (value, _), _ = solve(prior, costs, 4, soft=(li,lq))
        assert value == min(Q(23,30)+(li+lq)/3, Q(13,15)+li/3, Q(14,15))
        soft_checks += 1
    out["soft_loss_checks"] = soft_checks

    # Stochastic prefix: one noisy origin bit followed by erasure to G.
    stochastic = {}
    eps = Q(1,5)
    for h, y in product(range(2), repeat=2):
        stochastic[h, (y, "G")] = Q(1,2) * (1-eps if y == h else eps)
    assert bayes_error(stochastic, (0,1)) == eps
    out["single_read_then_reset_floor"] = str(eps)

    # A fair u/v mixture, fail report a0=1 with probability 1/3.
    errors = []
    for h, x in enumerate(ORIGINS):
        err = Q(0)
        for action in ("u", "v"):
            y, _ = transition(x, action)
            if y == "pass":
                pred_one = Q(1)
            else:
                pred_one = Q(1,3)
            err += Q(1,2) * ((1-pred_one) if INITIAL[h] else pred_one)
        errors.append(str(err))
    assert errors == ["1/3"] * 3
    out["core_minimax_witness_statewise_errors"] = errors
    out["elapsed_seconds"] = round(time.perf_counter()-started, 4)
    out["status"] = "PASS"
    ROOT.joinpath("checks").mkdir(exist_ok=True)
    target = ROOT / "checks" / "exact-results.json"
    target.write_text(json.dumps(out, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "path": str(target),
                      "hard_objectives": result_table,
                      "erasure_checks": out["exhaustive_erasure"],
                      "closed_form_checks": formula_checks, "soft_loss_checks": soft_checks,
                      "elapsed_seconds": out["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
