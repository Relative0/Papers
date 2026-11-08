"""Iteration 02: exact shared-clock/trajectory checks. Python 3.10+ stdlib.
Run: python -X utf8 checks.py
Writes checks.json beside this file; no other files or network operations.
"""
from itertools import product, combinations_with_replacement
from math import prod, ceil
from pathlib import Path
import json


def record(j, h, values, k=1):
    return dict(module=j, h=h, r=h+k, allowed=tuple(values))


def clock_domains(H, k, delay, records):
    bounds = {}
    for r in records:
        j = r['module']
        lo,hi = bounds.get(j,(-k,k))
        bounds[j] = (max(lo,r['h']-H,r['h']-r['r']),
                     min(hi,r['h'],r['h']-r['r']+delay))
    return {j:tuple(range(lo,hi+1)) for j,(lo,hi) in bounds.items()}


def body_paths(n, H, cap, initial):
    # Enumerate actual paths, independently of the frontier solver.
    paths = [(s,) for s in sorted(initial)]
    for _ in range(H):
        paths = [p+(s,) for p in paths for s in range(1<<n)
                 if (p[-1]^s).bit_count() <= cap]
    return paths


def brute(n,H,k,delay,records,cap=1,initial=None):
    initial = set(range(1<<n)) if initial is None else set(initial)
    domains = clock_domains(H,k,delay,records)
    paths = body_paths(n,H,cap,initial)
    solutions = []
    for values in product(*(domains[j] for j in domains)):
        offsets = dict(zip(domains,values))
        for path in paths:
            if all(path[r['h']-offsets[r['module']]] in r['allowed'] for r in records):
                solutions.append((offsets,path))
    return solutions


def construct(n,H,k,delay,records):
    clocks = clock_domains(H,k,delay,records)
    if any(not v for v in clocks.values()):
        return None,clocks
    ell = max(1,2*k)
    life = {}
    assigned = [[] for _ in range(H+1)]
    for r in records:
        j=r['module']
        u=r['h']-clocks[j][0]
        a,b=life.get(j,(u,u))
        life[j]=(min(a,u),max(b,u))
        assigned[u].append(r)
    starts,ends=[[] for _ in range(H+1)],[[] for _ in range(H+2)]
    for j,(a,b) in life.items():
        starts[a].append(j)
        ends[b+1].append(j)
    bags = []
    domains = {('x',t):tuple(range(1<<n)) for t in range(H+1)}
    domains.update({('d',j):v for j,v in clocks.items()})
    alive={}
    for t in range(H+1):
        for j in ends[t]:
            del alive[j]
        for j in starts[t]:
            alive[j]=None
        bags.append(tuple([('x',s) for s in range(max(0,t-ell),t+1)] +
                          [('d',j) for j in alive]))
    bag_sets=[set(b) for b in bags]
    separators = [tuple(v for v in bags[t] if v in bag_sets[t+1]) for t in range(H)] + [()]
    return dict(bags=bags,separators=separators,domains=domains,assigned=assigned,
                life=life,ell=ell),clocks


def local_ok(t,assignment,records,cap,initial):
    if t==0 and assignment[('x',0)] not in initial:
        return False
    if t and (assignment[('x',t-1)]^assignment[('x',t)]).bit_count()>cap:
        return False
    return all(assignment[('x',r['h']-assignment[('d',r['module'])])] in r['allowed']
               for r in records)


