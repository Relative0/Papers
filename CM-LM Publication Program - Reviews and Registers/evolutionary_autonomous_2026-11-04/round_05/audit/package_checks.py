from pathlib import Path
import re,json,hashlib,difflib,sys
H=Path(__file__).resolve().parent.parent
def read(p):return p.read_text(encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
snapshot=read(H/'review_snapshot.tex');final=read(H/'manuscript_final.tex');txt=read(H/'manuscript_final.txt')
assert final==snapshot.replace('arXiv:2405.03560v2, HTML inspected.','arXiv:2405.03560v2.')
urls=re.findall(r'\\url\{([^}]+)\}',final)
assert len(urls)==9 and all(url in txt for url in urls)
assert 'HTML inspected' not in final and 'HTML inspected' not in read(H/'references.bib')
bib=re.findall(r'\\bibitem\{([^}]+)\}',final)
cites=set(k for group in re.findall(r'\\cite\{([^}]+)\}',final) for k in group.split(','))
assert cites==set(bib)==set(re.findall(r'@\w+\{([^,]+)',read(H/'references.bib')))
assert re.search(r'\\begin\{thebibliography\}.*?\\end\{thebibliography\}',final,re.S)[0]==read(H/'bibliography.tex').strip()
for pat in [r'\$[^$]*\$',r'\\\[.*?\\\]']:
    assert re.findall(pat,final,re.S)==re.findall(pat,txt,re.S)
prior=read(H.parent/'round_04/manuscript_v2.tex')
start=r'\section{Declared system and quantities}';stop=r'\section{Relation to prior work and limits}'
assert prior.split(start)[1].split(stop)[0]==final.split(start)[1].split(stop)[0]
assert r'=\mathcal B(s_0)' in final
assert 'whose graph separates the zero and positive basins as specified below.' in final
assert 'relevant inspection retained from round 2' not in final
registered=json.loads(read(H/'input_hashes.json'))
for rel,digest in registered.items():
    path=H.parent.parent/rel
    assert path.is_file(),str(path)
    assert sha(path)==digest,str(path)
files=['review_snapshot.tex','review_snapshot.txt','manuscript_final.tex','manuscript_final.txt','bibliography.tex','references.bib','ARTIFACT_INDEX.txt','REPRODUCIBILITY.txt','M1_M4_CLOSURE.txt','PRIMARY_SOURCE_COMPARISON.txt']
result={'status':'PASS','retained_input_hashes_verified':len(registered),'all_inline_and_display_math_identical':True,'all_nine_urls_preserved':True,'mathematical_core_unchanged_from_round04_v2':True,'source_delta':'Only deletion of comma and HTML inspected in DRT bibliography.','file_hashes':{f:sha(H/f) for f in files},'runtime':sys.version}
(H/'audit/package_results.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
