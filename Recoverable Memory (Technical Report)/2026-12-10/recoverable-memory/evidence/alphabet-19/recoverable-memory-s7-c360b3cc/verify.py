"""Independent check of the explicit seed rows and necessary projection inequalities."""
from collections import Counter
from itertools import permutations, product
from math import prod, factorial
from pathlib import Path
import json

def projection_counts(row):
    triples = [t for t in permutations(range(7),3)
               if tuple(row[y] for y in t) == (0,1,2)]
    odd = 0
    for omit in range(3):
        counts = Counter(t[:omit] + t[omit+1:] for t in triples)
        odd += sum(v % 2 for v in counts.values())
    return len(triples), odd

def check_lower():
    # Relabeling positions preserves the two statistics. Check all fiber sizes,
    # computing odd contributions from actual triples, without a parity formula.
    stats = set()
    for a in range(8):
        for b in range(8-a):
            c = 7-a-b
            pair = projection_counts((0,)*a + (1,)*b + (2,)*c)
            if pair[0] != a*b*c:
                raise ValueError("fiber product mismatch")
            stats.add(pair)
    dp = {0:0}
    for _ in range(18):
        nxt = {}
        for cap,odd in stats:
            for total,score in dp.items():
                nxt[total+cap] = max(nxt.get(total+cap,-1),score+odd)
        dp = nxt
    max_score = max(odd+3*(p-210) for p,odd in dp.items() if p>=210)
    if max_score >= 126:
        raise ValueError("18 not excluded by this argument")
    return {"row_stats_product_odd":sorted(stats),"18_row_max_odd_plus_3_excess":max_score,
            "necessary_min":126,"lower_bound":19}

def main():
    lower = check_lower()
    # Independent explicit construction: right shifts cycle through each orbit.
    seeds = ["0001221","0110202","0021012"]
    rows = [s[i:]+s[:i] for s in seeds for i in range(7)]
    owners = {}
    for t in permutations(range(7),3):
        matches = [z for z,row in enumerate(rows)
                   if all(int(row[y]) == q for q,y in enumerate(t))]
        if not matches:
            raise ValueError(("missing triple",t))
        owners[t] = matches
    histories = 0
    uses = Counter()
    for g in permutations(range(7)):
        z = owners[g[:3]][0]
        uses[z] += 1
        for old in (0,1,2):
            if int(rows[z][g[old]]) != old:
                raise ValueError(("wrong history",g,old,z))
            histories += 1
    if histories != 3*factorial(7) or len(uses) != 21:
        raise ValueError("unexpected counts")
    multiplicity = dict(sorted(Counter(map(len,owners.values())).items()))
    deletion_losses = [sum(ms == [z] for ms in owners.values()) for z in range(21)]
    if min(deletion_losses) == 0:
        raise ValueError("found a deletable symbol")
    output = dict(lower, rows=rows,triple_multiplicity=multiplicity,
                  triple_coverage=[{"triple":t,"symbols":ms} for t,ms in owners.items()],
                  missing_triples_after_deletion=deletion_losses,
                  permutations=5040,histories_correct=histories)
    Path(__file__).with_name("verified.json").write_text(json.dumps(output,indent=2)+"\n")
    print(lower, multiplicity, histories, deletion_losses)

if __name__ == '__main__':
    main()

