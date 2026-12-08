# Is there a full parity class on four names at a stage, under law A and the walk law?

**Question.** A four-name implied knot (a set the stage constrains as a whole with every part free) that misses four pairs is a full parity class: its allowed words are all the odd words, or all the even words. That would be a new kind of fact, read from the states, above the not-all-equal knots that grow. Four real parity checks on five and six names are on record; no four-name full class is.

This study counts, exactly and with no reader, every four-name fact with two or more missed pairs that has a pair inside a cohort window of 100 names. It does so under law A and under the walk law (A477), flags any full class, and compares the laws by birth order. [16 to 12](../SIXTEEN-TWELVE-20261208-001/finding.md) · [Age or layer](../AGE-LAYER-20261208-001/finding.md)

**Why it is exact.** [Census](stock.py)
- **The four lots.** For a pairing ab|cd the 16 words fall into four lots: a = b and c = d; a ≠ b and c ≠ d; a = b and c ≠ d; a ≠ b and c = d.
- **Even or odd, never both.** A four-name implied knot misses even pairs only or odd pairs only (proved in the 16-to-12 finding).
- **Every one is caught.** Each two-pair implied knot misses exactly one lot of one pairing, so pinning a = b or a ≠ b forces c xor d while forcing neither name. A full class misses both lots of every pairing and is tied both ways (the advisor's argument, checked by hand).
- **The census.**
  - For every pair (a, b) of the window, it pins a = b = 0, then a = 0, b = 1; the global flip covers the other signs.
  - It lists every pair (c, d) of names below the read whose exclusive-or the pinned stage forces while forcing neither.
  - Candidates come from 192 sampled states. Every name constant in the samples is checked by SAT, with a state carrying its other value added when one exists. Every candidate is verified by SAT.
  - Each set found is read in full (all 16 words, every three-name part) and kept when it is an implied knot with two or more pairs.
- **What it covers.** A set is counted when some pairing whose lot it misses has a pair inside one cohort window. The stock *in a window* is the kept sets wholly inside it, which is complete for that window.

**Stages.** [Jobs](jobs.py)
- **Law A at 9/10:** the eight stored histories (seeds 0, 2, 6, 8, 9, 10, 15, 16).
- **The walk law at 9/10:** the first eight stored histories by seed that did not stall (seeds 1, 3, 4, 6, 7, 8, 9, 10; 20 of 36 stalled at three births). Law A's stored histories are also the ones that did not stall, so both arms are conditioned alike. The stall is decided by the third birth and the law runs on unchanged after it.
- **Reads.** Each history is read at names 200, 400 and 600: the stage is every knot before that name is born. A read no name reaches is an error.
- **Windows.** At each read, every cohort of 100 names below it: 12 windows per history, 192 jobs.
- **Settings.** Every job ties pairs over all names below the read (`--wide`), with 64 sampled states per pin. In the timing check, 64 samples gave the same sets as 192.

**Recorded per job.**
- Every kept set, with its missed words, signed class, whether it lies wholly in the window, and the pins that tie it.
- Any full class.
- Sets tied both ways that are not kept.
- The sizes of tied groups per pin.
- The window names lying in a kept set.
- **A faithfulness check:** under a = b the forced names must be exactly the thirds of the knots on (a, b), and under a ≠ b none.

**Assertions.**
- Every tied set misses at least two pairs.
- A kept set is tied both ways exactly when it misses four pairs.
- No pin has no state.

**Decision.** [Script](analyze_ff.py)
- **A full class.** Any full class found is the result, after an independent recheck. If none is found, the result reads "none in these windows", not "impossible".
- **Law against law.** Each history's count of two-pair sets inside windows is compared in two cells: cohort 0 at read 200, and the five later windows at read 600 summed.
  - The statistic is the difference in mean log(1 + count), walk law minus law A.
  - Its p is exact over all 12,870 splits of the 16 histories, two-sided.
  - Below 0.05, the verdict is "walk law higher" or "law A higher"; otherwise "not separated". Counts per 1,000 knots are reported beside.

**Checks.**
- **Known answers.** Every 16-to-12 census set on a law-A history lying inside one cohort must appear in its window at each later read with at least its pairs, or have a knot written on three of its names.
- **Lives.** Every in-window set gone at the next read (200 to 400 to 600) must have a knot written on three of its names; gains in pairs are counted.
- **Pins per set.** Each in-window set has 2, 6 or 12 pin entries for 2, 3 or 4 pairs.
- **Brute force.** Every four-name set on names 0 to 39 at read 200 of law A seed 0 and walk-law seed 1 is read in full ([brute.py](brute.py)) and must equal the census restricted to those names.
- **Control.** The advisor's step-to-four stage is tied both ways on {0, 1, 2, 3} (checked before the freeze).

**Scaffolds.**
- **Windows of 100 names by birth order.**
- **The read points.**
- **Both arms conditioned on not stalling.**

**Frozen predictions (the advisor's).**

| Prediction | Credence |
|---|---:|
| A four-pair set in the 160 law-A windows | 0.04 |
| A four-pair set in the 160 walk-law windows | 0.03 |
| A four-pair set in either | 0.06 |
| Law A, cohort 0, read 200: median two-pair count over histories between 50 and 200 | 0.60 |
| Law A, cohort 0, read 200: at least 30 on at least 6 of 8 histories | 0.80 |
| Law A, cohort 0, read 600: median between 70 and 300 | 0.60 |
| Law A, the 40 later windows at read 600: 1 to 15 two-pair sets in all | 0.65 |
| Law A, the 40 later windows at read 600: none | 0.10 |
| Law A: no three-pair set in a later window | 0.90 |
| Law A, cohort 0, read 600: a three-pair set on at least 4 of 8 histories | 0.75 |
| Walk law: a two-pair set inside a later window on at least 6 of 8 histories | 0.65 |
| Walk law's later-window total at read 600 above law A's | 0.80 |
| Walk law's later-window total at least three times law A's | 0.65 |
| Cohort 0, read 200: walk median above law A's | 0.55 |
| The frozen rule fires for the walk law | 0.20 |
| The frozen rule fires for law A | 0.12 |
| Share of class (2, 2) among two-pair sets higher under the walk law | 0.60 |
| All assertions hold | 0.95 |

The advisor reads the other thread's walk-law recurrence result as silent at these sizes. Its share is a lower limit, about 10⁻⁷ for the least two-pair pattern at 1/2, and no attachable pattern holding a full class is known.

**Compute.** Timed on law A seed 0: 73 seconds at read 200, window 0; 254 seconds at read 600, window 300. That makes about 35 to 40 minutes per history and 10 hours of one core in all, run 14 at a time (about 45 minutes). Registered as a long run. Reads 300 and 500 were cut to fit the hour; they are not run.
