# Why births under the meeting rule cannot lay the two-layer stages

`LAY-TWO-20261201-001`. Hand proofs for the take count, for the advisor's 16-law stage and for its all-private layout,
with the engine facts each step uses. The other layouts and the 24-knot carrier rest on the exhaustive search
(`roles.py`, `README.md`). Referee R1 confirmed with fixes, no Block, and proved the mixed layouts and the 24-knot
carrier by hand ([cover argument](referee-R1/cover_argument.md)); its wording fixes are applied below.

## The setting

A growth under a recorded meeting-rule form: the taking rule MET, short members cancelled with offshoots
(CANCEL-OFFSHOOT), release (RELEASE), no fillers and no bar on offshoots, fresh distinctions FLOOR0 or FLOOR1, and any
choice of take (oldest, newest, by count, or every eligible take as a branch). It starts from any structure in which
every distinction has one or two holders, which every census start does (`research/FORBID-EDITS-20261126-001/forbid.py`
64–94). The engine is `experiments/PARTS-MEET-AGAIN-20261124-001A/PARTS-MEET-AGAIN-20261124-001A-E001_meet_again/pm.py`
(cited by line below) with the definitions of `PARTS-MEET-AGAIN-20261124-001` and `RING-IN-BALANCE-20261123-001`.

## Engine facts

- **E1. A usable loose distinction is dealt if the next round completes, to a child of its holder.** A member is a knot
  holding a usable loose distinction (`usable`, 214–216; `live_members`, 606–614). In a round every member assigns every
  usable loose distinction to a birth, one per birth it is a parent of: the dealing loop raises an error if any is left
  (836–866). Under RELEASE a member keeps none (808), with no fillers and no bar nothing is barred, and a short member
  makes an offshoot from each (796). A distinction loose at the start of a round therefore goes to exactly one birth of
  that round, whose parent held it. A distinction made fresh in round r has its second holder in round r + 1, a start
  knot's loose distinction in round 1, and a start-shared distinction has two start knots as holders.
- **E2. A birth receives exactly one distinction from each of its parents.** A join's parents are members of one round.
- **E3. A birth takes at most one distinction.** The take has at least two holders at the start of the round, and no
  parent holds it (`take_candidates`, 672–715; step 5′, 894–937; definitions of `PARTS-MEET-AGAIN`, section 2 items 2
  and 4: "Every taking rule adds at most one distinction to a birth, except CARRY").
- **E4. Fresh count.** A birth with p received and t taken distinctions gets max(3 − p − t, 0) fresh ones under FLOOR0
  and max(3 − p − t, 1) under FLOOR1 (`fresh_count`, 110–124; inputs counted at 996). The knot law is not-all-equal
  throughout; the closing exceptions apply only to parity.
- **E5. (Whole stage only.)** A take is held at the start of the round by a knot that meets every parent, and a birth
  that takes nothing had no candidate (`take_candidates`; the chooser takes one whenever the list is not empty).

So every holder of a distinction is exactly one of: its **first** holder (a start knot, or the birth that made it
fresh), its **second** holder (a start knot sharing it, or the birth that received it loose), or a **later** holder,
which took it. A start knot takes nothing, and a later holder is made in a round after the second holder was made.

## The take count

**Lemma 1.** For any set S of at least two laws of a grown stage,
Σ over distinctions x of max(0, h_S(x) − 2) ≤ |S| − 2, where h_S(x) is the number of laws of S holding x.

*Proof.* Order S by round of birth, start knots first, ties in any order. A law that is the third or later holder of x
within S took x: if its two earlier holders in S were made in earlier rounds, x had two holders at the start of its
round; if one was made in the same round, x was not loose at the start of that round (a loose distinction goes to one
birth only, E1, and cannot be taken, E3), so it had two holders then too. Each law takes at most one (E3), and the
first two laws of S are never third holders within S. ∎

| Built carrier (`TWO-STACK-20261130-001`) | Laws | Holders | Left side | Right side | Outcome |
| --- | ---: | --- | ---: | ---: | --- |
| 36-knot | 36 | 4 on all 27 | 54 | 34 | In no grown stage |
| 27-knot | 27 | 3 on all 27 | 27 | 25 | In no grown stage |
| 24-knot | 24 | 2, 4, 2 in each block | 18 | 22 | Not excluded by the count |
| 16-law (every layout) | 16 | 4 on six, 2 on twelve | 12 | 14 | Not excluded by the count |

**Lemma 2 (roles).** Let S be a set of three-place laws of a grown stage, all of whose distinctions are held at least
twice in S. Write I = 3|S|, D for the number of distinctions S holds, s for the start knots in S, and o for the
number of first or second roles of S's distinctions held by laws outside S. Then the number of takes by laws of S is
I − 2D + o, and it is at most |S| − s.

