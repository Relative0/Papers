from pathlib import Path
import hashlib
import json
import re
import sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Frame, KeepTogether, PageBreak, PageTemplate,
    Paragraph, Spacer, Table, TableStyle,
)
from pypdf import PdfReader, PdfWriter
from pypdf.generic import (
    ArrayObject, BooleanObject, DictionaryObject, NameObject,
    NumberObject, TextStringObject,
)


sys.stdout.reconfigure(encoding="utf-8")
OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
PACKET = Path(r"C:\Users\brian\Downloads\B_papers\B_papers\Send Back")
RENDER = ROOT / "tmp/pdfs/palo_readme_render"
RENDER.mkdir(parents=True, exist_ok=True)
PDF = OUT / "Readme.pdf"
RAW_PDF = RENDER / "Readme_unlinked.pdf"

FILES = {
    "synthesis": "palo_cm_relationships.pdf",
    "compiler": "Operator_Level_CM_Compiler_Updated_2026-10-13.pdf",
    "finite": "finite_jet_sign_laws_REVISED_2026-10-13.pdf",
    "audit": "palo_adversarial_audit_2026-10-13.pdf",
}
EXPECTED_PAGES = {"synthesis": 23, "compiler": 20, "finite": 18, "audit": 12}

FONT_DIR = Path(r"C:\Windows\Fonts")
for name, filename in [
    ("Reader", "calibri.ttf"), ("Reader-Bold", "calibrib.ttf"),
    ("Reader-Italic", "calibrii.ttf"), ("Reader-Light", "calibril.ttf"),
    ("Reader-Mono", "consola.ttf"),
]:
    pdfmetrics.registerFont(TTFont(name, str(FONT_DIR / filename)))
pdfmetrics.registerFontFamily(
    "Reader", normal="Reader", bold="Reader-Bold", italic="Reader-Italic",
    boldItalic="Reader-Bold",
)

NAVY = colors.HexColor("#173449")
TEAL = colors.HexColor("#14766F")
TEXT = colors.HexColor("#263E4A")
MUTED = colors.HexColor("#58707B")
LINE = colors.HexColor("#D9E4E8")
PALE = colors.HexColor("#F0F6F6")
WHITE = colors.white
PAGE_W, PAGE_H = A4
LEFT = 49
RIGHT = 49
WIDTH = PAGE_W - LEFT - RIGHT

STYLES = {
    "kicker": ParagraphStyle("kicker", fontName="Reader-Bold", fontSize=9,
                             leading=12, textColor=TEAL, spaceAfter=10),
    "title": ParagraphStyle("title", fontName="Reader-Light", fontSize=31,
                            leading=34, textColor=NAVY, spaceAfter=10),
    "subtitle": ParagraphStyle("subtitle", fontName="Reader", fontSize=13,
                               leading=17, textColor=MUTED, spaceAfter=8),
    "meta": ParagraphStyle("meta", fontName="Reader", fontSize=9.5,
                           leading=12, textColor=MUTED, spaceAfter=15),
    "h1": ParagraphStyle("h1", fontName="Reader-Light", fontSize=25,
                         leading=29, textColor=NAVY, spaceAfter=10),
    "h2": ParagraphStyle("h2", fontName="Reader-Bold", fontSize=12.5,
                         leading=16, textColor=NAVY, spaceBefore=11, spaceAfter=5,
                         keepWithNext=True),
    "body": ParagraphStyle("body", fontName="Reader", fontSize=10.6,
                           leading=14.2, textColor=TEXT, spaceAfter=8),
    "small": ParagraphStyle("small", fontName="Reader", fontSize=9.2,
                            leading=12.1, textColor=MUTED, spaceAfter=6),
    "table": ParagraphStyle("table", fontName="Reader", fontSize=10,
                            leading=13.1, textColor=TEXT, spaceAfter=0),
    "tablehead": ParagraphStyle("tablehead", fontName="Reader-Bold", fontSize=9,
                                leading=12, textColor=TEAL, spaceAfter=0),
    "filename": ParagraphStyle("filename", fontName="Reader-Mono", fontSize=8.1,
                               leading=11, textColor=TEAL, spaceAfter=4),
    "cardtitle": ParagraphStyle("cardtitle", fontName="Reader-Bold", fontSize=12,
                                leading=15, textColor=NAVY, spaceAfter=3),
    "label": ParagraphStyle("label", fontName="Reader-Bold", fontSize=9.5,
                            leading=13, textColor=TEAL),
}


