"""New final-audit evidence; separate from the retained five positive fixtures."""
import ast
import hashlib
import importlib.util
import json
from copy import deepcopy
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROUND = Path(__file__).resolve().parents[1]
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def static_subsets(sensors, target):
    n, m = len(target), len(sensors)
    return [js for size in range(m + 1) for js in combinations(range(m), size)
            if all(target[x] == target[y] or any(sensors[j][x] != sensors[j][y] for j in js)
                   for x in range(n) for y in range(x))]

def independent_address(b):
    k = 2 ** b
    rows = list(product((0, 1), repeat=b + k))
    target = [r[b + sum(r[j] << j for j in range(b))] for r in rows]
    sensors = list(zip(*rows))
    sufficient = static_subsets(sensors, target)
    # Independent subset-of-states recursion, not the retained history solver.
    @lru_cache(None)
    def costs(xs, remaining):
        if len({target[x] for x in xs}) <= 1:
            return 0, Q(0)
        choices = []
        for j in remaining:
            children = [tuple(x for x in xs if sensors[j][x] == v) for v in (0, 1)]
            if any(not child or len(child) == len(xs) for child in children):
                continue
            rest = tuple(i for i in remaining if i != j)
            childcost = [costs(child, rest) for child in children]
            choices.append((1 + max(c[0] for c in childcost),
                            1 + sum(Q(len(child), len(xs)) * c[1]
                                    for child, c in zip(children, childcost))))
        assert choices
        return min(c[0] for c in choices), min(c[1] for c in choices)
    w, e = costs(tuple(range(len(rows))), tuple(range(b + k)))
    result = dict(b=b, states=len(rows), sufficient_subsets=len(sufficient),
                  static=min(map(len, sufficient)), installed=min(map(len, sufficient)),
                  adaptive_worst=w, adaptive_expected_uniform=str(e), memo_states=costs.cache_info().currsize)
    assert (result['static'], w, e) == (b+k, b+1, Q(b+1))
    return result

def fixed_prior_regression():
    rows = list(product((0,1), repeat=2))
    targets = [x*y for x,y in rows]
    answers = []
    for atom in (0,3):
        @lru_cache(None)
        def expected(xs, remaining):
            if len({targets[x] for x in xs}) <= 1: return Q(0)
            return min(Q(atom in xs) + sum(expected(tuple(x for x in xs if rows[x][j] == v),
                                                       tuple(i for i in remaining if i != j))
                                           for v in (0,1)) for j in remaining)
        answers.append(str(expected(tuple(range(4)), (0,1))))
    assert answers == ['1','2']
    return {'target':'AND','prior_atom_00_expected':answers[0],'prior_atom_11_expected':answers[1],
            'all_four_states_exact':True}

