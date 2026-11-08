"""Create a bounded read-only inheritance/source ledger; no network or secrets."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.parents[1]


def digest(path):
    data = path.read_bytes()
    return {"path": str(path), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def main():
    paper = OLD / "task-2" / "paper"
    source = OLD / "task-4" / "source"
    inputs = [source / "b-theory-self-awareness-review.html",
              source / "bundle" / "source-inventory.json",
              source / "bundle" / "mathematical-checks.json",
              source / "bundle" / "mathematical_checks.py",
              OLD / "task-2" / "sources" / "manifest.json",
              OLD / "task-2" / "sources" / "r4.html",
              OLD / "task-2" / "sources" / "acquirable.html",
              OLD / "task-2" / "results" / "draft-extracted.txt",
              OLD / "task-2" / "reviews" / "causal" / "final_review.md"]
    inputs += sorted(paper.glob("*.tex")) + [paper / "references.bib"]
    records = [digest(p) for p in inputs]
    supplied = json.loads((OLD / "task-2" / "sources" / "manifest.json").read_text(encoding="utf-8"))
    cached_checks = []
    for row in supplied:
        p = OLD / "task-2" / "sources" / (row["name"] + ".html")
        actual = digest(p)
        assert actual["sha256"] == row["sha256"], row["name"]
        cached_checks.append({"name": row["name"], "url": row["url"],
                              "supplied_hash_matches": True, **actual})
    inventory = json.loads((source / "bundle" / "source-inventory.json").read_text(encoding="utf-8"))
    entries = inventory if isinstance(inventory, list) else inventory.get("sources", [])
    online = [
        {"id": "B1", "url": "https://www.b-theory.com/manuscripts-html/reflective-self-models/",
         "status": "Live web reader failed; actual inherited manuscript HTML read and manifest hash verified",
         "depth": "Section 3 model/timing; Section 4 equivalence; Section 7 proposed interventions and limitations"},
        {"id": "B1-pdf", "url": "https://www.b-theory.com/manuscripts/r4-self-model-calibration-r1-2026-10-14.pdf",
         "status": "Live web reader failed; do not infer fresh PDF inspection"},
        {"id": "B2", "url": "https://www.b-theory.com/manuscripts-html/acquirable-predictive-models/",
         "status": "Actual live primary HTML accessed; cached inherited HTML also read",
         "depth": "Section 1 scope, Sections 3-4 targets, Section 7 alternating protocol/reset warning"},
        {"id": "P1-metadata", "url": "https://www.cs.columbia.edu/~mihalis/cv.pdf",
         "status": "Coauthor publication record accessed; original 1994 full theorem not retrieved",
         "original_doi": "10.1109/12.272431"},
        {"id": "P1a", "url": "https://www-verimag.imag.fr/EVENTS/2006/ATVA/ATVAtutorials/Yannakakis_ATVA2006_Tutorial.pdf",
         "status": "Actual primary tutorial PDF accessed", "depth": "Slides 8-17, 23-27"},
        {"id": "P1b", "url": "https://arxiv.org/pdf/1504.02444",
         "status": "Actual primary PDF accessed", "depth": "Introduction, homing definition and scope"},
        {"id": "P2", "url": "https://www.microsoft.com/en-us/research/wp-content/uploads/1996/03/Decision-Theoretic-Troubleshooting-A-Framework-for-Repair-and-Experiment.pdf",
         "status": "Actual primary PDF accessed", "depth": "Title/provenance, Sections 2.1 and 3 persistence/mapping variables",
         "original_publication_year": 1996, "archive": "https://arxiv.org/abs/1302.3563"},
        {"id": "P3", "url": "https://xiangyin.sjtu.edu.cn/Paper/17AutomaticaIni.pdf",
         "status": "Actual primary PDF accessed", "depth": "Introduction, Section 4.1 Definition 3 origin/end-state estimator",
         "doi": "10.1016/j.automatica.2017.02.032"},
        {"id": "P4", "url": "https://ftp.cs.ucla.edu/pub/stat_ser/R271-U.pdf",
         "status": "Actual primary PDF accessed", "depth": "Introduction and Section 2 structural counterfactual semantics"},
        {"id": "additional", "url": "https://arxiv.org/abs/1907.11034",
         "pdf": "https://arxiv.org/pdf/1907.11034", "status": "Primary abstract and opening text inspected",
         "depth": "Discovery pointer; not used as detailed theorem verification"},
        {"id": "mind-attempt", "url": "https://www.b-theory.com/manuscripts/mind-five-finite-constructions-r1-2026-10-05.pdf",
         "status": "Live retrieval failed; no detailed new MIND theorem claim made"},
    ]
    for row in online:
        row["access_or_attempt_date"] = "2026-11-04"
        row["timezone"] = "Asia/Bangkok"
    report = {"iteration": 1, "date": "2026-11-04", "timezone": "Asia/Bangkok",
              "scope": "State-changing causal diagnosis; excludes new noisy-risk gate and sensor-reliability tracks",
              "original_report_inventory_entries": len(entries),
              "inherited_files_read_or_verified": records,
              "manuscript_hash_validation": cached_checks,
              "online_primary_sources": online,
              "limits": ["Access date is new session access/attempt, not publication date or inherited fetch date.",
                         "Source ledger records reading depth; it does not imply exhaustive literature review.",
                         "Inherited hashes record the preserved originals; no prior files were modified.",
                         "No private credentials, databases, paid endpoints, or other research-track files accessed."]}
    out = ROOT / "sources" / "source-log.json"
    if out.exists():
        previous = json.loads(out.read_text(encoding="utf-8"))
        assert previous["inherited_files_read_or_verified"] == records, "An inherited input changed since ledger creation"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"path": str(out), "inherited_files": len(records),
                      "cached_manuscript_hashes": "PASS", "inherited_inventory_entries": len(entries)}, indent=2))


if __name__ == "__main__":
    main()
