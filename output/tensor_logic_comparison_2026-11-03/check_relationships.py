"""Independent finite checks of the comparison claims; Python standard library only.

These check mathematical examples, not an implementation of Tensor Logic.
Run: python check_relationships.py
"""
import itertools
import json
from fractions import Fraction
from pathlib import Path

BITS = (1, 0)
PAIRS = list(itertools.product(BITS, repeat=2))
TABLES = list(itertools.product((0, 1), repeat=4))


def value(table, x, y):
    return table[PAIRS.index((x, y))]


def lm(table, x, y):
    return tuple(value(table, x if r else 1-x, y if s else 1-y)
                 for r, s in PAIRS)


def select(table, a, b):
    return value(table, a, b)


def main():
    result = {}
    count = 0
    for table in TABLES:
        for x, y, a, b in itertools.product(BITS, repeat=4):
            assert select(lm(table, x, y), a, b) == value(table, int(a == x), int(y == b))
            count += 1
    result['agreement_pairing_cases'] = count

    count = 0
    for f, g, outer in itertools.product(TABLES, repeat=3):
        h = tuple(value(outer, v, w) for v, w in zip(f, g))
        for x, y, a, b in itertools.product(BITS, repeat=4):
            combined = tuple(value(outer, v, w) for v, w in zip(lm(f,x,y), lm(g,x,y)))
            assert combined == lm(h,x,y)
            assert select(combined,a,b) == value(outer,select(lm(f,x,y),a,b),select(lm(g,x,y),a,b))
            count += 1
    result['aligned_superposition_and_pairing_cases'] = count

    mismatch = 0
    for a, b in itertools.product(TABLES, repeat=2):
        for i, k in itertools.product(range(2), repeat=2):
            n = sum(a[2*i+j]*b[2*j+k] for j in range(2))
            assert (n % 2 == int(n > 0)) == (n != 2)
            mismatch += n % 2 != int(n > 0)
    result['matrix_product_output_cells_checked'] = 16*16*4
    result['xor_vs_existential_disagreements'] = mismatch
    result['two_witness_example'] = {'integer_count':2,'xor':0,'existential':1}

    # GF(2) rank 2, real rank 3: third binary row is XOR of the first two.
    m = [[1,1,0],[1,0,1],[0,1,1]]
    det = (m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1])
           -m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0]))
    assert det == -2
    assert [x ^ y for x,y in zip(m[0],m[1])] == m[2]
    assert m[0] != m[1] and any(m[0]) and any(m[1])
    result['rank_domain_example'] = {'matrix':m,'real_determinant':det,'real_rank':3,'F2_rank':2}

    # Boolean-corner realization does not imply whole-orthant realization.
    q = lambda s,t: (1+s)*(1+t)/2-1
    for s,t in itertools.product((-1,1),repeat=2):
        assert (q(s,t)>0) == (s==t==1)
    assert q(Fraction(1,10),Fraction(1,10)) < 0
    result['analytic_AND_corner_counterexample'] = {'corner_cases':4,'q_at_point_0_1_0_1':str(q(Fraction(1,10),Fraction(1,10)))}

    # Unit embeddings, but off-diagonal decoding exceeds threshold 1/2.
    e = [(Fraction(1),Fraction(0)),(Fraction(4,5),Fraction(3,5))]
    gram = [[sum(u*v for u,v in zip(a,b)) for b in e] for a in e]
    assert gram[0][0] == gram[1][1] == 1
    assert gram[0][1] > Fraction(1,2)
    result['embedding_false_positive'] = {'gram':[[str(x) for x in row] for row in gram], 'threshold':'1/2','false_positive':True}

    # Mixture is not a Boolean homomorphism, unlike one-hot selection.
    avg = lambda x: sum(x)/2
    assert avg((1,0)) != avg((1,0))*avg((1,0))
    result['soft_selection_conjunction_failure'] = {'average_of_pointwise_AND':0.5,'product_of_averages':0.25}

    # A refinement of observation partitions must preserve old distinctions.
    coarse = {'a':0,'b':0,'c':1}
    fine = {'a':(0,0),'b':(0,1),'c':(1,0)}
    assert all(fine[k][0] == coarse[k] for k in coarse)
    learned = {'a':0,'b':1,'c':0}
    assert coarse['a'] != coarse['c'] and learned['a'] == learned['c']
    result['refinement_vs_reembedding'] = {'projection_preserves_old_observation':True,'arbitrary_update_can_merge_old_classes':True}
    result['status'] = 'PASS'
    out = Path(__file__).with_name('check_results.json')
    out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))


if __name__ == '__main__':
    main()