def main():
    tracked = [ROUND / n for n in ('policy_checker.py', 'test_certificates.py',
                                   'certificate_fixtures.json', 'certificate_results.json')]
    before = {p.name:digest(p) for p in tracked}
    with tempfile.TemporaryDirectory(prefix='round5_independent_audit_') as temp:
        temp = Path(temp)
        for path in tracked:
            shutil.copy2(path, temp / path.name)
        run = subprocess.run([sys.executable, '-B', 'test_certificates.py'], cwd=temp,
                             capture_output=True, text=True, check=True)
        regenerated = {p.name:digest(temp / p.name) for p in tracked}
        assert before == regenerated, 'Disposable rerun differs from retained evidence'
        spec = importlib.util.spec_from_file_location('audited_checker', temp / 'policy_checker.py')
        checker = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(checker)
        fixtures = json.loads((temp / 'certificate_fixtures.json').read_text())
        assert (len(fixtures['valid']), len(fixtures['invalid'])) == (5, 19)
        accepts = {r['name']:checker.verify(r['model'], r['certificate']) for r in fixtures['valid']}
        rejects = {}
        for r in fixtures['invalid']:
            try:
                checker.verify(r['model'], r['certificate'])
            except checker.Invalid as exc:
                rejects[r['name']] = str(exc)
            else:
                raise AssertionError(r['name'])
        assert accepts['valid_suboptimal']['costs']['worst'] == '3'
        assert all(r['optimality'] == 'not checked' for r in accepts.values())
        # NEW shared INTERNAL node: two distinct histories reach one test node.
        model = dict(alpha=['a']*4, target=[0,1,0,1], sensors=[[0,0,1,1],[0,1,0,1]],
                     execution=['1','2'], installation=['3','5'], prior=['1/4']*4, requires=[[],[]])
        cert = dict(model_id=checker.model_id(model), roots={'a':'r'}, nodes={
            'r':dict(kind='test',sensor=0,branches={'0':'s','1':'s'}),
            's':dict(kind='test',sensor=1,branches={'0':'f','1':'t'}),
            'f':dict(kind='leaf',answer=0), 't':dict(kind='leaf',answer=1)},
            claims=dict(worst='3',expected='3',installed='8'))
        shared = checker.verify(model, cert)
        gated = deepcopy(model); gated['requires'][1] = [[0,1]]
        cert['model_id'] = checker.model_id(gated)
        try: checker.verify(gated, cert)
        except checker.Invalid as exc: shared_gate = str(exc)
        else: raise AssertionError('Shared internal node did not check each history')
        # A graph cycle can be untraversable as a full cycle for every feasible state.
        cyclic_model = dict(alpha=['a','a','b'], target=[0,1,1], sensors=[[0,1,1],[0,1,1]],
                            execution=['1','1'], installation=['1','1'], prior=['1/3']*3, requires=[[],[]])
        cyclic_cert = dict(model_id=checker.model_id(cyclic_model), roots={'a':'A','b':'B'}, nodes={
            'A':dict(kind='test',sensor=0,branches={'0':'B','1':'t'}),
            'B':dict(kind='test',sensor=1,branches={'0':'f','1':'A'}),
            'f':dict(kind='leaf',answer=0),'t':dict(kind='leaf',answer=1)},
            claims=dict(worst='2',expected='5/3',installed='2'))
        cycle_result = checker.verify(cyclic_model, cyclic_cert)
    assert before == {p.name:digest(p) for p in tracked}
    imports = {}
    for path in tracked[:2]:
        imports[path.name] = [ast.unparse(n) for n in ast.walk(ast.parse(path.read_text()))
                              if isinstance(n, (ast.Import, ast.ImportFrom))]
    sensors = [(0,1,0,0),(0,1,1,1),(0,0,0,1),(1,1,0,1)]
    target = [0,0,1,1]
    sufficient = static_subsets(sensors, target)
    def partition(js):
        groups = {}
        for x in range(4): groups.setdefault(tuple(sensors[j][x] for j in js), []).append(x)
        return sorted(groups.values())
    assert partition((0,1)) == [[0],[1],[2,3]]
    assert partition((2,3)) == [[0,1],[2],[3]]
    assert min(map(len, sufficient)) == 2
    assert not any(partition(js) == [[0,1],[2,3]] for size in range(5) for js in combinations(range(4),size))
    results = dict(status='PASS',command=[sys.executable,'-B',str(Path(__file__).resolve())],
                   retained_suite_stdout=run.stdout.strip(), retained_fixture_counts={'valid':5,'invalid':19},
                   retained_hashes_unchanged=before, imports=imports, rejections=rejects,
                   valid_suboptimal=accepts['valid_suboptimal']['costs'],
                   new_shared_internal_node=shared, new_shared_internal_gate_rejection=shared_gate,
                   new_untraversable_graph_cycle=cycle_result,
                   static_four_state=dict(sufficient_subsets=[list(js) for js in sufficient],
                                          ab_partition=partition((0,1)),cd_partition=partition((2,3)),
                                          minimum=2,target_partition_unattainable=True),
                   independent_address=[independent_address(b) for b in range(3)])
    results['fixed_prior_regression'] = fixed_prior_regression()
    (Path(__file__).parent/'independent_audit_results.json').write_text(json.dumps(results,indent=2)+'\n')
    print(json.dumps(dict(status='PASS',retained_valid=5,retained_invalid=19,
                         new_shared_internal=True,new_untraversable_graph_cycle_accepted=True,
                         independent_address=results['independent_address']),indent=2))
if __name__ == '__main__': main()
