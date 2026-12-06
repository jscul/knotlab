# Independent replay of the first drawn conditional use

| Scope | Verdict | Why |
| --- | --- | --- |
| Actual use from the two enrolled higher readings | **Successful** | The third registered suffix passes at birth 80 |
| Raw offer and payment chronology | Verified | All 173 offers, 39 accepted births and pre-offer menus replayed |
| Uninterrupted and fully exact earlier ancestry | Unresolved | The winning source inherits one authorized earlier alternate pair |
| G18 Comparing growth laws | Capability gained | Newly drawn reuse reaches a reading with two grown distinctions |

The ordered sample reached three of sixteen registered suffixes. In the first, the designated lower omission lacked `(1,22)` at birth 69, with no other paying pair for that knot. In the second, the omission of the original-reading birth lacked `(25,29)` at birth 75. Its alternate `(25,44)` cannot replace the required actual pair after enrollment. The two permanently empty states are recorded separately from exposure because neither received a subsequent raw offer. The replay found 131 offers on 29 stages with a nonempty eligible menu. The sum of the exact opportunity weights on the observed raw path was approximately 0.120298. [Released-prefix replay](released-through-02.json.gz) · [Exact early missing-pair checks](early_failures402.json)

The winning fresh suffix starts at the sealed birth-68 source. Birth 69 introduced 48 with `(24,33,48)`, which supplied `(33,48)` for the actual knot `(33,40,48)` at birth 80, raw offer 49 of that suffix. All three participants of the closing knot had grown. The reading `(39,48,9,19)` retains two original distinctions and changes from 16 to 14 words, excluding `0011` and `1100`. The exact menu immediately before the win had 41 qualifying spellings and total raw mass `41/12720`. The match used the nominated payer through every retained post-enrollment comparison. [Released-prefix replay](released-through-02.json.gz)

For each sign all three complete original inputs keep their sibling. Deleting the birth-68 knot and its matched neutral comparison restore the lost word on the same three originals. All three admit an intact mate with 48 fixed and 39 reversed. The designated lower-knot deletion restores 12 originals per sign and the introducing-birth deletion restores four, each only through its aligned older word. The replay checked 68 complete real states and 74 paid lifts. On original `0x27bff00`, the returned state `0x1eee4ac27bff00` reads `0011` and the intact state `0x16a4d2427bff00` reads `1011`. The two states agree on all 27 original values. [Released-prefix replay](released-through-02.json.gz)

The source reconstruction fixes both real rosters and all eight paid rosters at their marks. The winning source's early omission-of-M comparison used `(3,28)` at birth 12, where the actual pair was `(22,28)`. This was the registered pre-enrollment alternative. The other source passed the exact earlier-payer sensitivity. The fresh suffixes start their new generators at these exact sources. [Source replay](origins402.json.gz) · [Archived receiving calibrations](calibration402.json.gz)

**Next step:** Research directions — No next action selected.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- |
| 1 | Conditional opportunity under a fixed growth rule | 2/3 — explanatory | 3/3 — finite | Use the same exact opportunity accounting on an independently enrolled source → stop at its registered limit | Alternative · deferred |

**STOP.** The ordered batch stopped at the independently verified actual use. The thirteen remaining suffixes stayed unopened. The path-specific sum of opportunity weights is the sum of conditional success probabilities at the observed prefixes. It supplies an interpretable exposure measure for a changing finite menu.

**Corrections:** None to issued measurements.

**Goals:** G18 gains a genuinely drawn conditional next use on one independently enrolled source.

**Assumptions:** The result uses the fixed source rosters and the registered 0.9 old-third weighting. The sample ends at the first verified mark.

**Scaffolds:** The two enrolled roots, chronological comparisons and suffix seed schedule were fixed before the new offers. The winning root includes the documented earlier comparison alternate.

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python -B \
  research/GROWN-RECURSION-20261205-001L/independent/origin402.py
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python -B \
  research/GROWN-RECURSION-20261205-001L/independent/fixtures402.py
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python -B \
  research/GROWN-RECURSION-20261205-001L/independent/replay402.py \
  --design 7621bf97500e2ad82c60dfb820e5e24ddde73dde \
  --seal be77c53e887ec501e3e1d933c138d3fc07120c51 --through-rank 2
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python -B \
  research/GROWN-RECURSION-20261205-001L/independent/failures402.py \
  --seal be77c53e887ec501e3e1d933c138d3fc07120c51
```
