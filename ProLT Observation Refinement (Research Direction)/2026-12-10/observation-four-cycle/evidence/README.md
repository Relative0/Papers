# Observation four-cycle verification

Extract witness-replay.zip into a scratch directory and run python -B check.py there. For the independent integral link check run python -B verify_links.py witness-replay.zip from this directory with SymPy installed. The bounded search can be rerun from a separate extraction of fixed-parent-search.zip with python -B reproduce.py and a C++ compiler. The fixed-parent search does not supply the global lower bound. Its proof is Theorem 5.1. The November release supplies the original general construction controls.