def p(text, style="body"):
    return Paragraph(text, STYLES[style])


def link(key, page, label):
    return f'<link href="packet:{FILES[key]}:{page}" color="#14766F">{label}</link>'


def ref(key, page, label):
    return f'<b>{link(key, page, label)}</b>'


def box(text, style="body"):
    table = Table([[p(text, style)]], colWidths=[WIDTH])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PALE),
        ("BOX", (0, 0), (-1, -1), 0.5, LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))
    return table


def card(number, key, title, role, start_page):
    content = [
        p(title, "cardtitle"),
        p(link(key, start_page, FILES[key]), "filename"),
        p(role, "table"),
    ]
    table = Table([[p(number, "label"), content]], colWidths=[26, WIDTH - 26])
    table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (0, 0), 0),
        ("LEFTPADDING", (1, 0), (1, 0), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
        ("LINEBELOW", (0, 0), (-1, -1), 0.5, LINE),
    ]))
    return table


class ReaderDoc(BaseDocTemplate):
    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and flowable.style.name in ("title", "h1"):
            title = flowable.getPlainText().replace("\n", " ")
            key = f"page-{self.page}"
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(title, key, level=0, closed=False)


def page_chrome(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(TEAL)
    canvas.rect(LEFT, PAGE_H - 34, 28, 2.5, fill=1, stroke=0)
    canvas.setFont("Reader", 8.4)
    canvas.setFillColor(MUTED)
    canvas.drawString(LEFT + 37, PAGE_H - 34, "PALO / RESEARCH PACKET")
    canvas.drawRightString(PAGE_W - RIGHT, PAGE_H - 34, "14 OCTOBER 2026")
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.5)
    canvas.line(LEFT, 42, PAGE_W - RIGHT, 42)
    canvas.setFont("Reader", 8.5)
    canvas.drawString(LEFT, 28, "Brian Theory  |  Reader's guide")
    canvas.drawRightString(PAGE_W - RIGHT, 28, f"{doc.page} / 3")
    canvas.restoreState()


