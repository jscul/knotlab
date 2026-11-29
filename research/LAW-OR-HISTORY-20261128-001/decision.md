# Law or history: not-all-equal bond distance equals the cheapest path count plus one on the eight grown rounds tested

> **Referee report R1, 28 November 2026: refuted on the universal claims, three Blocks; the finite results stand**
> ([the report](referee-R1/report.md)). An exact search at all 953 pairs found B_NAE = W + 1 at every one; P1 and P2
> stand. Read this record with these corrections (logged in `docs/CORRECTIONS.md`):
> - **Block: the lower bound B_par ≤ B_NAE is not universal.** A canonical knot needs at least three distinctions, and
>   the least eligible cut can have two (a two-place parity tie). The referee's pattern has B_par = 4 > 3 = B_NAE. What
>   stands: the least eligible cut has its rest joined; if it has at least three distinctions it is a parity bond and
>   B_par ≤ B_NAE; in general its size bounds B_NAE + 1 from below.
> - **Block: the upper bound B_NAE ≤ W + 1 needs a cheapest path with joined rest.** The referee's bipartite pattern,
>   where every cheapest path leaves a tree of knots cut off from the outside, has B_NAE = 7 > 6 = W + 1. The comparison
>   holds when the least eligible cut has at least three distinctions and some cheapest path has joined rest; both hold
>   on the eight rounds tested.
> - **Block: the gate verdict.** "All nine hold" is withdrawn. Gate (i) fails as written: 14 pairs had a two-distinction
>   least cut below the canonical parity bond size, three pairs with no bond and 17 with no cheapest path were skipped,
>   and the run checked one cheapest path per pair where 266 pairs have ties (the referee's checks of all 1,578 paths
>   passed).
> - **Narrowing: what the rounds tell.** "A round read as a space by the law's own ruler needs distinctions with three
>   or more holders" is withdrawn: the three-or-more-holder case remains open for these member readings, and two holders
>   alone do not force the obstruction (one three-place start knot growing three members gives s + 1 at every pair).
>   What stands: on these eight rounds, equal witnessed steps can give different held bond distances under either law;
>   not-all-equal gives W + 1 throughout, while parity gives a smaller value at 86 pairs.
> - **Narrowings: the explanations.** A knot with no fixed distinction still needs both values (it supplies no fixed
>   colour); the hand items are for finite systems; each fixed internal meeting closes one odd cycle with the chosen free
>   tree, and the size formula subtracts the set's independent cycles (two such meetings can lie on an even cycle); at
>   m = 3 round 3 a seven-meeting odd cycle through just two start knots exists (its bond, 18, is above the path's 10).
>   The least meeting count is 2s at 920 pairs and 2s − 1 at the 33 pairs of two newest offshoots.
> - **Not a block.** The counting statements; "140 sets" are 140 eligible path occurrences (54 distinct cuts within
>   rounds); "86 read exactly" are 66 direct solves and 20 by symmetry; two prior records missing
>   (`BOND-METRIC-20261118-001`, `DISTANCE-INFO-20261117-001`).


Epic `LAW-OR-HISTORY-20261128-001`, under G1 Space from a law, at the owner's go-ahead ("Yes, let's do 1") on the
direction recommended after the ruler study. A discovery root owned by the ruler study's scope. Design, frozen
predictions, review and results: [README.md](README.md); code [lawhist.py](lawhist.py); outputs
[gates.json](gates.json), [summary.json](summary.json) and [rounds.json.gz](rounds.json.gz). The ruler study's pairs,
m = 3 through round 6 and m = 4 through round 4, each unordered pair counted once per round. Independent referee pending
Refereed (R1: refuted on the universal claims, three Blocks; the finite results stand; [report](referee-R1/report.md)).

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — the not-all-equal law's bond distance between members of a grown round | **Status:** Successful | It equals the cheapest path count plus one at all 953 pairs (P1 held; the referee's exact search agrees). The universal bounds claimed by hand need two conditions, both met here (R1) |
| Local direction — the member ruler on two-holder rosters | Retire | On these eight rounds both laws read the cheapest path count, parity up to two less; not a theorem about two holders (R1) |
| Broader exploration — growth whose distinctions have three or more holders | Known alternatives | The built weave (six holders) reads steps plus one; three-holder growth and grown overlapping patterns exist in the record; members not read there |
| Long-term goal — G1 Space from a law | Obstruction learned | On these eight rounds equal witnessed steps can give different held bond distances under either law; the three-or-more-holder case remains open (R1) |

The study tested the ruler study's one untested scaffold, the law. Its hand items settle most of the question:
- a part of the free distinctions that reaches the outside knot can always meet its needs (item 1);
- so every not-all-equal bond holds a joined set's whole cut (item 2);
- the least such cut is parity's bond (item 3, the reviewer's absorption lemma);
- the forcing chain gives the cheapest path's cut (item 5).

So B_par ≤ B_NAE ≤ W + 1 on every two-holder system with an outside knot. With the ruler study's refereed counts, the
not-all-equal law also reads every pair of members at least twice their witnessed steps, and steps plus one only beside
an offshoot (item 6). The obstruction belongs to the two-holder history, not to parity.

The run read the 86 pairs where parity reads below the cheapest path count. Not-all-equal read exactly W + 1 at all
86 (P1).
- By the reviewer's tree rule (item 4), a not-all-equal bond is a joined set's cut plus the meetings inside it outside a
  2-coloured spanning tree, so each cycle saves one distinction, and only an odd one.
- These histories' only odd cycles run through the start knots' own meetings, where closing one costs more than it
  saves.
