from pathlib import Path
import ast,re
H=Path(__file__).resolve().parent
t=(H/'review_snapshot.tex').read_text(encoding='utf-8').replace('arXiv:2405.03560v2, HTML inspected.','arXiv:2405.03560v2.')
(H/'manuscript_final.tex').write_text(t,encoding='utf-8')
tree=ast.parse((H.parent/'round_04/revise_assembly.py').read_text(encoding='utf-8'))
fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='readable')
env={'re':re};exec(compile(ast.Module(body=[fn],type_ignores=[]),'converter','exec'),env)
protected=re.sub(r'\\url\{([^}]+)\}',lambda m:r'\url{'+m[1].replace('~','URLTILDEPLACEHOLDER')+'}',t)
txt=env['readable'](protected).replace('URLTILDEPLACEHOLDER','~').replace('Version 2, 4 November 2026','Final research source, 4 November 2026')
(H/'manuscript_final.txt').write_text(txt,encoding='utf-8')
(H/'bibliography.tex').write_text(r'\begin{thebibliography}'+t.split(r'\begin{thebibliography}',1)[1].split(r'\end{thebibliography}',1)[0]+r'\end{thebibliography}'+'\n',encoding='utf-8')
p=H/'references.bib';p.write_text(p.read_text(encoding='utf-8').replace('arXiv:2405.03560v2, HTML inspected','arXiv:2405.03560v2'),encoding='utf-8')
