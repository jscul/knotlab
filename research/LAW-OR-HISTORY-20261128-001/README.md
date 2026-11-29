# Law or history: does the not-all-equal law read the grown round's steps where parity does not?

Epic `LAW-OR-HISTORY-20261128-001`, under G1 Space from a law, at the owner's go-ahead ("Yes, let's do 1") on the
direction recommended after the ruler study: test that study's one untested scaffold, the law. The epic is a discovery
root owned by the ruler study's scope (commits through `commit_epic.py --id RULER-GROWN-20261128-001`). Design and
predictions frozen before the run, after a review (section "Review before the freeze").

Seen before the freeze:
- brute-force explorations and the gates on random two-holder patterns outside the population;
- the pre-freeze reviewer's computations on starts with five and six mutually sharing knots;
- timings.

No not-all-equal bond distance between members of the population had been read. Results follow in sections of their
own; nothing above them changes except by a dated notice. The canonical K1–K3 test and the growth law are unchanged.

## The question

- **The ruler study.** On the widening rosters the members of one round are the literature's simplex lattice in
  witnessed steps. Under parity the law's bond distance between two members, B_par, is at least twice their steps at
  all 953 pairs read, and steps plus one only beside an offshoot.
  - On 867 pairs it equals the cheapest path count plus one in the history through that round (W + 1, each knot
    counted by its places minus two; the path can pass another member of the round).
  - On the other 86 it is one or two below W + 1 (`RULER-GROWN-20261128-001`, refereed).
- **The built weave.** Under not-all-equal, the open balanced weave's bond distance is steps plus one between any two
  distinctions (`RULER-20261111-001`). There every distinction has six holders; growth's histories give every
  distinction at most two (the roster proof).
- **The question.** On the same histories, what does the not-all-equal law read between members? Does it read the
  round's steps? If not, does it read the cheapest path count, or does it, like parity, read less at some pairs?

## Argued by hand (each checked in the run)

Throughout: every distinction has one or two holders, every loose distinction is wired to one outside knot that
carries no law, every knot has at least three places, two knots meet at most once, and the knots with the outside
knot are joined. Fix values on a set F of distinctions. A knot whose fixed distinctions all have one value c **needs**
a free distinction valued 1 − c. A knot with none fixed needs both values. Any other knot needs nothing. The values
extend to a state exactly when the free distinctions can meet every need, and that question splits over the **parts**
of the free distinctions (knots joined by free distinctions, the outside knot joined to its loose ones).

