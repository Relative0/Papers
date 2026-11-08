"""Prepare a fixed B-Theory reading copy from the reviewed 7 November source."""

from pathlib import Path
import hashlib
import importlib.util
import json
import shutil
import zipfile

from lxml import etree, html

ROOT = Path(__file__).resolve().parent
COLLECTION = ROOT.parent
MANUSCRIPT = COLLECTION / "output/pdf"
PACKAGE = COLLECTION / "research_roadmaps/evolutionary_manuscript_2026-11-07"
SITE = Path(r"C:\Users\brian\Documents\B-Theory\Website")
STAGE = ROOT / "site-files"
SLUG = "parabolic-switching"
BASE = f"/manuscripts-html/{SLUG}/"
PDF_NAME = "parabolic-switching-r1-2026-11-07.pdf"
TEX = MANUSCRIPT / "terminal_response_reviewed_2026-11-07.tex"
PDF = MANUSCRIPT / "terminal_response_reviewed_2026-11-07.pdf"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def put(path, content):
    target = STAGE / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def copy(source, path):
    target = STAGE / path
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)


assert sha(TEX) == "504294811725f5c51923738a912122b6db2e03fc19f5dbfc268fdfd4cc5b97ce"
assert sha(PDF) == "6e5c0a23d5861e4d752e7b5f976b4139592e4f1d2cbc6be856b404f1c8b510cd"
assert sha(ROOT / "mathml/main.tex") == sha(TEX)
copy(PDF, f"public/manuscripts/{PDF_NAME}")
copy(TEX, f"public/manuscripts-html/{SLUG}/main.tex")

