"""Independent rational enclosure, recurrent return-path check and analytic controls."""
from collections import deque
from fractions import Fraction as Q
import json

N = 1024
SUB = 16
MICRO = 10**6
BILLION = 10**9
EXPECTED = {84, 85, 277, 325, 337, 340, 341}


def parameters():
    # T = integral_0^1 du/(1+u^3), expand about 2 in denominator.
    moment = Q(1)
    low_t = Q(0)
    for j in range(90):
        low_t += moment / 2**(j + 1)
        moment *= Q(3*(j+1), 3*j+4)
    low_l = sum(Q(1, j*2**j) for j in range(1, 91))
    error = Q(1, 2**90)
    dl, dh = 2*low_t-1, 2*(low_t+error)-1
    cl = Q(3,10)-3*(low_l+error)/10+8*low_t/5
    ch = Q(3,10)-3*low_l/10+8*(low_t+error)/5
    return dl, dh, cl, ch


def cell_images(dl, dh, cl, ch):
    dm, cm = 671297697, 1429094003
    assert Q(dm-1,BILLION) < dl <= dh < Q(dm+1,BILLION)
    assert Q(cm-1,BILLION) < cl <= ch < Q(cm+1,BILLION)
    grid = 2*N*SUB
    p = grid*BILLION
    denominator = 8*p**3
    # |F'| <= 1/4, hence |Y'| <= 1/4; nearest subcell midpoint <= 1/(2*N*SUB).
    radius = Q(1,8*N*SUB) + Q(1,BILLION)
    boxes = []
    for i in range(N):
        values = []
        for j in range(SUB):
            w = (-(2*(i*SUB+j)+1)*BILLION-cm*grid) % p
            z = (w-dm*grid) % p
            values.append(z*(2*z-p)*(z-p)-w*(2*w-p)*(w-p))
        lo = (Q(min(values),denominator)-radius)*MICRO
        hi = (Q(max(values),denominator)+radius)*MICRO
        boxes.append((lo//1,-(-hi//1)))
    return boxes


def reachable(start, edges):
    visited = {start}
    pending = [start]
    while pending:
        more = edges[pending.pop()] - visited
        visited.update(more)
        pending.extend(more)
    return visited


def return_components(active):
    fw = {i:{(4*i+d)%N for d in range(4)} & active for i in active}
    bw = {i:set() for i in active}
    for i, targets in fw.items():
        for j in targets:
            bw[j].add(i)
    pending = deque(i for i in active if not fw[i] or not bw[i])
    while pending:
        i = pending.popleft()
        if i not in fw:
            continue
        for j in fw[i]:
            bw[j].remove(i)
            if not bw[j]:
                pending.append(j)
        for j in bw[i]:
            fw[j].remove(i)
            if not fw[j]:
                pending.append(j)
        del fw[i], bw[i]
    groups = set()
    for i in fw:
        if len(fw[i]) > 1:
            back = reachable(i, bw)
            if len(fw[i] & back) > 1:
                groups.add(tuple(sorted(back & reachable(i, fw))))
    return sorted(groups)


def coarse_check(boxes):
    rows = {}
    total = 0
    for low in range(min(a for a,b in boxes)//200*200, max(b for a,b in boxes)+1, 200):
        active = {i for i,(a,b) in enumerate(boxes) if a<=low+5700 and b>=low}
        branches = return_components(active)
        if branches:
            assert branches == [tuple(sorted(EXPECTED))], (low, branches)
            rows[str(low)] = branches
        total += 1
    assert total == 208 and list(rows) == ["-18200", "-18000"], (total,rows)
    # Distinct graph controls: full binary ring filtered to the seven words branches,
    # the single all-one loop has only one return choice.
    assert return_components(EXPECTED) == [tuple(sorted(EXPECTED))]
    assert return_components({341}) == []
    return dict(bands=total, branch_groups=rows, graph_controls="pass")


def trillionths(lo, hi):
    return [lo*10**12//1, -(-hi*10**12//1)]


def analytic_checks(dl, dh, cl, ch):
    a, b, end = Q(1,12), Q(13,48), Q(1,3)
    sl, sh = 2-ch-dh/2, 2-cl-dl/2
    al, ah = 3*(1-dh)/4, 3*(1-dl)/4
    assert 0 < 2-ch-end and 2-cl < dl < dh < 1
    assert a < sl < sh < Q(1,4)
    assert (a+end)/2 < sl and (a+b)/2 < sl
    def contrast(z,y):
        assert z < y and 2*sl-z-y>0
        return al*(y-z)*(2*sl-z-y), ah*(y-z)*(2*sh-z-y)
    lo,hi = contrast(a,b)
    # Paired sparse zeros at 2^j and 2^j+4. Both phase values recur as limits.
    z = a - Q(1,4**5)
    y = (1+z)/4
    ctl_lo,ctl_hi = contrast(z,y)
    assert Q(53,10000) < lo < hi < Q(55,10000) and hi < ctl_lo
    return dict(W_trillionths=trillionths(lo,hi),
                paired_zero_contrast_trillionths=trillionths(ctl_lo,ctl_hi),
                paired_zero_phases=[str(z),str(y)],
                vertex_bounds=[str(sl),str(sh)], primary_arc_verified=True)


if __name__ == "__main__":
    constants = parameters()
    result = coarse_check(cell_images(*constants))
    result.update(analytic_checks(*constants))
    print(json.dumps(result, indent=2))