story = []
story += [
    p("READ THIS FIRST", "kicker"),
    p("PALO and the<br/>research portfolio", "title"),
    p("A reader's guide to four companion PDFs", "subtitle"),
    p("Brian Theory  |  Packet guide prepared 14 October 2026", "meta"),
    p(
        "PALO (Probabilistic Approximate Logic) provides a setting for learning and reasoning "
        "with continuous, uncertain truth values. The Correspondence Matrix (CM), Logical Matrix "
        "(LM), guarded-dispatch and Finite Jet work supplies exact representations and conditions "
        "for interpreting or transforming numerical behavior. The strongest common theme is the "
        "passage from learned scores to a justified Boolean interpretation on a declared domain."
    ),
    card("01", "synthesis", "The main relationship report", 
         "<b>23 pages.</b> Start here for the algebraic bridge, differences in semantics, reciprocal "
         "benefits and proposed extensions. Its §§4-8 contain the closest connections; §9 "
         "separates chain-ring support and process semantics; §§10-12 outline future work.", 4),
    card("02", "compiler", "The updated CM compiler manuscript", 
         "<b>20 pages.</b> An exact Boolean compiler with declared frames, admission rules and "
         "fallback. New §4.4 explains what is preserved, or lost, when Boolean expressions receive "
         "a real-valued interpretation.", 7),
    card("03", "finite", "The updated Finite Jet manuscript", 
         "<b>18 pages.</b> Regularity restrictions on exact sign laws, now extended by corner "
         "margin bounds, polynomial degree comparisons away from thresholds, and analytic-model "
         "scope examples. See §7 and §§8.3-8.4.", 12),
    card("04", "audit", "The adversarial audit", 
         "<b>12 pages.</b> Challenges the comparison, checks selected arguments and records prior "
         "work, errata and coverage limits. Read its verdict first, then its version and coverage "
         "tables on PDF pp. 2-4.", 1),
    Spacer(1, 10),
    box(
        "<b>Suggested route:</b> synthesis §1 → this guide's revision maps (pp. 2-3) → "
        "the cited manuscript sections → audit verdict and coverage. Detailed relationships are "
        "developed in the synthesis rather than repeated here.", "table"
    ),
    Spacer(1, 10),
    p(
        "<b>Edition note.</b> The synthesis uses a 19-page compiler and a 14-page Finite Jet "
        "baseline. The audit is also scoped to frozen versions; it briefly inspects the compiler "
        "addition but does not fully review the later manuscript revisions. Use the updated papers "
        "for their current statements and the maps below for current locators.", "small"
    ),
    p("Page references in this guide are PDF viewer page numbers. Companion links target files "
      "saved together in one folder.", "small"),
    p(
        "<b>Contribution and status.</b> The Finite Jet additions synthesize established rigidity, "
        "R-function and approximation results, with explicit finite-order statements and reductions. "
        "The packet clarifies valid specifications and possible interfaces; an integrated PALO "
        "system or practical improvement remains proposed. See synthesis §§10-13 and the audit's "
        "priority and coverage discussion.", "small"
    ),
    PageBreak(),
]

story += [
    p("REVISION MAP / CORRESPONDENCE MATRICES", "kicker"),
    p("What changed in the CM compiler", "h1"),
    p(
        f"{ref('compiler', 7, 'New §4.4, PDF p. 7: Semantic boundary under real-valued relaxation.')} "
        "Added and audited on 13 October 2026, after the 26 September compiler revision. "
        "The main scientific addition is this section, with three references and supporting "
        "diagnostics. The compiler code and frozen performance results were not changed."
    ),
    p("Primitive agreement does not imply agreement under composition", "h2"),
    p(
        "Real contraction of a binary truth table reproduces PALO's primitive AND, OR, "
        "implication and equivalence formulas. Under independent Bernoulli inputs, it is the "
        "probability of the represented Boolean event. A whole-table expectation can nevertheless "
        "differ from recursive soft evaluation when subexpressions share events. "
        f"See {link('synthesis', 7, 'synthesis §§4-5')} for the full derivation and dependence correction."
    ),
    box(
        "<b>A concrete warning from the compiler's own worked example.</b><br/>"
        "The Boolean fusion (X ⇒ ¬Y) XOR (¬Y ⇒ X) ≡ X ⇔ Y is exact. At soft inputs "
        "p = q = 1/2, recursively evaluating the source with the stated soft XOR kernel gives "
        "<b>3/8</b>; the fused primitive equivalence gives <b>1/2</b>. The rewrite preserves its "
        "Boolean truth table while changing the numerical function. This compares the stated "
        "propositional kernels, not all of PALO's quantified or learning semantics.", "table"
    ),
    p("The new section makes the preservation obligations explicit", "h2"),
    p(
        "<b>Admission.</b> Recursive bilinear evaluation agrees with the whole-table "
        "product-distribution extension on the full cube exactly when its polynomial is affine "
        "in each distinct event coordinate after cancellation. Disjoint event supports at each "
        "composition suffice. The criterion can be costly to check. Agreement on a restricted "
        "parameter image can occur even when this full-cube criterion fails."
    ),
    p(
        "<b>Context and gradients.</b> Event identity and shared parameter identity differ; equal "
        "marginal probabilities alone do not justify substitution. Equality of functions under "
        "a common differentiable parameterization on an open domain suffices for equal parameter "
        "gradients. Selected-point agreement is insufficient; custom backward rules need "
        "their own contract."
    ),
    p(
        "<b>Thresholds.</b> With p = q = 0.6 and threshold 1/2, Boolean AND of crispified atoms "
        "is true, while thresholding their soft product 0.36 is false. A decision contract must "
        "declare the placement of crispification and the tie rule."
    ),
    p("Where the portfolio could add capabilities to PALO", "h2"),
    p(
        f"<b>Certified discrete interpretation</b> ({link('synthesis', 11, 'synthesis §7')}). "
        "Guarded dispatch could attach a sound Boolean or partial operator to selected learned "
        "scores, with coverage, reachability, ties and abstention recorded. Representative samples "
        "alone do not certify a continuous input cell."
    ),
    p(
        f"<b>Explicit semantic interfaces</b> ({link('synthesis', 10, 'synthesis §§5.4, 6 and 10')}). "
        "Small blocks could use declared joint distributions or dependence bounds; admitted "
        "classical fragments could use exact CM/LM processing. These are proposed interfaces "
        "or new evaluation modes, with separate costs and validation obligations."
    ),
    p(
        "PALO, in turn, supplies learned models and application workloads for testing the value "
        "of these interfaces. The packet establishes no integrated differentiable backend, "
        "learning improvement or CM-specific speed advantage. LMs are formula-valued Boolean "
        "objects, not PALO neural parameter tensors. ProLT is not analyzed in these four PDFs.",
        "small"
    ),
    p(
        "PALO reference used by the synthesis and audit: Stehr, Kim and Talcott, "
        "<i>A Probabilistic Approximate Logic for Neuro-Symbolic Learning and Reasoning</i>, "
        "JLAMP 124 (2022), 100719; their supplied 57-page author manuscript. "
        '<link href="https://doi.org/10.1016/j.jlamp.2021.100719" color="#14766F">'
        "doi:10.1016/j.jlamp.2021.100719</link>. See synthesis §2.1 for version details.", "small"
    ),
    PageBreak(),
]

