# Deviation (recorded 2026-12-09 06:00 UTC, before the rerun)

The frozen `closure.py` crashed with a solver out-of-memory error (Glucose, under the 8 GiB cap) at set 58 of 219. It writes only at the end, so every row was lost; 58 sets had printed their sizes to `run.log`. The rerun uses `run_one.py`: the same steps, with `closure.py`'s functions imported unchanged, one set per process (8 GiB cap, 10 minutes each), each row written at once. A set whose process fails is reported as not run.
