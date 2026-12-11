"""Integer interval arithmetic for a finite end-to-end test of the two schedules."""
from fractions import Fraction as Q

SCALE = 10**70


def ceil(x, y):
    return -(-x // y)


def terminal(d, extra_b):
    """Propagate an outward box in (deficit, r), one chronological mode at a time."""
    assert (d * SCALE).denominator == (d**3 * SCALE).denominator == 1
    dlo = dhi = int(d * SCALE)
    rlo = rhi = int(d**3 * SCALE)
    denom = SCALE**6
    for i in range(100_000):
        mode = "B" if (extra_b and i == 0) or (i - int(extra_b)) % 2 == 0 else "A"
        assert 0 < dlo <= dhi <= SCALE // 16
        new_dlo, new_dhi = dlo - rhi, dhi - rlo
        if mode == "B":
            # B uses the OLD positive deficit. Multiply r by (1-deficit^2)^3.
            rlo = (rlo * (SCALE**2 - dhi**2)**3) // denom
            rhi = ceil(rhi * (SCALE**2 - dlo**2)**3, denom)
        if new_dhi <= 0:
            assert rlo > 0
            return i + 1, mode, Q(rlo, 2*SCALE), Q(rhi, 2*SCALE)
        assert new_dlo > 0, "increase precision to disambiguate crossing"
        dlo, dhi = new_dlo, new_dhi
    raise AssertionError("crossing step budget")


def reference():
    # Geometric integral expansion on [0,1] and log series; errors each below 2^-120.
    moment = Q(1)
    t = Q(0)
    for k in range(120):
        t += moment / 2**(k+1)
        moment *= Q(3*k+3, 3*k+4)
    log2 = sum(Q(1,j*2**j) for j in range(1,121))
    c = Q(3,10) - 3*log2/10 + 8*t/5
    return t,c


def cubic(t):
    t %= 1
    return t*(t-Q(1,2))*(t-1)/2


def main():
    t,c = reference()
    seen = set()
    distinguished = False
    for n in range(4,8):
        d = Q(1,2**n)
        k,mode,lo,hi = terminal(d,False)
        j,mode2,lo2,hi2 = terminal(d,True)
        seen.update((mode,mode2))
        w = -c - t/d**2
        delta = 2*t-1
        phase = (cubic(w-delta) - cubic(w)) / 2
        # Lipschitz constants for the periodic cubic are <= 1/4. The t and
        # log errors above give |error in c| < 2*2^-120, |error in delta| < 2*2^-120.
        radius = (4**n + 4)*Q(1,2**120)
        norm = lambda g: (g-3*d**5/4+15*d**7/4)/d**9-Q(215,32)
        a,b = norm(lo-hi2),norm(hi-lo2)
        assert 0 <= b-a < Q(1,10**30)
        err = max(abs(a-phase),abs(b-phase))+radius
        bad = (cubic(w+delta)-cubic(w))/2
        # A sign-reversed shift must be distinguishable from the stated sign
        # by at least tenfold at one of these starts, including rounding.
        if min(abs(a-bad),abs(b-bad)) - radius > 10*err and not a <= bad <= b:
            distinguished = True
        assert err < 100*d**2
        print(f"n={n} hit steps {k}({mode}),{j}({mode2}); rigorous |residual|/h < {ceil(1000*err.numerator*d.denominator**2,err.denominator)/1000:.3f}")
    assert seen == {"A","B"} and distinguished
    print("PASS physical two-schedule controls, both crossing parities, sign-sensitive phase comparison")


if __name__ == "__main__":
    main()
