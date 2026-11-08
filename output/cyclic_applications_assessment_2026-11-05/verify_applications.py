"""Exact, dependency-free application diagnostics; no quantum noise simulation.

Run with Python 3.10+: python verify_applications.py
Writes verification_results.json beside this file. All bit vectors are little
endian. rho(a) has first column a, hence rho(t) e_j = e_(j+1 mod 4).
"""
from collections import Counter
from itertools import combinations
import json
from pathlib import Path


CHECKS = Counter()


def check(condition, category):
    CHECKS[category] += 1
    if not condition:
        raise AssertionError(category)


def parity(x):
    return x.bit_count() & 1


def mul4(a, b):
    out = 0
    for i in range(4):
        for j in range(4):
            if (a >> i) & (b >> j) & 1:
                out ^= 1 << ((i + j) % 4)
    return out


def circ(a):
    return [sum(((a >> ((i-j) % 4)) & 1) << j for j in range(4))
            for i in range(4)]


def transpose(rows, ncols):
    return [sum(((row >> j) & 1) << i for i, row in enumerate(rows))
            for j in range(ncols)]


def span(rows):
    out = {0}
    for row in rows:
        out |= {v ^ row for v in out}
    return out


def rank(rows):
    return len(span(rows)).bit_length()-1


def syndrome(rows, x):
    return sum(parity(row & x) << i for i, row in enumerate(rows))


def valuation(a):
    if not a:
        return 4
    # Expand a(t) in u=1+t, with binomial coefficients modulo two.
    from math import comb
    u_coeffs = 0
    for i in range(4):
        if (a >> i) & 1:
            for j in range(i+1):
                u_coeffs ^= (comb(i, j) & 1) << j
    return (u_coeffs & -u_coeffs).bit_length()-1


def css(a, b):
    aa, bb = circ(a), circ(b)
    hx = [x | (y << 4) for x, y in zip(aa, bb)]
    hz = [x | (y << 4) for x, y in zip(transpose(bb, 4), transpose(aa, 4))]
    return hx, hz


