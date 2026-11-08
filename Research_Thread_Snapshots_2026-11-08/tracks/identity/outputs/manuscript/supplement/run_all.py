"""Portable runner for every finite check distributed with the manuscript.

Usage: python run_all.py

Each inherited script is copied to an isolated temporary directory because
several historical scripts use the same output filename. The runner checks
stable counts rather than elapsed times or machine-specific integrity paths.
It writes portable_verification.json beside this file.
"""

from __future__ import annotations

import json
import platform
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parent

CHECKS = (
    (
        "continuity",
        "continuity_check.py",
        "results.json",
        {
            "status": "PASS",
            "universal_coupling.event_cases": 57600,
            "behavior.all_Moore_machines_n3_actions2_binary_output": 5832,
        },
    ),
    (
        "quotient",
        "quotient_check.py",
        "results.json",
        {
            "status": "PASS",
            "exhaustive.totals.machines": 10228,
            "exhaustive.totals.memory_partition_cases": 91844,
            "exhaustive.distinct_endomorphism_monoids": 546,
        },
    ),
    (
        "independent_quotient",
        "independent_quotient_check.py",
        "reviewer_checks.json",
        {
            "status": "PASS",
            "distinct_monoids_generated_by_at_most_two_maps_n3": 206,
            "partition_comparisons_for_these_monoids": 1030,
            "all_unary_binary_output_machines_n1_to_n3": 234,
            "machine_partition_comparisons": 1114,
        },
    ),
    (
        "record",
        "record_check.py",
        "results.json",
        {
            "status": "PASS",
            "all_nonempty_promises_n_le_6": 120,
            "direct_encoder_comparisons_n_le_4": 4042,
            "interval_constructions_n_le_40": 820,
            "exact_chromatic_interval_cases_n_le_12": 78,
        },
    ),
    (
        "independent_record",
        "independent_record_check.py",
        "reviewer_checks.json",
        {
            "status": "PASS",
            "interval_cases": 78,
            "arbitrary_subset_cases": 247,
            "direct_encoder_graph_comparisons": 8967,
        },
    ),
)


def lookup(value: object, dotted: str) -> object:
    for key in dotted.split("."):
        if not isinstance(value, dict) or key not in value:
            raise AssertionError(f"missing result field {dotted!r}")
        value = value[key]
    return value


def main() -> None:
    started = time.perf_counter()
    reports = []
    with tempfile.TemporaryDirectory(prefix="memory-review-") as tmp:
        scratch = Path(tmp)
        for name, script_name, result_name, expected in CHECKS:
            case_dir = scratch / name
            case_dir.mkdir()
            shutil.copy2(ROOT / script_name, case_dir / script_name)
            run_started = time.perf_counter()
            completed = subprocess.run(
                [sys.executable, script_name],
                cwd=case_dir,
                check=False,
                capture_output=True,
                text=True,
                timeout=300,
            )
            if completed.returncode:
                raise RuntimeError(
                    f"{name} failed with exit {completed.returncode}:\n"
                    f"{completed.stderr[-4000:]}"
                )
            result = json.loads((case_dir / result_name).read_text(encoding="utf-8"))
            observed = {}
            for dotted, wanted in expected.items():
                got = lookup(result, dotted)
                if got != wanted:
                    raise AssertionError(
                        f"{name}: {dotted} was {got!r}, expected {wanted!r}"
                    )
                observed[dotted] = got
            reports.append(
                {
                    "name": name,
                    "status": "PASS",
                    "seconds": round(time.perf_counter() - run_started, 6),
                    "verified": observed,
                }
            )

    output = {
        "status": "PASS",
        "python": platform.python_version(),
        "executable": sys.executable,
        "checks": reports,
        "seconds": round(time.perf_counter() - started, 6),
    }
    (ROOT / "portable_verification.json").write_text(
        json.dumps(output, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
