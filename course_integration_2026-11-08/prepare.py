from pathlib import Path
import json, hashlib, shutil, zipfile, html, re, importlib.util
from lxml import html as LH, etree
H=Path(__file__).resolve().parent
SITE=Path(r'C:\Users\brian\Documents\B-Theory\Website')
SOURCE=H.parent/'output/tensor_logic_autonomous_2026-11-04/technical_report_2026-11-05'
B=SOURCE/'companion_note'
STAGE=H/'site'; STAGE.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def put(name,text):
 p=STAGE/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text,encoding='utf-8')
def copy(src,name):
 p=STAGE/name;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,p)
base='/learn/observable-answers/'
download='/manuscripts-html/observable-answers/'
lessons=[]
def lesson(id,title,objective,sections,body,prompt,answer):
 lessons.append(dict(id=id,title=title,objective=objective,sections=sections,html=body,prompt=prompt,answer=answer))
lesson('01-enough-information','Enough information for which answer?',
 'Separate identifying a complete state from answering one specified question.','1–2',
 '''<h2>Start with the task</h2><p>A hidden card has two bits: colour <var>c</var> and shape <var>s</var>. The possible states are 00, 01, 10 and 11. Suppose the requested answer is just its colour. Reading colour leaves shape unknown, yet completely answers the question.</p>
 <div class="table-wrap"><table><caption>Same observation, same required answer</caption><thead><tr><th scope="col">State (c,s)</th><th scope="col">Colour answer</th></tr></thead><tbody><tr><td>00</td><td>0</td></tr><tr><td>01</td><td>0</td></tr><tr><td>10</td><td>1</td></tr><tr><td>11</td><td>1</td></tr></tbody></table></div>
 <p>An observation is sufficient when states sharing that observation always have the same required answer. The remaining shape uncertainty is irrelevant to this task. If the task changes to identifying the entire card, colour alone no longer suffices.</p>
 <h2>A representation is not a measurement</h2><p>Writing “observe the answer” defines an ideal description. It does not provide a sensor that reads it. The report therefore distinguishes an abstract sufficient representation, an available test library, and an executable query procedure.</p>
 <p>In the report, <var>F</var> denotes the required answer, <var>α</var> any free initial information, and <var>s</var><sub>j</sub> the readings available from supplied tests. These examples use complete yes/no readings. They are not the positive-only observation construction also studied in ProLT.</p>''',
 'If the task is “are colour and shape equal?”, is reading colour alone sufficient? Give two states witnessing your answer.',
 'No. States 00 and 01 have the same colour reading but different equality answers. Reading both bits suffices; a direct equality sensor would also suffice if the library actually supplied one.')
lesson('02-choose-tests','Which tests are worth acquiring?',
 'Find a cheapest sufficient static test set by separating conflicting states.','3',
 '''<h2>Pay for useful distinctions</h2><p>Let the target be x OR y on all four bit pairs. Test X reads x and costs 1; Y reads y and costs 1; R directly reads x OR y and costs 3. All tests are available, there is no free information, and the hidden state stays fixed.</p>
 <p>The state 00 has answer 0; 01, 10 and 11 have answer 1. Only pairs with different answers need separating. X misses the pair 00/01. Y misses 00/10. Together X and Y separate every conflicting pair, for total cost 2. R alone also works, at cost 3.</p>
 <p>This is a covering problem: every conflicting pair needs at least one selected test with unequal readings. A pair with no separating test makes exact recovery impossible. If the answer is already constant, no test is needed.</p>
 <h2>Static means selected in advance</h2><p>Here a static selection pays for every chosen reading, even if one answer would have allowed early stopping. The cheapest static selection is X and Y. Installation cost is a different price: a test used on any possible path counts once toward the installed library.</p>
 <p>The report uses an exact finite covering formulation. Exhaustive search is suitable for small teaching instances; this is not a scalable optimization claim.</p>''',
 'If R costs 1 instead of 3, which static selection is cheapest? If R is removed and Y is unavailable, can X alone recover the target?',
 'R alone is cheapest at cost 1. With only X, exact recovery fails: 00 and 01 give the same X reading but different outputs. Low price cannot repair missing information.')
