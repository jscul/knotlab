# Is "poorer above" age or layer?

## Final report as sent

**On one law alone, richness falls with birth order faster than knots per name explain; on closed 94 the gap is consistent with age, but the test could not have seen a layer effect of the earlier size.** A fact is an implied knot: a set of names the stage constrains as a whole with every part free.
- **One law at 9/10.** At the same read and band of mean knots per name, the first hundred names miss two or more pairs more often than later names: T = −0.062, p = 0.0005, negative on all 8 histories. It survives every other matching tried, and leaving out each history's two commonest later names. It runs inside the first hundred names too (names under 50 against 50 to 99, 7 of 8 histories), so nothing marks name 100: the axis is birth order, not a layer.
- **Closed 94.** Matching on knots per name takes the gap from −0.023 (p 0.026) to −0.006 (p 0.63). That is consistent with age, but the power against the kinds study's effect was 23% to 43%, so a layer effect of that size is not excluded.
- **Open 94 and one law at 1/2** are not separated: too few facts on later names.
- **The parity check** is legal on four tapes under both 94 rules and one law, and rare under the probe weighting (below).

Computed, refereed (confirmed with fixes). [Finding](finding.md) · [Frozen instrument](instrument.md) · [Referee](referee-R1/report.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · age against layer, no reader | **Status:** Successful · computed, refereed (confirmed with fixes) | One law: birth order beyond knots per name (8 of 8); closed 94: consistent with age, low power |
| Local direction · facts read from the states | Continue | The fall with birth order is robust; what the first names carry is still unnamed |
| Broader exploration · newness compounding (G18) | Obstruction learned | On one law, older names hold the richer facts beyond the knots they carry |
| G18 · how newness compounds; G17 · typical and rare meeting patterns | Narrowed (computed) | "Going up" on one law is birth order; every four-name multi-pair fact sits on early names |

**What was run.**
- **The sample.** Restricted probes on 32 jobs: eight one-law histories at 9/10 and eight at 1/2, each read at names 200 to 600, and closed and open 94 at birth 300 on eight seeds each. Cohort 0 and originals had 5,000 probes; later cohorts and upper-born names had 50,000.
- **The decision.** It compares classes within strata of stage and read, size and band of mean knots per name, under a permutation null.
- **The referee** reproduced two jobs byte for byte, rechecked every row's counts and 149 facts by its own SAT code, and recomputed the decision. It also tried twelve other matchings and planted controls for power.

[Sampler](cohorts.py) · [Decision](analyze_age.py) · [After the fact](posthoc.py)

**The parity check: legal elsewhere, and rare.**
- **Where it is.** Four checks are in the record: closed 94 seed 15, open 94 seeds 10 and 11, and one law at 9/10 seed 9. A check is an affine fact with a real four-name parity relation. One of the four is a conditional full parity on four names, so the kind is not tied to the first tape.
- **How it forms.** Each was assembled over three or four births, each pair falling at its own birth, and each was made by the later knots.
- **How rare.** None turned up in this study's 32 jobs, which by the advisor's count is about a one-in-six outcome, not evidence of absence. What it takes to recur is four missed pairs whose words close under exclusive-or beyond the group equalities, laid by separate births.
- **The walk law.** The other thread's walk law (A477) would make it recur almost surely, as one case of that thread's drafted, unrefereed proof.

[Recount](../KINDS-UP-20261208-001/recount_checks.json)

**The frozen predictions.**
- **Held:** the cross-read richer on 6 of 8 (8 of 8); three times the facts per probe; at least 1.6 times the knots per name; fewer than ten later facts at 1/2.
- **Failed:** a sign split no worse than 5 to 3 (8 to 0); matched age 400 on 7 of 8 (6 of 8); a check in this run.
- **Did not occur:** a five-name check (credence 0.40); a check wholly on upper-born names (0.03).

**Next step:** Research directions. The coordinator picks.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Follow four-name sets and near-checks along their histories | 3/3 if a fourth pair falls on four names; else 2/3 | 3/3 | Re-read the 15 three-pair and 25 two-pair four-name sets every 100 names to 3,000 births → a four-name set with four pairs (a full parity class), or the tally gained / unchanged / ended by a written knot | Alternative · deferred |
| 2 | Least sets of knots for a fact | 2/3 | 3/3 | 20 multi-pair and 20 single-pair sets per class on seeds 0 and 9 → a table of the cause's names by birth order and steps; refuted if under half of later-cohort causes hold a cohort-0 name | Alternative · deferred |
| 3 | A faithful stage with a full parity class on four names, or why none | 3/3 | 2/3 | Search on at most 10, then 12 names, with the gate as the constraint → a stage that replays through the gate, or exhaustion with the lost word of each near miss | Alternative · deferred |
| 4 | The lower's law against the closed rule, four cells | 1/3 (2/3 if the rule carries it) | 3/3 | Open 94 with ten times the upper probes; law A's first 100 names under the closed rule, 8 tapes → four T values with spreads | Alternative · deferred |
| 5 | The fact table law by law, walk law included | 2/3 | 2/3 | After the checks choose a clock → one table | Alternative · deferred |

These directions and ratings are the advisor's (Fable 5.2, extra-high effort, read from the study's files). It would stop: more probes for one law at 1/2, the check kind by class-restricted probes, an exact census as a comparison of classes, and a fourth matching variable. My checks:
- **Its counts hold.** From the stored rows:
  - every four-name set with two or more pairs is in a lower class (118, none upper);
  - 25 are of B394's class, 20 of them at 9/10;
  - 14 miss exactly the three matchings, each with six knots meeting it in two names, all on names under 28.