1. **The outside lemma.** A part holding the outside knot can always meet its needs.
   - Take a tree of the part's free distinctions grown from the outside knot. A knot's distinction toward the outside
     knot, one step up the tree, is its own; give every other free distinction any value.
   - Starting from the knots most steps from the outside knot, each knot sets its own distinction:
     - to its need;
     - or, needing both, to the opposite of one of its other free distinctions (it has one, since a knot needing both
       has at least two free places);
     - or to anything.
   - A knot's setting fixes only its own distinction, whose other holder is a step nearer the outside knot and sets its
     own later. The outside knot needs nothing.
   - Nearest known: a connected graph that is not an odd cycle has a 2-colouring of its edges in which every vertex of
     degree at least two sees both colours (Bondy and Murty, 1976, §6.1, the literature's), used by
     `NAE-GROWTH-20261119-001`'s T2. This adds fixed values and an outside knot that needs nothing.
2. **Every not-all-equal bond holds a joined set's whole cut.** Let F be a bond holding a distinction of members u and
   v (members hold loose distinctions).
   - By K1 some values on F do not extend, so some part fails; by item 1 it misses the outside knot. So every
     distinction leaving its knots C, loose ones included, is in F.
   - By K2, F holds only distinctions of C's knots: a fixed distinction away from C could be freed without curing the
     failing part.
   - So F is C's cut plus a set X of meetings inside C. A distinction of u in X would put u in C, whose loose
     distinctions are in the cut, so the cut holds a distinction of u and one of v. Hence |F| ≥ |cut(C)|.
3. **Absorption (the reviewer's lemma).** The least cut of a joined set holding a distinction of each of two members has
   its rest joined.
   - Suppose a part D of the rest misses the outside knot. D holds no loose distinction, and all its meetings leaving D
     go to C.
   - So the cut of C ∪ D is C's cut less those meetings: strictly smaller.
   - It still holds a distinction of u: u, having loose distinctions, is not in D, so a distinction of u running from C
     to D puts u in C, whose loose distinctions stay in the cut.
   - Parity's bonds are exactly such cuts with the rest joined (`BOND-NEXT-JOIN-20261117-001`, §2), so the least cut is
     B_par + 1. With item 2, **B_NAE ≥ B_par** at every pair.
4. **The tree rule (the reviewer's).** A part can fail for some values exactly when:
   - it misses the outside knot;
   - its free meetings form a spanning tree of its knots;
   - every fixed meeting inside it joins two knots of one colour in that tree's 2-colouring.

   Knots needing both values impose nothing. The proof:
   - item 1's argument works rooted at any knot that needs nothing, so a part with such a knot never fails;
   - if the free meetings hold a cycle, root a spanning tree at one end of an extra free meeting and give that meeting
     the root's missing value; the subtrees then complete;
   - on a tree, what each subtree requires of its meeting with its parent is computed from the leaves up, and failure
     forces the required values to alternate along every tree meeting.

   So a bond's X is exactly the meetings inside C outside the tree, and every one closes an odd cycle. Its size is
   |F| = |cut(C)| + c(C) = Σ_C (places − 2) + 2 − c(C), where c(C) counts C's independent cycles of meetings. Each
   cycle saves one distinction under not-all-equal, two under parity, and must be odd.
5. **The forcing chain.** Let P be a path of knots with no meeting between non-consecutive knots, from a knot meeting u
   to one meeting v and avoiding u and v, whose rest with the outside knot is joined. P's cut is a not-all-equal bond:
   - K1: P's part is P, with a spanning tree of free meetings and nothing fixed inside (item 4);
   - K2: freeing any distinction of the cut joins P's part to the outside knot's part, the only other part (item 1);
   - K3: item 1 with nothing fixed.

   So B_NAE ≤ W + 1. The cheapest path has no meeting between non-consecutive knots, since every knot counts at least
   one.
6. **Corollaries.** From items 3 and 5: B_par ≤ B_NAE ≤ W + 1. With the ruler study's refereed P2:
   - **B_NAE ≥ 2s at every pair**, and B_NAE = s + 1 exactly at the m offshoot pairs of each round (W + 1 = 2 there). The
     not-all-equal law does not read the round's steps either.
   - **B_NAE = W + 1 at the 867 pairs where B_par = W + 1.**

   So the only open pairs are the 86 where parity reads below W + 1.
7. **The exact reader** (by items 2 and 4). B_NAE + 1 is the least |cut(C)| + c(C) over joined sets C whose cut holds a
   distinction of each member and whose meetings inside admit a 2-colouring with the two-coloured ones a spanning tree,
   among those whose F passes K2. K2 can fail only where the rest is not joined. An integer program reads the least
   such C. Its tree and colouring are checked independently, and its F is checked as a bond part by part; a C whose F
   fails is excluded and the next one read. At the smaller rounds a second, independent reader lists every joined C
   with a cut of at most W + 1 and every X, checking each as a bond part by part. The population reads use item 1 for
   parts holding the outside knot; gates (i) and (ii) check that use.

## Population

The ruler study's histories, members and pairs: m = 3 through round 6 and m = 4 through round 4, every pair of members
of each round from round 2. Every count is one per unordered pair per round.
- **P1's population:** the 86 pairs where B_par < W + 1 (from the ruler study's archive):
  - 60 at the rounds read in full (m = 3 rounds 2–4: 6, 6, 12; m = 4 rounds 2–3: 12, 24), each read directly by both
    readers;
  - 26 at the larger rounds (m = 3 rounds 5–6: 12, 6; m = 4 round 4: 8), one representative per symmetry orbit read by
    the program.
- **Every pair:** W, the cheapest path's cut as a not-all-equal bond, the corollaries.
- **At the rounds read in full:** the least cut (absorption gate) and the canonical test on the path bonds.
- **The law's histories.** Not-all-equal growth from the same starts is checked to give the same histories (gate iii).

## Prior work in the program

`python3 -B scripts/track.py objects "not-all-equal bond distance graph-like bases two holders each distinction" --until 2026-11-28 --exclude LAW-OR-HISTORY-20261128-001`, with two narrower searches (bonds on knot
trees, cuts and rings; not-all-equal growth and members).
- `RULER-GROWN-20261128-001` and its referee: parity's reading of the same pairs.
- `NAE-GROWTH-20261119-001`: T2, no not-all-equal junction is ever implied under two holders, by the classical
  two-colouring lemma.
- `NAE-METRIC-20261118-001`: not-all-equal bond distance on graph-like bases (each distinction in at most two knots).
  `FREE-READ-20261118-001` and `RANDOM-FATES-20261112-001` (T1): steps plus one on knot trees and on patterns with no
  cycle of knots.
- `OVERLAP-READ-20261111-001`: different not-all-equal bond distances at one three-step separation on faithfully grown
  overlapping patterns.
- `RULER-20261111-001`: the built weave's ruler.
- `BOND-NEXT-JOIN-20261117-001` and `FRESH-COUNT-20261118-001`: parity's bonds as cuts.

What this adds: items 1–4 on two-holder systems with an outside knot, and the two laws compared on one history.

## Predictions (frozen)

| # | Prediction | Fails when |
| --- | --- | --- |
| G | Gates:<br>(i) on 150 draws of random small two-holder patterns (each drawn until it is joined to the outside, meets at most once and has knots of at least three places; a draw with no allowed state is counted and skipped): the part test equals brute force on every set, with and without item 1; the tree rule equals the part test on every part; no bond fails in the outside knot's part; every bond has one failing part, holds its whole cut and has cut(C) + c(C) distinctions; for pairs of knots holding loose distinctions, the least cut equals the least parity bond, B_par ≤ B_NAE ≤ W + 1, and both readers return the brute-force least bond;<br>(ii) on 2,000 draws of random patterns, fixed sets and values, every part holding the outside knot meets its needs;<br>(iii) not-all-equal growth gives the same histories at every round read;<br>(iv) W agrees with the ruler study and every cheapest path's cut has its rest joined, at every pair;<br>(v) every cheapest path's cut is a not-all-equal bond, at every pair;<br>(vi) the canonical K1–K3 test passes on every path bond of at most 10 distinctions at the rounds read in full and on every bond the program finds below the path (of at most 14);<br>(vii) at those rounds the least cut equals B_par at every pair (item 3) and every least cut set checks;<br>(viii) there the two readers agree at every departure;<br>(ix) B_NAE is constant on every symmetry orbit of departures read in full. | any gate fails |
| P1 | Not-all-equal reads exactly the cheapest path count: B_NAE = W + 1 at all 86 pairs where parity reads less. | one such pair with B_NAE < W + 1 |
| P2 | Measured: B_NAE − B_par and B_NAE − (W + 1) at the departures, by round; the sets found below the path, if any. | — |

The corollaries of item 6 are scored as checks in the summary, not as predictions.

**Why P1.** It is a judgment.
- Below W + 1 needs a valid C with an odd cycle (item 4). Every meeting except those between two start knots joins the
  two classes of one 2-colouring of the history: P_x by |x| mod 2, E_i^r by r + 1, R_i by 1, P_0 by 0. So every odd
  cycle uses a meeting between start knots.
- A path with no extra meeting holds at most two start knots. Closing an odd cycle needs a third start knot or P_0,
  which counts m − 1 or 2m − 2, against a saving of one.
- The reviewer's closest valid C near the start counted 19 against 8.
- P1 rests on these histories' structure: on random two-holder patterns not-all-equal reads below W + 1 at 107 of 460
  pairs (the reviewer's count).

**What each outcome would say.**
- If P1 holds, not-all-equal reads exactly the cheapest path count plus one between the members of a grown round, and
  parity reads up to two less where cycles of the history allow it. Neither reads the round's steps (item 6).
- If P1 fails, odd cycles through the start knots also shorten not-all-equal's bonds, by one each.

## Explorations before the freeze (outside the population)

- **A first form of item 2 was too narrow.** Bonds as a joined set's cut plus meetings closing odd cycles, every knot
  of the set with a fixed distinction:
  - with knots meeting more than once allowed: 96 of 873 bonds outside it;
  - with single meetings: 392 of 5,827 outside it.

  The missing bonds have a knot needing both values. Every set of the first form was a bond. The general item 2 and
  the tree rule (item 4) cover them.
- **The two laws compared.** On 200 random patterns with single meetings, over 660 pairs of knots holding loose
  distinctions, the least not-all-equal bond minus the least parity bond was 0 at 605 pairs, 1 at 46 and 2 at 9. It was
  never negative, as items 2 and 3 now prove.

## Scaffolds

- The start family, rounds and member reading are the ruler study's (A321); no new scaffold.
- The exact readers are complete by items 2 and 4.

## Compute

Timed before the freeze, printing counts and seconds only.
- 20 draws of gate (i) took 17 s.
- A departure takes about 1 s for each reader at the rounds read in full.
- A representative takes 3 to 6 s for the program at the larger rounds.
- The path bond's check is instant.

The whole run is estimated at 5 to 10 minutes, under a 4 GiB cap with one thread, registered in `docs/LONG_RUNNING.md`.
Outputs: `gates.json`, `summary.json` and `rounds.json.gz`.

## Review before the freeze

The advisor was unavailable (claude-fable-5-2 not recognized and the Fable usage limit reached; logged). An
independent reviewer read the design and the code, reasoned by hand about the population, and computed only outside
it: random two-holder patterns and starts with five and six mutually sharing knots. Its findings and what changed:

1. **Blocking: the draft's P1 (B_NAE ≥ 2s, s + 1 only at offshoot pairs) was decided by hand.** The reviewer's
   absorption lemma (item 3) gives B_cut = B_par. With item 2 that gives B_NAE ≥ B_par, and the ruler study's refereed
   P2 finishes it. The reviewer checked the lemma at 282 random pairs and 53 representatives of five and six knots. The
   draft P1 is now item 6, scored as a check. The prediction is the one open question: whether not-all-equal reads
   below W + 1 at the 86 departures (the draft's P2, now P1).
2. **Blocking: the exact search could report "no bond below the path" silently.** A listing that reached its limit, or
   a solver time-out, was read as a complete listing. Both now stop the run, and the listing stops once its sizes reach
   the best found.
3. **Should fix, adopted.**
   - P1's population is the 86 departures.
   - The tree rule is item 4, checked in gate (i) on every part. It gives the exact reader of item 7 (the reviewer's
     single program, rewritten here), which reads the 26 departures at the larger rounds that were otherwise left between
     bounds.
   - Item 5 needs consecutive knots meeting once: a path of two knots meeting twice has a cut that is not a bond. The
     histories have no doubled meeting (the ruler study's history gate).
   - Item 7 states that the population reads use item 1.
   - Gate (vi) tests every set found below the path.
   - The largest exact reads were timed.
4. **Notes adopted.**
   - Item 1 needs only two free places for a knot needing both values.
   - The part test's reason is that a knot needing nothing makes its part unable to fail.
   - "Why P1" uses the reviewer's 2-colouring and says that P1 rests on the histories' structure.
   - The path bond is checked at every pair, not only at representatives.
   - `OVERLAP-READ-20261111-001` is cited.
   - Words: steps in a tree for "farther" and "nearer", no unqualified distances, "knot" for "junction".

## Results (28 November)

> **Refereed (R1: refuted on the universal claims, three Blocks; the finite results stand; [report](referee-R1/report.md)).**
> Corrections in full at the top of [the decision](decision.md). In short:
> - Item 3's comparison needs the least eligible cut to have at least three distinctions.
> - Item 5's bound needs a cheapest path with joined rest.
> - Both conditions hold on the eight rounds tested; the referee's patterns break each elsewhere.
> - The G row's "holds" is withdrawn: gate (i) fails as written.
> - "Neither law reads the round's steps" holds on these eight rounds only. The three-or-more-holder case remains
>   open.
> - Item 4: a knot with no fixed distinction still needs both values; the hand items are for finite systems.

The run took 208 seconds under a 4 GiB cap with one thread (unit `law-or-history-run`, peak 194 MiB). Outputs:
[gates](gates.json), [summary](summary.json) and [every pair](rounds.json.gz). Population counts are one per unordered
pair per round; the gates count patterns, parts, bonds and queries.

| # | Verdict | Count |
| --- | --- | --- |
| G | **fails as written (R1)** | (i) 150 of 150 draws, 672,024 parts, 4,347 bonds, 531 knot pairs, 1,062 runs of the program and 1,028 of the enumeration, no disagreement of any kind. (ii) 2,000 of 2,000 parts holding the outside knot met their needs. (iii)–(v) hold at every round and every pair. (vi) 140 sets passed the canonical test. (vii) The least cut equalled B_par at every pair of the rounds read in full. (viii) The two readers agreed at all 60 departures there. (ix) holds. |
| P1 | **holds** | At all 86 departures B_NAE = W + 1: 66 read directly (60 at the rounds read in full, 6 representatives at the larger rounds) and 20 through their orbits. |
| P2 | measured | Below. |

The corollaries of item 6, scored as checks, hold at all 953 pairs: B_NAE ≥ 2s, B_NAE = s + 1 exactly at the 27 offshoot
pairs, and B_NAE ≥ B_par.

**P2, measured.**

| m | Round | Departures | B_NAE − B_par | Sets listed by the enumeration |
| --- | --- | --- | --- | --- |
| 3 | 2 | 6 | 1 at all 6 | 1 each |
| 3 | 3 | 6 | 1 at 3, 2 at 3 | 4 or 12 |
| 3 | 4 | 12 | 1 at all 12 | 1 each |
| 3 | 5 | 12 | 1 at all 12 | not run (larger round) |
| 3 | 6 | 6 | 1 at all 6 | not run |
| 4 | 2 | 12 | 1 at all 12 | 1 each |
| 4 | 3 | 24 | 1 at 12, 2 at 12 | 2 or 12 |
| 4 | 4 | 8 | 2 at all 8 | not run |

**What it says.**
- **Not-all-equal reads exactly the cheapest path count plus one between the members of a grown round,** at all 953
  pairs: 867 by item 6, 86 read exactly. Parity reads the same count at 867 pairs and one or two less at the other 86,
  where cycles of the history let a set save two distinctions per cycle. Under not-all-equal a cycle saves one only if
  it is odd, and the only odd cycles run through the start knots' own meetings, where closing one costs more than it
  saves.
- **Neither law reads the round's steps on these eight rounds** (item 6, with its conditions met here, R1). Both laws'
  bond distance between two members is at least twice their witnessed steps, and steps plus one only beside an
  offshoot. This is a finite statement about these rounds, not a theorem about two holders (R1).
- These are counts on two start families through rounds 6 and 4. Items 1, 2 and 4 are proved for finite two-holder
  systems with an outside knot; item 3's comparison with parity needs a least eligible cut of at least three
  distinctions, and item 5's bound a cheapest path with joined rest (R1). P1 is computed on the 86 departures, not
  proved.
- **Prior work missed (R1).** The bond-metric study, `BOND-METRIC-20261118-001`, compared parity and not-all-equal on
  other meeting patterns. The distance-information study, `DISTANCE-INFO-20261117-001`, distinguished two-place parity
  ties from canonical bonds of at least three distinctions.
