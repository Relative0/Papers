"""Apply narrowly scoped factual/statement errata; never touch frozen v1."""
from pathlib import Path
p=Path(__file__).parent
for name in ['draft.txt','draft.tex']:
    path=p/name;s=path.read_text(encoding='utf-8-sig')
    if name.endswith('.txt'):
        s=s.replace('Define epsilon(T)=', 'Let k_y(T) count the nonzero leaf sectors labelled y, and let K(T)=max_y k_y(T).\n\nDefine epsilon(T)=')
    else:
        s=s.replace(r'Define $\varepsilon(T)=',r'Let $k_y(T)=|\{h:R_h\ne0,\ g(h)=y\}|$ and $K(T)=\max_y k_y(T)$. Define $\varepsilon(T)=')
        s=s.replace(r'\tag{1}',r'\tag{1}\label{eq:recovery}')
        s=s.replace('Theorem 1. Equation (1) holds.',r'Theorem 1. Equation~\eqref{eq:recovery} holds.')
    s=s.replace('The recorded version, which actually measures every needed coordinate, has', 'The canonical recorded version, which measures exactly the active coordinates and no inactive coordinates, has')
    s=s.replace('even with additional records.', 'even with additional records. Thus every correct deterministic recorded tree has at least this K, while the canonical tree attains it; extra measurements can increase K and worsen the defect.')
    s=s.replace('so node count is','so internal query-node count is')
    s=s.replace('Exact coherent named-coordinate query complexity is N.', 'Exact worst-case coherent named-coordinate query complexity for finite-outcome finite protocols is N.')
    s=s.replace('a finite exact protocol on basis input x.', 'a finite exact protocol with finitely many outcomes per workspace measurement on basis input x.')
    s=s.replace('round 2','the coherent linear compilation section')
    s=s.replace('SOURCES.txt',r'source\_map.txt' if name.endswith('.tex') else 'source_map.txt')
    s=s.replace('v1.1','v1.2')
    path.write_text(s)
path=p/'REPRODUCIBILITY.txt';s=path.read_text(encoding='utf-8-sig')
s=s.replace('The targeted checker imports the independent checker\nand may repeat that check/search on import.', 'The targeted checker reads adjacent independent_checks.json to obtain its\ncases; rerunning that census does not independently rediscover those cases.')
s+='\nV1.2: narrow referee errata also define leaf counts, qualify canonical active-only syndrome measurement, correct internal-node wording, restrict the coherent proof to finite-outcome finite protocols, and repair source/dependency references. The builder still reconstructs v1.\n'
path.write_text(s)
print('Applied v1.2 errata to mutable draft only.')
