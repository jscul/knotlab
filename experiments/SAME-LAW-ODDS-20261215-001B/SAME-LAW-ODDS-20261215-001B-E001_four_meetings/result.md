# Exact comparison through four payments

**Result.** No distinct unnamed relations had matching S and I under one map at the same rule and stage. The 43 rules gave 215 cells, 379 openings and 1,778 comparisons. Four payments alone yielded 200 openings and 1,598 comparisons. No target required pricing. The [complete account with all laws](../../../research/SAME-LAW-ODDS-20261215-001/results.md) separates the preregistered finding from the post-run observation that a single total already separated every comparison. [Contract](contract.json) · [Design](../../../research/SAME-LAW-ODDS-20261215-001/design.md) · [Precedents](preregistration.md)

## Why the calculation is decisive within its bound

The [certificate](../../../research/SAME-LAW-ODDS-20261215-001/certificate/method.md) justifies summing equivalent unordered payers and identifying states only by complete permutation equivalence of the projected relation. The primary implementation checks a full relation transposition by comparing its two unequal input sections and the measured transposition separately on the entire indexed Boolean reading. On both objects it tries all equal-size class permutations and compares exact tables. The output data contain the histories and complete codes, including every positive and negative answer up to those symmetries. The independent route separately enumerates forbidden-weight sets and eliminates all spent letters on the original history at once, keeping one common assignment throughout all copies. It derives a per-name profile invariant under any simultaneous matching. A differing profile rules out a match. No profile collision was left in a cell. [Independent method and controls](../../../research/SAME-LAW-ODDS-20261215-001/independent/proof.md)

The [additional reconciliation](../../../research/SAME-LAW-ODDS-20261215-001/review/reconcile.py) decodes the stored tables and repeats projection from each representative of both calculations. The 891 retained transitions were checked against every possible supplier type below rank four. The destination relation and multiplicity matched, and no legal type was omitted. Reconciliation also checks exact codes for the paired readings, the independent per-name counts and each positive total, including the post-run reductions. A damaged bit, wrong history count or fabricated empty cell is rejected. Standalone comparison of the producer's own summaries would miss fabricated empty cells. All scientific output files of both enumerations reproduced byte for byte in a fresh temporary run. [Observer review](../../../research/SAME-LAW-ODDS-20261215-001/review/observer.md) · [Coverage review](../../../research/SAME-LAW-ODDS-20261215-001/review/census.md) · [Reconciliation](../../../research/SAME-LAW-ODDS-20261215-001/review/reconciliation.json)

## Resources and reproduction

The [primary preflight](../../../research/SAME-LAW-ODDS-20261215-001/review/plan.md) estimated five minutes. The run took 7.33 seconds plus 0.04 seconds for comparison, at a peak 39,988 KiB for enumeration. The [independent preflight](../../../research/SAME-LAW-ODDS-20261215-001/independent/pilots.md) projected about two minutes. The [run](../../../research/SAME-LAW-ODDS-20261215-001/independent/timings.txt) took 4.77 seconds at 59,480 KiB. The reconciliation pilot through rank three took 0.35 seconds. Allowing a factor of ten for more children, nine more weight values per child and four for class comparison gave an estimate under three minutes. It took 8.51 seconds. Each check had a 1 GiB cap. No sampling, cuts or prespecified tests left undone. The pricing comparison for newly matched openings had an empty domain.

From the repository root with Python 3.10 or later and assertions enabled, use a **new** temporary destination. The replay compares to the original files without changing them. Costs are recorded separately from scientific files.

~~~bash
set -eo pipefail
t=SAME-LAW-ODDS-20261215-001B
p=experiments/$t/$t-E001_four_meetings
o=artifacts/$t/$t-E001_four_meetings/run
r=research/SAME-LAW-ODDS-20261215-001
d=$(mktemp -d)
prlimit --as=1073741824 -- python3 -B "$p/census.py" --output "$d/run"
prlimit --as=1073741824 -- python3 -B "$p/compare.py" "$d/run"
for f in levels.jsonl comparison.json controls.json; do cmp "$d/run/$f" "$o/$f"; done
prlimit --as=1073741824 -- python3 -B "$r/independent/census.py" --depth 4 | cmp - "$r/independent/census.jsonl"
prlimit --as=1073741824 -- python3 -B "$r/review/reconcile.py" | cmp - "$r/review/reconciliation.json"
~~~

Pre-execution reviews are [R0](R0/red_team_report.json) and [R1](R1/red_team_report.json). The [promotion review](R2/red_team_report.json) includes links and hashes. Independent reproduction here means a separately written and frozen calculation in the same research task. No outside replication or claim about higher opening stages follows.