story += [
    p("REVISION MAP / FINITE JETS", "kicker"),
    p("What changed in Finite Jets", "h1"),
    p(
        "The 14-page reviewed manuscript of 27 September became an 18-page revision with "
        "quantitative additions on 13 October. Scope clarifications and the revision record were "
        "updated on 14 October, although the filename retains the 13 October date. These additions "
        "give the PALO comparison more precise margins, resources and domain assumptions."
    ),
    p("Existing foundation: finite-jet and quasianalytic rigidity", "h2"),
    p(
        f"{ref('finite', 6, '§4, PDF pp. 6-8')} was already present. A nonflat smooth score that "
        "is strictly nonzero throughout every local orthant can realize only an affine Boolean "
        "sign law; an analytic score cannot realize a non-affine law there. Here affine means "
        "a signed parity law, including constants and projections. Finite sigmoid/tanh predicate "
        "compositions are analytic. For such a PALO-style score minus a threshold, the constraint "
        "applies when input threshold coordinates vary independently through a full neighborhood. "
        f"The detailed PALO connection is in {link('synthesis', 14, 'synthesis §8')}."
    ),
    p("New: corner margins and derivative budgets", "h2"),
    p(
        f"{ref('finite', 12, '§7.1, Proposition 7.1 and Remark 7.2, PDF p. 12')} quantify "
        "how an exact non-affine realization loses output margin near the common corner under "
        "controlled derivatives. For C<super>k,α</super> regularity with a fixed Hölder budget, "
        "the bound has order ||x||<super>k+α</super>; smooth derivative budgets give the associated-function "
        "estimate. These concern spatial sensitivity, not a theorem about parameter-gradient "
        "optimization or training failure."
    ),
    p("New: correct signs away from the input thresholds", "h2"),
    p(
        f"{ref('finite', 13, '§7.2, Theorem 7.3, PDF pp. 13-14')} removes strips |x<sub>i</sub>| &lt; δ "
        "from [-1,1]<super>n</super>. Every Boolean law then admits polynomial sign realization. "
        "At fixed dimension, the required total degree distinguishes three specifications:"
    ),
]

