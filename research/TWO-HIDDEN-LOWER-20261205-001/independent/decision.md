# Independent replay of the first three-omission reading

| Scope | Verdict | Why |
| --- | --- | --- |
| Stopped one-birth test | **Status:** Successful | Rank 148 passes all three separate omissions and the paid control |
| Fixed-parent offer order | Resolved through the registered stop | 148 offers checked, with 14 lawful and one fully matched case |
| Other histories and weightings | Not assessed | One saved parent and one fixed offer order |
| G18 Comparing growth laws | Capability gained | One new four-distinction knot depends on an earlier joining birth and an individual starting knot |

Rank 148 adds `(15,19,27)` on the pair `(15,19)` already held by starting knot `(6,15,19)` and birth 3 `(8,15,19)`. It removes `00111` and `11000` from the observable order `(0,5,10,15,19)`, taking the relation from 24 to 22 allowed words. Keeping every other written knot, the two words return upon separate omissions of birth 27, birth 25 `(5,27,30)`, and zero-based starting knot 29 `(6,15,19)`. Omitting birth 26 `(0,10,30)` leaves the two words absent. The same visible values survive each comparison, with the other values free. Seven lost complementary pairs appeared across the 14 lawful offers. All seven return if birth 25 is omitted, two return if birth 26 is omitted, and only this pair returns when a single starting knot is omitted. [Primary receipt](sealed_replay.json)

The unique inclusion-minimal reading for the same three omissions is `(5,10,15,19)`. The literal table narrows from 16 words to 14, losing `0111` and `1000`. Each separate credited omission restores all 16. `knotlab check` confirms K1–K3 on the 14-word reading. The five-name reading fails K2 because forgetting distinction 0 retains this four-name restriction. Its earlier restriction is precisely the written `(0,10,19)` knot. [Exact shorter readings and canonical checks](sealed_replay.json)

On `00111`, order the hidden values `(27,30)`. Both signs of 27 are available at its introduction at birth 4. At birth 19, the new distinction 30 is already fixed at 0 on this word, so the hidden choices are `00` and `10`. On the starting omission all four choices occur from birth 19 through 24. In the actual history, birth 25 makes `00` unavailable because 5 and 30 are both 0. The remaining choice is `10`, and birth 27 requires 27=0 because 15 and 19 are both 1. The visible word therefore disappears at 27. The earlier omission leaves `00` at 27. The starting omission leaves `01`. Complementing gives the other observed word. In the starting omission, complete states already differ at upper stage 0, and a complete state with the eventual compatible sign of 27 differs at birth 4. The selected starting knot is 57th of the 65 knots in the successful unthinned donor order and 14th in the third unit's successful attempt. It survives as zero-based index 29 after thinning. [Clock replay](clock_replay.json)

The first registered paid comparison uses `(15,6)`. Its four sponsors and both final offers pass on the intact old history. The proof checks the same complete old states on both signs and the entire 31-name projection. It retains all 16,410 old states when the private final knot is used, and retains precisely the 15,110 states of the genuine final knot when that knot is used. In the lower omission, birth 3 can use `(8,15)` in place of its archived `(15,19)`. The first private sponsor `(6,15,31)` in that omitted context passes the word gate and loses its only paying pair. [Registered control and chronological diagnostics](prefix_replay.json)

The separately frozen post-stop replay skips that unfunded `(15,6)` source. The next source `(15,7)` pays all four sponsors and both final offers in each of the intact, earlier-omission and starting-omission histories. Independent MiniSat22 checks and direct model-bank validation confirm all 18 gates. The substitute leaves both target words available, so neither omission releases another target word. Each signed original restoration was checked on the exact complete old assignment, with all private values existential. [Post-stop control receipt](supplement_replay.json)

MiniSat22 supplied the independent whole-stage gate decisions and Glucose4 supplied exact visible and hidden projections. Direct literal checks verified 134 negative gate proofs, 14 positive gate banks, 578 visible witnesses, 490 signed single-deletion cells, 34 positive deletion witnesses, and 224 signed chronology rows with 426 timing witnesses. The underlying 166-offer syntax roster and its 197 paying aliases were reconstructed. The certified selection and the independent replay stop at 148. [Sealed audit and hashes](sealed_replay.json)

Run from the repository root.

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python -B research/TWO-HIDDEN-LOWER-20261205-001/independent/reconcile.py \
  --freeze 2929902de88e73fe46a6d137123c925f258aa440 \
  --implementation ac68f5a7f38677c56bba2cfd45652eadca37bf00 \
  --seal 999c58d8497ff585a3e684cc6b5a6d3df476c244 \
  --rank 148 --sha256 3a9a9e643b6150e30f9b758bff29297fc577cb02854491dcbb7d7d13d6be7ee0
.venv/bin/python -B research/TWO-HIDDEN-LOWER-20261205-001/independent/clock_replay.py
.venv/bin/python -B research/TWO-HIDDEN-LOWER-20261205-001/independent/supplement.py
```

**Next step:** Research directions — No next action selected for this independent replay.

**STOP.** The first controlled case and the stronger payment check are settled for this history. A useful intuition is that eliminating the hidden value of 27 creates a visible exclusion when the two written demands on it have empty intersection, after the earlier roster fixes 30 on the observed word. The measured hidden tables for both signs check that explanation here. A new history or a change to the growth law would need its own test.

**Corrections:** A pre-scoring amendment replaced the original three-sponsor control after its genuine fork was shown to lose two required mixed words. The sealed physical offer order and stop criterion stayed fixed.

**Goals:** G18 receives one independently checked finite example of a four-distinction knot with separate dependence on a starting knot and earlier birth.

**Assumptions:** The evidence covers one saved parent under the registered unconditioned gate and distinct-offer order.

**Scaffolds:** The fixed parent, observed distinctions and lexicographic offer order define the physical test. The paid fresh distinctions belong to the comparison.
