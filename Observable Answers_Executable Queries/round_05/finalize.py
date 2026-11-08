"""Build final successor without mutating prior rounds. No compiler invoked."""
from pathlib import Path
import hashlib,json,re,shutil
H=Path(__file__).resolve().parent
P=H.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
prior={str(p.relative_to(P)):sha(p) for i in range(1,5) for p in (P/f'round_{i:02d}').rglob('*') if p.is_file()}
(H/'PRIOR_SNAPSHOT.json').write_text(json.dumps(prior,indent=2)+'\n',encoding='utf-8')
s=(P/'round_04/draft/main.tex').read_text(encoding='utf-8')
def replace(a,b):
    global s
    assert a in s,a
    s=s.replace(a,b)
replace('Round 4, version 0.2','Round 5, version 1.0 (source edition)')
replace('For fixed $\\Omega,\\alpha$, sensors, prices and legal-action rules, replacing $F$',
        'For fixed $\\Omega,\\alpha$, sensors, prices, prior $p$ and legal-action rules, replacing $F$')
replace('The legal actions, paths and their prices are unchanged.',
        'The legal actions, paths, their prices and prior weights are unchanged.')
replace('chosen input bytes','canonical JSON encoding of the chosen model')
replace('worst/expected prices and a shared-node policy. Nineteen deliberate corruptions',
        'worst/expected prices and shared leaf nodes. The retained suite has exactly\nfive accepted fixtures (some exercise several properties). Nineteen deliberate corruptions')
replace('Round4 adds','Round 4 added')
replace('prior-round results are preserved without gratuitous reruns by the author.',
        'Round 5 reconciles the review and verifies the final artifacts independently.\nPrior-round results remain preserved; new checks are identified separately.')
replace('version0.1','version 0.1')
replace('requested minor clarifications, incorporated here.',
        'requested six minor revisions. Their resolution and the remaining public-source\nand rendering limitations are recorded in the accompanying review response.')
replace('\\texttt{round\\_04}; it imports','\\texttt{round\\_05}; it imports')
replace('The new \\texttt{check\\_worked.py}', 'The retained round-3 \\texttt{check\\_worked.py}')
replace('\\bibitem{cmlm} \\emph{CM/LM Boolean Operator Calculus}, local revised research\nmanuscript, 2026.',
        '\\bibitem{cmlm} Brian Theory. \\emph{Correspondence and Logical Matrices:\nA Typed Boolean Operator Calculus}. Local revised research manuscript,\nSeptember 2026; final adversarial-review bundle dated 27 September 2026.')
for a,b in {'equals1':'equals 1','states2,3':'states 2,3','states0,1':'states 0,1','value1':'value 1','prices1,100':'prices 1,100','cost1':'cost 1','hence1':'hence 1','price101':'price 101','returned1':'returned 1','price1':'price 1','is1':'is 1','pay1':'pay 1','cost3':'cost 3','is2':'is 2','Python3.10':'Python 3.10','12July2026':'12 July 2026','online2014':'online 2014','Section2.2':'Section 2.2','Round1':'Round 1','Round2':'Round 2','Round3':'Round 3'}.items():
    s=s.replace(a,b)
