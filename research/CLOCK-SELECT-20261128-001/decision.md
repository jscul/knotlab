# The closing knot's pairs as the selection: growth's record picks no odd product where no set of knots carries one

Epic `CLOCK-SELECT-20261128-001`, at the owner's go-ahead ("Yes, let's do 1") on direction 1 of the whole-choice study.
Design, frozen predictions, review and results: [README.md](README.md); code [clockselect.py](clockselect.py);
outputs [summary.json](summary.json), [gates.json](gates.json) and [rows.jsonl.gz](rows.jsonl.gz). One vote per
closure. Independent referee pending (brief in `referee-R1/`).

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — whether the closing knot's pairs supply an odd product at the 986 closures with no odd whole-choice set | **Status:** Successful | All gates hold; P1 holds with no case to test (K closes odd at none of the 986); referee pending |
| Local direction — a selection drawn from growth's record of rounds | Retire | Within the rounds there is one reading (A320). It commutes at 74 of the 986, always even, and closes odd only where a set of knots already does (7 closures) |
| Broader exploration — the readers' games on growth's closures | Known alternatives | At the 986 the odd product of commuting checks stays a choice among birth choices; the configuration that would let the record supply it is barred by the join rule |
| Long-term goal — G18 Comparing growth laws | Capability gained | The join rule's pair condition (every two knots of a group meet a common knot) is located as what keeps growth from making the closure where its record would select an odd product |

The selection read off growth's record is the closing knot's pairs: the eligible pairs that include a distinction
completed in the closing round. The other reading of the rounds coincides with it (item 1). At round 1 it is the
closure's whole choice minus the start knots'.
- **By hand:** where the newborn meets every start knot, it commutes exactly when every start knot's meeting count has
  one parity, and it then closes with the parity of the start's meeting count. So a ring of n closed by a knot meeting
  all n gives an odd product exactly when n is odd.
- **In the census closures:** it commutes at 160, all round 1, and closes odd at 7, all where a set of knots already
  closes odd. At the 986 it commutes 74 times and always closes even.
- **The configuration that would have worked** is a ring of five with one loose distinction at each knot (census start
  2408). It stalls: the join rule cannot make the five knots one group, because neighbouring ring knots meet no common
  knot.

**Next step:** Research directions — #1 recommended; awaiting the owner's choice between #1 and #2

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | The join rule's pair condition as the bar: under a law that drops only "every two knots of a group meet a common knot" (keeping the common-knot veto and the rest), does census start 2408 close by one birth meeting all five, and at which census starts does the closing knot's pairs then close odd where no set of knots does? A comparison of growth laws (G18) | 2/3 — Substantial | 3/3 — Ready | Grow the census starts under the variant → odd closing-knot selections at closures with no odd whole-choice set, or none | Alternative · recommended |
| 2 | Back to a native line: G1 Space from a law, idle since 21 November | 3/3 — Barrier | 1/3 — Stated | Reread G1's open question → a bounded test | Alternative · deferred |
| 3 | Read the record beyond the rounds (A320's challenge): the births' parents, the order of births | 1/3 — Incremental | 2/3 — Testable | At round 1 a closure has one birth, so only later closures could differ → their counts | Alternative · deferred |
| 4 | Credit check: Kleitman; Conway–Gordon and Sachs; Chartrand–Harary; Burger–Harborth | 1/3 — Incremental | 3/3 — Ready | Read the works → credit lines | Alternative · deferred |

1. **Payoff 2/3:** it would name the law feature that decides whether growth's record can select the readers'
   contradiction. The candidate is the pair condition that kept census starts 6830 and 2408 from their missing births.
   **Concreteness 3/3:** the variant is one condition removed, and the measure is this study's. It changes a growth law,
   which this program's G18 compares.
2. **Payoff 3/3**, **Concreteness 1/3**, as before. This is the standing 3/3 direction at a STOP.
3. **Payoff 1/3:** later closures are 106 of 1,819.
4. **Payoff 1/3**, **Concreteness 3/3.**

**STOP** on the local direction: within the record of rounds there is one reading, and it supplies nothing new. The
owner is present, so the choice between a law comparison (#1) and G1 (#2) is put to the owner rather than taken by
default.

**Corrections:** none from this study. The reviewer's three blocking findings were fixed before the freeze.

**Goals:** G18 gets a "capability gained" checkpoint row. No goal changed.

**Assumptions:** A320 (the closing knot's pairs as a selection, scaffold) gets its tested history line.

**Scaffolds:** A320 is the reading tested. Within the rounds it has no alternative (item 1), so it is reported as the
only reading of the rounds, not as a result about every reading of the record.

**Basket:** `BOTH-LONG-20261126-001#1` (3/3, 3/3), `VALUE-CHANGE-20261126-001#1` (3/3, 3/3) and B239 (3/3, 2/3).
None was taken, for the reasons recorded before:
- the first belongs to the layer line;
- the second appears answered by the third-reader study;
- the third is an older selected study.

This study took `NATIVE-CARRY-20261128-001#1`.

**Advisor:** unavailable (Fable 5.2 returned a usage limit; logged). An independent reviewer checked the design before
the freeze and found three blocking problems:
- the draft's item 4 was false;
- the two readings of the rounds were one;
- a hand-built ring of five contradicted the draft's reasoning for P1.

All were fixed, and P1 was restated before the freeze.

## What was found

- **Gates.**
  - Nothing is born in the closing round.
  - The decision-round reading equals K at all 106 later closures.
  - Every round-1 closure has one birth, and its unheld pairs split into K and the start knots' whole choice.
  - The natural rule's 145 and 53 reproduce.
  - Additivity, item 3's counts and item 4's condition and sign hold everywhere tested.
- **P1** holds with no case: K closes odd at none of the 986.
- **P2.**
  - **Census closures:** K commutes at 160 (all round 1) and closes odd at 7, all where a set of knots already closes
    odd. At the 986 it commutes at 74, all even. At later closures it never commutes.
  - **Samples:** K closes odd nowhere.
  - **Census start 2408** stalls before any birth.

## Intuitions (exact links, not evidence)

- **The record follows the birth order, and the join rule fixes which orders exist.** A knot meeting every knot of a ring
  of five carries the ring's odd product in its own pairs exactly when it is the newborn (item 4). It does not when the
  newborn is on the ring (census start 5088). Growth makes only the second, because a newborn's parents must pairwise
  meet a common knot. So the rule that orders births is what keeps the contradiction out of growth's record. The
  cheapest test is direction 1's variant law.