lesson('03-ask-in-order','Why asking in the right order helps',
 'Compare static, installed and adaptive costs in a paid-address example.','4–5',
 '''<h2>A switch chooses the relevant bit</h2><p>The state is (a,d₀,d₁). The answer is d₀ when address a=0, and d₁ when a=1. All eight states are feasible; each individual-bit reading costs 1, and the address is not free.</p>
 <p>A static subset must read all three coordinates: either data bit could matter, and the address decides which one. An adaptive policy first reads a, then reads the selected data bit. It spends exactly 2 on every input. Across all possible paths it still uses all three sensors, so its unit-price installed cost is 3.</p>
 <p>For b address bits and 2ᵇ data bits, the report proves static and installed optimum b+2ᵇ, and adaptive optimum b+1 on every input. A correct stopping path leaving r address bits unread must have read all 2ʳ compatible data bits with the same answer. It has therefore read at least (b−r)+2ʳ ≥ b+1 bits.</p>
 <h2>Try the address policy</h2><p>Choose a complete input, then inspect the two queries. Changing an input resets the trace. This explorer demonstrates the address-first policy, not every possible policy.</p>
 <form id="address-demo"><fieldset><legend>Hidden state (three independent bits)</legend><label>Address a <select name="a"><option>0</option><option>1</option></select></label> <label>Data d₀ <select name="d0"><option>0</option><option>1</option></select></label> <label>Data d₁ <select name="d1"><option>0</option><option>1</option></select></label></fieldset><button type="button" id="address-step">Read next query</button><button type="reset">Reset trace</button><p id="address-trace" role="status" aria-live="polite">No query read. Cost 0.</p></form>
 <p>A prior changes how inputs are weighted. A promise changes which inputs are feasible. Even a zero-probability feasible input must receive the right answer in this exact model.</p>''',
 'For b=2, what are the static, installed and adaptive costs? What changes at b=1 if the promise d₀=d₁ is supplied?',
 'For b=2: static 6, installed 6, adaptive 3. With the promise d₀=d₁, reading d₀ alone answers the b=1 task at cost 1. Merely assigning probability zero to unequal data states does not permit that shortcut while those states remain feasible.')
lesson('04-execute-prerequisites','Knowing a condition versus performing a check',
 'Explain why an uninformative query can still be operationally necessary.','7',
 '''<h2>A test can unlock another test</h2><p>Test g costs 0. Test t costs 1 and is permitted only after g has actually been read and returned 1. The requested answer is t.</p>
 <p>On all four states (g,t), a procedure must begin with g. If it returns 0, both values of t remain possible, but no permitted test can distinguish them. There is no legal exact procedure. Describing the answer as “the value of sensor t” does not make that sensor executable.</p>
 <h2>Restrict the feasible states</h2><p>Now suppose only (1,0) and (1,1) are feasible. The observer already knows g=1. Nevertheless, it must execute g to unlock t. Reading g and then t is legal and costs 1. The first test changes no uncertainty about the state; it changes which action is permitted next.</p>
 <p>A record containing only the remaining possible states would miss this difference. A procedure needs enough history to know which prerequisite tests were performed. More general protocols can also require their order.</p>
 <p>This is a declared mathematical execution rule. It is not a physical safety guarantee, and the model does not change the hidden state while measuring it. B-Theory's RF-IDENT has its own admissibility conditions, which must be checked separately before combining the models.</p>''',
 'Can a procedure skip g because the feasible-state restriction already implies g=1? Would assigning zero prior weight to g=0 fix the full four-state problem?',
 'It cannot skip the required execution of g. Zero prior weight does not remove feasible states, so the full four-state exact problem remains impossible. Removing those states by an explicit promise changes the problem.')