s=s.replace('59(4),457--467,2010','59(4), 457--467, 2010').replace('20,951--966,2016','20, 951--966, 2016').replace('1209.5601,2012','1209.5601, 2012').replace('\\emph{PLDI},2014','\\emph{PLDI}, 2014').replace('5(1),15--17,1976','5(1), 15--17, 1976').replace('4,301--313,1994','4, 301--313, 1994').replace('v4,12','v4, 12').replace('v5,2017','v5, 2017')
s=s.replace('Shared nodes allow a\ndecision DAG; a shared node is checked under every feasible history reaching it.', 'Shared nodes allow a decision graph (in particular a DAG); a shared node is\nchecked under every feasible history reaching it. Global graph acyclicity is\nnot required: termination is checked separately on every feasible-state path.').replace('Repeated\ntests or cycles are rejected.', 'Repeated tests or cycles on a feasible-state path are rejected.')
(H/'draft/main.tex').write_text(s,encoding='utf-8')
t=s[s.index('\\begin{abstract}'):s.index('\\end{document}')]
t=re.sub(r'\\(?:subsection|section)\{([^}]+)\}',r'\n\1\n',t)
t=re.sub(r'\\label\{[^}]+\}','',t)
t=re.sub(r'\\(?:cite|ref)\{([^}]+)\}',r'[\1]',t)
t=re.sub(r'\\(?:emph|texttt|url)\{([^}]+)\}',r'\1',t)
t=re.sub(r'\\(?:begin|end)\{[^}]+\}','',t)
(H/'READING_COPY.txt').write_text('FINAL SOURCE EDITION v1.0 | equations retain TeX notation; not rendered PDF.\n'+t,encoding='utf-8')
for name in ['policy_checker.py','test_certificates.py','certificate_fixtures.json','certificate_results.json']:
    shutil.copyfile(P/'round_04'/name,H/name)
r=(P/'round_03/CLAIM_REGISTER.txt').read_text(encoding='utf-8')
r=r.replace('technical companion v0.1 | round3','technical companion v1.0 | round 5').replace('The round4 hostile review is pending.','The round-4 hostile AI review found no fatal or major issue and requested R1-R6; see REVIEW_RESPONSE.txt. Final audit is recorded separately.')
r=r.replace('must\nalso be unchanged;', 'and the prior must\nalso be unchanged;')
r+='''\nFINAL CLARIFICATIONS AND CHECKER CLAIM\nprop:cover: ONE globally fixed subset selected before alpha; decoder uses alpha.\nprop:install: installed union covers ALL attained alpha fibers. Conditional\nselection is a different problem. prop:dp complexity charges legal-action\nevaluation and representation costs in addition to explicit-table work.\nprop:invariance fixes prior p, including for expected optimal costs.\n\nprop:checker: soundness and completeness within the stated trusted explicit\nmodel and canonical once-per-path format, proved by enumerating feasible states.\nThis is a simple reference verifier; no new verification theorem claimed.\nModel digest is canonical JSON binding, not authentication or a proof of reality.\nCode imports no optimizer. Five positive fixtures and nineteen rejected\ncorruptions are retained byte-identically from round 4. Shared nodes in these\nfixtures are shared LEAVES; internal-DAG coverage is not claimed for that suite.\nAcceptance of the cost-3 multiplexer does not certify optimality (optimum 2).\n\nHistorical evidence: round-2 reviewer counts 4,096/100 are non-replayable\nsupplementary testimony; the retained main enumerator has 300 cases. Round-4\nreview supplies a separate NEW 256-case recipe, not a recovered old harness.\nNo new run is relabeled as historical evidence.\n\nCM source authorship as printed: Brian Theory; September 2026, revised bundle\n27 September 2026. Exact source path/hash above remains the provenance anchor.\nNo stable public citation has been supplied. Used identities are displayed and\nderived in the draft; no unauthorized source distribution or upload occurs.\nHyafil-Rivest PDF access and Nisan-Szegedy full-text inspection remain limited\nas described above. Literature search is targeted, not exhaustive priority proof.\nSOURCE_REGISTER.json retains exact local source paths/hashes and public URLs.\n'''
(H/'CLAIM_REGISTER.txt').write_text(r,encoding='utf-8')
register=json.loads((P.parent/'tensor_logic_comparison_2026-11-03/source_register.json').read_text(encoding='utf-8'))
(H/'SOURCE_REGISTER.json').write_text(json.dumps({'local_sources':register['sources'],'public_urls':re.findall(r'\\url\{([^}]+)\}',s),'access_scope':'See CLAIM_REGISTER.txt; URLs do not imply newly verified full-text access.'},indent=2)+'\n',encoding='utf-8')
print('Final successor prepared; all earlier rounds untouched.')
