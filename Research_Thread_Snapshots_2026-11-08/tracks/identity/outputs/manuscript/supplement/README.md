# Reproducibility supplement

This directory collects byte-for-byte copies of the finite checks and recorded results used by the manuscript.

## Portable verification

Run all five inherited implementations from any Python 3.10+ installation:

```text
python run_all.py
```

The runner copies each historical script into its own temporary directory, verifies the stable counts reported in the manuscript, and writes `portable_verification.json`. It uses only the Python standard library and does not require the original iteration directories.

## Continuity separation

- continuity_check.py
- continuity_results.json
- independent_continuity_review.txt

## Robust-memory quotient

- quotient_check.py
- quotient_results.json
- independent_quotient_check.py
- independent_quotient_results.json
- independent_quotient_review.txt

## Trusted replacement record

- record_check.py
- record_results.json
- independent_record_check.py
- independent_record_results.json
- independent_record_review.txt

The individual scripts remain byte-for-byte copies from the three preserved research iterations. Some compute optional integrity paths relative to their original iteration directory; `run_all.py` isolates those path assumptions and validates the mathematical counts. The recorded JSON files retain the original runs. The manuscript reports all checks as corroboration, not proof.

