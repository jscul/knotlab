# A run sees the five-name parity kind: under law A it is held by 16% of growing histories at 70 names, 43% at 100 and 72% at 150; under the walk law it comes later, 19% at 150

**The five-name parity kind ("a = b, or a ≠ b, forces x ⊕ y ⊕ z", every part free) is a fact a run of moderate size sees under law A, and later under the walk law.** The table gives the share of growing histories holding at least one set of the kind, read exactly at four sizes, on 202 law-A and 219 walk-law histories that did not stall. The laws differ sharply at 150 names (Fisher's exact test, p = 1.6 × 10⁻²⁹). The shares are under the weighting of these growers from the single knot at 9/10. Computed, refereed (confirmed with fixes; the referee's own reader agreed set for set on 98 regrown histories, and found all 219 native sets). [Instrument](instrument.md) · [Analysis](analysis.json) · [Sample](rate_by_size.py) · [Re-read](native_last.py) · [Control](control_native.py) · [Referee](referee-R1/report.md)

| Names | Law A: with the kind (95% interval) | Sets | Walk law: with the kind (95% interval) | Sets |
|---:|---|---:|---|---:|
| 40 | 0 of 202 (0 to 1.8%; one timing history outside the sample held it) | 0 | 0 of 219 (0 to 1.7%) | 0 |
| 70 | 33 of 202, 16% (12 to 22%) | 80 | 2 of 219, 0.9% (0.1 to 3.3%) | 3 |
| 100 | 87 of 202, 43% (36 to 50%) | 327 | 9 of 219, 4.1% (1.9 to 7.7%) | 11 |
| 150 | 146 of 202, 72% (66 to 78%) | 1,259 | 41 of 219, 19% (14 to 25%) | 140 |

- **The sample.** 360 seeds per law grown to at most 650 births; 158 law-A and 141 walk-law histories stalled at their start and are set apart. Every growing history reached 150 names.
- **The reads.** Each read is the longest prefix with at most N names. The reader:
  - takes candidates from sampled states, and tops up any pin with under 16 sampled states (no pin fell below 16 after the top-up);
  - grades each candidate set by SAT.
