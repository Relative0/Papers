"""Read-only validation of deliverables; writes a new evidence manifest only."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parents[2] / "outputs" / "iteration_01"
assert root.is_dir()
read_json = lambda name: json.loads((root / name).read_text(encoding="utf-8"))
digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
final = read_json("checks_final.json")
assert final["status"] == "PASS"
assert final["checks_script_sha256"] == digest(root / "checks.py")
assert len(final["periodic_comparator_queries"]) == 5
assert sum(len(row["queries"]) for row in final["selective_path"][:5]) == 3
assert final["selective_path"][5]["queries"] == [{"threshold": "1/10", "answer": 0}]
assert final["selective_path"][5]["next_labels"] == [0, 1]
registry = read_json("sources/source_registry.json")
inherited = []
for item in registry["local_inherited_reads"]:
    path = Path(item["path"])
    assert path.is_file() and digest(path) == item["sha256"]
    inherited.append({"path": str(path), "sha256_matches_record": True})
report = (root / "report.txt").read_text(encoding="utf-8")
assert len(report.split()) > 3000
for source in registry["sources"]:
    if source["id"] in {"B1", "L1", "L2", "L3", "L4", "L5", "L6"}:
        assert source["url"] in report
for filename in ("report.txt", "checks.py", "checks.json", "checks_final.json", "ai_review.txt", "README.txt", "sources/source_registry.json"):
    assert (root / filename).is_file()
paths = sorted(p for p in root.rglob("*") if p.is_file() and p.name != "evidence_manifest.json")
manifest = {
    "status": "PASS",
    "date": "2026-11-04",
    "timezone": "Asia/Bangkok",
    "iteration": 1,
    "report_word_count": len(report.split()),
    "checks_final_script_hash_matches": True,
    "source_registry_json_valid": True,
    "inherited_hashes": inherited,
    "files": [{"path": str(p.relative_to(root)), "bytes": p.stat().st_size, "sha256": digest(p)} for p in paths],
    "git_status": "Not run: this research task explicitly prohibited Git actions.",
    "limitations": "File consistency and finite checks corroborate, but do not replace, the mathematical proofs or external peer review."
}
destination = root / "evidence_manifest.json"
with destination.open("x", encoding="utf-8") as stream:
    json.dump(manifest, stream, indent=2)
    stream.write("\n")
print(json.dumps({"status": "PASS", "report_word_count": manifest["report_word_count"],
                  "deliverable_files_hashed": len(paths), "inherited_hashes_match": len(inherited),
                  "script_hash_matches_final_run": True}, indent=2))