def css_checks():
    counts, distances, records = Counter(), Counter(), []
    for a in range(16):
        for b in range(16):
            hx, hz = css(a, b)
            check(all(parity(x & z) == 0 for x in hx for z in hz),
                  'CSS_commutation_each_scalar_pair')
            rx, rz = rank(hx), rank(hz)
            k = 8-rx-rz
            v = min(valuation(a), valuation(b))
            check(rx == rz == 4-v and k == 2*v,
                  'CSS_rank_valuation_each_scalar_pair')
            counts[k] += 1
            d = None
            if k:
                sx, sz = span(hx), span(hz)
                dx = min(x.bit_count() for x in range(1, 256)
                         if syndrome(hz, x) == 0 and x not in sx)
                dz = min(z.bit_count() for z in range(1, 256)
                         if syndrome(hx, z) == 0 and z not in sz)
                d = min(dx, dz)
                distances[(k, d)] += 1
            records.append({'a': a, 'b': b, 'rank_x': rx, 'rank_z': rz,
                            'k': k, 'distance': d})
    check(dict(counts) == {0: 192, 2: 48, 4: 12, 6: 3, 8: 1},
          'CSS_expected_dimension_distribution')
    check(max(r['distance'] for r in records if r['k']) == 2,
          'CSS_max_distance_two_in_this_family')

    # a=b=u=1+t. Four Z checks, each weight four; four ancillas.
    hx, hz = css(3, 3)
    check(rank(hx) == rank(hz) == 3, 'worked_code_ranks')
    # Each matching contains four data->ancilla CNOTs; all gates supported
    # on the Tanner graph. The transpose shifts rows by +1 in columns.
    layers = [[(half*4+(i+offset) % 4, i) for i in range(4)]
              for half in range(2) for offset in range(2)]
    edges = {(q, i) for i, row in enumerate(hz) for q in range(8)
             if (row >> q) & 1}
    check({gate for layer in layers for gate in layer} == edges,
          'syndrome_schedule_exact_edge_set')
    for layer in layers:
        check(len({q for q, _ in layer}) == 4 and
              len({i for _, i in layer}) == 4, 'syndrome_schedule_matching')

    def circuit(bits, selected_layers):
        for layer in selected_layers:
            for q, i in layer:
                bits ^= ((bits >> q) & 1) << (8+i)
        return bits

    def simultaneous_rotation(bits):
        out = 0
        for block in range(3):
            b = (bits >> (4*block)) & 15
            out |= (((b << 1) & 15) | (b >> 3)) << (4*block)
        return out

    for layer in layers:
        for bit in range(12):
            x = 1 << bit
            check(circuit(simultaneous_rotation(x), [layer]) ==
                  simultaneous_rotation(circuit(x, [layer])),
                  'each_layer_cyclic_covariance_on_binary_basis')
    for x in range(4096):
        out = circuit(x, layers)
        check((out & 255) == (x & 255) and
              (out >> 8) == ((x >> 8) ^ syndrome(hz, x & 255)),
              'reversible_syndrome_lift_all_data_and_ancilla_inputs')
        check(circuit(out, layers) == x, 'reversible_lift_involution_all_inputs')
    check(max(row.bit_count() for row in hz) == len(layers) == 4,
          'syndrome_depth_equals_ancilla_degree_lower_bound')
    syndrome_map = []
    for x in range(256):
        anc = 0
        for layer in layers:
            for q, i in layer:
                anc ^= ((x >> q) & 1) << i
        check(anc == syndrome(hz, x), 'syndrome_circuit_each_basis_input')
        syndrome_map.append(anc)
    # Matrix-unit test: both ideal ancilla measurement and the target channel
    # send |x><y| to the same syndrome-labelled block iff Hx=Hy; otherwise 0.
    # This checks the coherent channel, not only its probabilities.
    for x in range(256):
        for y in range(256):
            actual = (syndrome_map[x], x, y) if syndrome_map[x] == syndrome_map[y] else None
            expected = (syndrome(hz, x), x, y) if syndrome(hz, x ^ y) == 0 else None
            check(actual == expected, 'syndrome_instrument_each_matrix_unit')
    fibers = Counter(syndrome_map)
    check(len(fibers) == 8 and set(fibers.values()) == {32}, 'syndrome_fibers')
    check(all(any((row >> q) & 1 for row in hz) for q in range(8)),
          'all_eight_coordinates_active')
    return {
        'family': 'Hx=[rho(a),rho(b)], Hz=[rho(b)^T,rho(a)^T], a,b in F2[C4]',
        'pairs': 256, 'k_distribution': dict(sorted(counts.items())),
        'distance_distribution': [{'k': k, 'd': d, 'count': n}
                                  for (k, d), n in sorted(distances.items())],
        'positive_k_max_distance': 2,
        'worked_u_u': {'n': 8, 'k': 2, 'd': 2,
                      'hx_rows_little_endian': hx, 'hz_rows_little_endian': hz,
                      'z_only_ancillas': 4, 'z_only_CNOTs': 16,
                      'z_only_CNOT_layers': layers,
                      'rank_z': 3, 'syndrome_fiber_size': 32,
                      'reversible_lift': '(p,q,c) -> (p,q,c+bar(b)*p+bar(a)*q) in A^3',
                      'layers_commute_with_simultaneous_C4_shift': True,
                      'coordinate_readout_optimal_unhalved_diamond_error': '31/16',
                      'error_provenance': 'prior local linear-predicate theorem; not numerical diamond optimization',
                      'scope': 'ideal Z-syndrome only; no noisy or full CSS schedule claim'},
        'all_pairs': records,
    }


def gf_mul(a, b):
    out = 0
    for _ in range(8):
        if b & 1:
            out ^= a
        b >>= 1
        a <<= 1
        if a & 0x100:
            a ^= 0x11b
    return out


