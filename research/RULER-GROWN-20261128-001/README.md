# The ruler on grown rosters: does the law's bond distance between members equal their witnessed steps?

Epic `RULER-GROWN-20261128-001`, under G1 Space from a law, at the owner's go-ahead ("Yeah, let's do 1") on the G1
reread's direction 1. Design and predictions frozen before the run, after a review (section "Review before the
freeze").

Seen before the freeze:
- the grown histories' places and meetings;
- the history gate and the meeting-steps gate;
- the cheapest paths;
- timings;
- the reviewer's hand-built sets near the start knots (hand item 6);
- the reviewer's computations on starts outside the population, with five or more mutually sharing knots.

No bond between members of the population had been read. Results follow in sections of their own. Nothing above them
changes except by a dated notice. The canonical K1–K3 test and the growth law are unchanged.

## The question

- **The built weaves.** On the open balanced weave the not-all-equal knot sets bond distance equal to steps apart plus
  one at every distance (`RULER-20261111-001`, proved). On closed balanced weaves it does so below a third of the
  margin (`RULER-FLAT-20261111-001`).
- **The grown rosters.** Growth from m mutually sharing knots, two loose distinctions each, widens every round into
  the literature's simplex lattice in witnessed steps (`WIDENING-ROSTERS-20261125-001`, proved). The members of round
  t are the sums of t − 1 in m terms, a step moves one unit, and m offshoots are added. For m = 3 each round is the
  literature's triangular lattice in steps.
- **No pairwise measure at the growing end.** Under parity two loose distinctions of the growing end are tied or
  unrelated (`KNOTS-WITHIN-REACH-20261125-001`). The law's own graded measure is bond distance: the least size, minus
  one, of a set of distinctions whose allowed states, all else forgotten, form a knot.
- **The question.** At the members of one round, write B(u, v) for the least bond distance between a distinction u
  holds and one v holds. Does B equal the witnessed steps s plus one, as on the built weaves? If not, what does it
  count?

## Argued by hand (each checked in the run)

