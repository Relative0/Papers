"""Package local research into a self-contained user-facing iteration folder."""
from pathlib import Path
import html
import hashlib
import json
import re
import shutil
import zipfile

base = Path(__file__).resolve().parents[1]
src = base / "iteration_01"
out = base / "outputs" / "iteration_01"
out.mkdir(parents=True, exist_ok=True)
for relative in ("report.txt", "checks/exact_checks.py", "checks/results.json",
                 "reviews/independent_review.txt", "sources/sources.json"):
    target = out / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src / relative, target)

report = (out / "report.txt").read_text(encoding="utf-8")
blocks = re.split(r"\n\s*\n", report.strip())
rendered = []
for index, block in enumerate(blocks):
    if index == 0:
        lines = block.splitlines()
        rendered.append("<h1>Operational continuity<br>through system change</h1>")
        rendered.append("<p class='meta'>B-Theory · Iteration 01 of 03 · 4 November 2026</p>")
        rendered.append("<p class='sub'>Finite processes, memory, copying and mechanism replacement</p>")
        continue
    escaped = html.escape(block)
    escaped = re.sub(r"https://[^\s<>]+", lambda m: "<a href='" + m.group(0) + "'>" + m.group(0) + "</a>", escaped)
    if "\n" not in block and (re.match(r"\d+\. ", block) or block in ("RESULT", "STOPPING POINT")):
        rendered.append("<h2>" + escaped + "</h2>")
    elif any(line.startswith("    ") for line in block.splitlines()):
        rendered.append("<pre>" + escaped + "</pre>")
    else:
        rendered.append("<p>" + escaped.replace("\n", " ") + "</p>")

page = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>B-Theory: operational continuity — iteration 01</title>
<style>
:root{color-scheme:light;--ink:#183c38;--line:#d7e4df;--wash:#f0f6f2;--accent:#1b7467}
*{box-sizing:border-box}body{margin:0;background:#fffefa;color:var(--ink);font:18px/1.65 Georgia,Cambria,serif}
main{max-width:980px;margin:auto;padding:55px 40px 85px}h1,h2,.meta,.sub,nav{font-family:system-ui,"Segoe UI",sans-serif}
h1{font-size:44px;line-height:1.13;margin:0 0 20px}h2{font-size:22px;line-height:1.4;border-top:1px solid var(--line);padding-top:27px;margin-top:40px}
p{margin:17px 0}a{color:var(--accent);overflow-wrap:anywhere}.meta{font-size:14px;color:#526e64}.sub{font-size:19px}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:var(--wash);border-left:3px solid #89b5a4;padding:17px 20px;font:14px/1.6 Consolas,monospace}
nav{font-size:14px;background:var(--wash);padding:14px 20px;margin:25px 0}
@media(max-width:650px){main{padding:25px 18px}h1{font-size:32px}body{font-size:17px}pre{font-size:12px}}
@media print{main{max-width:none;padding:0}body{font-size:11pt}h1{font-size:26pt}h2{break-after:avoid}pre{font-size:9pt}nav{display:none}}
</style><main>""" + "\n".join(rendered[:3]) + """<nav>
<a href="report.txt">Plain text report</a> · <a href="checks/results.json">Exact results</a> ·
<a href="checks/exact_checks.py">Reproduce checks</a> · <a href="sources/sources.json">Source registry</a> ·
<a href="reviews/independent_review.txt">Independent AI review</a>
</nav>""" + "\n".join(rendered[3:]) + "</main></html>"
(out / "report.html").write_text(page, encoding="utf-8")
(out / "README.txt").write_text("""B-THEORY IDENTITY THROUGH CHANGE — ITERATION 01
Research date: 2026-11-04, Asia/Bangkok. Only iteration 1 is complete.

Read report.html or report.txt. The report is self-contained; source links need
internet access. Source registry records primary-reading depth and access limits.

Reproduce using Python 3.10+ (standard library, no network):
  python checks/exact_checks.py
It writes checks/results.json only. The inherited-input hashes are checked when
the original files remain at their recorded absolute paths; otherwise their
unavailability is reported. The retained results include all six unchanged hashes.

Contents:
  report.html / report.txt — definitions, proofs, counterexamples, status, next question
  checks/exact_checks.py / results.json — exact finite enumerations
  reviews/independent_review.txt — AI review of supplied theorem proposals
  sources/sources.json — actual URLs, access date, reading depth and failed accesses
  MANIFEST-SHA256.txt — artifact integrity

Results are mathematical claims under supplied finite deterministic contracts,
not a resolution of philosophical personal identity or a publication-priority
certification. No externally novel general theorem is asserted. Next iteration
should restrict the replacement family; do not duplicate active diagnosis work.
""", encoding="utf-8")

entries = []
for p in sorted(out.rglob("*")):
    if p.is_file() and p.name != "MANIFEST-SHA256.txt":
        entries.append(hashlib.sha256(p.read_bytes()).hexdigest() + "  " + p.relative_to(out).as_posix())
(out / "MANIFEST-SHA256.txt").write_text("\n".join(entries) + "\n", encoding="utf-8")
zip_path = base / "outputs" / "identity-iteration-01.zip"
with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
    for p in sorted(out.rglob("*")):
        if p.is_file():
            z.write(p, "iteration_01/" + p.relative_to(out).as_posix())
print(json.dumps({"output_folder":str(out), "archive":str(zip_path),
                  "report_words":len(report.split()), "files":len(entries)+1}, indent=2))
