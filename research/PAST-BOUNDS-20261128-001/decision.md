# Past the census bounds: one start in 16,981 gives an odd closing-knot selection where no set of knots does

Epic `PAST-BOUNDS-20261128-001`, at the owner's go-ahead ("sure, let's do 1") on a direction proposed after the clock
study's referee. Design, frozen predictions, review and results: [README.md](README.md); code
[pastbounds.py](pastbounds.py); outputs [summary.json](summary.json), [gates.json](gates.json) and
[rows.jsonl.gz](rows.jsonl.gz). Exhaustive over every five-knot start with 12, 13 and 14 distinctions; one vote per
start up to relabelling. Independent referee pending (brief in `referee-R1/`).

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — how often the closing knot's pairs close odd where no set of knots does, past the census bounds | **Status:** Successful | All gates hold; P1 and P2 hold; referee pending |
| Local direction — a selection read off growth's record | Retire | Through fourteen distinctions at five knots it adds one closure, the hand-built witness, and nothing at later rounds |
| Broader exploration — the readers' games on growth's closures | Known alternatives | The odd product of commuting checks is carried by a set of knots or supplied by a choice among birth choices, with one exception known |
| Long-term goal — G18 Comparing growth laws | Capability gained | At round 1 the question is settled by a case argument on the newborn's parents; past the bound the exception is unique |

The study enumerated every five-knot start with 13 or 14 distinctions (16,981 up to relabelling) and grew each under the
unchanged law. At round 1 a case argument on the number of the newborn's parents settles the question by hand. The
closing knot's pairs can close odd where no set of knots does only when the newborn meets all five start knots and
the start has an even number of distinctions. The run confirms it at every round-1 closure.

The exception occurs once: at the clock referee's witness, a ring of five with two doubled meetings and one loose
distinction at each knot. Of the four 14-distinction targets whose newborn meets all five, only the witness's selection
commutes. At later rounds the selection never commutes (292 target closures). The eligible-partner reading, found
after the clock study's run, closes odd at no target past the bounds. Under one vote per five-knot start, about 0.1% of
the 14-distinction targets have an odd closing-knot selection and none of the 13-distinction ones.

**Next step:** Research directions — #1 recommended; the choice is put to the owner

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Back to a native line: G1 Space from a law, idle since 21 November | 3/3 — Barrier | 1/3 — Stated | Reread G1's open question and the readers line's findings (crossing parity, outerplanarity obstructions, the starts' bounds) → a bounded test | Alternative · recommended |
| 2 | Prove P1 by hand: at a later closure the closing knot's pairs never commute | 1/3 — Incremental | 2/3 — Testable | Work out item 3 of the clock study for a newborn with an earlier newborn among its parents → a proof, or a start that breaks it | Alternative · deferred |
| 3 | Four-knot starts past the bound (13 and 14 distinctions), where odd meeting counts are allowed | 1/3 — Incremental | 3/3 — Ready | Enumerate and grow → the count, which the parity argument predicts at odd D | Alternative · deferred |
| 4 | Credit check for the readers line: Kleitman; Conway–Gordon and Sachs; Chartrand–Harary; Burger–Harborth; the quadrangulation catalogues | 1/3 — Incremental | 3/3 — Ready | Read the works → credit lines | Alternative · deferred |

1. **Payoff 3/3:** G1 is the central goal and has been idle for a week. The readers line now ends with three crisp facts:
   - the sign is a crossing parity;
   - the pattern carries it only through the outerplanarity obstructions;
   - growth's record supplies it once past the bounds.

   **Concreteness 1/3** until reread.
2. **Payoff 1/3:** it would turn P1's 292 closures into a theorem. **Concreteness 2/3.**
3. **Payoff 1/3.** **Concreteness 3/3.**
4. **Payoff 1/3.** **Concreteness 3/3.**

**STOP** on the selection line: past the bound at five knots, the record adds one closure, and nothing at later rounds.
The owner is present, so the pivot to G1 is put to the owner rather than taken by default.

**Corrections:** none from this study. The reviewer's blocking finding (the round-1 parts of P1 and P2 provable by
hand) was adopted before the freeze.

**Goals:** G18 gets a "capability gained" checkpoint row. No goal changed.

**Assumptions:** none new. A320 (the closing knot's pairs) gets a history line.

**Scaffolds:** the five-knot limit and the two sizes are a chosen part of the start space past the census, stated as
such. The eligible-partner reading was measured, not adopted.

**Basket:** `BOTH-LONG-20261126-001#1` (3/3, 3/3), `VALUE-CHANGE-20261126-001#1` (3/3, 3/3) and B239 (3/3, 2/3).
None was taken, for the reasons recorded before:
- the first belongs to the layer line;
- the second appears answered by the third-reader study;
- the third is an older selected study.

This study took no existing row; its direction was proposed after the clock study's referee and chosen by the owner.

**Advisor:** unavailable (Fable 5.2 returned a usage limit; logged). An independent reviewer checked the design before
the freeze. Its blocking finding was that the round-1 parts of P1 and P2 can be proved by hand: a case argument on the
newborn's parents, now item 3, with two 13-distinction fixtures. It also found these, all fixed:
- the subset cut at closures above twelve knots, replaced by a full subset transform;
- one-directional gates;
- an ungated reading;
- the description of A3;
- the scope's wording.

## What was found

- **Gates.**
  - The census's 3,772 five-knot starts with twelve distinctions are reproduced start for start, and their 872
    closures' verdicts equal the archived rows.
  - The witness closes as built.
  - Item 3 holds at every round-1 closure, and its two fixtures behave as argued.
  - Every round-1 closure has one birth.
- **P1.** No later closure with K odd and no odd set: K never commutes at the 292 later target closures.
- **P2.** None at 13 distinctions.
- **P3.**

  | D | Targets | K closes odd there |
  | --- | --- | --- |
  | 12 | 546 | 0 |
  | 13 | 868 | 0 |
  | 14 | 1,056 | 1 (the witness) |

## Intuitions (exact links, not evidence)

- **The exception needs the law's two group conditions met together, so it is rare.** The witness needs one birth to
  join all five start knots. That takes every two of them to meet a common knot, the pair condition, while no knot
  meets all of them. It also needs every meeting count even, for the closing knot's pairs to commute, and an odd
  number of meetings, for the sign. A ring of five meets the parity conditions but fails the pair condition. Two doubled
  chords at one knot repair the pair condition without breaking parity, at a cost of four distinctions. The cheapest
  test is direction 3: at four knots the parity condition differs.