lesson('05-frames-and-language','CM/LM, Tensor Logic and the output contract',
 'Explain frame cancellation and distinguish representation from acquisition advantage.','1, 6',
 '''<h2>Two matching frame changes can cancel</h2><p>In the report's Boolean ring, addition means XOR and multiplication means AND. The frame S<sub>g</sub> is the identity when g=1 and swaps the two coordinates when g=0. Applying the same swap twice restores the original vector, so S<sub>g</sub>S<sub>g</sub>=I in either case.</p>
 <p>The worked output is a bit p together with a pairing of S<sub>g</sub>IS<sub>g</sub>. Cancellation makes that pairing constantly 1. The requested output is therefore (p,1). With sensors p and g costing 1 and 100, only p must be read: optimum cost 1.</p>
 <p>If the intermediate matrix S<sub>g</sub> must also be exported, its entries reveal g, and both sensors are needed at total cost 101. That is a different requested output. Ordinary Boolean reasoning obtains the same costs under the same requirements.</p>
 <h2>Where Tensor Logic fits</h2><p>Tensor Logic proposes tensor equations as a common language for logical and numerical AI computations. CM/LM supplies explicit Boolean frames, polarity and pairings. Their possible connection concerns representation and interpretation. Similar-looking matrix products do not justify treating XOR, OR and numerical addition as interchangeable.</p>
 <p>The report does not implement a Tensor Logic backend or establish a CM-exclusive speedup. Its connection to B-Theory is the operational question: once an output is specified, which distinctions can an observer actually acquire? This complements ProLT, RF-IDENT and acquisition of predictive classes.</p>
 <p><a href="https://arxiv.org/html/2510.12269v3">Read the referenced Tensor Logic paper, version 3</a>. Use the report's Section 6 for the exact frame and pairing equations.</p>''',
 'If a program displays both (p,1) and Sg, may it claim cost 1 because the final pairing cancels? Why?',
 'No. The exported matrix still depends on g. Cancellation removes g from the pairing output, not from every additional output the program promises to return. With these sensors the expanded contract costs 101.')
lesson('06-check-a-policy','Check a procedure yourself',
 'Run the exact verifier and distinguish validity from optimality.','8–9',
 '''<h2>What the checker receives</h2><p>A model lists each feasible state's target, sensor readings, free initial label, exact prices, probabilities and prerequisite outcomes. A certificate supplies roots, test nodes, branches, leaf answers and claimed costs. The checker follows every feasible state through that proposed procedure.</p>
 <p>It checks that each test is permitted, every reachable branch exists, every final answer is correct and the claimed worst, expected and installed costs match. It includes feasible states with probability zero. Unused stored branches and nodes are rejected by the canonical format.</p>
 <h2>Run the working lab</h2><p>Download and extract the lab below. Python 3.10 or later is sufficient; no third-party packages, account or network call is required by the lab. In PowerShell, enter the extracted <code>observable_answers_lab</code> folder:</p>
 <pre><code>python -B worked_lab.py</code></pre>
 <p>The first exercise builds all eight address states and checks the two-query policy, with all execution and installation prices equal to 1. It prints worst 2, expected 2, installed 3. Two deliberate corruptions are rejected. The second builds the restricted prerequisite example and checks costs 1, 1 and 2: installation prices are separately fixed at 1 each.</p>
 <p><a href="/manuscripts-html/observable-answers/working-lab-v1.zip" download>Download the worked Python lab</a> · <a href="/manuscripts-html/observable-answers/companion-v1.1.zip" download>Download the complete reviewed companion package</a></p>
 <p>To reproduce the report's full evidence, extract the companion, enter <code>companion_note</code>, and run <code>python -B code/run_checks.py</code>. It compares generated results with the retained fixtures. Those fixtures use their own documented prices; do not mix them with this lab's unit prices.</p>
 <h2>A valid policy can be inefficient</h2><p>The checker compares a policy with its model and claimed costs. It does not compare it with all other policies. A correct three-query policy can therefore pass even where a two-query policy exists. Five valid fixtures and nineteen corruptions are included in the companion tests.</p>
 <p>Inputs are trusted explicit tables, not a hardened hostile-JSON interface. A model digest binds the table content, not its physical truth. Exact finite checks do not establish a scalable tensor algorithm or human peer-review approval.</p>''',
 'A policy gives correct answers but claims installed cost 2 while using all three unit-price sensors across its possible paths. Should the checker accept it? If its claim is fixed to 3, does acceptance prove optimality?',
 'The false installed-cost claim must be rejected. With truthful claims and legal correct execution, it may pass; acceptance still proves only validity and those costs, not optimality.')