*Proof.* Each of the I holdings in S is a first, second or later holding; S holds 2D − o of the first and second ones
and the rest are takes. Each born law takes at most one and a start knot none (E3). ∎

For the 16-law stage, I − 2D = 48 − 36 = 12, so **o + s ≤ 4**, and every law that is not a start knot takes at most one.

## The 16-law stage

Four four-law covers sit on the four crossing triples (0,2,4), (0,3,5), (1,2,5), (1,3,4) of six held blocks, which meet
pairwise in one block. In each block one member is shared by the two covers through it (held four times) and the other
two are private, one to each cover (held twice). A cover's four laws read its three shared members s_a, s_b, s_c and
three private ones p_a, p_b, p_c in one of two layouts:

- **hub layout** (the advisor's): (s_a,s_b,s_c), (s_a,p_b,p_c), (p_a,s_b,p_c), (p_a,p_b,s_c): the three laws other than
  the hub pairwise share a private distinction, which no other law holds;
- **centre layout:** (p_a,p_b,p_c), (p_a,s_b,s_c), (s_a,p_b,s_c), (s_a,s_b,p_c): the centre shares one private
  distinction with each of three leaves, and only leaves hold shared distinctions.

Every one of the 16 layouts binds: on the 18 held distinctions the six held-block majorities realize exactly the 18
words the four upper laws allow; with three further free blocks each crossing triple and the top take exactly the six
unequal words, and deleting any one law lets an equal top word occur (`orient16.py`, `out/binding16.json`). A whole
stage of only these laws has 18 distinctions, and extra laws may shrink the image; the exclusion concerns containing
the laws.

### Theorem A: the hub layout (L16-0000, the advisor's stage)

No stage grown as in the setting contains the 16 laws of the hub layout, whatever other laws it has.

*Proof.* Take a cover whose three private distinctions have both their first and second holders among the 16. By E1,
each pair of its three non-hub laws is then either two start knots or a parent and a child made in consecutive rounds.
Three born laws cannot pairwise differ by one round (three differences of ±1 cannot sum to zero), and with exactly one
start knot the other two would both be its children, made in round 1, yet differ by one round. So such a cover has at
least two start knots. Every other cover has an outside role on a private distinction. The covers' non-hub laws are
disjoint, so with a covers of the first kind, s ≥ 2a and o ≥ 4 − a. With o + s ≤ 4 this gives a = 0, s = 0 and o = 4,
one outside role in each cover's private distinctions. Lemma 2 then gives 16 takes: every law takes. A law made in the
earliest round in which any of the 16 is made takes a distinction with two holders made before it, so neither is among
the 16: that distinction has two outside roles, and o ≥ 5. Contradiction. ∎

The proof uses E1, E3, Lemma 2 and the order of takes. It needs no bound on the start's size, the number of outside
laws, the fresh count or the choice.

### Theorem B: the centre layout (L16-1111)

No stage grown as in the setting contains the 16 laws of the centre layout, whatever other laws it has.

*Proof.* Only the 12 leaves hold shared distinctions, two each. Each of the six shared distinctions has four holders
among the 16, at most two of which are its first and second holders, so at least two leaves took it, and one more for
each of its first two holders outside the 16. That is at least 12 takes by 12 leaves taking at most one each (E3). So
every leaf takes exactly one shared distinction, and every shared distinction has a leaf as its second holder. A leaf
ℓ takes b(ℓ), whose second holder ℓ′ is a leaf made before ℓ; ℓ′ takes b(ℓ′), whose second holder is made before ℓ′,
and so on without end through 12 leaves. Contradiction. ∎

The proof uses only E3 and the order of takes, not E1: it holds however late a member deals its loose distinctions.

### The mixed layouts and the 24-knot carrier

For the 14 layouts with one to three centre covers, and for the 24-knot carrier (whose six covers are three of each
layout), the search finds no assignment of roles and rounds meeting E1 to E4 (README.md). Its inclusion-minimal sets
of facts with no solution in this encoding use E1, E3, E4's counts and the order of takes, as in Theorem A
(`out/cores.json`). The referee proves these cases by hand ([cover argument](referee-R1/cover_argument.md)): in a
target of m covers the knots that take nothing and the outside first or second roles total exactly m; each cover needs
at least one; so each has exactly one, every knot holding a shared member takes, and the earliest such knot has no
earlier holder to take from.

## What this does not cover

- Two-layer carriers made otherwise: five-law covers, analogous joint constructions on four crossing triples,
  carriers with unread distinctions, and bindings on actual states not forced by crossing triples.
- Other settings: SHORT-TAKES and CARRY (a birth may hold two old shared distinctions), HOLD and CANCEL-WAIT (a member
  may deal a loose distinction later), starts with a distinction held three times or more. `out/probes.json` gives the
  necessary-condition search under a later dealing round and under two takes per birth, as probes only.