def gf_pow(a, n):
    out = 1
    for _ in range(n):
        out = gf_mul(out, a)
    return out


def gf_det(mat):
    mat = [list(row) for row in mat]
    det = 1
    for j in range(len(mat)):
        pivot = next((i for i in range(j, len(mat)) if mat[i][j]), None)
        if pivot is None:
            return 0
        mat[j], mat[pivot] = mat[pivot], mat[j]
        v = mat[j][j]
        det = gf_mul(det, v)
        inv = gf_pow(v, 254)
        mat[j] = [gf_mul(x, inv) for x in mat[j]]
        for i in range(j+1, len(mat)):
            coeff = mat[i][j]
            mat[i] = [x ^ gf_mul(coeff, y) for x, y in zip(mat[i], mat[j])]
    return det


def cyclic_bytes(a, b):
    out = [0]*4
    for i in range(4):
        for j in range(4):
            out[(i+j) % 4] ^= gf_mul(a[i], b[j])
    return out


def aes_checks():
    for a in range(1, 256):
        check(gf_mul(a, gf_pow(a, 254)) == 1, 'GF256_each_nonzero_inverse')
    a = [2, 1, 1, 3]
    mat = [[a[(i-j) % 4] for j in range(4)] for i in range(4)]
    check(mat == [[2, 3, 1, 1], [1, 2, 3, 1], [1, 1, 2, 3], [3, 1, 1, 2]],
          'AES_standard_matrix')
    a2 = cyclic_bytes(a, a)
    a3 = cyclic_bytes(a2, a)
    a4 = cyclic_bytes(a3, a)
    check(a3 == [0x0e, 0x09, 0x0d, 0x0b] and a4 == [1, 0, 0, 0],
          'AES_inverse_and_order')
    minors = Counter()
    for size in range(1, 5):
        for rows in combinations(range(4), size):
            for cols in combinations(range(4), size):
                determinant = gf_det([[mat[i][j] for j in cols] for i in rows])
                check(determinant != 0, 'AES_each_square_minor_nonzero')
                minors[size] += 1
    # All 32 F2 basis inputs suffice for equality of these F2-linear maps.
    for bit in range(32):
        b = [0]*4
        b[bit//8] = 1 << (bit % 8)
        out = cyclic_bytes(a, b)
        check(cyclic_bytes(a3, out) == b, 'AES_inverse_each_binary_basis_input')
        check(cyclic_bytes(a, [b[-1]]+b[:-1]) == [out[-1]]+out[:-1],
              'AES_shift_covariance_each_binary_basis_input')
    return {'field': 'F2[beta]/(beta^8+beta^4+beta^3+beta+1)',
            'ring': 'GF(256)[z]/(z^4+1) = GF(256)[v]/v^4, v=z+1',
            'mix_polynomial_coefficients_hex': ['02', '01', '01', '03'],
            'inverse_coefficients_hex': [f'{x:02x}' for x in a3],
            'a_fourth_power': a4, 'nonzero_minors_by_size': dict(minors),
            'byte_branch_number': 5,
            'branch_number_proof': 'all 69 square minors nonzero implies >=5; any singleton input attains 5',
            'scope': 'known AES layer, not new cipher, security advantage, or CM-exclusive result'}


def main():
    results = {'status': 'PASS', 'css': css_checks(), 'aes': aes_checks(),
               'assertions_by_category': dict(CHECKS), 'total_assertions': sum(CHECKS.values()),
               'review_status': 'authoring-agent exact self-checks; not independent review'}
    path = Path(__file__).with_name('verification_results.json')
    path.write_text(json.dumps(results, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in results.items() if k not in ('css', 'aes')}, indent=2))
    print('CSS distances:', results['css']['distance_distribution'])
    print('AES nonzero minors:', results['aes']['nonzero_minors_by_size'])


if __name__ == '__main__':
    main()
