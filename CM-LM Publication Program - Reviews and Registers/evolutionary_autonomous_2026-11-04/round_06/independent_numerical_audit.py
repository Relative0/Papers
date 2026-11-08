"""Audit root receipt structure; independently replay K=2 and K=10 only."""
from pathlib import Path
from fractions import Fraction as F
import hashlib
import json
import platform
import time

folder = Path(__file__).resolve().parent
data = json.loads((folder/'certified_results.json').read_text())
Q = 2**data['bits']
count = 0
started = time.perf_counter()


def check(condition):
    global count
    assert condition
    count += 1


def down(x):
    return F(x.numerator*Q//x.denominator, Q)


def up(x):
    return -down(-x)


def map_full(r, s, q):
    if max(r, s) <= q:
        u = r*s/q
    elif min(r, s) >= q:
        u = q+(r-q)*(s-q)/(1-q)
    else:
        u = min(r, s)
    return u, r+s-r*s


def P(d):
    return F(25, 12)*d*d-F(625, 216)*d**3


def audit_display(box):
    lo, hi = F(box['lower']), F(box['upper'])
    dl, du = F(box['lower_decimal']), F(box['upper_decimal'])
    check(dl <= lo <= hi <= du)
    check(lo-dl < F(1, 10**12))
    check(du-hi < F(1, 10**12))


replayed = []
for row in data['rows']:
    k = row['K']
    whole = row['critical_pre_first_d']
    audit_display(whole)
    previous = F(whole['lower'])
    lows, highs = [], []
    for sub in row['subboxes']:
        left, right = map(F, sub['d_range'])
        check(left == previous and left <= right)
        previous = right
        rl, rh, sl, sh = map(F, sub['initial_box'])
        check(rl == down(P(left)-120*left**4))
        check(rh == up(P(right)+120*right**4))
        check(sl == F(3, 5)-right and sh == F(3, 5)-left)
        check(0 < rl <= rh < F(2, 5) < sl <= sh < F(3, 5))
        check(sub['alpha_updates'] == (sub['updates_to_certified_freeze']+k-1)//k)
        audit_display(sub['G_K'])
        lows.append(F(sub['G_K']['lower']))
        highs.append(F(sub['G_K']['upper']))
        if k in (2, 10):
            lo = (down(rl), down(sl))
            hi = (up(rh), up(sh))
            steps = 0
            while lo[1] < F(3, 5):
                q = F(2, 5) if steps % k == 0 else F(3, 5)
                lo = tuple(map(down, map_full(*lo, q)))
                hi = tuple(map(up, map_full(*hi, q)))
                check(0 < lo[0] <= hi[0] <= F(2, 5))
                check(0 < lo[1] <= hi[1] <= 1)
                steps += 1
            check(steps == sub['updates_to_certified_freeze'])
            check(lo[0]/2 == lows[-1] and hi[0]/2 == highs[-1])
            replayed.append({'K': k, 'steps': steps})
    check(previous == F(whole['upper']))
    check(min(lows) == F(row['G_K']['lower']))
    check(max(highs) == F(row['G_K']['upper']))
    check(k**3*min(lows) == F(row['K_cubed_G_K']['lower']))
    check(k**3*max(highs) == F(row['K_cubed_G_K']['upper']))
    audit_display(row['G_K'])
    audit_display(row['K_cubed_G_K'])

result = {'status': 'PASS', 'assertions': count, 'independent_replays': replayed,
          'python_version': platform.python_version(),
          'seconds': time.perf_counter()-started,
          'root_code_sha256': hashlib.sha256((folder/'certified_checks.py').read_bytes()).hexdigest(),
          'root_receipt_sha256': hashlib.sha256((folder/'certified_results.json').read_bytes()).hexdigest(),
          'scope': 'Exact receipt coverage, cubic-box, aggregation and rounding checks; independent Fraction/full-map replay only K=2 and K=10. Longer trajectories reviewed from source, not rerun.'}
(folder/'independent_numerical_results.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps(result, indent=2))
