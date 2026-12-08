# One native write takes a four-name reading from 16 words to 12, B394's table included, at about one old write in 27 on one law at 9/10

**Growth under the stored laws makes the change by itself: an accepted write takes a full four-name set to exactly two missed pairs, every part free: 771 sets at 324 writes in the two-name census, 389 of the sets in B394's class.** An *implied knot* is a set the stage constrains as a whole with every part free. A two-pair four-name one is of class (0, 2) (all-equal with one matching, B394's table), (2, 2) (two matchings) or (1, 1) (one equal pair with one unequal pair).
- **Every write, one form (Part 2).** Sets holding two names of an old write that go from 16 words to 12 at it:
  - one law at 9/10 to name 600: 729 in 8,095 old writes, on all 8 histories, 363 of class (0, 2);
  - open 94: 30 in 1,798, on 7 of 8 tapes, 21 of class (0, 2);
  - one law at 1/2: 11 in 3,911, on 5 of 8 histories;
  - closed 94: 1 in 1,753.
- **How the (0, 2) table forms.** Before the write (a, b, t), the stage already implies "a = b and c = d force t = a", a five-name fact. The write forbids t = a = b, so it removes every word on (a, b, c, d) with a = b and c = d: the all-equal pair and one matching. On open 94 seed 13, birth 174, the write (49, 75, 114) takes {3, 7, 49, 114} from 16 words to 12, missing 0000, 0011, 1100 and 1111.
- **The sampled sets (Part 1).** Of the 121 four-name two-pair facts in the stored samples, 3 changed at one knot with all four names present. Two are (1, 1). One is (2, 2), at a knot holding only one of its names; the advisor's lemma rules (2, 2) out only for knots holding two. The other 118 lost their pairs at two different knots, including all 28 of class (0, 2) and the three named native sets of B394's class.

All of this is computed, refereed (confirmed with fixes). Births are counted from one; the stored lists index them from zero, so the write at index 173 is birth 174. [Instrument](instrument.md) · [Analysis](analysis.json) · [Part 1](births.json) · [Part 2](out/) · [Exact recheck](exactness/) · [Referee](referee-R1/report.md)

**Part 2: every old write, sets holding two of its names.** Candidates come from sampled states and each is verified by SAT.
- **The frozen script was not exact.** It dropped every name constant in its 192 samples without proving it forced, so the instrument's "the list is exact for this form" was wrong. It missed one set: on one law 9/10 seed 16, birth 162, the write (2, 26, 65) takes {2, 28, 54, 65} from 16 words to 12 (class (0, 2), missing 0000, 0110, 1001, 1111). Name 28 takes its rarer value in about 1 in 160 sampled states.
- **The corrected totals stand on two exact censuses:**
  - the referee's own, which proves every forced name and every exclusive-or by SAT;
  - a rerun of the same reduction with every constant name checked by SAT ([atwrite.py](../FOLLOW-FOUR-20261208-001/atwrite.py)).
  Both find 771, adding exactly that set. The table below is corrected.

| Arm | Old writes | Sets going 16 to 12 at one write | (0, 2) | (1, 1) | Stages with one | First, counted in old writes | Holding a later-born name |
|---|---:|---:|---:|---:|---:|---|---:|
| One law at 9/10 (to name 600) | 8,095 | 729 | 363 | 366 | 8 of 8 | 15 to 98 | 628 |
| Open 94 (300 births) | 1,798 | 30 | 21 | 9 | 7 of 8 | 141 to 219 | 20 |
| One law at 1/2 (1,200 births) | 3,911 | 11 | 5 | 6 | 5 of 8 | 38 to 504 | 6 |
| Closed 94 (300 births) | 1,753 | 1 | 0 | 1 | 1 of 8 | 208 | 1 |

- **The form allows only (0, 2) and (1, 1).** (0, 2) arises when the stage with a = b = 0 and t = 1 forces c ≠ d; (1, 1) when it forces c = d. No (2, 2) can arise in this form.
- **The sets come in bunches.** 771 sets come from 324 writes: 299 on one law at 9/10, 16 on open 94, 8 at 1/2 and 1 on closed 94. A write that ties several names to one bit makes many sets at once. On one law 9/10 seed 0, two writes make 56 of its 148 sets (31 at index 1414 and 25 at index 715).
- **Rates per old write.**
  - Writes making at least one change: one in 27 on one law at 9/10, one in 112 on open 94, one in 489 at 1/2 and one in 1,753 on closed 94.
  - Sets: one per 11, 60, 356 and 1,753 old writes. Closed 94 refuses upper knots wholly on the originals (A468), and one law at 1/2 draws a fresh third half the time. Why the rates differ this much is not tested.
- **The two parts agree.** The one Part 1 set covered by Part 2's form and range, {0, 15, 20, 35} on one law at 1/2 seed 1, is in Part 2's list at the same write, and no other of the 121 is.

**Part 1: when the sampled sets' pairs fell.**

| Stage | Set | Class | Fall knot | Names of the set it holds |
|---|---|---|---|---:|
| One law 1/2 seed 1, name 300 | {0, 15, 20, 35} | (1, 1) | (15, 35, 48) | 2 |
| One law 9/10 seed 6, name 500 | {1, 4, 7, 89} | (2, 2) | (2, 3, 89) | 1 |
| One law 9/10 seed 9, name 600 | {6, 14, 36, 47} | (1, 1) | (25, 46, 117) | 0 |