- **Its equal-pool reading holds.** The yields from the summaries are 11-fold on seed 0 and 20-fold on seed 9.
- **Two of its cheap checks, run.**
  - Without each history's two commonest later names, the verdict stands.
  - The gradient inside cohort 0 is real (7 of 8 histories; its prediction of 6 of 8 holds, though made after the run).
- **Where it is wrong.** It judged closed 94's power adequate. The referee's planted controls show that the kinds study's effect becomes a T of only −0.017 to −0.020 under this weighting, since most weight sits at four and five names, so power is 23% to 43%. I side with the referee.
- **#1 overlaps the coordinator's lead 2,** the 16-to-12 study, which reads the same four-name sets backward to when their pairs fell. #1 follows them forward.
- **#5 must not duplicate** the other thread's count of protected sets under the walk law.
- **Where I differ.** None in order. #1 is the cheapest route to a full parity class on four names, the strongest new kind.

**Corrections:** None to published records. The finding's draft ("on a built lower", "equally often", "disappears") was narrowed before publication on the referee's report.
**Goals:** G18 and G17 checkpoint.
**Assumptions:**
- **A478 (new before the run).** Match on knots per name in cohorts of 100 names. Knots per name does not explain the one-law gap, and the gap runs inside cohort 0, so the cohort boundary is a reading choice with no weight.
- **A466** (the first 100 names as originals on one law) is weakened as a layer: nothing marks name 100.

**Scaffolds:**
- **The cohorts, the bands and the restricted probes** (A478).
- **Whether the one-law result is about the model.** It survives twelve other matchings and a cut inside cohort 0, so it is about the model under the probe weighting.
- **Closed 94's "age".** This is about the test's power, not the model.
- **What should replace the scaffolds.** A clock read from the states, such as when a fact first holds (the advisor's "fact's own age"), in place of cohorts.

**Advisor:** Fable 5.2 reviewed the design before the freeze. It moved the decision from age in names born to knots per name, added closed and open 94, and set the predictions. At the close it pressed the reading, found that nothing marks name 100, proposed the cheap checks (two run here) and wrote the directions. [Hivemind](../../docs/ADVISOR_HIVEMIND.md)