put('src/data/observable-answers-course.json',json.dumps(lessons,ensure_ascii=False,indent=2)+'\n')
put('src/data/observable-answers-course.ts',"import lessons from './observable-answers-course.json';\nexport const observableAnswersCourse = { title: 'From Knowing an Answer to Obtaining It', description: 'Work through the distinctions an answer requires, the tests that supply them, and the cost of an executable procedure.', href: '/learn/observable-answers/', lessons };\n")
put('src/pages/learn/observable-answers/index.astro','''---
import BaseLayout from '../../../layouts/BaseLayout.astro';
import { observableAnswersCourse as course } from '../../../data/observable-answers-course';
import '../../../styles/course.css';
---
<BaseLayout title={`${course.title} – B-Theory`} description={course.description}>
<article class="content-panel article-panel course-resource"><a href="/learn/">← All courses and series</a><p class="eyebrow">Six written lessons · worked examples · Python lab</p><h1>{course.title}</h1><p class="course-lead">{course.description}</p>
<p>Begin with binary states and truth tables. The first four lessons need no matrix background. Lesson 5 explains the CM/LM connection; lesson 6 uses Python 3.10+. Allow time to work through the questions before revealing their answers.</p>
<p><a class="button button-primary" href={`${course.href}${course.lessons[0].id}/`}>Start lesson 1 →</a></p>
<ol class="course-lessons">{course.lessons.map((lesson,index)=><li><a href={`${course.href}${lesson.id}/`}><span><small>Lesson {index+1}</small><strong>{lesson.title}</strong><small>{lesson.objective}</small></span><span aria-hidden="true">→</span></a></li>)}</ol>
<h2>Read, run and inspect</h2><div class="course-links"><a href="/manuscripts-html/observable-answers/">Full report online</a><a href="/manuscripts/observable-answers-v1.1-2026-11-08.pdf">Seven-page PDF</a><a href="/manuscripts-html/observable-answers/working-lab-v1.zip">Worked lab</a><a href="/observable-answers/">Project context and downloads</a></div>
<p>Based on the complete concise technical report v1.1, 8 November 2026. Lessons are a teaching adaptation. The report and code have internal adversarial AI review; human peer review and comprehensive novelty assessment remain open. Videos are outside this text-course edition.</p>
<h2>Where to go next</h2><p><a href="/learn/correspondence-matrices/">CM foundations</a> · <a href="/logical-topology/">ProLT observation</a> · <a href="/rf-ident/">Permitted identification</a> · <a href="/acquirable-predictive-models/">Acquirable predictive models</a></p></article>
</BaseLayout>
''')
put('src/pages/learn/observable-answers/[lesson].astro','''---
import BaseLayout from '../../../layouts/BaseLayout.astro';
import { observableAnswersCourse as course } from '../../../data/observable-answers-course';
import '../../../styles/course.css';
export function getStaticPaths() { return course.lessons.map((lesson,index)=>({params:{lesson:lesson.id},props:{lesson,index}})); }
interface Props { lesson: typeof course.lessons[number]; index: number; }
const {lesson,index}=Astro.props;
const previous=course.lessons[index-1]; const next=course.lessons[index+1];
---
<BaseLayout title={`${lesson.title} – Observable Answers – B-Theory`} description={lesson.objective}>
<article class="content-panel article-panel course-resource"><a href={course.href}>← Course overview</a><p class="eyebrow">Lesson {index+1} of 6 · written lesson</p><h1>{lesson.title}</h1><p class="course-lead">{lesson.objective}</p><div class="article-copy" set:html={lesson.html}></div>
<section class="section-block"><h2>Try it before opening the answer</h2><p>{lesson.prompt}</p><details><summary>Show answer and explanation</summary><p>{lesson.answer}</p></details></section>
<p>Report sections: {lesson.sections}. <a href="/manuscripts-html/observable-answers/">Read the complete mathematical account</a>.</p>
<nav class="course-pagination" aria-label="Lesson navigation"><span>{previous&&<a href={`${course.href}${previous.id}/`}>← {previous.title}</a>}</span><span>{next?<a href={`${course.href}${next.id}/`}>Next: {next.title} →</a>:<a href={course.href}>Return to course overview →</a>}</span></nav></article>
</BaseLayout>
<script>
const form = document.querySelector<HTMLFormElement>('#address-demo');
if(form) {
 let step=0;
 const button=document.querySelector<HTMLButtonElement>('#address-step')!;
 const trace=document.querySelector<HTMLElement>('#address-trace')!;
 const reset=()=>{step=0;button.disabled=false;trace.textContent='No query read. Cost 0.';};
 form.addEventListener('change',reset);form.addEventListener('reset',reset);
 button.addEventListener('click',()=>{
  const a=(form.elements.namedItem('a') as HTMLSelectElement).value;
  const d=(form.elements.namedItem(a==='0'?'d0':'d1') as HTMLSelectElement).value;
  step++;
  trace.textContent=step===1?`Read a = ${a}. Cost 1. The selected data bit is still unread.`:`Read a = ${a}, then d${a} = ${d}. Answer ${d}. Total execution cost 2. Static and installed optima: 3.`;
  button.disabled=step===2;
 });
}
</script>
<style>:global(#address-demo fieldset){display:flex;flex-wrap:wrap;gap:1rem;margin:1rem 0}:global(#address-demo button){margin:.3rem;padding:.6rem 1rem}:global(#address-demo select){padding:.4rem}details{border:1px solid var(--line);padding:1rem;border-radius:8px}summary{cursor:pointer;font-weight:700}:global(#address-trace){min-height:5em} </style>
''')
put('src/content/projects/observable-answers.md','''---
title: Observable Answers and Executable Queries
description: Which distinctions an answer requires, what acquiring them costs, and whether a legal procedure exists.
order: 9.6
phase: Observe
status: Technical report
question: Can an observer obtain the answer it needs through the tests it can actually perform?
paperTitle: 'From Observable Answers to Executable Queries for CM/LM Programs'
paperStatus: Technical report v1.1, internally reviewed with AI assistance; human peer review and comprehensive novelty assessment remain open.
paperContribution: Connects finite information sufficiency, costed static selection and legal adaptive acquisition, with a pointwise addressing bound and an independent policy verifier.
paperLocation: Sections 2–5 for model and proofs; Section 6 for CM/LM; Sections 7–9 for execution, verification and reproducibility.
paperPdf: /manuscripts/observable-answers-v1.1-2026-11-08.pdf
paperReadingCopy: 1
paperSourceVersion: Reviewed seven-page technical report v1.1, 8 November 2026. Original PDF and source preserved byte-for-byte.
paperByline: Brian Theory
paperSupplement: /manuscripts-html/observable-answers/companion-v1.1.zip
paperSupplementLabel: Download reviewed code and evidence
---

## From an answer to an executable procedure

An abstract description can contain enough information for an answer without providing a way to obtain it. This report separates sufficient information, available tests and legal execution in a finite exact model. It is an expository synthesis with reproducible examples, not a claim of a new general optimizer or CM-exclusive speedup.

[Start the six-lesson course](/learn/observable-answers/) or [read the complete report online](/manuscripts-html/observable-answers/).

## Connection to B-Theory and Tensor Logic

The report complements [ProLT](/logical-topology/), [RF-IDENT](/rf-ident/) and [Acquirable Predictive Models](/acquirable-predictive-models/) by asking what acquiring a requested distinction costs and which prerequisite actions are needed. Their different admissibility and dynamics assumptions require separate checks before combining results.

Tensor Logic supplies a tensor-equation motivation; CM/LM makes Boolean frames and pairings explicit. The worked cancellation has an ordinary Boolean baseline with the same optimum. No Tensor Logic runtime, learned-embedding guarantee, physical sensing result or theory of consciousness is established.

## Reading formats and reproduction

[Seven-page PDF](/manuscripts/observable-answers-v1.1-2026-11-08.pdf) · [HTML/MathML reader](/manuscripts-html/observable-answers/) · [LaTeX source](/manuscripts-html/observable-answers/main.tex) · [Text transcription](/manuscripts-html/observable-answers/REPORT.txt) · [Reviewed companion package](/manuscripts-html/observable-answers/companion-v1.1.zip) · [Worked lab](/manuscripts-html/observable-answers/working-lab-v1.zip).

The seven-page report is the current reader-facing manuscript. The longer Round 6 draft is historical background, not a separate stronger submission. Internal AI audits and exact tests are distinct from external peer review. Source and code downloads do not by themselves grant an open-source license; distribution terms remain for the author to choose before public release.
''')
# Copy the actual reviewed bytes, never regenerate the PDF here.
copy(B/'source/main.pdf','public/manuscripts/observable-answers-v1.1-2026-11-08.pdf')
copy(B/'REPORT.txt','public/manuscripts/observable-answers-v1.1-2026-11-08.txt')
for n,src in [('main.tex',B/'source/main.tex'),('REPORT.txt',B/'REPORT.txt'),('companion-v1.1.zip',SOURCE/'cm_lm_acquisition_companion_v1.1.zip')]:copy(src,'public'+download+n)
# Generate a full semantic reader from the unmodified source's TeX4ht conversion.
spec=importlib.util.spec_from_file_location('mathml_presentation',SITE.parent/'research/website-manuscript-audit/mathml_presentation.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
doc=LH.parse(str(H/'mathml/main.html'));mod.normalize_mathml(doc.getroot())
assert sha(H/'mathml/main.tex')==sha(B/'source/main.tex')
# Installed TeX4ht drops the second pmatrix row in this source. Restore the
# three explicit 2x2 displays against the unchanged, reviewed source equations.
arrays=doc.xpath('//mtable[@class="array"]');assert len(arrays)==3
g='<mi>g</mi>'; ng='<mo>¬</mo><mi>g</mi>';p='<mi>p</mi>';q='<mi>q</mi>'
np='<mo>¬</mo>'+p;nq='<mo>¬</mo>'+q
matrices=[[[g,ng],[ng,g]],[['<mn>1</mn>','<mn>0</mn>'],['<mn>0</mn>','<mn>0</mn>']],[[p+q,p+nq],[np+q,np+nq]]]
source=(B/'source/main.tex').read_text(encoding='utf-8')
assert r'S_g=\begin{pmatrix}g&\neg g\\\neg g&g\end{pmatrix}' in source
assert r'C_{\land}=\begin{pmatrix}1&0\\0&0\end{pmatrix}' in source
assert r'pq&p\neg q\\\neg p\,q&\neg p\,\neg q' in source
for table,rows in zip(arrays,matrices):
 for child in list(table):table.remove(child)
 for cells in rows:
  row=etree.SubElement(table,'mtr')
  for cell in cells:
   td=etree.SubElement(row,'mtd',columnalign='center')
   for child in etree.fromstring(('<mrow>'+cell+'</mrow>').encode('utf-8')):td.append(child)
 assert len(table.findall('mtr'))==2 and all(len(row.findall('mtd'))==2 for row in table.findall('mtr'))
assert not doc.xpath('//img'), 'unexpected rasterized mathematical content'
assert len(doc.xpath('//div[@class="proof"]'))==4
sections=doc.xpath('//h3[@class="sectionHead"]');assert len(sections)==9
for link in doc.xpath('//link[@href="main.css"]'):link.set('href',download+'main.css')
for a in doc.xpath('//a[@href]'):
 if a.get('href').startswith('main.html#'):a.set('href','#'+a.get('href').split('#',1)[1])
body=doc.find('body');header=LH.fromstring('<header class="reader-header"><nav aria-label="Reading formats"><a href="/learn/observable-answers/">Course</a> · <a href="/papers/#observable-answers">Manuscript index</a> · <a href="/manuscripts/observable-answers-v1.1-2026-11-08.pdf">PDF</a> · <a href="/manuscripts-html/observable-answers/main.tex">LaTeX</a> · <a href="/manuscripts-html/observable-answers/companion-v1.1.zip">Code and evidence</a></nav><p>Brian Theory · Technical report v1.1 · 8 November 2026 · Site reading copy 1. Internal AI review; human peer review pending.</p></header>')
for table in doc.xpath('//table[not(ancestor::table)]'):
 wrapper=LH.Element('div',attrib={'class':'math-scroll','tabindex':'0','role':'region','aria-label':'Mathematical display; scroll horizontally if needed'})
 table.addprevious(wrapper);wrapper.append(table)
body.insert(0,header)
toc=LH.Element('nav',attrib={'aria-label':'Report sections'});ul=etree.SubElement(toc,'ol')
for i,s in enumerate(sections):
 if not s.get('id'):s.set('id',f'section-{i+1}')
 a=etree.SubElement(etree.SubElement(ul,'li'),'a',href='#'+s.get('id'));a.text=s.text_content()
body.insert(1,toc)
head=doc.find('head');style=etree.SubElement(head,'style');style.text='body{max-width:960px;margin:auto;padding:24px;font:18px/1.65 Georgia,serif;color:#172d29;background:#fafbf8}h1,h2,h3,.reader-header,nav{font-family:Arial,sans-serif}h1{font-size:clamp(26px,5vw,38px)}a{color:#12634a;overflow-wrap:anywhere}math[display="block"],.math-display{display:block;max-width:100%;overflow-x:auto;padding:.5rem 0}.reader-header{padding:1rem;border:1px solid #b9cec1}table{max-width:100%} .maketitle{margin-top:2rem} .center{margin:auto} @media(max-width:600px){body{padding:16px;font-size:17px}}'
style.text+=' .math-scroll{max-width:100%;overflow-x:auto} .math-scroll:focus{outline:2px solid #12634a} .math-scroll table{margin-inline:auto}'
put('src/data/manuscripts-html/observable-answers.html',etree.tostring(doc,encoding='unicode',method='html'))
copy(H/'mathml/main.css','public'+download+'main.css')
put('public'+download+'reader-conversion.json',json.dumps({'source_sha256':sha(B/'source/main.tex'),'pdf_sha256':sha(B/'source/main.pdf'),'math_expressions':len(doc.xpath('//math')),'sections':9,'proofs':4,'converter':'Existing MiKTeX make4ht HTML5/MathML; normalized with existing site reader helper','matrix_repairs':'Restored dropped second rows of three 2x2 matrices against exact reviewed source; shape and source assertions retained','scope':'Full report; teaching lessons separate'},indent=2)+'\n')
# Integrate only these shared entry points, with guarded expected contents.
for name in ['src/data/courses.ts','src/pages/learn/index.astro']:
 p=SITE/name; before=STAGE/'before'/name
 if before.exists():text=before.read_text(encoding='utf-8')
 else:text=p.read_text(encoding='utf-8');put('before/'+name,text)
 if name.endswith('courses.ts'):
  text="import { observableAnswersCourse } from './observable-answers-course';\n"+text
  text=text.replace('export const courseRoutes = [','export const courseRoutes = [\n  observableAnswersCourse.href,\n  ...observableAnswersCourse.lessons.map((lesson) => `${observableAnswersCourse.href}${lesson.id}/`),')
 else:
  text=text.replace('</BaseLayout>','<section class="section-block"><h2>Observation and executable queries</h2><a class="feature-card" href="/learn/observable-answers/"><span class="status-label">Six written lessons · worked examples · Python lab</span><h3>From Knowing an Answer to Obtaining It</h3><p>Which distinctions does an answer require, what do the tests cost, and can an allowed procedure obtain them?</p><span class="card-link">Explore the course →</span></a></section>\n</BaseLayout>')
 put(name,text)
manifest={str(p.relative_to(STAGE)).replace('\\','/'):sha(p) for p in STAGE.rglob('*') if p.is_file() and 'before' not in p.relative_to(STAGE).parts}
(H/'staged-files.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Prepared',len(manifest),'site files; full reader math:',len(doc.xpath('//math')))

