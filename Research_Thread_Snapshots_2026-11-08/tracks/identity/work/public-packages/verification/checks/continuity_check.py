"""Bounded exact CPU checks for operational continuity, iteration 01.

Python 3.10+, standard library. No network, stochastic simulation, or source edits.
Writes only checks/results.json alongside this script.
"""
from itertools import product, combinations
from pathlib import Path
from collections import defaultdict
from fractions import Fraction
import hashlib
import json
import platform
import time


def factors(target, observed):
    """Is target a function of observed, on the entire supplied finite H?"""
    decoder = {}
    for want, got in zip(target, observed):
        if got in decoder and decoder[got] != want:
            return False
        decoder[got] = want
    return True


def explicit_decoder(target, observed, alphabet=3):
    return any(all(d[s] == r for r, s in zip(target, observed))
               for d in product(range(alphabet), repeat=alphabet))


def behavioral_equivalence(transitions, output):
    """Greatest output-respecting bisimulation on a deterministic Moore machine."""
    n = len(output)
    rel = {(i, j) for i in range(n) for j in range(n)
           if output[i] == output[j]}
    while True:
        new = {(i, j) for i, j in rel
               if all((t[i], t[j]) in rel for t in transitions)}
        if new == rel:
            return rel
        rel = new


def word_signature(state, transitions, output, horizon):
    """Independent direct word evaluation; records every endpoint output."""
    out = []
    for k in range(horizon + 1):
        for word in product(range(len(transitions)), repeat=k):
            x = state
            for a in word:
                x = transitions[a][x]
            out.append(output[x])
    return tuple(out)


def memory_checks():
    maps = list(product(range(3), repeat=4))
    count = 0
    for r, s in product(maps, repeat=2):
        by_fibers = all(s[i] != s[j] or r[i] == r[j]
                        for i, j in combinations(range(4), 2))
        assert by_fibers == explicit_decoder(r, s) == factors(r, s)
        count += 1
    binary = list(product(range(2), repeat=4))
    transitive = 0
    for r, s, t in product(binary, repeat=3):
        if factors(r, s) and factors(s, t):
            assert factors(r, t)
        transitive += 1
    return {"register_pairs_H4_alphabet3": count,
            "transitivity_triples_H4_alphabet2": transitive}


def all_eight():
    H = list(product(range(2), repeat=2))
    # State number 2*v+m; task output v; tick toggles v only.
    output = [v for v, m in H]
    tick = [2 * (1 - v) + m for v, m in H]
    eq = behavioral_equivalence([tick], output)
    assert eq == {(i, j) for i in range(4) for j in range(4)
                  if H[i][0] == H[j][0]}
    transforms = {
        "preserve": [(v, m) for v, m in H],
        "erase_memory": [(v, 0) for v, m in H],
        "flip_visible_bit": [(1-v, m) for v, m in H],
        "reset_both": [(0, 0) for v, m in H],
    }
    rows = []
    for survivor in (True, False):
        for name, image in transforms.items():
            mem = factors([m for v, m in H], [m for v, m in image])
            pred = all((i, 2 * v + m) in eq
                       for i, (v, m) in enumerate(image))
            rows.append({"lineage": survivor, "change": name,
                         "memory": mem, "predictive": pred})
    assert len({(r["lineage"], r["memory"], r["predictive"])
                for r in rows}) == 8
    # Mechanism replacement adds a redundant hidden bit k and toggles it.
    H2 = list(product(range(2), repeat=3))
    t2 = [H2.index((1-v, m, 1-k)) for v, m, k in H2]
    # Check all matched pairs form an output-preserving bisimulation.
    bridge = {(i, j) for i, (v, m) in enumerate(H)
              for j, (v2, m2, k) in enumerate(H2) if v == v2}
    assert all(output[i] == H2[j][0] and (tick[i], t2[j]) in bridge
               for i, j in bridge)
    return {"states": H, "predictive_classes": [[0, 1], [2, 3]],
            "eight_profiles": rows,
            "replacement_states": len(H2),
            "replacement_bisimulation_pairs": len(bridge)}


def exhaustive_machines():
    count = 0
    for flat in product(range(3), repeat=6):
        ts = [flat[:3], flat[3:]]
        for b in product(range(2), repeat=3):
            eq = behavioral_equivalence(ts, b)
            sigs = [word_signature(i, ts, b, 2) for i in range(3)]
            direct = {(i, j) for i in range(3) for j in range(3)
                      if sigs[i] == sigs[j]}
            assert eq == direct
            count += 1
    return {"all_Moore_machines_n3_actions2_binary_output": count,
            "direct_word_max_length": 2}


def canonical_partitions(n):
    for p in product(range(n), repeat=n):
        if p[0] == 0 and all(p[i] <= 1 + max(p[:i]) for i in range(1, n)):
            yield p


def universal_coupling_checks():
    n = 4
    partitions = list(canonical_partitions(n))
    assert len(partitions) == 15
    functions = list(product(range(n), repeat=n))
    cases = 0
    for e, r in product(partitions, repeat=2):
        e_in_r = all(e[i] != e[j] or r[i] == r[j]
                     for i, j in combinations(range(n), 2))
        r_in_e = all(r[i] != r[j] or e[i] == e[j]
                     for i, j in combinations(range(n), 2))
        p_implies_m = s_implies_p = m_implies_p = True
        for f in functions:
            p = all(e[i] == e[f[i]] for i in range(n))
            after = [r[f[i]] for i in range(n)]
            m = factors(r, after)
            s = tuple(after) == r
            p_implies_m &= (not p or m)
            s_implies_p &= (not s or p)
            m_implies_p &= (not m or p)
            cases += 1
        assert p_implies_m == e_in_r
        assert s_implies_p == r_in_e
        assert m_implies_p == (len(set(e)) == 1)
    return {"equivalence_register_partition_pairs_n4": len(partitions)**2,
            "all_replacements_per_pair": len(functions),
            "event_cases": cases, "three_universal_characterizations": "PASS"}