def frontier(n,H,k,delay,records,cap=1,initial=None,certificate=False):
    initial = set(range(1<<n)) if initial is None else set(initial)
    plan,clocks = construct(n,H,k,delay,records)
    if plan is None:
        return dict(sat=False,witness=None,empty_clock_domain=[j for j,d in clocks.items() if not d])
    bags,seps,domains = plan['bags'],plan['separators'],plan['domains']
    previous = {()}
    backpointers,tables,work = [],[],0
    for t,bag in enumerate(bags):
        incoming = () if t==0 else seps[t-1]
        keep = {}
        for vals in product(*(domains[v] for v in bag)):
            work += 1
            a = dict(zip(bag,vals))
            if tuple(a[v] for v in incoming) not in previous:
                continue
            if local_ok(t,a,plan['assigned'][t],cap,initial):
                key = tuple(a[v] for v in seps[t])
                keep.setdefault(key,vals)
        previous = set(keep)
        tables.append(previous)
        backpointers.append(keep)
    sat = () in previous
    witness = None
    if sat:
        global_assignment,key = {},()
        for t in range(H,-1,-1):
            a = dict(zip(bags[t],backpointers[t][key]))
            for v,value in a.items():
                assert v not in global_assignment or global_assignment[v]==value
                global_assignment[v]=value
            key=tuple(a[v] for v in (seps[t-1] if t else ()))
        witness=dict(offsets={j:global_assignment['d',j] for j in clocks},
                     trajectory=[global_assignment['x',t] for t in range(H+1)])
        assert validate(n,H,k,delay,records,cap,initial,witness)
    entries=[prod(len(domains[v]) for v in s) for s in seps[:-1]]
    bag_entries=[prod(len(domains[v]) for v in b) for b in bags]
    result=dict(sat=sat,witness=witness,clock_domains=clocks,work_bag_assignments=work,
                max_active_clocks=max(sum(v[0]=='d' for v in bag) for bag in bags),
                max_bag_entries=max(bag_entries),max_separator_entries=max(entries,default=1),
                wire_bits_with_8bit_header=sum(8+v for v in entries),
                message_domain_entries=entries,feasible_table_counts=[len(t) for t in tables])
    if certificate:
        result['certificate']=dict(
            kind='complete local projection tables; final empty table proves UNSAT',
            layers=[dict(t=t,bag=[list(v) for v in bags[t]],
                         separator=[list(v) for v in seps[t]],
                         domains=[list(domains[v]) for v in seps[t]],
                         true_tuples=[list(a) for a in sorted(tables[t])]) for t in range(H+1)])
    return result


def validate(n,H,k,delay,records,cap,initial,witness):
    d,path=witness['offsets'],witness['trajectory']
    if len(path)!=H+1 or path[0] not in initial:
        return False
    if any(s not in range(1<<n) for s in path):
        return False
    if any((a^b).bit_count()>cap for a,b in zip(path,path[1:])):
        return False
    for j,domain in clock_domains(H,k,delay,records).items():
        if d.get(j) not in domain:
            return False
    return all(path[r['h']-d[r['module']]] in r['allowed'] for r in records)


def verify_certificate(n,H,k,delay,records,cap,initial,cert):
    # Recompute every local recurrence, including all alleged zero entries.
    plan,_=construct(n,H,k,delay,records)
    if plan is None:
        return False
    previous={()}
    for t,layer in enumerate(cert['layers']):
        bag,sep=plan['bags'][t],plan['separators'][t]
        expected=set()
        for vals in product(*(plan['domains'][v] for v in bag)):
            a=dict(zip(bag,vals))
            incoming=tuple(a[v] for v in (plan['separators'][t-1] if t else ()))
            if incoming in previous and local_ok(t,a,plan['assigned'][t],cap,initial):
                expected.add(tuple(a[v] for v in sep))
        assert layer['separator']==[list(v) for v in sep]
        assert layer['domains']==[list(plan['domains'][v]) for v in sep]
        assert expected=={tuple(v) for v in layer['true_tuples']}
        previous=expected
    return not previous


def one_module_criterion(H,k,delay,records):
    if any(not d for d in clock_domains(H,k,delay,records).values()):
        return False
    assert len({r['module'] for r in records})<=1
    assert all(len(r['allowed'])==1 for r in records)
    rr=sorted(records,key=lambda r:r['h'])
    return all((a['allowed'][0]^b['allowed'][0]).bit_count()<=b['h']-a['h'] for a,b in zip(rr,rr[1:]))


