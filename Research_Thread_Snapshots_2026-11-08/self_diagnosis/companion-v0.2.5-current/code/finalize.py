"""Freeze the new paper/art after actual source, exact-check and PDF closure."""
from pathlib import Path
import json,hashlib,shutil,zipfile,ast,difflib
R=Path(__file__).resolve().parents[1];PROJECT=R.parents[2];BASE=R.parent
M=BASE/'minimax-continuation-2026-11-07'
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_bytes())
frozen=load(R/'verification/preservation-before.json')
assert all(Path(p).is_file() and h(Path(p))==digest for p,digest in frozen.items())
# Final independent review binds actual current inputs. The earlier hostile
# seal remains intact, with its EXACT three-source successor bridge.
independent=load(R/'reviews/rigor-readback-r1/input-hashes.json')
for row in independent['actual_inputs']:assert h(Path(row['path']))==row['sha256'],row['path']
hostile=load(R/'reviews/hostile-integration-r1/input-hashes-final.json')
bridge=load(R/'reviews/hostile-integration-r1/layout-closure-v2/bridge.json')
changed={row['path']:row for row in bridge['supersedes_only_three_source_hashes']}
assert len(changed)==3 and bridge['status'].startswith('PASS')
for row in hostile['inputs']:
    if row['path'] in changed:
        x=changed[row['path']]
        assert row['sha256']==x['previous_sealed_sha256']
        assert h(Path(x['preserved_before_path']))==row['sha256']
        assert h(Path(row['path']))==x['successor_sha256']
    else:assert h(Path(row['path']))==row['sha256'],row['path']
for row in load(R/'reviews/hostile-integration-r1/layout-closure-v2/input-hashes.json')['inputs']:
    assert h(Path(row['path']))==row['sha256'],row['path']
for name,digest in load(R/'verification/round2-evidence-hashes.json').items():
    assert h(R/'evidence/round2'/name)==digest,name
repro=load(R/'verification/new-reproduction-summary.json')
assert repro['status']=='PASS' and len(repro['runs'])==7 and all(x['exit_code']==0 for x in repro['runs'])
pdf=R/'output/pdf/diagnosing-while-repairing-companion-v0.2.4.pdf'
qa=load(R/'verification/pdf-qa.json')
assert qa['pages']==40 and not qa['typesetting_errors'] and h(pdf)==qa['pdf_sha256']
# Recorded only after the authoring agent actually viewed final renders.
qa.update(status='PASS',visual_review='passed',visual_scope='Authoring agent viewed all40 final pages on7contact sheets and inspected pages1,26,27,28,29,38,39,40 individually at full-page resolution. Title/status spill and cross-section figure float corrected in actual successor, rebuilt and re-viewed. No clipping, overlap, broken equation/table, missing glyph or unreadable reference found. Bounded layout QA, not human review or exhaustive typography certification.',full_page_inspections=[1,26,27,28,29,38,39,40],human_visual_review='not_run')
(R/'verification/pdf-qa.json').write_text(json.dumps(qa,indent=2)+'\n')
visual=R/'verification/visual-review';assert not visual.exists();visual.mkdir()
for n in range(1,8):shutil.copyfile(R/f'tmp/rendered/contact-{n}.png',visual/f'contact-{n}.png')
sources={p.relative_to(R/'paper').as_posix():h(p) for p in (R/'paper').rglob('*') if p.is_file()}
for name,digest in sources.items():assert h(R/'verification/build/input'/name)==digest,name
(R/'verification/final-source-hashes.json').write_text(json.dumps(sources,indent=2)+'\n')
old=BASE/'companion-manuscript-v0.2.3-2026-11-07/paper';diff=[]
for p in sorted((R/'paper').glob('*.tex')):
    before=(old/p.name).read_text(encoding='utf-8').splitlines(True) if (old/p.name).exists() else []
    diff+=list(difflib.unified_diff(before,p.read_text(encoding='utf-8').splitlines(True),fromfile='v0.2.3/'+p.name,tofile='v0.2.4/'+p.name))