- **Rechecked:** each has all 16 words on the stage just before its knot and exactly 12 after, with every three-name part free.
- **Of the 242 falls,**
  - 105 are at knots holding two names of the set, 49 at knots holding one, and 88 at knots holding none;
  - 125 are inside the lower: the 94 lower in its stored order, or the first hundred names' growth on a one-law history.
- **The controls held:** the founder fixture reads as two knots, and the advisor's seven-knot stage as one. The Part 2 script never ran its control; the referee ran it as a black box, and it lists both seven-knot sets, class (1, 1), at the seventh knot.

**No larger steps in this form.** The exact rerun keeps every set whose reading the write narrows to one parity, full before or not. It finds only steps from none to two pairs (771) and from one to two (2,089), and none ending at three or four pairs.

**Even and odd pairs never mix.** A four-name set with every part free misses even pairs only (all-equal and the matchings) or odd pairs only (one name against three), for as long as it stays an implied knot. Proof: an even and an odd missing word differ in one or three names. If in one, the three-name part without that name loses both completions of a word. If in three, the first word and the other's complement differ in one, and the complement is missing too by the global flip. The advisor stated it; all 121 sampled sets and all 771 census sets agree. So (0, 2) and (2, 2) are even, and (1, 1) is odd.

**What this says about B394.** B394's worked example has two one-write changes from 16 words to 12, both of class (0, 2) (the referee's truth table):
- **The lower step.** (r, s, c, y) changes at the mark (z, w, m), a knot holding none of its names, through the supplied six-name relation.
- **The closing step.** The target (r, s, h, k) changes at the closing (h, k, y), a knot holding two of its names. Before it, the example implies "h = k and r = s force y = h", this finding's five-name mechanism.

So the law makes B394's (0, 2) table at one write natively, 389 times, in the form of the example's closing step. It does so almost always on long-present names. In none of the 771 were both write names born within five births before the write, as h and k are in the example. In 744 of them the older write name was born more than 100 births earlier, or is an original or start name.

The form of the lower step, a (0, 2) change at a knot holding none of the set's names, is not read by the census. The census also reads only upper births on the 94 tapes, not the lower roster B394 names.
- **Among the 121.** Of the 56 falls of the 28 sampled (0, 2) sets, 31 are at knots holding none of the set's names. Six of those sets lost both pairs at such knots, but at two different knots; on open 94 seed 14, {13, 15, 22, 50} lost them two writes apart.
- **Part 1's one change at such a knot** (seed 9 above) is of class (1, 1).
- **The tied pair.** B394's copy runs through the set's tied pair, and the gate refuses it when a knot already holds that pair with another third. In 111 of the 389 (0, 2) sets the tied pair (c, d) is in no knot at the write. B394 in its own terms (passing one older reading through two newly born names) was not run. A (0, 2) table on four names was already native before this study, but made over two knots.

**The advisor's frozen predictions.**

| Prediction | Credence | Outcome |
|---|---:|---|
| At least one of the 121 at one knot | 0.75 | holds (3) |
| Count at one knot: none / 1–3 / 4–8 / 9 or more | 0.25 / 0.37 / 0.24 / 0.14 | 1–3 |
| No (2, 2) set at one knot | 0.82 | fails (one, at a knot holding one name) |
| Some (1, 1) set at one knot | 0.58 | holds (two) |
| Some (0, 2) set at one knot | 0.50 | fails among the 121; Part 2 has 389 |
| Some (0, 2) set at one knot with all four names present before it | 0.45 | fails among the 121; Part 2 has 389 |
| Some set at one knot only because its youngest name is born there | 0.20 | none |
| At least a quarter of the 242 falls at a knot holding two names of the set | 0.65 | holds (105, 43%) |
| Part 2: a change within the first 100 old writes of an open 94 tape | 0.80 | fails (first at 141) |

*Aside, outside the prediction:* on all 8 one-law 9/10 histories the first change comes within 15 to 98 old writes.

**A sharpening (the referee's).** The five-name fact holds before the write for every (0, 2) set. In 14 of the 9/10 arm's, the four-name fact "c = d force t = a" already holds, so the five-name fact is not always irreducible.

**Seen before the freeze.** The timing pilots on open 94 seed 13 and one law 9/10 seed 0 (to 800 births) had already shown such changes. So existence was not what the run decided; the counts, classes and forms were.

**Not shown.**
- **Sets holding one or no name of the write.** Part 2 does not read them, so its counts are a lower bound on all one-write changes.
- **The six-name form of B394's supplied relation,** with a mark disjoint from the set and a (0, 2) table.
- **Whether a native (0, 2) reading passes through two new names** as B394's construction asks.

**Corrections to the instrument.** Two, both logged.
- Its opening said earlier rosters showed the change only with a supplied six-name premise; the record shows only that its boundary example used one.
- It called Part 2's list exact; one set was missed (above).

[Corrections](../../docs/CORRECTIONS.md)

**Cost.** Part 1 took under a minute. Part 2 took about 17 minutes of one core in all (5 to 11 seconds per 94 tape, 27 to 35 seconds per history at 1/2, 70 to 99 seconds per history at 9/10), run eight at a time.