- Parity saves two per cycle of any kind, which is where its one or two below come from.

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Three or more holders: does any growth whose distinctions have three or more holders give members a bond distance that reads their steps? | 3/3 — Barrier | 2/3 — Testable | List the record's growths that make three-holder distinctions, define members and witnessed steps there, and read the bond distance on the smallest → it tracks steps plus one, or a first pair where it does not | Selected · awaiting go-ahead |
| 2 | Prove the ruler study's P2 for every round from round two; it now covers both laws | 2/3 — Theorem | 2/3 — Testable | Bound a joined set's cut by the members' meetings, with the start knots and the pure sums as cases → a proof, or a breaking pair at a larger round | Alternative · deferred |
| 3 | Prove this study's P1 by hand: not-all-equal reads W + 1 on these rosters | 1/3 — Incremental | 2/3 — Testable | The reviewer's reduction (a cheapest path plus closed trees with odd cycles) → a proof, or a valid set below the path | Alternative · deferred |
| 4 | Credit check for the readers line | 1/3 — Incremental | 3/3 — Ready | Read the cited works → credit lines | Alternative · deferred |

1. **#1, payoff 3/3:** items 2, 3 and 6 close the two-holder route for both laws, so a grown round read as a space by the
   law's own ruler needs distinctions with three or more holders, as on the built weave (six). That is G1's question
   9. **Concreteness 2/3:** the record has growth with pairs in three knots (`GROW-COUNT-20261111-001`) and grown
   overlapping patterns read under not-all-equal (`OVERLAP-READ-20261111-001`). With three holders a bond is no longer
   a cut, so the readers need the allowed states, by satisfiability on small patterns.
2. **#2, payoff 2/3:** a theorem for every round, now for both laws. **Concreteness 2/3:** the cut formula and the
   pre-freeze reviewers' counts by runs give a route.
3. **#3, payoff 1/3:** a local proof. **Concreteness 2/3:** the reviewer's reduction formula and 2-colouring.
4. **#4, payoff 1/3. Concreteness 3/3.**

**STOP** on the member ruler for two-holder rosters: both laws are read, and the obstruction is proved for two holders
(with the ruler study's computed counts for its last step). **GO** on three holders (#1), put to the owner, who has
chosen each step of this line in this session.

**Corrections:** none. The draft's first prediction was decided by hand before the freeze; the pre-freeze reviewer found
that, and the design was restated (the README's review section).

**Goals:** G1 gets an "obstruction learned" checkpoint row and a line under "Stands on". No goal changed.

**Assumptions:** none new. A321 (the member reading) gets a history line: tested under the second law.

**Scaffolds:**
- The start family, rounds and member reading are the ruler study's.
- The law, that study's untested scaffold, is now tested: both laws give the same lower bound, and differ only where
  parity's cycles save.

**Basket:** `BOTH-LONG-20261126-001#1` (3/3, 3/3) leads this line's group, with its open half ("does a least change flip
exactly two class labels?"); B196 (3/3, 2/3) follows. Neither was taken: the first belongs to the layer line, and B196
asks for a decision procedure on bounded reach.

**Advisor:** unavailable (claude-fable-5-2 not recognized, the Fable usage limit reached; logged). An independent
reviewer checked the design before the freeze. Its two Blocks were adopted:
- the draft's first prediction was provable (the absorption lemma);
- the exact search could report "no bond below the path" silently.

Its tree rule became item 4 and the exact reader. All its should-fix points were adopted.

## What was found

- **Gates.** All nine hold:
  - 150 random patterns with 672,024 parts and 4,347 bonds, no disagreement;
  - 2,000 parts holding the outside knot, all met their needs;
  - the same histories under both laws;
  - every cheapest path's cut a not-all-equal bond, at every pair;
  - 140 sets passed the canonical test;
  - the absorption lemma held at every pair read in full;
  - the two readers agreed at all 60 departures read in full.
- **Corollaries** (scored as checks): B_NAE ≥ 2s at all 953 pairs, s + 1 exactly at the 27 offshoot pairs, and
  B_NAE ≥ B_par.
- **P1** holds: B_NAE = W + 1 at all 86 departures.
- **P2.** B_NAE − B_par is 1 at 63 departures and 2 at 23 (m = 3 round 3: three; m = 4 round 3: twelve; m = 4 round 4:
  eight).

## Intuitions (exact links, not evidence)

- **What a law saves on a cycle.**
  - Under parity a bond is a minimal cut of the meeting graph (the literature's bond; the cut space's minimal words), and
    every cycle inside the set saves two distinctions.
  - Under not-all-equal the tree rule allows only meetings that join two knots of one colour of a 2-colouring of a
    spanning tree, so a set can fix exactly the meetings that make it fail to be bipartite. That is the literature's
    odd-cycle test (König: a graph is bipartite exactly when it has no odd cycle).
  - So on a bipartite two-holder history not-all-equal reads exactly the cheapest path count plus one.
  - Cheapest test: a history with no start clique (a bipartite start) should give B_NAE = W + 1 at every pair, by item 4
    alone.
- **Two holders make every bond a wall.**
  - When each distinction has at most two holders, every constraint sits on the meeting graph, and a bond must enclose a
    joined set of knots whose cut holds both members' distinctions.
  - A route between two members of a round is at least twice their witnessed steps long, since a step goes up through a
    common parent, and every knot on it pays at least one.
  - That is the literature's bound of a separating cut by path length, and it is why no law tested reads the round's
    steps here. With three or more holders a constraint can bind distinctions without enclosing knots, as on the built
    weave.
  - Cheapest test: direction 1.
