"""Record comparison inputs without modifying any manuscript or archive."""
import hashlib
import json
import re
import tarfile
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent.parent
SOURCES = {
 'CL': 'CM LM Boolean Calculus (Research Manuscript)/CM_LM_Final_Adversarial_Review_and_Revision_2026-09-27/final_bundle/revised_manuscript/CM_LM_Boolean_Operator_Calculus_Revised.tex',
 'FJ': 'Finite Jet Sign Rigidity (Research Manuscript)/REVISED_PACKAGE_2026-10-13/MANUSCRIPT/finite_jet_sign_laws_REVISED_2026-10-13.tex',
 'CO': 'CM Compiler Computation (Research Manuscript)/Current_Compiler_Study/02_CONTRACT_REVISION_20260926/Operator_Level_CM_Compiler_Revised_Draft.tex',
 'GU': 'Guarded Boolean Dispatch (Methods Note)/REVIEWED_PACKAGE_2026-09-28/Guarded_Boolean_Paper_B_Reviewed_2026-09-28/manuscript/guarded_boolean_dispatch_revised.tex',
 'OR': 'The MIND/01_Papers/01 Observation Refinement Descent (Research Manuscript)/Current_Manuscript/Observation_Refinement_Descent_and_Cone_Draft_v0.5.tex',
 'HU': 'The MIND/01_Papers/02 Hierarchical Concepts (Research Note)/Current_Manuscript/v0.3_Original_Fresh_Referee/Paper_U_Resolution_Limited_Ultrametric_Concepts_v0.3.tex',
 'SF': 'The MIND/01_Papers/03 Structured Boolean Factorization (Research Note)/Current_Manuscript/THEOREM_NOTE_DRAFT.tex',
 'SF-status': 'The MIND/01_Papers/03 Structured Boolean Factorization (Research Note)/Current_Research_Status/PHASE5B_MASTER_REPORT.md',
 'SC': 'CM Structural Decomposition (Research Direction)/CM_Structural_Computation_Final_Research_Package/manuscripts/v3/paper_v3.tex',
 'GR': 'ProLT Observation Refinement (Research Direction)/RESEARCH_BRIEF.md',
 'BT': 'Binary Order Thinning (Research Manuscript)/COLLECTION_README.md',
 'PL': 'Observation Topologies (Expository Manuscript)/COLLECTION_README.md',
 'BR': 'LM-Modal Bridge (Technical Companion)/COLLECTION_README.md',
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    archive = Path(r'C:\Users\brian\Downloads\arXiv-2510.12269v3.tar.gz')
    with tarfile.open(archive, 'r:gz') as tf:
        data = tf.extractfile('main.tex').read()
    (OUT/'tensor_logic_v3_main.tex').write_bytes(data)
    registry = {'date':'2026-11-03', 'timezone':'Asia/Bangkok',
                'archive':{'path':str(archive),'sha256':sha(archive.read_bytes()),'member':'main.tex','member_sha256':sha(data)},
                'sources':{}}
    entries = {'TL':OUT/'tensor_logic_v3_main.tex', **{k:ROOT/v for k,v in SOURCES.items()}}
    for key,p in entries.items():
        data = p.read_bytes()
        lines = data.decode('utf-8-sig').splitlines()
        anchors = [{'line':i+1,'text':l.strip()} for i,l in enumerate(lines)
                   if re.search(r'\\(?:section|subsection|label)\{|\\begin\{(?:theorem|proposition|corollary|abstract)\}',l)]
        registry['sources'][key] = {'path':str(p),'sha256':sha(data),'lines':len(lines),'anchors':anchors}
    (OUT/'source_register.json').write_text(json.dumps(registry,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(f'Registered {len(entries)} sources; preserved only main.tex from the supplied archive.')


if __name__ == '__main__':
    main()
