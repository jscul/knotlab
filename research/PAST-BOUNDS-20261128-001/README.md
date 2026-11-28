# Past the census bounds: where do the closing knot's pairs close odd while no set of knots does?

Epic `PAST-BOUNDS-20261128-001`, under G18 Comparing growth laws, at the owner's go-ahead ("sure, let's do 1") on a
direction proposed after the clock study's referee. Design and predictions frozen before the run, after a review
(section "Review before the freeze"). The witness and the reviewer's two fixtures, single starts checked by hand, had been
seen. Results follow in sections of their own; nothing above them changes except by a dated notice. The canonical K1–K3
test, the growth law, the birth rule (A314) and the readings A318 and A320 are unchanged.

## The question

The closing knot's pairs (K, A320) are the eligible pairs that include a distinction completed in the closing round.
They close odd at none of the 986 odd-attaining census closures with no odd whole-choice set. The census allows at most
twelve distinctions. The clock study's referee built a five-knot start with fourteen distinctions that ordinary growth
closes, with K odd and no set of knots holding an odd whole choice.

This study passes only the distinction bound, and only for five-knot starts: every five-knot start with 13 or 14
distinctions, under the unchanged law. Among their closures that attain odd with no odd whole-choice set, it asks where
K closes odd (one vote per start up to relabelling). Three-knot starts cannot exceed twelve distinctions under these rules.
Four-knot starts at 13 and 14 are not run; their parity differs, since odd meeting counts are allowed with four knots.

## Argued by hand (each checked in the run)

