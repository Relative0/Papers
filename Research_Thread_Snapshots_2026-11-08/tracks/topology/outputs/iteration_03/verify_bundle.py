"""Read-only certificate and preservation verification. Standard library only."""
from pathlib import Path
from fractions import Fraction
import hashlib,json,zipfile

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def mm(a,b):return [[sum(x*y for x,y in zip(row,col)) for col in zip(*b)] for row in a]
def det(a):
    a=[[Fraction(x) for x in row] for row in a];value=Fraction(1)
    for j in range(len(a)):
        i=next((i for i in range(j,len(a)) if a[i][j]),None)
        if i is None:return 0
        if i!=j:a[i],a[j]=a[j],a[i];value=-value
        pivot=a[j][j];value*=pivot
        for i in range(j+1,len(a)):
            factor=a[i][j]/pivot
            for k in range(j,len(a)):a[i][k]-=factor*a[j][k]
    return value

def verify():
    main=json.loads((OUT/'checks.json').read_text())
    audit=json.loads((OUT/'audit_final_nine_state.json').read_text())
    b=main['relative_boundary_B']
    assert b==audit['relative_d2']
    assert main['relative_edges']==audit['deleted_edges']
    assert main['relative_triangles']==audit['deleted_triangles']
    expected=[[int(i==j)*(1 if i<8 else 2) for j in range(9)] for i in range(9)]
    assert det(b)==2
    for cert in (main['smith_certificate'],audit['smith_certificate']):
        assert mm(mm(cert['U'],b),cert['V'])==expected
        assert abs(det(cert['U']))==abs(det(cert['V']))==1
    assert main['inclusion_certificate']['boundary_cycle_pairing']==audit['boundary_evaluation']==-2
    assert main['script_sha256']==sha(OUT/'exact_checks.py')
    for bit in main['individual_bit_checks']:
        jj=bit['unit_minor_columns']
        assert abs(det([[row[j] for j in jj] for row in bit['relative_boundary']]))==1
    prior=[];sources=[];inherited=[];old_archive_members=0
    for folder in ('iteration_01','iteration_02'):
        old=ROOT/'outputs'/folder
        for item in json.loads((old/'deliverables.json').read_text()):
            p=old/item['name'];actual=sha(p);assert actual==item['sha256'],p
            prior.append({'path':str(p),'sha256':actual})
        with zipfile.ZipFile(old/'source_snapshots.zip') as z:
            for member in z.namelist():
                if member.startswith('sources/'):
                    p=ROOT/'work'/folder/member
                    assert p.read_bytes()==z.read(member),p
                    old_archive_members+=1
    s1=json.loads((ROOT/'outputs/iteration_01/sources.json').read_text())
    s2=json.loads((ROOT/'outputs/iteration_02/sources.json').read_text())
    for entry in s1['public_sources']+s2:
        if 'sha256' not in entry:continue
        name=entry.get('snapshot_absolute_path',entry.get('path'))
        if not name:continue
        p=Path(name);actual=sha(p);assert actual==entry['sha256'],p
        sources.append({'path':str(p),'sha256':actual})
    for entry in s1['inherited_local_sources']:
        p=Path(entry['path']);actual=sha(p);assert actual==entry['sha256'],p
        inherited.append({'path':str(p),'sha256':actual})
    sealed=ROOT/'work/iteration_03/prior_output_inventory.json'
    if sealed.exists():
        for entry in json.loads(sealed.read_text()):
            assert sha(Path(entry['path']))==entry['sha256'],entry['path']
    manifest=json.loads((OUT/'sources.json').read_text())
    with zipfile.ZipFile(OUT/'source_snapshots.zip') as z:
        assert z.testzip() is None
        for entry in manifest['public_sources']:
            for member_key,hash_key in [('snapshot_member','sha256'),('text_extraction_member','text_extraction_sha256')]:
                if member_key in entry:
                    assert hashlib.sha256(z.read(entry[member_key])).hexdigest()==entry[hash_key]
    return {'status':'all assertions passed','relative_matrix_agrees_between_implementations':True,
        'independent_smith_certificates_verified':2,'integer_determinant':2,'inclusion_degree':-2,
        'individual_bit_unit_minors_verified':2,
        'prior_deliverables_verified_against_original_manifests':prior,
        'prior_source_snapshots_verified_against_original_inventories':sources,
        'prior_source_html_and_text_files_matching_original_archives':old_archive_members,
        'inherited_local_sources_verified_against_original_inventory':inherited,
        'prior_output_inventory_unchanged':sealed.exists(),
        'source_archive_verified':True,
        'new_search_scope':'fixed nine-state witness; independent eleven-state precursor retained; no exhaustive minimum-size search',
        'image_QA':'PNG visually inspected after correcting a plot-library math-label incompatibility and central-label spacing',
        'review_limit':'Independent AI implementations and mathematical audit; not external peer review'}

if __name__=='__main__':print(json.dumps(verify(),indent=2))