degree_rows = [
    [p("SPECIFICATION", "tablehead"), p("DEGREE AS δ → 0", "tablehead")],
    [p("Signed parity on a subset S; signs only", "table"), p("Exactly |S|", "table")],
    [p("Non-affine law; signs only", "table"), p("Θ(log(1/δ))", "table")],
    [p("Any nonconstant law; |P| ≤ 1 on the whole cube<br/>and fixed output margin 0 &lt; γ &lt; 1", "table"),
     p("Θ(1/δ)", "table")],
]
degree_table = Table(degree_rows, colWidths=[WIDTH * 0.75, WIDTH * 0.25])
degree_table.setStyle(TableStyle([
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("BACKGROUND", (0, 0), (-1, 0), PALE),
    ("LINEBELOW", (0, 0), (-1, -1), 0.5, LINE),
    ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ("TOPPADDING", (0, 0), (-1, -1), 6),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
]))
story += [
    degree_table,
    Spacer(1, 5),
    p("Constants have degree zero. Constants in the asymptotic bounds may depend on the fixed "
      "dimension, law and margin. No growing-arity, coefficient-size or evaluation-cost bound is claimed.", "small"),
    p("New scope examples and constructive alternatives", "h2"),
    p(
        f"{ref('finite', 16, '§8.4, PDF p. 16')} distinguishes a full neighborhood from finite data "
        "or correlated and restricted reachable inputs. It gives an analytic guarded-AND example "
        "and a nonsmooth exact one. "
        f"{ref('finite', 15, 'Expanded §8.3, PDF pp. 15-16')} relates classical R-functions and their "
        "finite differentiability to the corner exponent. Existing flat selectors in "
        f"{link('finite', 8, '§5, PDF pp. 8-9')} give another route to exact sign laws in "
        "non-quasianalytic classes. These are conceptual alternatives under different regularity "
        "assumptions, not direct analyses of PALO's learning procedure."
    ),
    box(
        "<b>How to read the claim.</b> The strongest connection is thresholded soft semantics, "
        "margins and restricted input domains. These results do not establish a failure of PALO: "
        "its approximate truth semantics does not require exact Boolean signs everywhere around "
        "independently variable thresholds. A PALO-specific conclusion requires an explicit match "
        "between its score, domain and the theorem's hypotheses.", "table"
    ),
]

doc = ReaderDoc(
    str(RAW_PDF), pagesize=A4, leftMargin=LEFT, rightMargin=RIGHT,
    topMargin=57, bottomMargin=55,
    title="PALO and the Research Portfolio - Reader's Guide",
    author="Brian Theory", subject="Guide to four PALO-related research PDFs and manuscript revisions",
    pageCompression=1,
)
frame = Frame(LEFT, 55, WIDTH, PAGE_H - 112, leftPadding=0, rightPadding=0,
              topPadding=0, bottomPadding=0)
doc.addPageTemplates(PageTemplate(id="guide", frames=[frame], onPage=page_chrome))
doc.build(story)

reader = PdfReader(RAW_PDF)
if len(reader.pages) != 3:
    raise RuntimeError(f"Expected 3 pages, generated {len(reader.pages)}")
writer = PdfWriter()
writer.clone_document_from_reader(reader)
relative_links = []
for page_num, page in enumerate(writer.pages, 1):
    for annotation_ref in page.get("/Annots", []):
        annotation = annotation_ref.get_object()
        action = annotation.get("/A")
        if not action or action.get("/S") != "/URI":
            continue
        uri = str(action.get("/URI", ""))
        if not uri.startswith("packet:"):
            continue
        filename, target_page = uri.removeprefix("packet:").rsplit(":", 1)
        annotation[NameObject("/A")] = DictionaryObject({
            NameObject("/S"): NameObject("/GoToR"),
            NameObject("/F"): TextStringObject(filename),
            NameObject("/D"): ArrayObject([NumberObject(int(target_page) - 1), NameObject("/Fit")]),
            NameObject("/NewWindow"): BooleanObject(True),
        })
        relative_links.append({"guide_page": page_num, "file": filename, "pdf_page": int(target_page)})