(R/'verification/source-diff.patch').write_text(''.join(diff),encoding='utf-8')
(R/'reviews/AUTHORING-READBACK.txt').write_text('FINAL V0.2.4 AUTHORING READBACK\nInternal AI authoring/source/layout assessment, not human peer review.\nRead both final simulated mathematical source/art reviews and explicit three-\nsource layout bridge, checked actual byte bindings. IV24-01 gap-wording and\nIV24-02 dependency precision closed; final I/J mathematical bodies unchanged\nby layout repair. Exact new7certificate checks PASS in fresh copiedtrees.\nActual40page finalPDF rendered, all40viewed on7contacts; pages1/26-29/38-40\nalso inspected individually. Title/status split and figure interleaving fixed,\nrecompiled and re-viewed. Final TeX/source/figure bytes equal built inputs.\nNo source/priority, human or device gate is upgraded. Nonfatal Fontconfig\nmessage retained. Managedrunner provisioning failure was handled by explicit\nreviewed per-command local execution exceptions, without settings changes.\nPublication remains unapproved; live status updates retain dated beforecopies.\n',encoding='utf-8')
art=PROJECT/'output/art/local-reset-companion-v0.2.4';assert not art.exists();art.mkdir(parents=True)
for p in (R/'paper/figures').iterdir():shutil.copyfile(p,art/p.name)
art_info=dict(status='PASS exact-source/SVG-data and actualPNG/PDF visual checks',source='Companionv0.2.4 sections8/9',files={p.name:h(p) for p in art.iterdir() if p.is_file()},scope='Two nontrivial LF-optimal reporting segments only; complete singleton cells in manuscript. Costcomparison changes errorguarantee. No measured apparatus data, exactD4value or full frontier.')
(art/'ART-MANIFEST.json').write_text(json.dumps(art_info,indent=2)+'\n')
report=dict(status='PASS',edition='companion v0.2.4',pages=40,pdf_sha256=h(pdf),protected_reference_paths_checked=len(frozen),v03_unchanged=True,v023_and_all_earlier_editions_unchanged=True,LR01_and_old_programme_unchanged=True,research_iterations_total=7,remaining_ceiling_slots=3,remaining_slots_not_forced=True,new_results=['Deterministic acquisition plus arbitrary terminal coins cannot attain6353/30625 atcap4;6353/30625<D4<=38/175, exactD4unknown.','Minimumuniformexpectedreads55/24,totalunitcost127/24,underall4originrisks<=1/4atcap4;notworst-originmeanorfullfrontier.'],exact_reproduction='7selectednewcomplete/physicalchecksPASSinfreshcopies; optionaldiscoveryandfailedcandidatearenotdefaultchecks.',rigor='Two internal simulated AI actual-source/art readbacks, corrected findings and explicit final layout bridge; not human peer review.',visual_scope=qa['visual_scope'],art_manifest_sha256=h(art/'ART-MANIFEST.json'),source_limitations='No new literature retrieval or upgrade of unavailable/preview/selected-reading scopes; priority/significance and full dependency comparison remain open.',open=['ExactD4/fullydeterministicoptima,uniquenessanddrawlocations.','All-horizon/wider-contractandcompleteconstrained-costfrontierresults.','Externalpriority/significance,missingoriginals,human-authorship/venue/disclosure/review,physicalvalidation.'],media_status='Separatejustifiedfilmstillundergoingpilot/encodedgates;thispaperreceiptmakesnomediapassclaim.',git='Workspaceisnot aGitrepository;explicit sourcediff andSHA256preservation used.',execution='ManagedrunnerhelperfailedbeforePython;approvedper-commandlocalCPUexceptionscompletedchecks/build,no globalpermissionsor settingschanged.')
(R/'verification/final-verification.json').write_text(json.dumps(report,indent=2)+'\n')
destination=PROJECT/'output/pdf'/pdf.name;assert not destination.exists();shutil.copyfile(pdf,destination)
manifest=R/'MANUSCRIPT-SHA256.txt'
def portable(p):
    parts=p.relative_to(R).parts
    return 'tmp' not in parts and '__pycache__' not in parts and parts[:2]!=('verification','build') and parts[:2]!=('verification','isolated-round2')
files=[p for p in sorted(R.rglob('*')) if p.is_file() and p!=manifest and portable(p)]
for p in files:
    if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'))
    if p.suffix=='.json':json.loads(p.read_bytes())
manifest.write_text('\n'.join(h(p)+'  '+p.relative_to(R).as_posix() for p in files)+'\n')
archive=PROJECT/'output/diagnosing-while-repairing-companion-v0.2.4-source.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
    for p in files+[manifest]:z.write(p,p.relative_to(R).as_posix())
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    rows=z.read(manifest.name).decode().splitlines()
    assert {line.split('  ',1)[1] for line in rows}|{manifest.name}==set(z.namelist())
    for line in rows:
        digest,name=line.split('  ',1);assert hashlib.sha256(z.read(name)).hexdigest()==digest,name
assert h(destination)==h(pdf)
assert all(Path(p).is_file() and h(Path(p))==digest for p,digest in frozen.items())
receipt=dict(report,archive=str(archive),archive_sha256=h(archive),archive_members=len(files)+1,manifest_sha256=h(manifest),archive_crc_and_all_member_hashes='PASS',all_reference_paths_unchanged_at_paper_freeze=True)
receipt_path=BASE/'companion-v0.2.4-delivery-receipt.json';assert not receipt_path.exists();receipt_path.write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