def examples():
    bad=[record(0,1,[0]),record(0,2,[3])]
    exact=frontier(2,3,1,2,bad,certificate=True)
    assert not exact['sat'] and not brute(2,3,1,2,bad)
    bad_slice_offsets={tuple(d[j] for j in sorted(d)) for d,p in brute(2,3,1,2,bad,cap=2)}
    assert len(bad_slice_offsets)==3 and frontier(2,3,1,2,bad,cap=2)['sat']
    assert verify_certificate(2,3,1,2,bad,1,set(range(4)),exact['certificate'])
    relaxed=[dict(r,module=i) for i,r in enumerate(bad)]
    relaxed_solutions=brute(2,3,1,2,relaxed)
    assert len(relaxed_solutions)==18
    assert validate(2,3,1,2,relaxed,1,set(range(4)),dict(offsets={0:1,1:-1},trajectory=[0,1,3,3]))
    ambiguous=[record(0,2,[0]),record(1,2,[3])]
    solutions=brute(2,4,1,2,ambiguous)
    counts={}
    for d,p in solutions:
        key=str(tuple(d[j] for j in sorted(d)))
        counts[key]=counts.get(key,0)+1
    assert counts=={'(-1, 1)':18,'(1, -1)':18} and len(solutions)==36
    ambiguous_slice_offsets={tuple(d[j] for j in sorted(d)) for d,p in brute(2,4,1,2,ambiguous,cap=2)}
    assert len(ambiguous_slice_offsets)==6
    assert validate(2,4,1,2,ambiguous,1,set(range(4)),dict(offsets={0:1,1:-1},trajectory=[0,0,1,3,3]))
    assert validate(2,4,1,2,ambiguous,1,set(range(4)),dict(offsets={0:-1,1:1},trajectory=[3,3,1,0,0]))
    assert not brute(2,4,0,2,ambiguous)
    assert frontier(2,4,1,2,ambiguous)['sat']
    # Same shared clock + equal local timestamp also forces simultaneity.
    same=[record(0,1,[0]),record(0,1,[1])]
    assert not frontier(1,2,1,2,same)['sat']
    # Forgetting a clock between disjoint report windows can be wrong.
    # With persistence, one module must report the same bit at all its times.
    gap=[record(0,1,[0]),record(0,5,[1])]
    assert frontier(1,6,1,2,gap,cap=0)['max_active_clocks']==1
    # Partial-state MIND M4 relations, lifted to the full three-bit domain.
    parity_sets=[tuple(s for s in range(8) if ((s>>u)^(s>>v))&1 == b)
                 for u,v,b in ((0,1,0),(1,2,0),(2,0,1))]
    m4=[record(0,1,values) for values in parity_sets]
    assert not frontier(3,2,1,2,m4)['sat'] and not brute(3,2,1,2,m4)
    separate_last=[dict(r,module=int(i==2)) for i,r in enumerate(m4)]
    assert frontier(3,2,1,2,separate_last)['sat'] and brute(3,2,1,2,separate_last)
    return dict(independent_retiming_failure=dict(shared=exact,slice_feasible_offset_vectors=3,relaxed_solution_pairs=18,
                relaxed_witness=dict(per_record_offsets=[1,-1],trajectory=['00','01','11','11']),
                short_certificate='Hamming(00,11)=2 > (2-d)-(1-d)=1 for every shared d'),
                exact_timestamp_rejection_becomes_ambiguity=dict(feasible_offset_counts=counts,
                offset_trajectory_pairs=36,slice_feasible_offset_vectors=6,zero_offsets_sat=False,
                witness1=dict(offsets=[1,-1],trajectory=['00','00','01','11','11']),
                witness2=dict(offsets=[-1,1],trajectory=['11','11','01','00','00'])),
                unavoidable_same_time_conflict=dict(shared_local_time=1,values=[0,1],sat=False),
                mind_m4_partial_constraints=dict(labels=[0,0,1],same_clock_sat=False,separate_last_clock_sat=True))