- **Exactness.** The reader is exact except for one skip rule (the referee's finding): a set that fails its grade as a candidate under a wrong pin is never graded under its own. That needs a sampling coincidence, and the referee logged one, at law-A seed 7,000,300, where this study's read still listed the set. Three checks show no set was lost where checked:
  - the referee's independent reader agrees set for set on 98 regrown histories (392 reads);
  - re-reading 30 growing histories per law with the skip rule keyed by pair gives the same sets on all 240 reads (post-run check);
  - the known answer at read 200 holds.

  The direct reads of every listed set at every size show only that no set listed at one read was missed at another.
- **The known answer.** On the 16 stored histories at read 200 the reader lists all 219 native sets of the pinned-parity census, and 12 more outside that census's scope.

**What the kind looks like when it forms.**
- **Classes.** At 150 names under law A, by history: eq_same on 123, eq_opp on 121 and neq on 44; by set, neq is 120 of 1,259. The walk law is alike in order: 27, 20 and 11 histories.
- **Sets per holding history:** a median of 2 at 70 and 100 names, and 5 at 150 under law A; 2 at 150 under the walk law.
- **Endings.** Missing words only grow, so the pinned parity itself never ends; only "exactly 24 words with every part free" can end, when a later knot makes the set a wider fact.
  - Under law A, 10 of 80 sets end between 70 and 100 names and 24 of 327 between 100 and 150 (8% pooled); a direct read confirms each.
  - Under the walk law none of 14 ends.
  - Most sets at a read are new since the last one: 257 of 327 at 100 names, and 956 of 1,259 at 150, under law A.

## Does the native kind last

The 219 native sets read at name 200 were re-read on their stored histories:

| Law | Still exactly 24 words at name 400 | At name 600 |
|---|---:|---:|
| Law A (212 sets) | 205 | 205 |
| Walk law (7 sets) | 7 | 5 |

The sets that end take 22 words. They are few events: one set on law-A seed 0, six on seed 16 that share three names, and two on walk-law seed 1 that are one parity (the advisor's reading).

**Density and where the sets sit** (post-run checks from the stored rows; [checks](post_checks.py)).
- **Denser histories hold it less.** Under law A at 150 names, the share holding the kind falls with the knots the stage has: 71 of 83 histories at 350 to 399 knots, 59 of 79 at 400 to 449, 13 of 25 at 450 to 499, and 3 of 15 at 500 or more. At 70 names it is 30 of 131 at 150 to 199 knots and 3 of 70 above. The stored law-A history with no native set (seed 9) is also the densest.
- **The law difference is not density.** The laws are compared at equal names, and the walk law writes fewer knots per name (median births at 150 names: 360 against 406.5). At equal knots the gap stays: at 150 names and 350 to 399 knots, law A holds the kind on 71 of 83 histories and the walk law on 22 of 129.
- **Holding is not monotone in size.** Three law-A histories lose the kind between reads: one holds it only at 100 names, and two hold it at 70 names, not at 100, and again at 150.
- **The sets sit on the first names.** In every one of the 1,820 set-reads the set holds a name below 39 (law A's greatest least name is 38, the walk law's 36); only 89 have their least name at 20 or more.

**What this adds to the least stage.** The least stage of the kind has 10 names, and law A at birth 60 (about 25 names) held the kind in about one growing history in 400, never through a least stage. The rate rises steeply after that: under 2% at 40 names to 72% of law-A histories at 150. So under law A the kind is a fact a run of 100 to 150 names usually meets, on its first names; under the walk law four fifths of histories still hold none at 150 names. The walk law, under which the least stage provably recurs, forms the kind later than law A. The causes of the sampled sets were not read here.

## The advisor's predictions, frozen before the run

| Prediction | Credence | Outcome |
|---|---:|---|
| Law A: 2–15% at 40 | 0.8 | fails (0%) |
| Law A: 16–46% at 70 / 31–63% at 100 / 62–92% at 150 | 0.8 each | hold (16.3%, 43%, 72%) |
| Walk law: 0–7% at 40 | 0.8 | holds (0%) |
| Walk law: 2–17% at 70 / 12–39% at 100 | 0.8 each | fail (0.9%, 4.1%) |
| Walk law: 18–50% at 150 | 0.75 | holds (18.7%) |
| Law A above the walk law at 70, 100 and 150 | 0.85 | holds |
| Fisher p < 0.05 at 150 names | 0.88 | holds (1.6 × 10⁻²⁹) |
| neq below both eq classes by history at 150: law A / walk law | 0.8 / 0.7 | hold (44 against 121 and 123; 11 against 20 and 27) |
| eq pins at least 70% of law A's pins at 150 | 0.8 | holds (88%) |
| neq 5–45% of law A's sets at 150 | 0.7 | holds (9.5%) |
| Law A's median sets per holding history at 150 between 3 and 15 | 0.75 | holds (5) |
| Law A's sets ending between reads: 0.5–6% / under 10% / none | 0.65 / 0.9 / 0.1 | fails (8.4%) / holds / did not occur, as leaned |
| Walk law: no set ends between reads | 0.35 | occurred (none of 14 ended), against the lean |
| Every set listed as ended reads under 24 words directly | 0.8 | holds (34 of 34) |
| A set missed through a pin with too few sampled states | 0.15 | did not occur (after the top-up no pin had under 16 sampled states, so that route was closed) |
| All 219 native sets found at read 200 | 0.85 | holds |

The re-read at 400 and 600 was seen before the freeze and is left out. The row "some pin under 2 sampled states at 150 names" (0.5) is undecided: the guard topped every pin up to 16 and the count before the top-up was not stored.

## Scaffolds

- **The growers, their seeds and the cap of 650 births.**
- **The read sizes** 40, 70, 100 and 150 names; 200 was cut for time.
- **The sampled-state reader,** made exact by SAT grading and the direct reads, and checked against the 219 native sets.

The rate is a sample under a named weighting (these growers from the single knot), not a property of the model; the model's own statement is the least stage's recurrence under the walk law.

## Not shown

- The rate past 150 names, and at read 200 on the sampled histories.
- Why the walk law, whose old thirds come by a walk, forms the kind later than law A at the same density. The advisor's intuition: given its paying pair, the walk law's old third lies a few partner steps away (a walk with restart, the literature's personalized PageRank), law A's anywhere; its stop chance 1/2 is a dial. Untested.
- The causes of the sampled sets (whether they are least stages; at birth 60 none were).

**Cost.** The rate jobs took 6.5 core-hours, 39 minutes on 12 processes; the 16 control jobs and the re-read add a little.
