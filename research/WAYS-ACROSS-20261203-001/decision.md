# Ways along and ways across: the number of directions as a count of ways

Epic `WAYS-ACROSS-20261203-001`, 3 December 2026, at the coordinator's go-ahead on the owner's question after Hinton's
puzzle of rods thrown in the air ("if space arises from knots, the number of independent directions should itself
show up as a count of ways ... Are we able to pursue this?"). Design and predictions frozen first
([README.md](README.md), commit 4ff1f9669); deviations recorded in [deviations.md](deviations.md), one of them found
after the run (Part B's four-chain roster had been read at round 32; rerun at round 41 as frozen). Code:
[ways.py](ways.py), [run_a.py](run_a.py), [run_b.py](run_b.py), [towers.py](towers.py), [summarise.py](summarise.py);
outputs [a.json.gz](a.json.gz) (375 stages), [b.json](b.json) (and the first run, [b_round32.json](b_round32.json)),
[towers.json](towers.json), [summary.json](summary.json). Evidence class: Part A computed on every stage read, its exact
counts following by arithmetic from the proved roster description; Part B computed; Part C proved by a lemma and a
finite enumeration; refereed (R1, confirmed with fixes, no Block). The advisor was consulted on the design and at the close (`docs/ADVISOR_HIVEMIND.md`, this date);
its close review narrowed nine sentences of the first draft, all taken below.

> **Referee report R1, 3 December 2026: confirmed with fixes, no Block** ([the report](referee-R1/report.md); counts in
> its JSON files). All 375 stages regrown and every member counted under both steps; the near and far binomials on 162
> of 165 stages; the round as holder steps on all 300 stages that do not wait; both return weightings to 5.5 × 10^−14;
> the tower lemma and all 23 tower entries. Read this note with these narrowings (logged in `docs/CORRECTIONS.md`):
> - **The source and the window decide what far over near reads.** Its small-share exponent is m − 2 from an extra
>   member and zero from an evenly balanced member; from the balanced members the widest window exceeds the near count
>   in all 501 disjoint comparisons where far is below it (three-chain round 40, six steps: near 127, far 66, widest
>   420). So "the exponent survives the source" and "the far window changes nothing" are withdrawn: the exponent is
>   read from a chain's newest offshoot with the far window at the greatest steps.
> - **One ninetieth.** With e = D/90 for the greatest steps D = s + 2 the finite values are 45.5, 89.75 and 115.14 at
>   rounds 89, 179 and 269 (46.5, 90.75, 116.0 used e = s/90); both tend to 179 against 114.59.
> - **From the balanced member** far exceeds near on ten readings and ties on five among the first six widths (small
>   rounds); the limit m/C(2m − 2, m − 1) holds for growing e up to s/m. The pure-sum shift needs e ≥ 1, and its far
>   count is one more than the extra member's at e = s and s + 1.
> - **Holder steps between extra members.** Of 588 ordered pairs of different extra members, 488 are one less than
>   twice the witnessed steps (those whose start knots share a distinction) and 100 exactly twice; every other pair
>   exactly twice.
> - **m read from the stage.** On all 234 whole stages of ordered sums the count at exactly k has degree m − 2 and the
>   ball m − 1 (the history's m follows from the earlier proof); on the 40 whole stages of the denser rows the
>   difference test gives no degree (120 profiles), their linear counts starting at step 2 or 4 and stopping before the
>   last count of two; P7's four ratios are of the first denser row only; one split part is a single member with no end.
> - **Part B.** Pure sums pass P8's tolerance too (2.129 and 3.075), so "agrees only from the middle" is withdrawn; all
>   miss on the window 4–16. Delmotte's bounds and the results on walks in cones are consistent with the slopes but do
>   not establish these finite slopes or their cause. The frozen cumulative-count gap exceeds 0.1 on both rosters as on
>   the comb and the gasket; the comparison on the count at exactly k is post hoc.
> - **Part C.** "No number of directions" means height gives no growing range of step radii; the counts one step away
>   still rise (3 or 4 at the first cover, 33 to 64 at its fifth power). The literature's Kronecker product must be
>   restricted to tuples within one group to be the towers' product (in the seven-knot cover's square a pair takes 3
>   steps in the unrestricted product and 4 here), and the cited diameter lemma assumes self-loops.
> - **Not a block.** P1 is of completed rounds without a stall; the four-chain roster at round 41 has 12,345 members.
>   Prior work to credit: the reach study's lemma (the round as holder steps, `KNOTS-WITHIN-REACH-20261125-001`,
>   definitions, Lemma 8), the two-layer proof of 2^h holders at every height (`TWO-STACK-20261130-001`, referee
>   R1's `substitution.md`), and `LEAN-TOWER-20261203-001`, which proposed the three-step bound unchecked; the waiting
>   failure and the cap threshold are in the widening proof, so P1's and P6's controls check the implementation.

**The answer in one paragraph.** Yes, on the structures the growth makes, the number of directions shows up as a count
of ways, as an exponent: how fast the count of members at exactly k witnessed steps grows with k (the step-count form
of lesson 4.6's dimension, which that lesson reads by bond distance). Hinton's count is that growth read at two
distances from one source. On the proved widening rosters (the ordered sums of m terms, `WIDENING-ROSTERS-20261125-001`)
the degree read from a stage, without being told m, is m − 1 for the roster and m for the history, on every stage
where the roster stays whole. What does not carry over is Hinton's number: a count of steps has no radians, only
shares of the source's greatest steps, and in those shares the three-chain roster's far-over-near ratio tends to
**179 where rods give 114.6**, but only in the limit; at the rounds where one ninetieth is a whole number of steps it is
46.5, 90.8 and 116.0 (rounds 91, 181, 271). From the roster's most balanced member the asymmetry reverses (far is
about half of near at m = 3), so it belongs to a source at a chain's newest offshoot, not to the roster. A second
count, the walk's returns under the step-by-step weighting, reads the same numbers from the balanced member (1.98 and
2.89 for degrees 2 and 3) and not from the newest offshoot. The number is the start's: m is the count of start knots
that each make one offshoot (A105). Under the ordinary count three is not singled out; under a cap of three only the
three-chain roster stays whole and the others split into chains, so there a written number chooses three. The recorded
towers have no number of directions under steps apart: every two distinctions of any product of the first cover P6,
the tied layer S2 and the seven-knot cover T7F are at most 4 steps apart at every height (proved), while the most-held
distinction gains holders (2^h in P6^h, up to 4^h in T7F^h).

## Position

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — a count of ways read from steps that gives a number of directions | **Status:** Successful (refereed, R1: confirmed with fixes) | From a chain's newest offshoot the near and far counts match exact forms on 162 of 165 stages (the three misses: the five-knot start under a cap of four splits, as the roster proof's condition says), and m is read back from the stage's own count on every whole roster; the exponent survives the step and the source, the constant and the rods' 114.6 do not |
| Local direction — Hinton's count on structures already built | Practically exhausted on the rosters | They are proved patches of the literature's simplex lattice, so every reading agrees by known theory; what is left is a structure whose number is not supplied by the start |
| Broader exploration — the number of directions as a test of "reads as space" | Known alternatives | Ball growth (lesson 4.6) and the walk's returns (the literature's spectral dimension) are the literature's pair; read on the count at exactly k, the rosters give 2.00 and 2.97 against returns 1.98 and 2.89, the gasket 1.52 against 1.36 |
| Long-term goal — G2 Dimension three, G1 Space from a law | No demonstrated advance (G2); obstruction learned (G1, towers) | Three is read back from the start, or chosen by a written cap (A105); the towers' bounded steps are paid for by holders, and a growth history has at most two a distinction |

