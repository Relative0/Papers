"""Check the built manuscript routes and the fixed reading-copy payload."""

from pathlib import Path
import hashlib
import zipfile

from lxml import html

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "site-checkout"
DIST = SITE / "dist"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


pages = {
    "index": DIST / "papers/index.html",
    "project": DIST / "parabolic-switching/index.html",
    "reader": DIST / "manuscripts-html/parabolic-switching/index.html",
    "text": DIST / "reading-text/parabolic-switching/index.html",
    "evolutionary": DIST / "evolutionary-logic-2/index.html",
}
docs = {name: html.parse(str(path)) for name, path in pages.items()}
title = "Terminal response and worst-case bounded-run switching near a parabolic critical branch"
assert title in docs["index"].getroot().text_content()
assert title in docs["reader"].getroot().text_content()
assert "historical priority assessment remain open" in docs["project"].getroot().text_content()
assert "full bridge to observation and learning remains proposed work" in docs["evolutionary"].getroot().text_content()
reader = docs["reader"]
assert len(reader.xpath("//math")) == 340
assert [len(t.xpath("./mtr")) for t in reader.xpath("//mtable")] == [2, 2, 5]
assert len(reader.xpath("//nav[@aria-label='Manuscript sections']//a")) == 10
assert "main.html#" not in pages["reader"].read_text(encoding="utf-8")
assert "??" not in pages["reader"].read_text(encoding="utf-8")
assert "PDF page 8" in docs["text"].getroot().text_content()

pdf = DIST / "manuscripts/parabolic-switching-r1-2026-11-07.pdf"
tex = DIST / "manuscripts-html/parabolic-switching/main.tex"
assert sha(pdf) == "6e5c0a23d5861e4d752e7b5f976b4139592e4f1d2cbc6be856b404f1c8b510cd"
assert sha(tex) == "504294811725f5c51923738a912122b6db2e03fc19f5dbfc268fdfd4cc5b97ce"
for name, expected in {
    "source.zip": {"main.tex", "README.txt"},
    "verification.zip": {"validation/verify_final.py", "reviews/hostile_closure_round_03.txt", "production_2026-11-07/PRODUCTION_RECEIPT.json"},
}.items():
    with zipfile.ZipFile(DIST / "manuscripts-html/parabolic-switching" / name) as archive:
        assert expected <= set(archive.namelist())

for page in docs.values():
    for anchor in page.xpath("//a[@href]"):
        href = anchor.get("href")
        if href.startswith("/manuscripts-html/parabolic-switching/") or href.startswith("/manuscripts/parabolic-switching-") or href.startswith("/reading-text/parabolic-switching/") or href.startswith("/parabolic-switching/"):
            candidate = DIST / href.lstrip("/").split("#", 1)[0]
            if href.endswith("/") or candidate.suffix == "":
                candidate /= "index.html"
            assert candidate.is_file(), (page.geturl(), href)

print("PASS: index, project, Evolutionary Logic link, full reader, 340 MathML expressions, PDF, source, text, and verification downloads")
