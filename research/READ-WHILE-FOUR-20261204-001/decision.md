# A free birth reused a distinction at bond distance four while its value was still open

**None of the 100 fresh histories produced a free use of a reading of the original layer.** All 100 reached 600 legal births. Across the histories, 19,224 distinct grown names appeared again after their introduction. Each of the 22,190 grown names still had two allowed values for at least one fixed assignment to the same 27 original distinctions. This rules out a reading on any subset of those inputs, at every earlier use of that name. Dependence on a lower knot wholly at four remains open for the law. [Frozen design](preregistration.md) · [Independent census](independent/verdict.json)

| Scope | Verdict | Why |
| --- | --- | --- |
| A free use needing a lower knot wholly at four | No witness in this sample | Zero eligible uses in 60,000 legal births |
| A free use while a lower knot is wholly at four | Observed | Seven original knots at four immediately before one actual reuse |
| Readings made by free growth | Established in an earlier history | The earlier binding passed its deletion and fresh-pair comparisons |
| G1 Space from a law and G18 Comparing growth laws | Obstruction learned | In this sample a new value always retained some freedom at fixed original input |

## What was tested

Use the first independently grown and thinned layer from seed stream one, with 32 individually necessary starting knots on 27 distinctions. Fix 100 fresh seeds, the registered uniform choice of a held pair, an existing-third offer weighting of 0.9 and a check at every birth. The proposer received no reading, grouping or distance measurement. The earlier controlled history served as a calibration and belongs outside the 100. The first new run started after the design was committed. [Starting layer and registration](preregistration.md) · [Growth ledger](../../artifacts/READ-WHILE-FOUR-20261204-001/READ-WHILE-FOUR-20261204-001-E001_free_overlap/growth/eligibility.json)

Of 60,000 births, 51,685 reused at least one previously grown distinction. Those births included 102,971 occurrences of such names. All 100 histories reused their own first fresh distinction. A separate replay validated the legal offers and every accepted prefix. It checked 4,460 saved pairs of full states against all 632 knots in their respective terminal histories. Each pair agrees on the 27 original values. Together the pairs differ on every one of the 22,190 fresh names. Restrict either terminal state to any earlier prefix and it remains an allowed state there. For any holder the same pair therefore supplies opposite values at a common original input at every prefix where the holder exists. Regeneration from the 100 frozen seeds reproduced all 60,000 ordered births exactly. [Reuse counts](../../artifacts/READ-WHILE-FOUR-20261204-001/READ-WHILE-FOUR-20261204-001-E001_free_overlap/growth/reuse_counts.json) · [Accepted-prefix checks](independent/histories.json) · [Seed replay](replay_seeds.json)

The preregistered intervention would fix the holder's reading, remove each of the 32 original knots separately, and repeat those deletions on a matched fresh pair. In this sample zero holders qualified, leaving zero candidate deletion panels, zero private comparisons and zero unresolved candidates. A count of releases out of 32 has no denominator here. The archived positive calibration did run both panels. For the six-input reading it reproduced four actual releases out of 32 and zero private releases out of 32, with all eight oriented release assignments matched. A second registered input-removal order gave six actual releases and zero private releases, with twelve assignments matched. [Fresh sample controls](../../artifacts/READ-WHILE-FOUR-20261204-001/READ-WHILE-FOUR-20261204-001-E001_free_overlap/controls/summary.json) · [Both calibration panels](../../artifacts/READ-WHILE-FOUR-20261204-001/READ-WHILE-FOUR-20261204-001-E001_free_overlap/controls/calibration-c837c3684210.json) · [Independent calibration](independent/calibration.json)

## The nearest miss

In the registered first-appearance measurement, 93 of the 100 first fresh holders had at least one original knot wholly at bond distance four as soon as they appeared. The count per history ranged from zero to ten. All 3,200 original-knot comparisons at these prefixes were decided. The independent check reproduced one history with an exact positive and one with an exact zero. [First-appearance census](first_holder.json) · [Positive replay](independent/first-h0000.json) · [Zero replay](independent/first-h0006.json)