spec = importlib.util.spec_from_file_location(
    "mathml_presentation", SITE.parent / "research/website-manuscript-audit/mathml_presentation.py"
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
doc = html.parse(str(ROOT / "mathml/main.html"))
for operator in doc.xpath("//math//mrow[@class='qopname'][*]"):
    # TeX4ht splits limsup into token children; the shared normalizer expects text.
    value = "".join(operator.itertext()).strip()
    assert value == "limsup"
    operator.clear()
    operator.set("class", "qopname")
    operator.text = value
repairs = module.normalize_mathml(doc.getroot())
assert len(doc.xpath("//math")) == 340
assert not doc.xpath("//img"), "Unexpected rasterized equations"
assert not doc.xpath("//math//mrow[not(*) and normalize-space(text())]")
assert [len(t.xpath("./mtr")) for t in doc.xpath("//mtable")] == [2, 2, 5]

for link in doc.xpath("//link[@href='main.css']"):
    link.set("href", BASE + "main.css")
common = etree.Element("link", rel="stylesheet", href="/manuscripts-html/reader.css")
doc.find("head").insert(0, common)
for link in doc.xpath("//a[@href]"):
    href = link.get("href")
    if href.startswith("main.html#"):
        link.set("href", "#" + href.split("#", 1)[1])
title = "Terminal response and worst-case bounded-run switching near a parabolic critical branch"
doc.xpath("//title")[0].text = title + " — B-Theory"
etree.SubElement(doc.find("head"), "meta", name="description", content="A focused research note on terminal transfer, delayed intervention margins, and bounded-run switching near a parabolic critical branch.")
etree.SubElement(doc.find("head"), "link", rel="canonical", href="https://www.b-theory.com" + BASE)
style = etree.SubElement(doc.find("head"), "style")
style.text = "body{max-width:960px;margin:auto;padding:24px;font:18px/1.65 Georgia,serif;color:#172d29;background:#fafbf8}h1,h2,h3,.reader-header,nav{font-family:Arial,sans-serif}h1{font-size:clamp(26px,5vw,38px)}a{color:#12634a;overflow-wrap:anywhere}math[display=block],.math-display{display:block;max-width:100%;overflow-x:auto;padding:.5rem 0}.reader-header{padding:1rem;border:1px solid #b9cec1}.reader-note{background:#eaf2ed;padding:1rem;margin:1rem 0}.contents-list{columns:2;column-gap:30px}.contents-list li{break-inside:avoid;margin:.4rem 0}@media(max-width:650px){body{padding:16px;font-size:17px}.contents-list{columns:1}}"
body = doc.find("body")
header = html.fromstring(
    f'<header class="reader-header"><nav aria-label="Reading formats"><a href="/">B-Theory home</a> · <a href="/papers/#{SLUG}">Manuscript index</a> · <a href="/{SLUG}/">Project context</a> · <a href="/manuscripts/{PDF_NAME}">PDF</a> · <a href="{BASE}main.tex">LaTeX</a> · <a href="{BASE}source.zip">Source package</a> · <a href="{BASE}verification.zip">Review and verification records</a></nav></header>'
)
body.insert(0, header)
note = html.fromstring(
    '<aside class="reader-note">Focused research note · 7 November 2026 · Site reading copy 1. The source has no named author line. Independent AI mathematical, hostile, and scoped editorial reviews identified no remaining substantive blocker after minor revisions. Human specialist review and historical priority assessment remain open. This reader reproduces the complete eight-page source with 340 mathematical expressions.</aside>'
)
body.insert(1, note)
sections = doc.xpath("//h3")
assert len(sections) == 10
toc = etree.Element("nav", attrib={"aria-label": "Manuscript sections"})
etree.SubElement(toc, "h2").text = "Contents"
ordered = etree.SubElement(toc, "ol", attrib={"class": "contents-list"})
for index, section in enumerate(sections):
    section_id = section.get("id") or f"section-{index}"
    section.set("id", section_id)
    section.set("tabindex", "-1")
    etree.SubElement(etree.SubElement(ordered, "li"), "a", href="#" + section_id).text = " ".join(section.text_content().split())
body.insert(2, toc)
put(f"src/data/manuscripts-html/{SLUG}.html", etree.tostring(doc, encoding="unicode", method="html"))
copy(ROOT / "mathml/main.css", f"public/manuscripts-html/{SLUG}/main.css")

source_readme = (
    "Terminal response and worst-case bounded-run switching near a parabolic critical branch\n"
    "Site reading copy 1, 7 November 2026. Exact reviewed production source.\n"
    f"main.tex SHA-256: {sha(TEX)}\nPDF SHA-256: {sha(PDF)}\n"
    "The manuscript source contains no named author line. Human peer review is open.\n"
)
put(f"public/manuscripts-html/{SLUG}/README_SOURCE.txt", source_readme)
source_zip = STAGE / f"public/manuscripts-html/{SLUG}/source.zip"
with zipfile.ZipFile(source_zip, "w", compression=zipfile.ZIP_DEFLATED) as archive:
    archive.write(TEX, "main.tex")
    archive.writestr("README.txt", source_readme)

verification_files = [
    "README.txt", "REVIEW_RESPONSE.txt", "final_validation.json",
    "validation/verify_final.py", "validation/coefficients.json",
    "validation/round_03_standalone.json",
    "reviews/mathematical_round_01.txt", "reviews/mathematical_closure_round_03.txt",
    "reviews/hostile_round_01.txt", "reviews/hostile_closure_round_03.txt",
    "reviews/priority_significance.txt", "reviews/editorial_closure_round_03.txt",
    "reviews/literature_search_and_access.txt",
    "production_2026-11-07/PRODUCTION_RECEIPT.json",
    "production_2026-11-07/README_PRODUCTION.txt",
]
verification_zip = STAGE / f"public/manuscripts-html/{SLUG}/verification.zip"
with zipfile.ZipFile(verification_zip, "w", compression=zipfile.ZIP_DEFLATED) as archive:
    for item in verification_files:
        archive.write(PACKAGE / item, item)
put(f"public/manuscripts-html/{SLUG}/provenance.json", json.dumps({
    "site_reading_copy": 1, "manuscript_date": "2026-11-07",
    "source_sha256": sha(TEX), "pdf_sha256": sha(PDF),
    "math_expressions": len(doc.xpath("//math")), "sections": len(sections),
    "mathml_repairs": repairs, "source_zip_sha256": sha(source_zip),
    "verification_zip_sha256": sha(verification_zip),
    "review_scope": "Internal AI mathematical, hostile, and editorial review; no human peer review or certified priority"
}, indent=2) + "\n")
print(json.dumps({"files": len(list(STAGE.rglob("*"))), "math": len(doc.xpath("//math")), "sections": len(sections), "repairs": repairs}, indent=2))
