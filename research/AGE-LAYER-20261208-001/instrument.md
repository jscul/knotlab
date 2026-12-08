# Is "poorer above" age or layer?

**Question.** Read from the allowed states, implied knots on upper-born names miss two or more pairs less often than implied knots on originals, at matched size (the kinds study, filled classes). An implied knot is a set the stage constrains as a whole with every part free. Original names also carry three to five times as many knots. Is the difference the layer (being original) or the age (knots gathered)? On a one-law history the first 100 names are "originals" only by convention, since one law made every name. So cohorts of names can be compared at matched age, and at matched knots per name. [Kinds](../KINDS-UP-20261208-001/finding.md)

**Histories.** Law A grows each history from the single knot. There are eight stored histories at 9/10 (seeds 0, 2, 6, 8, 9, 10, 15 and 16) and eight at 1/2 (seeds 0 to 7). Each is read at names 200, 300, 400, 500 and 600: the stage is every knot before that name is born. Cohort k is names 100k to 100k + 99. Its *age* at read point N is N − 100k, the names born since the cohort began. [Sampler](cohorts.py)

**Amended before freezing, on the advisor's review.**
- **Knots per name decides.** A cohort's age in names born is not an even clock (cohort 0 holds about twice cohort 1's knots at equal age), so the decision matches on knots per name within one read point.
- **Matched age** in names born is reported, not decided.
- **Closed and open 94** (birth 300, seeds 9 to 16) are added. There the lower is a different law: originals against upper-born names.

**Facts.** At each history and read point (or tape), restricted probes draw 4 to 7 names uniformly from one class and a uniform word. The classes are cohort k on the histories, and originals or upper-born names on the tapes. A word with no state is shrunk within the set, and the result is kept when it is an implied knot (the kinds study's tool, unchanged). Each kept set records:
- its hits (the probes that found it);
- its kind and missed words;
- the least, mean and greatest knots per name of its names, and the knots meeting it in two or more names.

Cohort 0 and originals get 5,000 probes; later cohorts and upper-born names get 50,000. [Sampler](cohorts.py)

**Decision.** [Script](analyze_age.py)
- **Classes.** The lower class is cohort 0, or originals. The upper class is later cohorts, or upper-born names.
- **Strata.** Each stratum is one stage and read point, one size (4 to 7), and one band of mean knots per name (under 6, 6 to 9, 9 to 13, 13 to 18, 18 or more).
- **The statistic.** In each stratum holding both classes, D is the upper share minus the lower share of facts missing two or more pairs, each set weighted by its hits over its pairs. The arm's T is the average of D, weighted by the lesser class count.
- **The null.** It permutes class labels within strata, 2,000 times.
- **Verdicts.**
  - *Lower richer* (the layer, or what it carries beyond knots per name) or *upper richer*: two-sided p below 0.05.
  - *Age, not layer*: p at least 0.05, with a lesser-count total of at least 50.
  - *Not separated*: otherwise.
- **Reported, not decided:**
  - the cross-read comparison on the histories (cohort 0 at reads 200 to 300 against later cohorts at reads 400 to 600, matched on knots per name);
  - the matched-age table;
  - every fact of the check kind, with its rate per four-pair fact by arm and class.

**The parity check's recurrence.** Answered before the run. The referee of the kinds study held three more checks in its originals-only probes (open 94 seeds 10 and 11, one law at 9/10 seed 9). All recompute as checks wholly on originals, made by the upper over four births each, so the kind recurs. This study counts checks per four-pair fact in its own probes. [Recount](../KINDS-UP-20261208-001/recount_checks.json)

**Scaffolds.**
- **Cohorts of 100 names, the bands, and the probes' classes** are reading choices.
- **The restricted probes** follow the kinds referee's method.

**Frozen predictions (the advisor's, for the amended design).**

| Prediction | Credence |
|---|---:|
| 9/10, same read, one band: the sign split no worse than 5 to 3 | 0.65 |
| 9/10 cross-read: cohort 0 richer on at least 6 of 8 histories | 0.55 |
| 9/10 cross-read: cohort 0 has at least three times the facts per probe | 0.85 |
| 9/10 matched age 400: cohort 0 richer on at least 7 of 8 | 0.80 |
| 9/10: cohort 0 holds at least 1.6 times cohort 1's knots per name at each matched age, every history | 0.90 |
| 1/2 matched age: fewer than ten later facts in most cells | 0.75 |
| This run: a check on a tape other than closed seed 15 | 0.88 |
| This run: a five-name check | 0.40 |
| This run: a check wholly on upper-born names | 0.03 |

**Compute.** 32 jobs at one core and 8 GiB, sixteen at a time, each a few minutes.