def static_record_checks():
    # Full encoder sees h; receiver sees c(h) and protected record z(h).
    maps = list(product(range(3), repeat=4))
    total = 0
    for c, label in product(maps, repeat=2):
        expected = max(len({label[i] for i in range(4) if c[i] == v})
                       for v in set(c))
        actual = None
        for k in range(1, 4):
            if any(factors(label, list(zip(c, z)))
                   for z in product(range(k), repeat=4)):
                actual = k
                break
        assert actual == expected
        total += 1
    # Restricted encoder sees vertex r, terminal c identifies an edge of C5.
    incidences = [(edge, vertex) for edge in range(5)
                  for vertex in (edge, (edge+1) % 5)]
    c = [edge for edge, vertex in incidences]
    labels = [vertex for edge, vertex in incidences]
    by_k = {}
    witness = None
    for k in (1, 2, 3):
        valid = []
        for g in product(range(k), repeat=5):
            z = [g[v] for edge, v in incidences]
            if factors(labels, list(zip(c, z))):
                valid.append(g)
        by_k[str(k)] = len(valid)
        if valid and witness is None:
            witness = list(valid[0])
    assert by_k["2"] == 0 and by_k["3"] > 0
    # With c at the encoder, one endpoint bit suffices.
    z_full = [int(v != edge) for edge, v in incidences]
    assert factors(labels, list(zip(c, z_full)))
    return {"all_readout_label_pairs_H4_alphabet3": total,
            "C5_incidence_origins": len(incidences),
            "C5_valid_restricted_encodings_by_alphabet": by_k,
            "C5_three_symbol_encoding": witness,
            "C5_full_encoder_min_symbols": 2,
            "C5_restricted_encoder_min_symbols": 3}


def moore_supporting_witness():
    # h0,h1,h2,z0,z1. Each action singles out one origin and merges the others.
    ts = [tuple([4 if j == a else 3 for j in range(3)] + [3, 4])
          for a in range(3)]
    b = (0, 0, 0, 0, 1)
    eq = behavioral_equivalence(ts, b)
    assert all((i, j) not in eq for i, j in combinations(range(3), 2))
    collisions = []
    for a, t in enumerate(ts):
        merged = [h for h in range(3) if t[h] == 3]
        assert len(merged) == 2 and all(t2[3] == 3 for t2 in ts)
        collisions.append({"first_action": a, "permanently_merged_origins": merged})
    # Two copies each start at the SAME unknown origin, tested by a0 and a1.
    signatures = [(b[ts[0][h]], b[ts[1][h]]) for h in range(3)]
    assert len(set(signatures)) == 3
    return {"transitions": ts, "output": b, "pairwise_predictively_distinct": True,
            "one_copy_exact_recovery": False, "collision_certificate": collisions,
            "two_copy_signatures": signatures,
            "uniform_prior_optimal_one_copy_success": str(Fraction(2, 3))}


def input_integrity():
    # The public package is path-neutral. Historical source-integrity records
    # remain in the internal archive and are not needed for the finite checks.
    root = Path(__file__).resolve().parent
    expected = {
        "task-4/source/b-theory-self-awareness-review.html":
        "7bc1b05c348873884bd7d382ba5ad42f9ff9e2e870337eb5ea713e95b12cac8d",
        "task-4/source/bundle/source-inventory.json":
        "685a74dd91a56a5e84d1d3fd1297b3ec845c973ec92f4379f1a7863aabc8ae61",
        "task-4/source/bundle/mathematical_checks.py":
        "b3ff2dbcbE8f59212bc53384f516e2932f1bbbb5ab79d07911b1d6096ddd9753".lower(),
        "task-4/source/bundle/mathematical-checks.json":
        "a5bdda14a07527bcb9fc2eb2030817fc8765b23fecad52f1b14cd87c1e20f70e",
        "task-2/paper/01_foundations.tex":
        "f25ed45445557a6f5a9affcb10147d6fae60f9f512d5f27b06e770a4bcaae4f1",
        "task-2/paper/03_causal.tex":
        "5a217862d54c0eb26cd276c881f6cffba83d49cd3a7456a42c66eed6cdc8eaa6",
    }
    records = []
    for rel, digest in expected.items():
        path = root / rel
        if path.is_file():
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
            assert actual == digest, f"Inherited input changed: {path}"
            records.append({"path": str(path), "sha256": actual, "unchanged": True})
        else:
            records.append({"path": str(path), "not_available_in_this_environment": True})
    return records


if __name__ == "__main__":
    start = time.perf_counter()
    results = {
        "status": "PASS", "access_date": "2026-11-04",
        "python": platform.python_version(), "arithmetic": "integers and Fraction only",
        "memory": memory_checks(), "classification": all_eight(),
        "behavior": exhaustive_machines(), "protected_records": static_record_checks(),
        "universal_coupling": universal_coupling_checks(),
        "supporting_Moore_witness": moore_supporting_witness(),
        "inherited_input_integrity": input_integrity(),
    }
    results["wall_seconds"] = round(time.perf_counter() - start, 6)
    path = Path(__file__).resolve().with_name("results.json")
    path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))