After the primary census, we asked whether this separation could survive to an *actual* free reuse of the same distinction. We selected the first reuse of the first fresh name by its timing alone, requiring birth 40 or earlier and at most 12 births after introduction. Seventy-four histories met those conditions. The first supplied the example, so this check stopped with the other 73 unscored. In the first history, birth 4 on (7,16,27) introduced 27 and birth 15 on (1,9,27) reused it. Immediately before birth 15, seven original knots were wholly at four. One of them, **(5,13,24)**, had all three members at four from 27 after every birth from 4 through 14. Complete enumeration of allowed states and a separate projection computation agreed at every one of those eleven prefixes. The prefix immediately before birth 15 had 27,504 allowed states. [Actual reuse and timing-only cohort](early_reuse.json) · [All eleven prefixes](near_miss_interval.json)

At that same pre-use stage, the allowed states `0x1dff` and `0x8001dff` differ only on 27. The other two values in its birth knot (7,16,27) are opposite, so either value of 27 satisfies that knot. No other preceding knot uses 27. This directly identifies the missing condition in the example. [Independent actual-use check](independent/early_reuse.json)

The later freedom need not be this simple. At birth 600 the first holder could change entirely alone in 76 histories. In 13, exactly one other grown name had to change with it at fixed original input. In the remaining 11 at least two others had to change. All still admitted two holder values. In the near-miss history itself, birth 141 first ruled out a change of the holder alone and birth 157 first ruled out a change with at most one companion. At each of these two prefixes every original knot had a member outside exact bond distance four. These are two measurements at stated times. The comparison does not assume monotone bond distance. [Two-copy change counts](independent/first_holder_flips.json) · [Timing and geometry on the same history](near_miss_interval.json)

## Reproduction

From the repository root, use the research Python environment with single-threaded math libraries. The first command independently replays all 100 seeds against the stored ordered births. The next two replay the scientific verdict against the archived histories. The remaining commands reproduce the registered baseline and the exploratory measurements. Timing fields in regenerated diagnostic files can vary.

```sh
study=research/READ-WHILE-FOUR-20261204-001
family=artifacts/READ-WHILE-FOUR-20261204-001/READ-WHILE-FOUR-20261204-001-E001_free_overlap
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
.venv/bin/python -B "$study/replay_seeds.py"
.venv/bin/python -B "$study/independent/audit.py" --histories "$family/growth/histories"
.venv/bin/python -B "$study/independent/verdict.py" --final
.venv/bin/python -B "$study/first_holder.py" --workers 4
.venv/bin/python -B "$study/early_reuse.py" audit
.venv/bin/python -B "$study/first_holder_flips.py"
.venv/bin/python -B "$study/independent/flips.py"
.venv/bin/python -B "$study/near_miss_interval.py"
```

The original run took 37.17 seconds on 12 workers. The external advisor and its permitted fallback both returned their account usage limit before the freeze. A separate researcher reviewed the design and replayed the outcome. The projection calculations compare exact bond distance, the size of the smallest minimally constrained projection containing both names less one. [Pre-use spacing receipt](../../artifacts/READ-WHILE-FOUR-20261204-001/READ-WHILE-FOUR-20261204-001-E001_free_overlap/spacing/summary.json) · [Matched control replay](independent/verdict.json)

**Next step:** Research directions — No next action selected.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Explain how the earlier controlled holder lost its last freedom | 2/3 — Substantial | 2/3 — Testable | Compare the last opposing states before its determining birth with the new law → isolate which alternatives it excludes | Alternative · deferred |
| 2 | Repeat the same free-offer weighting | 1/3 — Incremental | 3/3 — Ready | Draw another fixed sample → reach its declared limit | Alternative · deferred |

**STOP** at the requested 100 histories. The first direction could distinguish the recorded partially constrained holders from a genuinely determined one. The count of positions that differ between two allowed words is the literature's Hamming distance. Minimizing it over words that share the original inputs and disagree on the holder gives the change counts above. That count alone has no established implication for a lower knot's bond distance. A further batch under the same weighting would give more opportunities but would leave this mechanism unexplained. [Definition of the changed-position count](https://xlinux.nist.gov/dads/HTML/HammingDistance.html)

**Corrections:** None.

**Goals:** G1 and G18 gain a finite obstruction at the registered weighting.

**Assumptions:** A365 records the fixed layer, seeds, law and observation points.

**Scaffolds:** The first-holder baseline and exploratory short-delay cutoff select the diagnostic examples. Neither selected the growth offers.