1. **With the newborn meeting all five start knots: odd only at even D.** A round-1 closure has one birth (A3, the
   commutation-at-birth study's argument, whose hypotheses hold here; the count is checked), and each parent gives it one
   distinction.
   - If the newborn meets all five start knots, a start of D distinctions has five loose distinctions and D − 5 start
     meetings.
   - By the clock study's item 4, K then commutes only when every start knot's meeting count has one parity, and with
     five knots that parity must be even. Where K commutes there, it closes odd exactly when D is even.
2. **The witness.** The clock referee's start is a ring of five (in the archived numbering 0–1–3–4–2), with knot 0 sharing
   two distinctions with each of knots 3 and 4, and one loose distinction at every knot.
   - Every two of the five knots meet a common knot, so one birth meets all five.
   - Every meeting count is even, and there are 9 start meetings, so K closes odd.
   - No set of knots has an odd whole choice (all 64 checked).
3. **At round 1 the question is restricted by hand (the reviewer's argument).** At a round-1 closure of a five-knot
   start whose birth has k parents, K closes odd at a closure with no odd whole-choice set only when k = 5 and D is even:
   - **k = 1 or 2:** a commuting K closes even.
   - **k = 3:** assume K commutes (R1). Each non-parent meets every parent with its own parity. Odd parity would mean meeting all three parents,
     which the common-knot veto bars. The sign is then the common parity of the three parent–parent meetings: odd only
     when they meet once each. Then the newborn and its parents are four mutually meeting knots, an odd whole-choice
     set.
   - **k = 4, one non-parent:** where K commutes it closes with D's parity. At thirteen distinctions the pair condition
     leaves 105 of the 252 starts with these loose counts. Of the 63 also passing the veto, exactly (α) and (β) have
     commuting K (R1), and each has an odd whole-choice set:
     - (α): the newborn with three parents is four mutually meeting knots;
     - (β): the whole closure's choice commutes, so by the clock study's additivity either it or the start knots' whole
       choice closes odd.
   - **k = 5:** item 1.

   So item 3 restricts an odd round-one target to an all-five birth at even size; the census finds one such target
   through fourteen (R1). The open question is the later closures.

## Population and weighting

- **Starts.** Every five-knot start with exactly D distinctions, D = 12, 13 and 14, under the census's other rules:
  - one or two shared distinctions on each meeting pair of knots, on a connected set of pairs;
  - zero to two loose distinctions at a knot;
  - at least three places at every knot.

  One vote per start up to relabelling, as in the census. D = 12 is the census's own five-knot starts (3,772), read
  again as a gate. There are 6,854 at 13 and 10,127 at 14, counts measured while timing.
- **Growth.** Ordinary parity growth, four rounds and forty knots, as the census.
- **At every closure:**
  - whether some birth choice closes odd (the literature's span test over the pairs' columns, A314);
  - every set of knots' whole choice, by a subset transform over all subsets with no cut, giving the category: odd
    minimal set, only nonminimal odd sets, or none;
  - K, whether it commutes and its sign;
  - the clock referee's eligible-partner reading: a pair fails when its two distinctions have different numbers of
    eligible partners decided in its decision round. It is measured only; it was found after that study's run and has
    no predictive status here.

## Prior work in the program

`python3 -B scripts/track.py objects "closing knot pairs past the census bounds thirteen fourteen distinctions five-knot starts" --until 2026-11-28 --exclude PAST-BOUNDS-20261128-001`

- `CLOCK-SELECT-20261128-001` and its referee — K, A320, items 3 and 4, additivity, the 14-distinction witness and the
  eligible-partner reading.
- `NATIVE-CARRY-20261128-001` and its referee — whole-choice sets and the categories. Its referee's subset transform is
  the method of the full read here, rewritten.
- `LOCAL-COMMUTE-20261127-001` — A314, A3 and the odd-attainment test.
- `EVEN-ORIENT-20261127-001` and its referee — the census starts' bound of twelve distinctions as what keeps the six-pair
  kinds out (each needs thirteen); the same move past the bounds.
- `FORBID-EDITS-20261126-001` — the census's start rules and the engine wrapper.
- `SETTLE-BOUND-20261126-001` and `LOOK-ALIKE-20261126-001` — unrelated objects matched on the words "start" and "knot"
  (a bound on when a local reader's view settles; which grown starts look alike to a local reader).

## Predictions (frozen)

| # | Prediction | Fails when |
| --- | --- | --- |
| G | Gates:<br>(i) the enumeration is the census's 3,772 five-knot starts with twelve distinctions, start for start;<br>(ii) at twelve distinctions the closures are the census's 872 (811 of round 1, 60 of round 2, 1 of round 3) and every verdict (odd attainment, whole-choice category, K) equals the archived rows;<br>(iii) the witness is enumerated at fourteen, closes in round 1 by one birth meeting all five, attains odd, has no odd whole-choice set, and its K commutes and closes odd;<br>(iv) the clock study's items 3 and 4 hold wherever defined (one-birth round-1 closures with K nonempty);<br>(v) at twelve distinctions the eligible-partner reading closes odd at exactly census starts 6797 and 7055 among the target closures, and commutes at 22;<br>(vi) item 3 here: at every round-1 closure of 13 or 14 distinctions where K closes odd, an odd whole-choice set exists, or one birth meets all five start knots and D is even; the reviewer's two starts (α) and (β) close with K odd and an odd whole-choice set;<br>(vii) one birth at every round-1 closure. | any gate fails |
| P1 | At no closure of a later round grown from a 13- or 14-distinction start, where birth choices attain odd and no set of knots has an odd whole choice, do the closing knot's pairs commute and close odd. | one such closure |
| P2 | A consequence, scored and reported as such: no closure with K odd and no odd whole-choice set at 13 distinctions (item 3 at round 1, P1 at later rounds). | — |
| P3 | Measured, not predicted, for D = 12, 13 and 14:<br>• starts, closures by round, odd-attaining closures by category;<br>• the target closures split by round and by whether the newborn meets every start knot, each with K's commuting and odd counts;<br>• the eligible-partner reading's count among the targets;<br>• round-1 closures with more than one birth. | — |

**Why P1.**
- It is a judgment. At the census's 106 later closures K never commuted.
- At a later closure K's pairs reach through earlier newborns, whose distinctions go one to each later birth. I expect
  the counts of item 3 of the clock study to break there as they did in the census.

## Scaffolds

No new scaffold.
- K is A320, refereed.
- The five-knot limit and the two new sizes are a chosen part of the start space past the census, stated as such.
- The eligible-partner reading is measured, not adopted.

## Compute

The enumeration-order first 302 starts per size were timed: enumerating the three sizes takes about 340 s, and the
subset transform read all 1,819 census closures in 3.5 s. The whole run is estimated at about eight minutes, under a
4 GiB cap with one thread, registered in `docs/LONG_RUNNING.md`.

## Review before the freeze

The advisor was unavailable (a usage limit; logged). An independent reviewer read the design and code, reasoned by
hand, and checked only the witness, the enumerator at smaller sizes, and every reading on census closures outside the
gate population. Its findings and what changed:

1. **Blocking: the round-1 parts of P1 and P2 can be proved by hand.** The case argument on the number of parents is now
   item 3, a gate with its two 13-distinction fixtures. P1 is restated as a claim about later closures, the only part
   left open. The draft's expectation that four-parent closures "fail or close even" was wrong: they close with D's
   parity and are excluded by odd whole-choice sets.
2. **Should fix.**
   - **P2** is now reported as a consequence.
   - **The twelve-knot subset cut** touched P1's only remaining falsifiers. Every subset is now read by a subset transform
     after the whole-choice referee's method, checked against that referee's categories on all 1,819 census closures with
     no disagreement.
   - **Gates (i) and (ii)** now check both directions.
   - **The eligible-partner reading** has a gate.
   - **A3** is described as the commutation-at-birth study's argument.
   - **Item 1** states its condition.
   - **P3** splits the targets by round and by the newborn.
   - **The scope** names only the distinction bound for five-knot starts; three-knot starts cannot pass it, and four-knot
     starts are not run.
3. **Notes adopted.**
   - The witness gate asserts its round, its single birth and its newborn.
   - Item 2's veto is vacuous for a group of all five.
   - The prefix and the counts are worded as measured.
   - The literature's span test is marked.
   - The weighting is stated in the question.

## Results (28 November)

> **Refereed (R1, confirmed with fixes, one Block; [report](referee-R1/report.md)).** Corrections in full at the top of
> [the decision](decision.md):
> - **Block:** the uniqueness is K's; other fixed readings of the record give odd products at further targets.
> - The counts are bounded by the caps and the weighting, and at sixteen distinctions another start gives a target.
> - The forty-knot cap cut 16, 20 and 25 growths at 12, 13 and 14 distinctions.
> - Target counts by round are 501/44/1, 759/103/6 and 873/168/15. Every commuting target K occurs in round one.

The run took 352 seconds under a 4 GiB cap with one thread (unit `past-bounds-run`, peak 127 MiB). All starts were
processed; the forty-knot cap cut 16, 20 and 25 growths at 12, 13 and 14 distinctions (R1). Outputs:
[summary](summary.json), [gates](gates.json) and [rows](rows.jsonl.gz). One vote per five-knot start up to relabelling.

| # | Verdict | Count |
| --- | --- | --- |
| G | holds | (i) The enumeration is the census's 3,772 five-knot starts with twelve distinctions, start for start. (ii) Their 872 closures (811, 60 and 1 by round) and every verdict equal the archived census rows. (iii) The witness is enumerated at fourteen, closes in round 1 by one birth meeting all five, attains odd, has no odd whole-choice set, and its 27 closing-knot pairs commute and close odd. (iv) The clock study's items 3 and 4 hold wherever defined. (v) The eligible-partner reading at twelve closes odd at exactly census starts 6797 and 7055, commuting at 22. (vi) Item 3 here holds at every round-1 closure of 13 and 14 distinctions, and the reviewer's (α) and (β) close with K odd and an odd whole-choice set. (vii) Every round-1 closure has one birth. |
| P1 | holds | At no later closure grown from a 13- or 14-distinction start (109 and 183 target closures) does K commute. |
| P2 | holds, as a consequence | None at 13 distinctions. |

**P3, measured** (target closures attain odd under birth choices and have no odd whole-choice set):

| D | Starts | Closures (by round 1/2/3) | Targets | K commutes there | K closes odd there | Eligible-partner reading odd there |
| --- | --- | --- | --- | --- | --- | --- |
| 12 | 3,772 | 872 (811/60/1) | 546 | 30 | 0 | 2 |
| 13 | 6,854 | 1,189 (1,051/131/7) | 868 | 41 | 0 | 0 |
| 14 | 10,127 | 1,320 (1,093/211/16) | 1,056 | 44 | 1 | 0 |

Round-one/two/three target counts are 501/44/1, 759/103/6 and 873/168/15 respectively. Every commuting target K occurs
in round one (R1).

- **The witness is the only K target in this census (as bounded by R1).** Under ordinary parity growth through four
  rounds with a forty-knot cap, K closes odd at one of 16,981 five-knot starts with 13 or 14 distinctions, counting each
  start up to relabelling once (and at none of the 3,772 with twelve). That start is one of 1,056 targets at fourteen
  distinctions: the clock referee's witness, a round-1 closure whose newborn meets all five start knots. At 14, four target closures have a newborn meeting all five; only the witness's K commutes.
- **Elsewhere K commutes only at round-1 targets whose newborn misses a start knot,** always even (30, 41 and 43). It
  never commutes at a later target closure.
- **The eligible-partner reading,** found after the clock study's run, closes odd past the bounds at no target closure.
  It closes odd at zero of 868 and zero of 1,056 targets at thirteen and fourteen respectively (R1).
- **The weighting.** Under one vote per five-knot start up to relabelling, K closes odd where no set of knots does at 1
  of 1,056 target closures at fourteen distinctions (about 0.1%) and at none of 868 at thirteen. With one vote per
  distinct labelling of the five knots it is 60 of 111,180 (R1). At sixteen distinctions the witness with two more
  shared distinctions is another target (R1), so "through fourteen" is a bound of the census.

**What it says.**
- Past the census's distinction bound, at five knots and under the caps, growth's record read as the closing knot's
  pairs (K) supplies an odd
  product of commuting checks where no set of knots carries one exactly once, at the configuration the clock referee
  built by hand.
- K closes odd at no other target in this census. Across the two new sizes, 282 grown closures do not attain odd under
  any birth choice (R1). Other fixed readings of the record give odd products at further targets (R1).