with PDF.open("wb") as stream:
    writer.write(stream)

check = PdfReader(PDF)
assert len(check.pages) == 3
assert len(check.outline) == 3
text_pages = [page.extract_text() for page in check.pages]
assert all(text_pages)
assert "What changed in the CM compiler" in text_pages[1]
assert "What changed in Finite Jets" in text_pages[2]
assert "Θ(log(1/δ))" in text_pages[2]
assert "Θ(1/δ)" in text_pages[2]
assert "3/8" in text_pages[1] and "1/2" in text_pages[1]
assert "\u25a0" not in "\n".join(text_pages)
assert not any(char in "\n".join(text_pages) for char in "\u2011\u2013\u2014")

sources = []
for key, filename in FILES.items():
    source = PACKET / filename
    page_count = len(PdfReader(source).pages)
    assert page_count == EXPECTED_PAGES[key]
    sources.append({"file": filename, "path": str(source), "pages": page_count,
                    "sha256": hashlib.sha256(source.read_bytes()).hexdigest()})
for item in relative_links:
    assert 1 <= item["pdf_page"] <= next(s["pages"] for s in sources if s["file"] == item["file"])

evidence = {
    "guide_date": "2026-10-14", "timezone": "Asia/Bangkok",
    "output": str(PDF), "output_sha256": hashlib.sha256(PDF.read_bytes()).hexdigest(),
    "pages": 3, "page_word_counts": [len(re.findall(r"\S+", t)) for t in text_pages],
    "companion_pdf_links": relative_links, "sources": sources,
    "source_comparisons": {
        "compiler": {
            "baseline_tex": str(ROOT / "Revision_Preservation_2026-10-14/Sources_and_PDFs/43adabc58921649f/Current_Compiler_Study/02_CONTRACT_REVISION_20260926/reproducibility/semantic_boundary_20261013/baseline/Operator_Level_CM_Compiler_Revised_Draft.tex"),
            "current_tex": str(ROOT / "CM Compiler Computation (Research Manuscript)/Current_Compiler_Study/02_CONTRACT_REVISION_20260926/Operator_Level_CM_Compiler_Revised_Draft.tex"),
            "added_lines": 46, "removed_lines": 3, "main_addition": "Section 4.4",
        },
        "finite_jet": {
            "baseline_tex": str(ROOT / "Finite Jet Sign Rigidity (Research Manuscript)/FINAL_REVIEWED_PACKAGE_2026-09-27/FINAL_SUBMISSION_PACKAGE/FINAL_MANUSCRIPT/finite_jet_sign_laws_FINAL_SUBMISSION.tex"),
            "current_tex": str(ROOT / "Finite Jet Sign Rigidity (Research Manuscript)/REVISED_PACKAGE_2026-10-13/MANUSCRIPT/finite_jet_sign_laws_REVISED_2026-10-13.tex"),
            "added_lines": 174, "removed_lines": 8,
            "main_additions": ["Section 7.1", "Section 7.2", "Section 8.3", "Section 8.4"],
        },
    },
    "checks": {"three_pages": True, "three_bookmarks": True,
               "relative_links_within_source_page_ranges": True,
               "math_text_extracts_correctly": True, "visual_qa": "pending"},
}
(OUT / "SOURCE_AND_QA_RECORD.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
(RENDER / "Readme_extracted.txt").write_text(
    "\n\n".join(f"=== PAGE {i + 1} ===\n{t}" for i, t in enumerate(text_pages)), encoding="utf-8"
)
print(json.dumps({"output": str(PDF), "pages": len(check.pages),
                  "words_per_page": evidence["page_word_counts"],
                  "companion_links": len(relative_links), "bookmarks": len(check.outline)}, indent=2))
