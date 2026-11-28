# Past the census bounds: one start in 16,981 gives an odd closing-knot selection where no set of knots does

> **Referee report R1, 28 November 2026: confirmed with fixes, one Block** ([the report](referee-R1/report.md)). All 20,753
> rows reproduce, the round-1 argument holds (with its premises stated), and P1 holds (K never commutes at the 292
> later targets). Read this record with these corrections (logged in `docs/CORRECTIONS.md`):
> - **Block: the uniqueness belongs to K, not to growth's record.** In this capped five-knot census the closing knot's
>   pairs give an odd product at one target. Other fixed readings of the same record give odd products at further
>   targets: selecting the pairs whose two distinctions have equal numbers of eligible partners in their decision round
>   closes odd at two other 14-distinction targets (where K fails to commute), and selecting the pairs whose counts are
>   four and five closes odd at three 13-distinction targets. Each passes in all 720 orders with no odd whole choice.
>   They were found during review.
> - **Narrowing: scope and weighting.** Under ordinary parity growth through four rounds with a forty-knot cap, K closes
>   odd at one of 16,981 five-knot starts with 13 or 14 distinctions (one vote per start up to relabelling), one of 1,056
>   targets at fourteen; with one vote per labelling it is 60 of 111,180. At sixteen distinctions another start (the
>   witness with two more shared distinctions) gives a target, so "through fourteen" is a bound of the census.
> - **Narrowing: premises.** At thirteen, 105 of the 252 starts with four-parent loose counts pass the pair condition,
>   63 also pass the veto, and exactly (α) and (β) have commuting K. Item 3 restricts an odd round-1 target to an
>   all-five birth at even size; the census finds one through fourteen.
> - **Not a block.** The forty-knot cap cut 16, 20 and 25 growths at 12, 13 and 14 distinctions. Target counts by
>   round are 501/44/1, 759/103/6 and 873/168/15.


Epic `PAST-BOUNDS-20261128-001`, at the owner's go-ahead ("sure, let's do 1") on a direction proposed after the clock
study's referee. Design, frozen predictions, review and results: [README.md](README.md); code
[pastbounds.py](pastbounds.py); outputs [summary.json](summary.json), [gates.json](gates.json) and
[rows.jsonl.gz](rows.jsonl.gz). Exhaustive over every five-knot start with 12, 13 and 14 distinctions; one vote per
start up to relabelling. Refereed (R1, confirmed with fixes, one Block; [report](referee-R1/report.md)).

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — how often the closing knot's pairs close odd where no set of knots does, past the census bounds | **Status:** Successful | All gates hold; P1 and P2 hold; refereed (R1: confirmed with fixes, one Block on the record-wide attribution) |
| Local direction — the closing knot's pairs past the bound | Retire | Through fourteen distinctions at five knots K adds one closure, the hand-built witness, and nothing at later rounds; other readings of the record add more (R1) |
| Broader exploration — the readers' games on growth's closures | Known alternatives | Under K the odd product is carried by a set of knots or supplied by a choice among birth choices, with one exception in this census; other fixed readings give further exceptions (R1) |
| Long-term goal — G18 Comparing growth laws | Capability gained | Item 3 restricts an odd round-1 target to an all-five birth at even size; the census finds one such K target through fourteen (R1) |

The study enumerated every five-knot start with 13 or 14 distinctions (16,981 up to relabelling) and grew each under the
unchanged law. At round 1 a case argument on the number of the newborn's parents (item 3) restricts an odd round-one
target to an all-five birth at even size: the closing knot's pairs can close odd where no set of knots does only when
the newborn meets all five start knots and the start has an even number of distinctions. The run confirms the
restriction at every round-1 closure, and the census finds one such target through fourteen (R1).

In this capped census the exception occurs once: at the clock referee's witness, a ring of five with two doubled meetings and one loose
distinction at each knot. Of the four 14-distinction targets whose newborn meets all five, only the witness's selection
commutes. At later rounds the selection never commutes (292 target closures). The eligible-partner reading, found
after the clock study's run, closes odd at no target past the bounds. Under ordinary parity growth through four rounds
with a forty-knot cap, K closes odd at one of 16,981 five-knot starts with 13 or 14 distinctions, counting each start up
to relabelling once; that start is one of 1,056 targets at fourteen distinctions (60 of 111,180 with one vote per
labelling). Other fixed readings of the same record give odd products at further targets (R1).

