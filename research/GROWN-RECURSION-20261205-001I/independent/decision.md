# Independent replay of the next wholly grown reading

| Scope | Verdict | Why |
| --- | --- | --- |
| Two accepted writes from the fixed birth-64 state | **Successful** | Six complete histories make the new four-distinction knot |
| Exact first-introduction and next-use census | Exhausted | All 188 held pairs and every eligible next spelling accounted for |
| Freely drawn ancestry from a starting layer | Unresolved | The six intermediate writes supplying birth 64 were enumerated |
| G18 Comparing growth laws | Capability gained | The next reading and the knot that makes it use grown distinctions |

Of 188 held pairs, 185 permit a fresh distinction at birth 65 on the physical roster and 174 permit it on all 20 chronological rosters. Their 48,546 unwritten old-name spellings at birth 66 reduce to 886 candidate knots, 614 exact signed panels and 16 qualifying literal-signed spellings. Ten fail the physical whole-stage gate. Seven of those lose the required `001` on `(4,26,48)`. Six distinct histories pass every check. The separate replay used Glucose4 for its full-stage and signed queries, with 3,740 full checks of supported introductory payments. [Census summary](census66_summary.json) · [Full independent receipts](census66_referee.json.gz) · [Sealed issue check](issued_referee.json)

Birth 65 uses either `(1,47)` or `(19,47)` to introduce 48. All six winning continuations then use `(47,48)`, paid by that introduction alone, to write a knot with third 44, 45 or 46. Each changes the reading on `(45,48,44,46)` from 16 to 14 allowed words, dropping `0000` and `1111`. Every single erasure is free. Each winner has mass `9/175028000` for two consecutive raw offers, conditional on the fixed birth-64 state and the registered 0.9 old-third weighting. The six sum to `27/87514000`. These are enumerated paths. [Full independent receipts](census66_referee.json.gz)

The intact sibling exists for all 37 complete original inputs per sign with the `(1,47)` introduction and all 23 with `(19,47)`. In each winner the six separate omissions of 64, 62, 60, 58, the designated starting knot and birth 20 restore 26, 21, 85, 8, 1 and 1 complete original inputs per sign respectively. Blocking the one aligned ancestral word eliminates every return on its corresponding cut. The 26 latest-omission inputs have the intact postwrite mate with both 47 and 48 reversed. The less restrictive prewrite read keeping 48 fixed and changing 47 has 20 such originals per sign for the first introduction and 6 for the second. The two older required mates and the optional 58 mate also passed. [Full signed and private certificates](census66_referee.json.gz)

When `(45,44,46)` all have value `t`, the birth-64 reading makes `47=t`. Each of the three possible last thirds therefore gives two operands with value `t` in the new knot and forces `48=1−t`. This is the same one-clause forcing step used in Boolean unit propagation. It explains why all three thirds preclude the same two words. The exact projections and omission checks establish the remaining parts of the result. [Signed reading receipts](census66_referee.json.gz)

**Next step:** Research directions — No next action selected.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Forcing by a held pair of grown distinctions | 2/3 — mechanism | 3/3 — finite | Test the same conditional forcing on a separately selected source → stop at its finite registered limit | Alternative · deferred |

**STOP** for this audit. The fixed two-write census and issued comparison are complete. A future source would test whether the same forcing step persists across different growth histories.

**Corrections:** The prior H calibration's named unoffered case fails birth-60 sign exclusivity and the physical gate. At its actual stop both signs of the designated lower omission close and both birth-20 signs remain live. No change to the sealed census.

**Goals:** G18 Comparing growth laws gains a conditional transfer whose closing knot also uses only grown distinctions.

**Assumptions:** The probability conditions on one complete source and the registered raw weighting. No accepted-only rate or rate over starting layers was estimated.

**Scaffolds:** The selected birth-64 source, fixed comparison histories and signed reading were specified before the census. The independent result carries no fresh draws.

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python -B \
  research/GROWN-RECURSION-20261205-001I/independent/pilot398.py
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python -B \
  research/GROWN-RECURSION-20261205-001I/independent/audit398.py \
  --design 0dc794bfc3e341948633c888adbc5a53f7f9bf3f
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python -B \
  research/GROWN-RECURSION-20261205-001I/independent/compare398.py \
  --seal f65c305929f2dd6817129c06769202d6f6cff8ac
```