def exhaustive():
    counts={}
    for n in (1,2):
        N=1<<n
        allowed=[(),tuple(range(N))]+[(v,) for v in range(N)]
        initials=[set(),set(range(N))]+[{v} for v in range(N)]
        count=0
        for owners in product(range(2),repeat=2):
            for payloads in product(allowed,repeat=2):
                rr=[record(j,h,vals) for j,h,vals in zip(owners,(1,2),payloads)]
                for cap in (0,1):
                    for initial in initials:
                        a=frontier(n,3,1,2,rr,cap,initial)
                        b=brute(n,3,1,2,rr,cap,initial)
                        assert a['sat']==bool(b)
                        if a['sat']:
                            assert any(d==a['witness']['offsets'] and tuple(a['witness']['trajectory'])==p for d,p in b)
                        count+=1
        counts[f'{n}_bit_two_report_cases']=count
    # Three reports expose keeping the same clock across a middle report.
    count=0
    allowed=[(),(0,),(1,),(0,1)]
    for owners in product(range(2),repeat=3):
        for payloads in product(allowed,repeat=3):
            rr=[record(j,h,vals) for j,h,vals in zip(owners,(1,2,3),payloads)]
            for cap in (0,1):
                assert frontier(1,4,1,2,rr,cap)['sat']==bool(brute(1,4,1,2,rr,cap))
                count+=1
    counts['three_report_cases']=count
    # Boundary kappa=0, H=0; empty records; empty initial sets and clock domains.
    boundary=0
    for H in (0,1,2):
        for k in (0,1):
            for values in ((),(0,),(1,),(0,1)):
                for initial in (set(),{0},{1},{0,1}):
                    for rr in ([],[record(0,H,values,k)]):
                        assert frontier(1,H,k,2*k,rr,1,initial)['sat']==bool(brute(1,H,k,2*k,rr,1,initial))
                        boundary+=1
    invalid=[dict(module=0,h=0,r=9,allowed=(0,))]
    assert not frontier(1,1,1,1,invalid)['sat'] and not brute(1,1,1,1,invalid)
    counts['boundary_cases']=boundary+1
    return counts


def metric_checks():
    cases=0
    for n in (1,2):
        for H in (1,2,3):
            for k in (0,1):
                for stamps in combinations_with_replacement(range(H+1),2):
                    for vals in product(range(1<<n),repeat=2):
                        rr=[record(0,h,[v],k) for h,v in zip(stamps,vals)]
                        assert one_module_criterion(H,k,2*k,rr)==bool(brute(n,H,k,2*k,rr))
                        cases+=1
    for vals in product(range(4),repeat=3):
        rr=[record(0,h,[v]) for h,v in zip((1,2,3),vals)]
        assert one_module_criterion(4,1,2,rr)==bool(brute(2,4,1,2,rr))
        cases+=1
    return cases


def scaling():
    out=[]
    for p in (1,4,16,64):
        rr=[r for j in range(p) for r in (record(j,6*j+1,[0]),record(j,6*j+2,[1]))]
        ans=frontier(2,6*p,1,2,rr)
        assert ans['sat'] and ans['max_active_clocks']==1
        assert ans['max_bag_entries']<=192 and ans['max_separator_entries']<=48
        out.append(dict(modules=p,H=6*p,global_offset_vectors=3**p,
                        **{key:ans[key] for key in ('work_bag_assignments','max_active_clocks','max_bag_entries',
                                                   'max_separator_entries','wire_bits_with_8bit_header')}))
    return out


def wire_check():
    sat=unsat=0
    for a,b in product(range(4),repeat=2):
        rr=[record(0,1,[a]),record(0,2,[b])]
        root_raw=bool(brute(2,3,1,2,rr))
        source_reduce=(a^b).bit_count()<=1
        assert root_raw==source_reduce
        sat+=root_raw
        unsat+=not root_raw
    return dict(cases=16,sat=sat,unsat=unsat,header_bits=8,capacity_bits_per_round=3,
                raw_batch_bits=12,raw_rounds=ceil(12/3),reduction_bits=9,reduction_rounds=ceil(9/3),
                central_with_local_encoding_bits=9,central_with_local_encoding_rounds=3,
                compute_round_allowance=1,total_round_bounds=dict(raw=5,reduction=4,central_with_local_encoding=4),
                output='one exact decision at remote root; input already closed at source; no witness requested')


if __name__=='__main__':
    result=dict(method='exact CPU integer enumeration; no randomness',examples=examples(),
                exhaustive=exhaustive(),metric_criterion_cases=metric_checks(),
                staggered_lifetime_family=scaling(),communication=wire_check())
    Path(__file__).with_name('checks.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k in ('exhaustive','metric_criterion_cases','staggered_lifetime_family','communication')},indent=2))
    print('All exact checks passed.')
