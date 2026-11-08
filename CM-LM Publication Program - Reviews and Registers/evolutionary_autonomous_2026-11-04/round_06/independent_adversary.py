"""Independent exact checks for round-06 bounded-beta-run claims.

Finite corroboration only; no rounded point is called critical.
"""
from fractions import Fraction as Q
from itertools import product
import json

A, B = Q(2, 5), Q(3, 5)
checks = 0


def check(condition):
    global checks
    assert condition
    checks += 1


def step(z, symbol):
    r, s = z
    q = A if symbol == 'A' else B
    if max(r, s) <= q:
        u = r*s/q
    elif min(r, s) >= q:
        u = q + (r-q)*(s-q)/(1-q)
    else:
        u = min(r, s)
    return u, r+s-r*s


def orbit(z, word):
    for symbol in word:
        z = step(z, symbol)
    return z


def ordered(x, y):
    return all(a <= b for a, b in zip(x, y))


def legal(word, k):
    return 'B'*k not in ''.join(word)


def transform(word, k):
    """Move the next B left through As; fill absent Bs by replacement."""
    word = list(word)
    target = [('A' if (i+1) % k == 0 else 'B') for i in range(len(word))]
    mutations = []
    for i in range(len(word)):
        if word[i] == target[i]:
            continue
        check(target[i] == 'B' and word[i] == 'A')
        try:
            j = word.index('B', i+1)
        except ValueError:
            word[i] = 'B'
            mutations.append('replace')
            check(legal(word, k))
            continue
        while j > i:
            check(word[j-1:j+1] == ['A', 'B'])
            word[j-1:j+1] = ['B', 'A']
            mutations.append('swap')
            check(legal(word, k))
            j -= 1
    check(word == target)
    return ''.join(word), mutations


grid = [Q(i, 10) for i in range(11)]
for r, s in product(grid, repeat=2):
    if min(r, s) <= A:
        z = r, s
        check(ordered(step(z, 'B'), step(z, 'A')))
        check(ordered(orbit(z, 'BA'), orbit(z, 'AB')))
        for symbol in 'AB':
            check(step(z, symbol)[0] <= A)

word_count = 0
states = [(Q(1, 10), Q(1, 5)), (Q(11, 20), Q(1, 100)),
          (Q(1, 100), Q(11, 20)), (Q(2, 5), Q(9, 10)),
          (Q(9, 10), Q(2, 5)), (Q(3, 10), Q(7, 20))]
for k in range(2, 6):
    for n in range(1, 7):
        for letters in product('AB', repeat=n):
            word = ''.join(letters)
            if not legal(word, k):
                continue
            target, mutations = transform(word, k)
            word_count += 1
            for z in states:
                check(ordered(orbit(z, target), orbit(z, word)))

print(json.dumps({'checks_passed': checks, 'legal_words_checked': word_count,
                  'scope': 'exact finite corroboration, not continuum proof'}, indent=2))
