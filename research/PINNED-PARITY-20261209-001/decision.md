# Which parities does a stage force once one pair is pinned?

## Final report as sent

**On all 16 histories, some pinned pair of the first hundred names forces a parity wider than single names and tied pairs (2,610 of 158,400 pins). 56 of these parities are held by the whole set only: "a = b (or a ≠ b) forces x ⊕ y ⊕ z", with every four-name part free.** An implied knot is a set the stage constrains as a whole with every part free.
- **The 56.** They are 219 distinct five-name sets: 52 parities under law A on 7 of 8 histories, 4 under the walk law on 3 of 8.
- **Their kind.** They are the five-name form of the parity-check kind, met once before by sampling. None was made by one write: each was assembled over 2 to 4 births.
- **The rest.** Most wider parities on six or more names are made of their parts (1,637 of 1,655 graded sets). On five names, 23% of graded sets are not.

Computed, refereed (confirmed with fixes; the referee recomputed all 158,400 pins and matched every one). [Finding](finding.md) · [Frozen instrument](instrument.md) · [Deviation](deviation.md) · [Referee](referee-R1/report.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · parities forced under one pin, no reader | **Status:** Successful · computed, refereed (confirmed with fixes) | Wider parities on every history; 56 held by the whole only |
| Local direction · facts read from the states | Continue | A new exact census of the parity-check kind |
| Broader exploration · something new going up | Capability gained, early names | The five-name parity check is common on the first hundred names; whether it forms higher up is unread (name 600 cut) |
| G18 · how newness compounds; G17 · typical and rare meeting patterns | Capability gained (computed) | A choice with one exclusive-or condition still open is a native kind, made over several births |

**What was run.** Every pair of names 0 to 99 at name 200, on 8 law-A and 8 walk-law histories at 9/10, pinned equal and unequal. The forced space was computed exactly, each wider parity graded, and the negative control run on each positive pin. Name 600 was cut for time.

[Census](pinned.py) · [Tallies](analyze_pp.py) · [Brute-force control](control_bruteforce.py)

**The frozen predictions.**
- **Held:** a positive pin on 16 of 16 histories; least width 3; some of least width 4; more under a = b; the assertions.
- **Failed:** every least-width set implied by its parts (378 graded sets are not); largest extra at most 3 (16).
- **Occurred though given 0.04:** a set of width 3 or more with every part free.

**Next step:** Research directions. The owner picks.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Births and least closed stage of the held-by-the-whole sets and the other not-implied sets | 3/3 | 3/3 | Regrade the 378 (and the 219); date each missed pair's fall and the write that made it; take a least set of knots, close it, run the gate and the order search → all dated; drop the pattern route if no closed stage under 25 names | Alternative · deferred |
| 2 | The exact search on the five-name kind, to 10 names (then a six-name full class) | 3/3 | 3/3 | The parity-stage encoding with five names and the 24 allowed words, four sign classes, n = 6 to 10 → the first stage found, or n = 10 | Alternative · deferred |
| 3 | B1 re-read: rounds of case analysis and least sets of knots | 2/3 | 3/3 | Report the 748 of 778; mend the stored value; one round of case analysis with propagation per forced fact; least sets on the 31 passing writes and 31 matched others → that sample, no further recursion designs | Alternative · deferred |
| 4 | Pins on later names at names 400 and 600, by sample | 2/3 | 3/3 | 1,000 sampled pins per history in names 100–199 at name 400 and 300–399 at 600, the held-by-the-whole sets re-read at 600 (about 7 core-hours) → one pass | Alternative · deferred |
| 5 | The exact search further: lazy clauses and a seeded search | 2/3 | 2/3 | Add completion clauses lazily, time n = 10 against 634 s; seed with one equal-pin and one unequal-pin pattern from #1 or #2 → n = 12, or an hour a cell | Alternative · deferred |

These directions and ratings are the advisor's (Fable 5.2, extra-high effort, read from the three studies' files), written for all three closes. My checks:
- **Its count of not-implied sets holds.** The referee independently gives 378 graded sets not implied by their parts, and 56 parities (219 sets) held by the whole only, against the frozen grading's 33. The finding now reports both.
- **"Old kind, early names" holds.** The five-name form is the kinds study's open 94 seed 11 check, and all 219 sets are dated over 2 to 4 births, none at one write (the referee's table). New here is the exact count, and the reading as a choice with one exclusive-or condition still open: (a ⊕ b = α) ∨ (a ⊕ x ⊕ y ⊕ z = β).
- **Its per-history contrast (law A more than the walk law, rank sum about 0.01) is after the fact** and on one read, unmatched for density. It is not a result.
- **The closure lemma and "a full class is two of the 33's kind" are by hand,** unverified. The second is cheap to assert in any rerun (#1, #2).
- **B1: "one-knot propagation never reaches the third on 748 of 778" and the open-label artefacts** agree with the B1 referee's findings, now folded in. #3 is the cheap mend.
- **Where I differ.** I would take #2 first. It answers the "strongest small" question exactly, with code already built and checked. #1 dates the sets, and the referee has already dated the falls of all 219.

**Corrections:** None to published records. The draft's "33" and "almost all implied" were narrowed before publication on the referee's report.
**Goals:** G18 and G17 checkpoint.
**Assumptions:** None new. The pinned window and the read are reading choices within the census scaffold A480's kind.

**Scaffolds:**
- **The window (names 0 to 99) and the read (name 200).** The 56 parities are about the model on those names: exact for every pin read.
- **The grading's choices** (one name per tied class, four parities per pin). These are about the scaffold; the referee's full enumeration replaces them.
- **What should replace them.** Pins on later names (#4).

**Advisor:** Fable 5.2 designed the census's checks before the freeze (W and least width by classes, grading, the negative control, the control stage) and set the predictions. At the close it pressed the counts, gave the Res(⊕) link and wrote the directions. [Hivemind](../../docs/ADVISOR_HIVEMIND.md)
