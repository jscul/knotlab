# Every native five-name parity set lies in an attachable pattern, so the walk law makes each recur; their closed causes take 14 to 81 names (median 45) and are not patterns themselves

**Each of the 219 native five-name parity sets ("a = b forces x ⊕ y ⊕ z", every part free) lies inside an attachable pattern: its closed cause together with the history writes that bore its names and paid its pairs.** These patterns have 21 to 89 names (median 59). An implied knot is a set the stage constrains as a whole with every part free.
- **So each fact recurs under the walk law.** By the refereed walk-law recurrence theorem, each such fact recurs almost surely on histories that do not stall (the referee's check). The rate is not computed. This holds for every one of the 219, not only for the full-class stages.
- **The closed cause, exactly.** The fewest names of a faithful closed stage that keeps a set's fact range from 14 to 81, median 45. The only set on 16 names or fewer is law A seed 10, {1, 10, 19, 25, 60}: 14 names and 17 knots, least on both counts.
- **The closed cause is not a pattern.** Every closed stage falls into 3 to 53 classes of knots that share no pair. So no closed stage is attachable on any entrance pair: a pattern's writes must each pay a pair already held, which keeps its knots in one class. The bare closed stage is the wrong object for the recurrence question. The writes that join its pieces are elsewhere in the history.

All of this is computed, with no reader; the recurrence is the refereed theorem applied to computed attachability. Refereed (confirmed with fixes; the referee recomputed all 219 sets and computed the exact minima, the classes and the attachable patterns). [Instrument](instrument.md) · [Deviation](deviation.md) · [Analysis](analysis.json) · [Census](closure.py) · [Referee](referee-R1/report.md)

**What the frozen census read.** It took deletion-minimal cores in two fixed orders (the stage's order and reversed), closed each by adding the knots the core constrains, and kept the smaller.
- **Sizes.** 14 to 86 names (median 50), 17 to 141 knots (median 68).
- **The deletion order mattered.** The reversed order gave the smaller closure on 217 of 219; it keeps the earliest causes.
- **Asserted on all 219, both orders:** the closed stage keeps the eight missed words with every part free, and passes the archived reader.
- **The closure rarely acts.** It added knots for only 4 sets in the order kept.
- **Attachability.** On 30 sampled sets, none of up to 10 held pairs tried attached (25 decided; 5 not decided after crashes or timeouts). The referee's class certificate now decides all five, and every other set too: no closed stage is attachable.

**The exact numbers (the referee's).**

| | Deletion-minimal (the frozen census, better of 2 orders) | Exact least names |
|---|---:|---:|
| Smallest / median / largest | 14 / 50 / 86 | 14 / 45 / 81 |
| Sets on 16 names or fewer / 30 or fewer | 1 / 16 | 1 / 20 |
| Median, law A (212 sets) / walk law (7 sets) | 50 / 21 | 45 / 21 |

- **The gap to the minimum.** The census was exact on 61 of 219 sets; the gap is a median of 3 names and at most 21.
- **The law difference rests on 7 walk-law sets from 3 histories,** with no test.
- **The 219 are not independent.** They are 56 pinned parities, so several sets differ in one name.

**The attachable patterns (the referee's).**
- **What they are.** Start from the closed cause and add, until nothing changes, the write that bore each name, the first write holding each paid pair, and every write a prefix forces. Written in the history's order, this is attachable on an entrance pair inside the start knot, for all 219.
- **Sizes.** 21 to 89 names, 36 to 208 writes.
- **Planted.** Three of them, planted after a launch on walk-law exteriors, passed the gate at all 360 writes and kept the fact on the whole stage (9 of 9).

**The deviation.** The frozen script crashed with a solver out-of-memory error at set 58 and lost every row. The rerun ran the same steps, one set per process; its first 58 rows equal the crashed run's printed rows.

**The advisor's frozen prediction.**

| Prediction | Credence | Outcome |
|---|---:|---|
| A closed stage on 14 names or fewer for some set | 0.45 | holds (one, on exactly 14; no other below 19) |
| Its stop: no closed stage on 16 names or fewer | — | not reached |

**Not shown.**
- **The recurrence rate,** and recurrence under law A (the theorem covers the walk law only).
- **The least attachable pattern behind a set.** The referee's patterns are upper bounds.
- **Whether a copy's five-name fact keeps every part free after later writes.**
- **How near a set is to a full parity class.**

**Cost.** The rerun took about 10 minutes on 12 cores.