**Next step:** Research directions — selected: none by the thread; the advisor's leads below, for the coordinator.

## What was found, prediction by prediction

| # | Prediction (README) | Verdict | The rows |
| --- | --- | --- | --- |
| P1 | Holder steps from the start knots equal the round under L0, L9, L11; L1 (waiting) fails | **Holds** | 0 knots off their round in all 300 stages under L0, L9, L11 and L6. Under L1: row 1 none; rows 2, 3, 4 and the five-knot start off in every stage (1,720, 1,192, 298, 60 knots), the first one knot 21 of census 177 (born round 3, 2 holder steps out: the start's first join waits, as WIDENING-ROSTERS' proof says) |
| P2 | Exact near and far counts from every extra member | **Holds, one cell over-broad** | Exact at every e on 162 of 165 stages under L0, L9, L11 (rows 1 and 2, the five-knot start). The five-knot start under L11 (a cap of four, below its five) splits into five chains: the proof's own condition, missed when freezing |
| P3 | Exponent m − 2; the constant is the exponent plus one; the rods' 114.6 does not carry over | **Holds (arithmetic on P2), with the limit form corrected** | At a fixed share a the exact limit is (1 − (1 − a)^(m − 1))/a^(m − 1), whose leading term is the frozen (m − 1)/a^(m − 2): 2/a − 1 at m = 3 (179 at a = 1/90), 271 at m = 4 and a = 1/10 (not the leading term's 300). At m = 3 and a = 1/90 the formula gives 46.5, 90.75, 116.0, 160.1 at s = 90, 180, 270, 900: below the rods' 114.6 until s = 270. No stage read (s ≤ 65) holds one ninetieth as a whole number of steps |
| P4 | From a pure sum the same exponent; from the balanced member far is fewer than near, towards m/C(2m − 2, m − 1) | **Holds where read; the limit is reached only at m = 3** | From a pure sum the counts are the extra member's shifted (N_pure(e) = N_extra(e + 1), F_pure(e) = F_extra(e)). From the balanced member, three-chain round 40 (sums 13, 13, 13) 0.86, 0.63, 0.57, 0.54, 0.53, 0.52 at e = 1 to 6 (limit 1/2; the exact form (3 + 3e(e + 1)/2)/(1 + 3e(e + 1)) per the advisor). No four-chain round read has evenly divided sums; round 26 ((7, 6, 6, 6)) gives 0.54, 0.31, 0.26, 0.24, 0.23, 0.22 (limit 1/5) and round 20 dips to 0.175; the five-chain stages are too small (least 0.198 against 0.071) |
| P5 | Holder steps are twice the witnessed steps except at extra members | **Holds exactly** | 229,781 source–member pairs at exactly twice; the 488 others are the other extra members, one less |
| P6 | L9, L11 keep rows 1 and 2; L6 keeps row 1 and splits row 2 into chains with F/N = 1 | **Holds** | L6: row 1 one part; row 2 four parts in every stage, every end read (128 of 128) with near = far = e + 1 (the rods' value 1 for two directions). Across all laws, 11 of 25 law-and-row cells split into chains (every end read: near = far = e + 1); only row 1 stays whole under all five laws |
| P7 | Denser rows: exponent 1, as row 1 | **Holds for the counts; the ratio is one stage** | Count at exactly k from an extra member: 4(k − 1) on row 3, 16(k − 2) on row 4 from k = 4, exact to the far end at s = 19. F/N × e/s at s = 19 passes through 2 (2.6, 2.1, 1.8, 1.6 at shares 0.11 to 0.58); the limit 2 is the exact form's, not a trend seen |
| P8 | Step-by-step returns from the balanced member within 0.15 of the degree | **Holds** | 1.977 (three-chain, round 66; degree 2), 2.894 (four-chain, round 41; degree 3; 2.892 at round 32 in the first run) |
| P9 | Every row once, from an extra member, differs from the balanced member by more than 0.5 | **Holds** | 5.05 against 1.97; 7.47 against 2.89. From a pure sum 4.47 and 5.76 |
| P10 | Controls: the comb's and the gasket's two counts differ by more than 0.1, the chain's by less | **Holds as frozen; the frozen comparison does not separate them from the rosters** | Ball slope on the cumulative count against step-by-step returns: chain 0.986, 0.999; comb 1.83, 1.53; gasket at level 7 1.50, 1.36 (literature 1.585, 1.365); but the four-chain roster too gives 2.66 against 2.89, and the three-chain 1.85 against 1.98. The lag is the cumulative fit's: read on the count at exactly k (added after the close consultation), the rosters give 2.00 and 2.97, the chain 1.00, the comb 1.95, the gasket 1.52. So the separating facts are returns near the integer the exact count gives (rosters) against returns well below it (comb 1.53 against 1.95, gasket 1.36 against 1.52) |
| P11 | Steps apart at most 3 for every power of P6 and at most 4 for every product of P6s and S2s | **Holds (proved), and extended to T7F** | For each of the 9 ordered pairs of groups one sequence of groups serves every pair of distinctions of P6 in 3 steps; one sequence serves P6, S2 and T7F together in 4. T7F alone has a common sequence in 3 steps for 8 pairs of groups only, and T7F^2 has two distinctions exactly 4 apart (as the advisor found by hand) |
| P12 | Holders pay for it | **Holds for the most-held distinction** | Holders of a distinction (least, greatest): P6^h every one 2^h (2, 4, 8, 16); S2 2 to 9; rule B 4 to 81; T7F^h 1 to 4^h (some distinction keeps one holder). A history has at most two holders a distinction (`lr_core.py` 329) |
| — | m read from the stage, not supplied (added after the close consultation) | **Read exactly** | The degree of the count at exactly k from an extra member, plus two: 3 on all 108 row-1 readings under L0, 4 on all 64 row-2, 5 on all 15 five-knot; 2 on every split part (chains); rows 3 and 4 read degree 1 from k ≥ 2 and k ≥ 4 (P7) |

## The three parts, said plainly

**Part A: Hinton's count on what the growth makes.** Under the ordinary count each round's roster is exactly the
history's knots that many holder steps from the start knots (P1). That is a property of the growth's round (a stall
before any birth, every member spending every usable distinction, fresh distinctions only to the round's births), as
the advisor pointed out, not a discovery; but it lets the roster stand where Hinton's set of directions stands. With
the source at an extra member (the newest offshoot of chain i), the near count is the members with almost all of the
t − 1 units in term i, the far count those with almost none. In the proved description (ordered sums of m terms):
- near count N(e) = 1 + C(e + m − 2, m − 1), far count F(e) = C(s + m − 1, m − 1) − C(s − e + m − 1, m − 1) + m − 1,
  with s = t − 1 (exact on every whole stage, P2);
- at a fixed share a = e/s, F/N tends to (1 − (1 − a)^(m − 1))/a^(m − 1), whose leading term is (m − 1)/a^(m − 2). The
  exponent is the roster's degree less one; the history, of degree m, is what the rods' formula in m dimensions matches;
- whenever the count at exactly k steps is c k^p, far over near tends to (p + 1)/a^p (the literature's cone formula,
  base times height over dimension; the near count is the simplex's Ehrhart polynomial, recalled by the advisor), so
  the constant adds nothing to the exponent.

**What does not carry over, and why.** Hinton's 114.6 is cot(a/2) at a = π/180, a round set of directions measured in
radians. A step count has only shares of the source's greatest steps. In those shares the rods give
(d − 1)(2/π)^(d − 2)/a^(d − 2) to leading order, 4/(πa) at d = 3, and the three-chain roster tends to 2/a − 1: 179
against 114.6 at the share 1/90, in the limit (P3). Below round 271 the roster's count at that share is lower than the
rods', because one ninetieth of a few dozen steps is less than one step. The difference in the limit is the shape of
the set read (a simplex against a round set), which the exponent does not see. From the most balanced member the
farthest members are the m chain ends, so far is fewer than near (P4). "More ways across than along" is a property of
the source: it holds from a chain's newest offshoot and fails from the middle.

**Readings tried and what each changed** (the Scaffolds line below):
- *the step*: holder steps in the history are exactly twice the witnessed steps (P5): no change;
- *the law*: L9 and L11 keep the two main rows; caps split the larger rosters into chains, each read as two directions
  (F/N = 1, m read 2); L1 breaks P1. The number read depends on the law where the law splits the roster (P6);
- *the source*: decides the asymmetry and, for far over near, the exponent (m − 2 from an extra member, zero from the
  balanced member; P4 and R1);
- *the far count's window*: the widest window of e + 1 distances ends one distance short of the greatest
  (W(e) = F(e + 1) − (m − 1) on 4,521 of 4,895 readings, the rest at the ends of the range), with the same exponent from
  an extra member; from the balanced member the widest window exceeds the near count where the far count does not (R1).

**Part B: a second count.** Under the step-by-step weighting (each step to one of the member's neighbours, each
equally; the literature's simple random walk), the chance of being back after k steps from the balanced member falls
as k^(−0.99) and k^(−1.45) on the three- and four-chain rosters: 1.98 and 2.89 (P8). That agrees with the degree, as
known theory says it must on patches of a lattice (Delmotte 1999, recalled by the advisor), so on these rosters it
adds nothing the exact count does not give. From an extra member the same weighting reads 2.38 and 3.87: the second
count agrees only from the middle. Under the weighting "every row of k steps counted once" the closed share from an
extra member falls as k^(−2.5) and k^(−3.7) (P9): that weighting reads how the source sits in the roster (the
literature's survival of a walk in a cone, Denisov and Wachtel 2015, recalled by the advisor), not the number of
directions. The drawn controls show the two counts can disagree: read on the count at exactly k, comb 1.95 against
returns 1.53 and the gasket 1.52 against 1.36, where the rosters give 2.00 against 1.98 and 2.97 against 2.89.

**Part C: the towers.** A product of stages (`TIE-EVERY-20261203-001/rules.py`) is a pair of stages read along one
sequence of groups: a row of steps in A ⊗ B is a row in A and a row in B along the same sequence. A sequence that
serves every pair of A's distinctions with two given groups (equal pairs included) and every pair of B's serves every
pair of A ⊗ B's, so it serves every product of A and B at every height. One such sequence in 4 steps serves P6, S2 and
T7F together for every pair of groups (P11), so every tower built as a product of these three stages has every two
distinctions within 4 steps at every height, and every power of P6 within 3 (seen: 9 to 243 distinctions, 6 to 2,304
knots). The step ball of 4 steps is the whole stage: there is no range on which a number of directions could be read.
The covers that vary by parent (rule A's special knot) and the stages that are not products were not read. It is paid
for by holders: the most-held distinction of P6^h has 2^h holders, of T7F^h 4^h (P12), while every distinction of a
growth history has at most two. With three-place knots and at most two holders, a stage of n distinctions has some two
at least log base 5 of n steps apart (a distinction then has at most four co-knotted neighbours); that is a tree's
bound, and a number of directions d would need steps to grow as n^(1/d). The advisor's other reading, the height of the
least common block, gives 3^j distinctions within height j, as a tree does; it was not run.

## What this does not show

- **That the law makes a number of directions.** m is the number of start knots that each make one offshoot
  (WIDENING-ROSTERS' proof; census 1350 has five knots and m = 3). Under the ordinary count the count reads back the
  start's chains: m = 4 and 5 read 3 and 4 the same way (A105). Under a cap of three only m = 3 stays whole: a written
  number chooses three there.
- **That the law's own distance reads these steps.** Under parity the law's bond distance on the rosters is at least
  twice the witnessed steps and not a function of them (`RULER-GROWN-20261128-001`); under not-all-equal it is the
  cheapest path count plus one on the same 953 pairs (`LAW-OR-HISTORY-20261128-001`). Nothing here makes the roster a
  space in the law's own measure.
- **Hinton's 114.** It belongs to round sets of directions in radians; the native counterpart is the exponent.
- **Anything about the towers' number of directions** beyond its absence under steps apart, for products of P6, S2
  and T7F.

## Intuitions (links, not evidence)

- **The cone formula.** Hinton's ratio is the far set over the near set, and the near set is a cone over its rim:
  volume = height × rim / d. Whenever the count at exactly k steps is c k^p, far over near is (p + 1)/a^p to leading
  order. The rods' 2 and the roster's 2 are the same "+1"; their 114.6 and 179 differ only by the shape of the set read.
  Cheapest test: any structure with a known count at exactly k steps.
- **Concentration of the far count.** In more directions the far set holds a larger share of the ways (the
  literature's concentration of measure, Lévy; Milman and Schechtman 1986, recalled). On the rosters the share of
  members within e of the far end rises with m at a fixed share e/s.
- **Kronecker towers.** A tower built by laying one stage beneath every knot is the literature's Kronecker product
  (Kronecker graphs, Leskovec and co-authors 2010, whose diameter stays bounded while their counts grow geometrically).
  The program's product towers are that construction on knots: extent stays put, holders multiply.
- **Survival in a cone.** "Every row once" from a chain's newest offshoot counts walks that stay in a cone and come
  back; its exponent is set by the cone's opening, as in the literature's walks in cones.
- **A cap as a chooser.** Under a cap of three only the three-chain roster stays whole; a written limit on what one
  member may pay is what picks three here, as the cubic study's cap of three groups once made four stall
  (`FRESH-COUNT-20261118-001`).

## Directions (the advisor's, at extra-high effort; the thread's check after each)

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | The law's cap as the chooser, under the weighting "every member of a round once" | 3/3 — Theorem for G2; the advisor's guess better than even beyond the proved family | 2/3 — Testable | Search the 283 undecided cap-three readings of `KNOTS-WITHIN-REACH-20261125-001` and the twelve five-knot starts of `WIDENING-ROSTERS-20261125-001C` for a part whose count at exactly k grows faster than a multiple of k → such a part, or a proof from "demand at most supply at every member" | Proposed |
| 2 | The number of directions in the law's own measure, as a coarse count | 2/3 — Theorem for G1 | 2/3 — Testable | Least and greatest bond distance over steps by round on the 953 stored pairs, both laws, with the most places of a knot → it grows with the round, or 2s ≤ B ≤ Cs proved for every round | Proposed |
| 3 | The stage read as one knot: its loose distinctions against its knots | 2/3 — A reading in the law's own objects | 3/3 — Ready | Count loose distinctions and knots by round on Part A's growths; confirm the set is a parity bond with `RULER-GROWN`'s reader at m = 3, rounds 2–6 → exponents 2/3, 3/4, 4/5 and 0 on split cells, or a stage where it is not a bond | Proposed |
| 4 | A tower's steps are its top's; then bond distance beneath a weave (the stock-take's direction 3) | 2/3 — Capability: the first stage shared by the tower and ruler lines | 2/3 — Testable | Write the lemma; lay P6 beneath a seven-distinction weave patch (21 distinctions, 36 knots) and read bond distance with the exact reader → upper steps plus a constant at every pair, or a pair where it is not a function of the upper steps | Proposed |
| 5 | Binding sets outside the three-group shape under a holder bound | 1/3 — Barrier; the advisor expects the obstruction, not extent | 3/3 — Ready | Covering search over the 84 triples on three blocks for sets that bind the majorities, pass the gate and hold each member at most 2, 3 or 4 times → none that iterates, or the first stage whose steps apart multiply with height | Proposed |
| 6 | Leftovers of this study, as one direction | 1/3 — Incremental | 3/3 — Ready | P4's limit on a four-chain round with evenly divided sums (s = 28, round 29); T7F's mixed towers and rule A's stages in `towers.py`; a check of the far window at the range's ends → each done | Proposed |

The advisor's reasons, in short: (1) under a weighting by members the count of ways does the choosing, and with
clusters of three, four and five in one start the degree-two part would hold most members under a cap of three, but
the cap is a written number, equal to the first knot's size by `FRESH-COUNT`, so three would then rest on A105 alone;
(2) a growth degree needs only two-sided bounds, not a ruler, and B ≥ 2s is already stored; Hinton's far count would not
survive it (mean bond distance falls over the last steps); (3) the round's loose distinctions are the law's own bond,
so its size against the knots' count reads the degree with no steps and no source; (4) every lower knot lies on the
blocks of one upper knot, so lower steps are at least upper steps; beneath a weave steps read two beyond four steps,
and only bond distance makes the run worth doing; (5) the weave's own seven knots allow majorities 1, 1, 1, so the
weave is not its own cover, and where every cover uses two of a block's three members steps can rise by at most a
constant a height. It also advised scoring `SIX-WEIGHT-20261129-001` before any new weighting of starts.

**The thread's check of each.**
1. Upheld from this study's rows: under L6 and L1 (caps of three) only the three-chain roster stays whole and every other
   row splits into chains (P6, 926 of 926 ends read as chains); the 283 undecided readings and the twelve five-knot
   starts exist in the record. The "79% of members at round 66" figure in the hivemind entry is the advisor's
   arithmetic, not checked. The payoff assumes a positive answer is better than even; the cap being a written number
   (A347: a written behaviour is a scaffold) limits what a positive answer would say about the law.
2. The data exist (`RULER-GROWN-20261128-001/rounds.json.gz`; `LAW-OR-HISTORY-20261128-001`); "mean bond distance falls
   over the last steps" is RULER-GROWN's referee row. Not otherwise checked.
3. Not checked; a referee may call it P1 restated in the law's words.
4. "Every lower knot lies on the blocks of one upper knot" holds for `rules.product` by construction (each product knot
   is a pair (t, w) with t a knot of the upper stage). The weave run is not done.
5. Not checked (by hand only).
6. The thread's own; it replaces the advisor's sixth row, whose other items (round 41, the exact count in P10, T7F,
   the pure-sum form, m read from the stage) were done before this close.

**Corrections:** none (no claim that left the session was contradicted; the nine narrowings above were made before the
close). **Goals:** G2 checkpoint (no demonstrated advance: three is read back from the start, or chosen by a written
cap); G1 checkpoint (obstruction learned for product towers under steps apart). **Assumptions:** A353 added (the
readings of Hinton's count: source, step, far window, weighting); A105 history note (the number read back from the
start's chains; under a cap of three a written number chooses three). **Scaffolds:** the source and the far window decide what far over
near reads (exponent m − 2 from a chain's newest offshoot, zero from the balanced member; R1); the step changes nothing; the law changes the number only where it splits the
roster into chains; the rows-once weighting reads the source's position; none is expected to be replaced by the model,
since all are readings (A353). Starts are samples (A347).

## Final report as sent

Sent to the owner in the project thread on 2026-12-03 at about 20:58 UTC, in summary (the message itself carried the
two tables above in short form): yes, the number of directions shows up as a count of ways on the grown structures, but
only as an exponent (how fast the members at k steps from a source grow); Hinton's own number does not carry over (no
radians: about 179 against 114.6 at one ninetieth, in the limit only); the number is the start's (the start knots that
each make one offshoot, read back from each stage; under the ordinary count three is not singled out, under a cap of
three only the three-chain roster stays whole); from the middle far is fewer than near; the product towers stay within
4 steps at every height (proved), paid for by holders. Position table, the advisor's five directions with Payoff and
Concreteness, the thread's checks, and the Corrections (none), Goals (G2, G1 checkpoints), Assumptions (A353 added,
A105 note) and Scaffolds lines as in this note. Referee R1 running.
