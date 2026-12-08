# Does a native write take a four-name reading from 16 words to 12 at once?

**Question (B394's lower half).** On the earlier lower rosters, a four-name reading changed from 16 allowed words to 12 at one write only when a six-name relation was supplied as a premise. Can growth under the stored laws make that change by itself? An *implied knot* is a set the stage constrains as a whole with every part free. A two-pair four-name implied knot comes in three signed classes, by the lesser weights of its two pairs' words:
- (0, 2): all-equal with one matching, such as 0000 and 0011 (B394's table);
- (2, 2): two matchings;
- (1, 1): one equal pair with one unequal pair.

Three native sets of B394's class were traced before this design; each lost its two pairs at different births. [Kinds](../KINDS-UP-20261208-001/finding.md) · [B394's origin](../CHANGING-READINGS-20261206-001/decision.md)

**Part 1: when the sampled sets' pairs fell.** [Script](births.py)
- **Population.** Every four-name implied knot missing two pairs in the stored samples: 18 in the kinds study's frozen sample and 103 in the age-versus-layer study's restricted probes, 121 distinct sets.
- **The fall of a pair.** The least prefix of the stage's knots on which its word has no state. The lower's knots come first in their stored order, then the births. The fall knot is the prefix's last knot. Every word must fall (asserted).
- **Recorded for each fall:** the knot, how many of the set's names it holds, and whether each of its other names was old or born there.
- **A native one-write change:** both pairs fall at one knot, all four names are present before it, and the youngest is not born there.

**Part 2: every write's changes, one form.** [Script](perwrite.py)
- **The form.** For each old write (all three names present before it), every four-name set holding two names of the write that has all 16 words before it and misses exactly two pairs after it, every three-name part free.
- **How it is found.** A write removes a word exactly when the word forces its three names equal. On a set (a, b, c, d) with (a, b) in the write and t its third, two pairs go at once exactly when the stage with a = b = 0 and t = 1 forces the exclusive-or of c and d while forcing neither. Candidates come from 192 sampled states, and each is verified by SAT, so the list is exact for this form.
- **Classes.** The form makes only (0, 2) (when c ≠ d is forced) or (1, 1). Sets holding one name or no name of the write are not read here; Part 1 sees them.
- **Stages.** All stored, every write accepted under its law:
  - closed and open 94, seeds 9 to 16, all 300 births;
  - one law at 9/10 (seeds 0, 2, 6, 8, 9, 10, 15 and 16) to the birth of name 600;
  - one law at 1/2 (seeds 0 to 7), all 1,200 births.

**Seen before freezing.** Timing pilots:
- Part 2 on open 94 seed 13 found six sets at births 173 and 206, five of class (0, 2).
- Part 2 on one law 9/10 seed 0 to 800 births found 51.
- The two controls below.
- The advisor's predictions were frozen in the hivemind before these pilots.

So that such changes exist is not what this run decides. It counts them by class, arm and form, and Part 1 places the sampled sets among them.

**Controls** (asserted in the scripts).
- **The founder fixture** reads as two knots.
- **The advisor's seven-knot stage,** (0,1,2), (0,2,3), (1,2,4), (2,3,4), (0,2,5), (0,5,6), (0,4,6), reads as one knot with all names present for {0,1,3,6} and {1,3,4,6}. Part 2 finds both, class (1, 1).

**Not run.**
- **B394 in its own terms:** passing one older one-pair reading through two newly born names on the sealed PAIR sources. None of the 121 sets holds two later-born names.
- **The drafted two-payer test.** The advisor showed it is passed by the founder fixture and failed by B394's own example, so it was dropped.

**Scaffolds.**
- **The stored order of the 94 lower's knots** in Part 1.
- **The two-name form** in Part 2.
- **The probe weighting behind the 121.**

**Frozen predictions (the advisor's, before the pilots).**

| Prediction | Credence |
|---|---:|
| At least one of the 121 at one knot | 0.75 |
| Count at one knot: none / 1–3 / 4–8 / 9 or more | 0.25 / 0.37 / 0.24 / 0.14 |
| No (2, 2) set at one knot | 0.82 |
| Some (1, 1) set at one knot | 0.58 |
| Some (0, 2) set at one knot | 0.50 |
| Some (0, 2) set at one knot with all four names present before it | 0.45 |
| Some set at one knot only because its youngest name is born there | 0.20 |
| At least a quarter of the 242 falls at a knot holding two names of the set | 0.65 |
| Part 2: some full four-name set loses two pairs within the first 100 old writes of an open 94 tape | 0.80 |

**Compute.** Part 1: 121 sets, two binary searches each. Part 2: about 5 seconds per 94 tape and 16 seconds per one-law history to 800 births in the pilots; the full set is under half an hour on one core.
