# No four-name full parity class, and no forced parity of any width, on these histories under law A or the walk law

**No stage of 24 stored histories forces the exclusive-or of any set of names, so no four-name full parity class exists on them.** A four-name *implied knot* is a set the stage constrains as a whole with every part free. With four missed pairs it would be a full parity class: its allowed words all the odd words, or all the even words, a new kind of fact read from the states.
- **The whole-stage check** (the referee's, replicated). The forced exclusive-ors of a stage are the vectors orthogonal to every difference of two of its states. On the last stage of each history the differences span every name. A shorter part of a history allows every state the whole allows, so no earlier stage forces one either.
  - The histories: eight law-A histories at 9/10 (3,000 births) and sixteen walk-law histories at 9/10 (1,600 births).
  - No parity check of any width is forced at any stage of them. [Whole stage](wholestage.json)
- **The exact census agrees, in 192 windows.** It counts every four-name fact with two or more missed pairs that has a missed pairing with a pair inside a cohort of 100 names (law A at names 200, 400 and 600), or that lies inside a cohort (the walk law, by a cut recorded before that arm ran). None misses four pairs.
- **Facts wholly inside one window sit on the first hundred names.**
  - At name 600, cohort 0 holds 445 to 2,300 two-pair facts per law-A history and 467 to 1,990 per walk-law history.
  - No later window, at any read, holds more than 4.
  - Three-pair facts appear only in cohort 0.
  - Sets reaching across windows are not like this. Of law A's 17,896 distinct sets at name 600, 48% hold a name of 100 or more, and 68 hold four, 63 of them across a window boundary. The walk law's were not read across windows.
- **They do not grow past three pairs.** Of 28,338 in-window sets followed from one read to the next, none ended, 45 gained a third pair, and none gained a fourth.
- **The laws are not separated** on the frozen rule: cohort 0 at name 200 gives p = 0.87, the later windows at name 600 give p = 0.50.

All of this is computed with no reader, refereed (confirmed with fixes). [Instrument](instrument.md) · [Deviation](deviation.md) · [Analysis](analysis.json) · [Census](stock.py) · [Referee](referee-R1/report.md)

**The stock wholly inside cohort 0** (all eight histories summed).

| Law, read | Two pairs: (2, 2) | (1, 1) | (0, 2) | Three pairs | Four pairs |
|---|---:|---:|---:|---:|---:|
| Law A, name 200 | 3,022 | 1,469 | 1,087 | 651 | 0 |
| Law A, name 600 | 3,635 | 2,859 | 2,153 | 652 | 0 |
| Walk law, name 200 | 3,788 | 1,389 | 411 | 380 | 0 |
| Walk law, name 600 | 4,626 | 2,409 | 998 | 424 | 0 |

- **The class shares differ.** Two matchings, (2, 2), are 58% of two-pair facts under the walk law at name 600 against 42% under law A, and higher at every read.
- **The three-pair facts.** All but one in-window set (class (0, 2, 2)) are the three-matchings class (all-equal allowed, every two-against-two word missing). One more pair would make them a full class, and the whole-stage check shows none ever gets it on these histories.
- **Within cohort 0** the facts gather on the earliest names: at name 600, 47 to 48% have all four names below 40, under either law.

**What the census reads.** A set is read when one of its missed pairings has a pair inside one cohort.
- **Law A.** A full class is read whenever two of its names share a cohort, so at name 200 every possible full class is read. 131 of the 729 sets of the 16-to-12 census are not reachable, because each pair of their missed pairing straddles two cohorts.
- **The wide rows.** Law A's census reads 14,542 row entries reaching outside their window; they are 8,592 distinct sets per history.
- **The walk law:** sets inside one cohort only.

**The frozen decision.** Each history's count of two-pair sets wholly inside windows, walk law against law A, with an exact permutation p over all 12,870 splits.

| Cell | Law A | Walk law | Difference in mean log(1 + count) | p | Verdict |
|---|---|---|---:|---:|---|
| Cohort 0, name 200 | 212 to 1,678 | 252 to 1,604 | +0.05 | 0.87 | not separated |
| Later cohorts, name 600 | 0 to 2 (5 in all) | 0 to 4 (11 in all) | +0.23 | 0.50 | not separated |

**Checks.**
- **Brute force: every four-name set on 12 sets of names read in full.**
  - Two runs were ours: names 0 to 39 at name 200 of law A seed 0 and walk-law seed 1. Our script's bank of sampled states had no effect, because the solver ignores phases without assumptions, so it read every set by SAT. It found 78 and 357, exactly the census's lists.
  - Ten were the referee's: other histories and reads, windows of 60 names, and sets across cohorts. They agree with the census on every set its coverage reaches.
- **Rows.** The referee rechecked all 60,652 stored rows with its own solver, with no mismatch.
- **Known answers.** The frozen check passes 285 of 285, but it covers only the 101 of the 729 16-to-12 sets inside one cohort. The referee's extension found the 598 reachable ones present at all 1,131 later reads where they should appear.
- **Faithfulness.** For every pinned pair inside a cohort, the forced names were exactly the thirds of the knots on it, and none under a ≠ b. This checks those pairs, not whole stages.
- **Assertions.** Every pin had a state; every tied set missed two or more pairs; no set was tied both ways. Each in-window set had 2 pin entries for two pairs and 6 for three.
- **Control.** The advisor's step-to-four stage reads as a full class tied both ways ([control.json](control.json)).
- **Samples.** The instrument's argument and the census's docstring say 192 sampled states per pin; the jobs used 64, as the instrument's settings state. The list is exact either way, since every constant name and every candidate is settled by SAT.

**The advisor's frozen predictions** (scored on sets wholly inside windows, as worded).

| Prediction | Credence | Outcome |
|---|---:|---|
| A four-pair set in the law-A windows / walk-law windows / either | 0.04 / 0.03 / 0.06 | none in each |
| Law A, cohort 0, name 200: median two-pair count 50 to 200 | 0.60 | fails (588) |
| Law A, cohort 0, name 200: at least 30 on at least 6 of 8 | 0.80 | holds (8 of 8) |
| Law A, cohort 0, name 600: median 70 to 300 | 0.60 | fails (1,004) |
| Law A, later windows at name 600: 1 to 15 in all | 0.65 | holds (5) |
| Law A, later windows at name 600: none | 0.10 | did not occur |
| Law A: no three-pair set in a later window | 0.90 | holds |
| Law A, cohort 0, name 600: a three-pair set on at least 4 of 8 | 0.75 | holds (6 of 8) |
| Walk law: a two-pair set in a later window on at least 6 of 8 | 0.65 | fails (4 of 8) |
| Walk law's later total at name 600 above law A's | 0.80 | holds (11 against 5) |
| Walk law's later total at least three times law A's | 0.65 | fails (2.2 times) |
| Cohort 0, name 200: walk median above law A's | 0.55 | holds (642 against 588) |
| The frozen rule fires for the walk law / for law A | 0.20 / 0.12 | neither |
| (2, 2) share higher under the walk law | 0.60 | holds (58% against 42%) |
| All assertions hold | 0.95 | holds |

**Not shown.**
- **Other seeds, other laws, longer growth.** The whole-stage check covers these 24 histories only.
- **Whether any faithful stage can hold a full class.** This is the parked exact search (PARITY-STAGE).
- **The walk law's sets across windows,** and reads at names 300 and 500 (both cut for time).

**Cost.**
- **Law A's 96 windows:** 95 to 1,598 seconds each, 16.4 core-hours.
- **The walk law's 96, narrow:** 29 to 181 seconds each, 1.9 core-hours.
- **Wall time:** about an hour and a quarter on 10 to 14 cores.
- **The whole-stage check:** a few minutes. The cut was recorded at 22:37 UTC, just before the walk-law arm ran.
