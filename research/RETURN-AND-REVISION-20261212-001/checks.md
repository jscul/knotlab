# Replaying one size further

The [revision replay](repairs/check.md) and [clock replay](clocks/check.md) both reproduced their saved JSON exactly in the project environment. The full checks ran in 7.92 and 2.68 seconds under separate 512 MiB caps. The [eight-place law](../EIGHT-MAKERS-20261211-001/seed/primitive.py) also reproduced its saved K1–K3 result under 256 MiB. The larger cases took 12.22 seconds combined, peaking at 327,732 KiB under a 1 GiB cap. The replays check finite cases. The general claims use the proofs.

- The seven-middle-knot chain had all nine predicted possibilities for the switch. Minimizing separately within each earlier parity class, then taking the more costly of the two draws and the best original class, gave six changes. This is the predicted bound. The matching upper bound for a single preparation comes from the proof.
- At release sizes 48 and 72, the complete count was 10,800 distinct first common births at age 106. Ten had two deletion parents. For sizes (144,144), (96,192) and (192,96) the straight counts were 82, 72 and 68, all at age 274. The last three checks enumerated straight examples only.

Run [the extra cases](one_more.py) from the repository root.

```bash
timeout 110s prlimit --as=1073741824 -- env OPENBLAS_NUM_THREADS=1 .venv/bin/python -B research/RETURN-AND-REVISION-20261212-001/one_more.py
```