**Next step:** Research directions — #1 recommended; the choice is put to the owner

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Back to a native line: G1 Space from a law, idle since 21 November | 3/3 — Barrier | 1/3 — Stated | Reread G1's open question and the readers line's findings (crossing parity, outerplanarity obstructions, the starts' bounds) → a bounded test | Alternative · recommended |
| 2 | Test whether K must fail commutation at later closures (R1's wording) | 1/3 — Incremental | 2/3 — Testable | Work out item 3 of the clock study for a newborn with an earlier newborn among its parents → a proof, or a start that breaks it | Alternative · deferred |
| 3 | Four-knot starts past the bound (13 and 14 distinctions), where odd meeting counts are allowed | 1/3 — Incremental | 3/3 — Ready | Enumerate and grow; with four start knots an odd first-round K already has an odd whole-choice set, so a target hit would have to occur later (R1) | Alternative · deferred |
| 4 | Credit check for the readers line: Kleitman; Conway–Gordon and Sachs; Chartrand–Harary; Burger–Harborth; the quadrangulation catalogues | 1/3 — Incremental | 3/3 — Ready | Read the works → credit lines | Alternative · deferred |
| 5 | Which fixed readings of growth's record close odd where no set of knots does (R1's equal-count and four-and-five readings) | 1/3 — Incremental | 2/3 — Testable | Enumerate the relabelling-invariant readings by decision-round counts and rounds → a class that never closes odd, or one more witness | Alternative · deferred (found in review) |

1. **Payoff 3/3:** G1 is the central goal and has been idle for a week. The readers line now ends with three crisp facts:
   - the sign is a crossing parity;
   - the pattern carries it only through the outerplanarity obstructions;
   - in this capped five-knot census the closing knot's pairs give an odd product at one target, and other fixed
     readings of the same record give odd products at further targets (R1).

   **Concreteness 1/3** until reread.
2. **Payoff 1/3:** it would turn P1's 292 closures into a theorem. **Concreteness 2/3.**
3. **Payoff 1/3.** **Concreteness 3/3.**
4. **Payoff 1/3.** **Concreteness 3/3.**
5. **Payoff 1/3:** a classification would say which selections the record supplies; it bears on the readers line, not
   on G1. **Concreteness 2/3:** the referee's two readings are the first members.

**STOP** on the closing-knot selection line: past the bound at five knots K adds one closure in this capped census, and
nothing at later rounds. Other fixed readings of the record add further closures (R1), so the line is closed for K, not
for every reading (direction 5).
The owner is present, so the pivot to G1 is put to the owner rather than taken by default.

**Corrections:** the referee (R1) found one Block, three narrowings and one not-a-block (logged in
`docs/CORRECTIONS.md`; the notice at the top). Block: the uniqueness is K's, not growth's record's. Narrowings: the
census's caps and weighting, item 3's premises, A320's rationale. Not a block: the cap cuts and round splits, now
reported. Before the freeze, the reviewer's blocking finding (the round-1 parts of P1 and P2 provable by hand) was
adopted.

**Goals:** G18 gets a "capability gained" checkpoint row, worded for K and the census (R1). No goal changed.

**Assumptions:** none new. A320 (the closing knot's pairs) gets a history line, and its rationale is corrected (R1).

**Scaffolds:** the five-knot limit and the two sizes are a chosen part of the start space past the census, stated as
such. The eligible-partner reading was measured, not adopted. K and the comparison readings each select eligible pairs
by a supplied rule, and the caps and weighting determine the reported frequency (R1).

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

  Round-one/two/three target counts are 501/44/1, 759/103/6 and 873/168/15 respectively. Every commuting target K
  occurs in round one (R1).

## Intuitions (exact links, not evidence)

- **The exception needs the law's two group conditions met together.** One of the four fourteen-distinction targets
  whose newborn meets all five start knots has commuting K under this weighting (R1). The witness needs one birth to
  join all five start knots. That takes every two of them to meet a common knot, the pair condition, while no knot
  meets all of them. It also needs every meeting count even, for the closing knot's pairs to commute, and an odd
  number of meetings, for the sign. A ring of five meets the parity conditions but fails the pair condition. Two doubled
  chords at one knot repair the pair condition without breaking parity, at a cost of four distinctions. The cheapest
  test is direction 3: at four knots the parity condition differs.