1. **A bond under parity is a cut (prior work).** Wire every loose distinction to one outside knot. A bond is the set of
   distinctions with one holder in a joined set U of knots whose rest, with the outside knot, is joined too
   (`BOND-NEXT-JOIN-20261117-001`, §2; the finite constraint lemma of `FRESH-COUNT-20261118-001`'s Theorem 5; the
   literature's bonds of a graph, its minimal edge cuts). So B(u, v) + 1 is the least such cut holding a distinction of
   u and one of v. The canonical test is run on the least cuts of the smaller rounds (gate x).
2. **The history (the roster proof).** Through round t the knots are:
   - the start knots R_i, meeting each other;
   - one sum P_x for each x in ℕ^m with Σx ≤ t − 1, whose parents are the P_{x − e_i} with x_i > 0, except that the
     pure sum r·e_i has P_{(r−1)e_i} and the offshoot E_i^r as parents;
   - m chains of offshoots, E_i^1 with parent R_i and E_i^r with parent E_i^{r−1};
   - P_0, with every R_i as a parent.

   Every meeting is a parent's, except the start knots' with each other. The members of round t hold m loose
   distinctions each (sums) or two (offshoots); older knots hold none. Places:

   | Knot | Places |
   | --- | --- |
   | sum below the top with k ≥ 2 positive terms | k + m |
   | pure sum | m + 2 |
   | P_0 and the sums with every term positive | 2m |
   | R_i | m + 1 |
   | every offshoot | 3 |
3. **The cut of a path (hand).** For a joined set U, the cut has Σ_{x∈U} places(x) − 2·(meetings inside U)
   distinctions, that is Σ (places − 2) + 2 − 2c, where c counts U's independent cycles of meetings. For a path with no
   extra meeting among its knots this is Σ (places − 2) + 2 (R1).
   - Write W(u, v) for the least sum, over the knots of a path from a knot meeting u to a knot meeting v that avoids u
     and v, of each knot's places minus two.
   - The cut of a cheapest path has W + 2 distinctions and holds u's and v's meetings with its ends. When the rest stays
     joined it is a bond, so B ≤ W + 1.
   - In the loose reading the set must hold u and v, and the cut of u, the path and v gives
     B_loose ≤ W + (places(u) − 2) + (places(v) − 2) + 1.
   - This is Theorem 5's long bond with each knot counted by its places. Theorem 5 claims only the infinite system (the
     literature's orthant); here the bond is carried to the finite round with its growing end wired out.
4. **Meetings between members (hand).** One witnessed step is two meetings, through the common parent, and moving one
   unit changes the sums by 2 in the literature's taxicab norm. So members s steps apart are 2s meetings apart. Two
   newest offshoots are the exception: they are 2s − 1 apart, down their chains and through the start knots' own
   meeting.
5. **The offshoot pairs (hand).** A newest offshoot E_i^t and the newest pure sum P_{(t−1)e_i} are one step apart, and
   their common parent E_i^{t−1} has three places. Its cut is a bond, so B ≤ 2 = s + 1 there.
6. **The start knots shorten bonds (the reviewer's sets, hand).** The start knots and P_0, S = {R_i, P_0}, meet each
   other: m(m − 1)/2 + m meetings among m + 1 knots. Their cut is only 2m distinctions (each R_i–E_i^1 and P_0–P_{e_i}),
   so S acts as one knot of 2m places. A path through S that enters by an E_i^1 and leaves by a P_{e_j} costs more
   than S itself, and a set holding S and P_{e_i} saves one more with E_i^1 (two of its three places then lie inside).
   Hence B < W + 1 at some pairs:

   | m | Round | u | v | W | Set | Cut |
   | --- | --- | --- | --- | --- | --- | --- |
   | 3 | 2 | E_1^2 | P_{e_2} | 6 | {E_1^1} ∪ S | 7, so B ≤ 6 |
   | 4 | 2 | E_1^2 | P_{e_2} | 8 | {E_1^1} ∪ S | 9 |
   | 3 | 3 | E_1^3 | P_{(0,1,1)} | 10 | {E_1^2, E_1^1, P_{e_2}, E_2^1} ∪ S | 10, so B ≤ 9 |

   In the loose reading at m = 3 round 2, the set {P_{e_1}, P_{e_2}, E_1^1, E_2^1} ∪ S has cut 10, where u, the path
   and v cost 12. So the full B is not W + 1 in general. The run measures by how much, and where.

## Population

- **Starts.** m mutually sharing knots with two loose distinctions each, for m = 3 and m = 4, the family the roster
  proof covers.
- **Growth.** Ordinary parity growth, the roster proof's law, through round 6 for m = 3 (77 knots) and round 4 for m = 4
  (55 knots).
- **Pairs.** Every pair of members of each round from round 2, counted once each:
  - m = 3: 15, 36, 78, 153 and 276 pairs at rounds 2–6;
  - m = 4: 28, 91 and 276 pairs at rounds 2–4.

  Every fraction reported is over these pairs.
- **Readings.**
  - B, over the distinctions each member holds (the question's reading).
  - B_loose, over loose distinctions only, at m = 3 rounds 2–5 and m = 4 rounds 2–3, as a check on that choice.
  - Each is also read with S barred from the set (B_S, B_loose,S) and compared with the cheapest path avoiding S (W_S).
    S stays in the rest. Where removing S leaves u and v in different parts, no bond avoids S. At round 2 that is
    every pair on two different chains of sums, since the chains meet only through S. These pairs are counted as
    separated by S and stand outside P1.
- **Symmetry.** Permuting the start knots is a symmetry of the start, the law and the history (gate v). At m = 3 rounds 5
  and 6 and m = 4 round 4, one pair per orbit is read and the result applies to its orbit. At the smaller rounds every
  pair is read, and gate (viii) checks that the results are constant on orbits.
- **Exact devices.**
  - The program is given the path's cut size as an upper bound. This is valid by item 3 wherever gate (vii) holds, and
    it changes no optimum.
  - Its flow inside the set is rooted at u or a knot meeting u (at u alone in the loose reading), since every
    admissible set holds one of them.
  - Gate (ix) compares both devices with the plain program on every pair of the smaller rounds, in every reading.

## Prior work in the program

`python3 -B scripts/track.py objects "bond distance minimal cut meeting graph grown rounds members witnessed steps ruler lattice distance" --until 2026-11-28 --exclude RULER-GROWN-20261128-001`, and four narrower searches
(cubic growth in bond distance; the ruler across levels; bond distance on trees and rings; bond balls on grown patterns).

- **`FRESH-COUNT-20261118-001` and `CUBIC-FROM-A-KNOT-20261117-001`.** Theorem 5 is for the infinite parity system on
  ℕ^a, the a-fold counting pattern.
  - It proves bond distance at most (2a − 2)d + 2a − 1 between distinctions whose closest ends are d meetings apart,
    by the cut of a shortest path.
  - It proves bond distance at least the greatest coordinate difference of their ends, so bond balls of order r^a.
  - It states that the finite round's growing end is not claimed and that the constants are far apart.

  This study measures the least bond exactly at finite rounds, for the members of one round.
- **`BOND-NEXT-JOIN-20261117-001`.** The parity bond as a cut, with loose distinctions wired to one outside vertex; short
  bonds are one knot's distinctions or the cut of two adjacent knots.
- **`WIDENING-ROSTERS-20261125-001`.** The roster, its parent lists, its witnessed steps and its balls.
- **`KNOTS-WITHIN-REACH-20261125-001`.** No graded pairwise relation between loose distinctions under parity; its
  holder-step count is not a bond distance.
- **Bond distance equal to steps plus one.**
  - The open balanced weave: `RULER-20261111-001`; closed balanced weaves: `RULER-FLAT-20261111-001`.
  - Knot trees and rings: `FREE-READ-20261118-001`, `NAE-METRIC-20261118-001`, `CUMULANT-DIST-20261118-001`.
  - Not-all-equal patterns with no cycle of knots: `RANDOM-FATES-20261112-001B`, T1.
- **Cycles of knots can shorten a ruler.** `RULER-LEVEL-20261114-001` (as narrowed by its referee: within-level knots
  can shorten the finite profile). `CYCLE-RULER-20261115-001`: the smallest shortening is a closed fork. Item 6 is one
  more case.
- **Measures on other growths.** `RANDOM-FATES-20261112-001` (least bonds between far distinctions grow roughly
  linearly in arrival separation) and `GROWN-DISTANCE-20261109-001` (band growth reads its cut length).

## Predictions (frozen)

| # | Prediction | Fails when |
| --- | --- | --- |
| G | Gates:<br>(i) on 300 random small joined patterns the program equals brute force: distinction pairs against minimal parity supports and every set of knots; pairs of knots, plain, rooted, bounded and with a barred knot, against every set of knots;<br>(ii) roster sizes C(t + m − 2, m − 1) + m;<br>(iii) for m = 3 the greatest count within r steps is 3r² + 3r + 1 where 3r ≤ t − 1;<br>(iv) every pair solved, and every returned set checked independently (a cut, both sides joined, a distinction of each member, no barred knot) in every reading, the start-barred ones at the pairs S does not separate;<br>(v) the history is item 2, named from the meetings alone, with m offshoot pairs a round;<br>(vi) item 4 at every pair;<br>(vii) every cheapest path's set (in the loose reading with u and v) is a bond of the size item 3 states, with and without S barred;<br>(viii) W is constant on every symmetry orbit, and so are the B on the rounds read in full;<br>(ix) on the rounds read in full every bounded, rooted program equals the plain program;<br>(x) every least cut of at most 14 distinctions on the rounds read in full passes the canonical K1–K3 test (knotlab's check_knot up to 8 distinctions; above, its forgetting conditions on knotlab's relation, without the report's width and closure fields). | any gate fails |
| P1 | Away from the start knots the least bond is the cut of a cheapest path. With S barred from the set and the path, B_S = W_S + 1 at every pair S does not separate, and B_loose,S = W_S + (places(u) − 2) + (places(v) − 2) + 1 at every such pair of its rounds. | one pair |
| P2 | The rosters' steps are not the law's: B ≥ 2s at every pair, and B = s + 1 exactly at the m offshoot pairs of each round (full B). | one pair |
| P3 | Measured, for each round: B by s, mean B by s, whether B is a function of s; B − (W + 1) over the pairs, with and without S barred; B − (W° + 1), W° being the reviewer's count with S as one knot (review, item 5); how many pairs with B < W + 1 have a least set holding a start knot; cycles in the least sets; B_loose − B by s. | — |

**Why P1.** It is a judgment.
- With S barred, the cycles left are the four-knot cycles of sums and the rungs between each chain and its pure sums.
  A knot added to close one lowers the cut only when more than half of its places lie inside the set.
- An offshoot (three places) would need two inside. A cheapest path never leaves that unused: it would pass through the
  offshoot instead.
- At m = 3 the pure and two-term sums have five places and need three inside. At m = 4 they have six and need four. I
  expect no cheapest set to arrange this at the rounds read.
- The reviewer found no departure with S barred on the starts with five to seven mutually sharing knots it read (outside
  the population; their sums have at least seven places).

**Why P2.** It is a judgment.
- Members are at least 2s − 1 meetings apart (item 4), and every knot costs at least one.
- Item 6's sets save one or two distinctions near the start.
- The thinnest margin is at two newest offshoots: their cheapest path runs down both chains and across two start knots,
  B = 2s + 2m − 5 if nothing beats it, one above 2s at m = 3.
- The reviewer's computations on the starts with five to seven knots found P2 at every pair read.

**What each outcome would say.**
- If P1 and P2 hold, the law's ruler on the grown rosters counts the history between two members, each knot by its
  places minus two, shortened only where the start knots meet each other. It does not count the round's steps.
- It grows from about 2s along the offshoot chains to 4(m − 1) a step where every term is positive.
- It equals s + 1 only beside an offshoot.
- A failure of P1 shows where meetings among the history's knots carry a bond more cheaply than any path away from the
  start. A failure of P2 shows the law reading a pair closer than twice its steps.

## Scaffolds

- **The start family and rounds.** The roster proof's family at m = 3 and 4, read to the rounds the compute allows; a
  chosen part of the starts, as `WIDENING-ROSTERS-20261125-001` chose it.
- **The member reading** (new scaffold entry A321): a member's bond distance is the least over its held distinctions. P1
  tests the loose-only reading beside it.
- **The start-barred reading.** P1 is stated for bonds that avoid S. It attributes departures to the start; no claim
  about the model rests on it alone.
- **The law.** Ordinary parity growth only. Under not-all-equal a bond is not a cut, and reading it needs the allowed
  states, which these sizes put out of reach; not run.
- The symmetry reduction, the path's bound and the rooting are exact devices, checked by gates (viii) and (ix); they are
  not scaffolds.

## Compute

Timed before the freeze, printing counts and seconds only.
- A probe of 21 pairs a round, with every program and the plain checks, took 70 s. At m = 3 round 4 that was 1.5 s a
  pair.
- Five round-6 representatives took 0 to 11 s each with the root restriction, against 13 to 105 s without it.
- Round 6 at m = 3 has 54 orbits, and m = 4 round 4 has 23.

The whole run is estimated at 12 to 15 minutes, under a 4 GiB cap with one thread, registered in
`docs/LONG_RUNNING.md`. Outputs: `gates.json`, `summary.json` and `rounds.json.gz` (every pair with its paths, sets and
values).

## Review before the freeze

The advisor was unavailable: claude-fable-5-2 was not recognized as a model, and the fallback claude-fable-5-1 had
reached its usage limit (logged). An independent reviewer read the design and the code and reasoned by hand about the
population. It computed only on structures outside it: starts with five to seven mutually sharing knots, census start
178, and random small patterns. Its findings and what changed:

1. **Blocking: the draft's P1 (B = W + 1 at every pair) is false by hand.** The start knots and P_0 act as one knot of 2m
   places (item 6; its four sets were checked before the freeze, each a bond of the cut stated). P1 is now stated
   with S barred. The full B is measured (P3), and P2 is a prediction of its own.
2. **Blocking: gate (i) failed as coded** (215 checked, 2 disagreeing at the study's seed). The failing random patterns
   had a part with no loose distinction, so their wired graph was not joined. The gate now draws only joined patterns.
   It tests whole stars, the rooting, the bound and a barred knot against every set of knots. Run before the freeze:
   218 patterns and 267 knot pairs, no disagreement.
3. **Should fix, all adopted.**
   - The list of first departures read a field that orbit-expanded rows lack.
   - "The least set is the least path" miscounted ties. B − (W + 1) and the least set's cycles are reported instead.
   - P2's "consequence" flag was hard-coded.
   - Gate (vii) was automatic under the bound. Every cheapest path's set is now checked to be a bond of the size item 3
     states, in both readings, with and without S.
   - The loose bound's validity is checked, and gate (ix) covers the loose reading.
   - A distinction with three holders stops the run.
   - The canonical K1–K3 test runs on the least cuts of the smaller rounds (gate x).
4. **Notes adopted.**
   - Item 5 now states only the offshoot pairs' bound; P2 carries the rest.
   - The comparison of two neighbouring paths with one is made at equal length: 6L + 4 against 4L + 2 at m = 3.
   - The literature's lattice, orthant and taxicab norm are each named once. The other words of space are replaced.
     The population heading no longer says "weighting", and every fraction is over pairs counted once.
   - Prior work on cycles of knots shortening a ruler is added.
5. **The reviewer's computations outside the population** (disclosed above), which informed P1's statement but are not
   evidence about m = 3 and 4:
   - With S barred, B = W + 1 at every pair read for five and six knots.
   - For five or more knots the full B equals W° + 1, the cheapest path with S counted as one knot of 2m places, less
     one for each step between S and a P_{e_i}. W° fails at m = 3: the reviewer's set at round 4 beats it by holding a
     five-place P_{e_1} with three of its places inside. W° is measured here (P3), not predicted.

## Results (28 November)

> **Refereed (R1, confirmed with fixes, one Block; [report](referee-R1/report.md)).** Corrections in full at the top of
> [the decision](decision.md):
> - **Block:** the G row's "holds" is withdrawn. The direct optima agree; gate (i) accepted 218 of the required 300
>   joined controls; gate (iv) failed on the copied sets (a pair read through its orbit carries the representative's
>   set; the referee's [direct witnesses](referee-R1/bonds.json) replace them); gates (vii) and (x) had narrower
>   coverage than stated.
> - A cheapest path can pass another member of the same round, so "through their past" is withdrawn.
> - P2 holds from round two. The counting is one per unordered pair per round and reading.

The run took 717 seconds under a 4 GiB cap with one thread (unit `ruler-grown-run`, peak 207 MiB). Outputs:
[gates](gates.json), [summary](summary.json) and [every pair](rounds.json.gz). Population fractions and step means count
each unordered pair once per round and reading; controls count patterns and queries (R1).

| # | Verdict | Count |
| --- | --- | --- |
| G | **fails as frozen (R1)** | (i) 218 random joined patterns (of the 300 required) and 267 knot pairs, no disagreement. (ii)–(vi) hold at every round. (vii) Every cheapest path's set is a bond of the stated size. (viii) and (ix) hold on every orbit and every pair read in full. (x) All 400 least cuts tested are knots. |
| P1 | **fails at m = 3; holds at m = 4** | With S barred: held reading 42 of 917 pairs below W_S + 1, all at m = 3 rounds 5 and 6, each by one; loose reading 51 of 365, all at m = 3 rounds 4 and 5, by one (three by two). At m = 4 no pair departs in either reading (371 and 95 pairs). 36 pairs are separated by S at round 2. |
| P2 | holds | B ≥ 2s at all 953 pairs. B = s + 1 at exactly the 27 offshoot pairs (m a round). |

**What the departures are.** Every departure the run read, held or loose, full or with S barred, has a least set of one
of two kinds:
- **It holds a start knot.** These are item 6's start sets: the start knots and P_0 meet each other, and their whole cut
  is 2m.
- **It holds a chain cycle, at m = 3 only.** A chain cycle is the four knots E_i^r, E_i^{r+1}, P_{(r+1)e_i}, P_{re_i}.
  A cheapest route can pass a pure sum P_{re_i} by its three offshoots E_i^{r−1}, E_i^r, E_i^{r+1}. At m = 3 the pure
  sum has five places, and three of them (the pure sums on either side and its own offshoot) then lie on the route, so
  adding it to the set saves one distinction.
- At m = 4 the pure sum has six places and adding it saves nothing. This is the mechanism the frozen "Why P1" named and
  judged absent. In the held reading at m = 3 rounds 5 and 6 the least set is the cheapest path plus such a pure sum
  (for example P_{(2,0,0)}).

**P3, measured.**

| m | Round | Pairs | B = W + 1 | B − W − 1 = −1 / −2 | B = W° + 1 | Mean B at s = 1, 2, 3, … |
| --- | --- | --- | --- | --- | --- | --- |
| 3 | 2 | 15 | 9 | 6 / 0 | 15 | 3.5, 6.0, 7.0 |
| 3 | 3 | 36 | 30 | 3 / 3 | 36 | 3.5, 7.5, 9.0, 9.0 |
| 3 | 4 | 78 | 66 | 12 / 0 | 66 | 3.7, 9.0, 10.8, 11.5, 11.0 |
| 3 | 5 | 153 | 141 | 12 / 0 | 141 | 3.9, 9.6, 13.7, 14.4, 14.4, 13.0 |
| 3 | 6 | 276 | 270 | 6 / 0 | 270 | 4.1, 10.2, 15.1, 17.9, 17.6, 17.0, 15.0 |
| 4 | 2 | 28 | 16 | 12 / 0 | 28 | 5.0, 8.0, 9.0 |
| 4 | 3 | 91 | 67 | 12 / 12 | 91 | 4.6, 10.1, 11.5, 11.0 |
| 4 | 4 | 276 | 268 | 0 / 8 | 276 | 4.8, 12.0, 14.9, 15.2, 13.0 |

- **B is not a function of s at any round.** At each of the 222 pairs one step apart, B is the cheapest common parent's
  places minus one: 2 beside an offshoot, and 4, 5 or 7 elsewhere.
- **The mean is not monotone in s.** It falls at the last step in five of the eight rounds (R1). At m = 3 round 6 it
  rises from 4.1 at one step to 17.9 at four, then falls to 15.0 at seven. The farthest pairs sit at the ends of the pure sums, where the cheapest routes run down the offshoot chains.
- **B = W + 1 at 867 of 953 pairs.** Every departure is by one or two.
- **The reviewer's count W°** (S as one knot of 2m places, less one per step between S and a P_{e_i}) gives B = W° + 1 at
  every pair at m = 4 and at m = 3 rounds 2 and 3. At m = 3 rounds 4–6 it is one too high at 12, 12 and 6 pairs: the
  chain cycles, alone or beside the start.
- **The least sets.** Most are paths (no cycle). Those with three cycles at m = 3, or six at m = 4, hold the whole start
  (m + 1 mutually meeting knots).
- **The loose reading.** B_loose − B lies between 2 and 8. Where both readings are paths it is the two members' places
  minus two each.

**What it says.**
- **The law's bond distance does not read the round's steps.** At every pair read it is at least twice the witnessed
  steps. It equals steps plus one only beside an offshoot, the one place where the built weaves' ruler appears.
- **What it reads is a cheapest path in the history through that round** (which can pass another member of the same
  round, R1), each knot counted by its places minus two: exactly at 867 of the 953 pairs, and within two at the rest. It is shortened only
  where the start knots meet each other, or, at m = 3, where a pure sum can be passed by its three offshoots.
- **The far pairs are read closer than the middle ones,** through the offshoot chains that run back to the start.
- These are finite counts on two start families through rounds 6 and 4. P2 is computed, not proved, and shown from
  round two.
- **Prior work missed (R1).** The study of faithfully grown overlapping patterns, `OVERLAP-READ-20261111-001`, found
  different bond distances at the same three-step separation under not-all-equal. The parity study of ring growth,
  `RING-READ-20261118-001`, recovered grown knots from distinction bond distances.
