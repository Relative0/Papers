# Switching checks

Run with Python 3 and SymPy.

```sh
sha256sum -c SHA256SUMS
python -B recovered/round7/replay.py
python -B recovered/round8/replay.py
python -B evidence/sharp/replay.py
python -B check_bridge.py
python -B direct_control.py
```

The last command checks finite starts. Designated-phase attainment requires the infinite digit criterion.
