# The self-cover rule grows its own tower: proof, and what it hands in

`SELF-COVER-20261202-001`. A proof assembled from proved results (`TAKE-UP-20261202-001`, `ONE-HELD-20261202-001`), with
its finite inputs computed. Words are the glossary's: a **law** is a knot read under not-all-equal; a **rule** is a
growth rule (as in the pair rule, the laying rule, the one-distinction rule). Revised after the advisor's review before
freezing (`docs/ADVISOR_HIVEMIND.md`, 2 December 2026): its words, the hypothesis "faithful", and the reading of A333.

## The rule

A **cover pattern** R is a pattern on three groups of three slots, one slot per group in each law, containing the
slot-0 law (0, 3, 6). The **self-cover rule** keeps the registered gate and the one-distinction proposal (ONE-HELD's
A342), and adds a **written record**:
- **Groups.** Each distinction has a group: the founder's three get groups 0, 1, 2 in place order, and a new member
  inherits its block's group.
- **Blocks.** In each round every distinction x gets two new members of its block, x_1 and x_2, in that order, shared
  by every knot holding x; x itself counts as x_0.
- **The round.** The two new members are new in every round, or, without rounds, keyed by an absolute expansion depth
  inherited at birth and incremented when the knot expands (a newborn at depth one has laid no cover yet).

One round: every knot present at the round's start, with its places read by group as (a, b, c), lays for each law
(s_A, s_B, s_C) of R the knot (a_(s_A), b_(s_B − 3), c_(s_C − 6)). R's slot-0 law gives the knot itself. The laws are
laid in the written order, the first currently connected law next, and a law that meets no held distinction yet
waits. Every laid knot is a birth, kept only if the gate reads the new stage faithfully.

## Theorem 1: the rule grows the tower of its cover pattern

**Theorem 1.** Let R be a faithful cover pattern, connected by shared distinctions, such that no law of R^h is implied
by the others, for every h. From one knot, after r rounds the rule holds exactly R^r, for every r. Every birth is a
legal one-distinction proposal, and every prefix is faithful.

*Proof.* By induction on r.
1. **The start of round r.** Name each distinction of the round-(r − 1) stage by its group and its digits (the
   founder's empty, x_s's those of x followed by s), with a 0 appended. Then the stage, R^(r − 1), is the copy inside
   R^r of the laws whose last letter is the slot-0 law.
2. **Round r lays the laws of R^r.** In round r the knot w lays (w, ℓ) for each other law ℓ of R. In group g that law
   holds the distinction of w's g-digits followed by ℓ's slot in g, which is the new member of w's block in that slot.
   So the laid laws are the laws of R^r, and the round ends at R^r. This step is bookkeeping: the rule is written so
   that it carries out the substitution.
3. **Legality.** Two laws (w, ℓ) and (w, ℓ′) of R^r share the group-g distinction exactly when ℓ and ℓ′ share their
   slot in g. Taking the first currently connected law each time, each laid law meets the knot w or a law laid before it. Its new distinctions are
   named next.
4. **Faithfulness.** Every prefix is a part of R^r. R^r is faithful (TAKE-UP's Theorem 3) and implies none of its laws
   from the others, so each part implies no law it lacks and is faithful (ONE-HELD's Lemma 1, TAKE-UP's Lemma 3). ∎

**Which cover patterns qualify.**
- **Open faithful patterns qualify.** These are faithful, connected by shared distinctions, and have some group in which
  no two laws differ only there. ONE-HELD's referee shows each law of such a tower has a state breaking it alone.
  "Faithful" cannot be dropped. The advisor's counterexample (0,3,6), (1,3,7), (1,4,6), (0,4,7) has no such pair, yet
  it implies (1,3,6).
- **The strict ones.** Among them are P6 and the second six-law class, strict at every round (proved), and the five-law
  class F5 and a seven-law class, strict through round 3 (computed).
- **Patterns connected by shared pairs (T7, N7)** hold an eight-law set from round 3. The gate then refuses the rule
  there (ONE-HELD's Theorem 2, first case).

**The gate is idle on qualifying patterns** (the advisor's observation). It refuses nothing they lay. Its content here is
which cover patterns it stops: T7, N7, the pattern with the round-by-round rotation of the odd group, and the four laws
meeting once each.

## Recursion or repetition

**The rule's output, read one layer up, is its input.** Read the round-r stage by block majorities, where a block is a
distinction with its two round-r new members. Its readings then take exactly the allowed states of the round-(r − 1)
stage (TAKE-UP's Theorem 5, which needs only R to bind its top on any values). The same holds at every layer: the
layer-k readings are the stage of round r − k.

**Against A333, with the objection stated.**
- **For.** One uniform rule, applied by every knot each round, makes a stage whose readings one layer up are the
  previous stage. That meets B338's wording directly. It also meets A333's second condition: the relation one layer up
  is again an instance of the input.
- **Against.** "The rule takes its last stage as the next round's start" is true of every growth rule, so it cannot
  carry the claim alone. And every knot lays the same pattern every round, all births at the raw layer. Layers appear
  only because the reading moves. A strict reader would call that a written substitution, repetition written into the rule (A333); the
  glossary's copier (A244) is a pattern made by growth, which this is not.
- **The fair claim.** The registered gate permits a written substitution that grows the strict tower from one knot. Its output, read up, is its input. The
  cover pattern and the block names are written into the rule, so it is not recursion found by growth.
- **A known mechanism, as an intuition only.** This is a substitution system: parallel rewriting, Lindenmayer's kind.
  "x is its own slot 0" is the inclusion of each stage in the next.
  Here, unlike there, different copies share distinctions and each addition must pass the gate (the referee;
  Lindenmayer 1968, https://doi.org/10.1016/0022-5193(68)90079-9).
- **Credit** (the referee). The stock-take proof (TWO-STACK) already established strictness at every height, and
  ONE-HELD's proof already gave growth from any target law along any connected order. The contribution here is the
  explicit generator and the tests of its supplied choices.

## What is handed in, and what the tested rule is given

The tested rule is given a cover pattern and fresh shared members for each expansion depth (the referee's wording). For
the six-law member-swap variant, relative matching on each shared pair must agree for faithfulness; odd-member swaps
preserve strictness. New members are available on demand where a pattern leaves slots unused.

`selfcover.py`, `async_cover.py` and `ingredients.py` remove each piece in turn (the decision note has the counts). By
argument (the advisor's, checked against the runs where stated):

| Piece | Removable? | Why |
| --- | --- | --- |
| The cover pattern | No (it is the rule) | A pattern that leaves its top free grows just as readily (P6-3). No pattern-free rule was tested here |
| Shared block members, matched alike by every knot holding them | No | Two covers that match a shared pair's members by an exchange give four laws meeting once each, which imply four triples no knot holds. Independent per-knot matching survives round 2 in 13 of 100 runs and finishes round 3 in none (four reach it). Per-knot swaps keep the shared identities; it is the relative matching on each shared pair that must agree |
| New members every round, or an expansion depth | No | In R^r a distinction present from round t lies in r − t blocks as its own slot 0, so a bounded stamp cannot do. With the same members every round the stage is not the tower, and the fixed members do not form the written layers |
| Group labels | Yes | The supplied group label can be replaced by reading the odd place as the place outside the one pair the knot shares. This gives P6^r. The original program reuses the founder's roles whenever it acts; reading its unique pair after the first cover gives the same result |
| Member order in the odd group | Yes, for strictness | Any per-knot swap there stays faithful and strict, but gives towers that are not always P6^r |
| The written order, synchronous rounds | Yes | Waiting replaces the order; an expansion depth inherited at birth replaces the round (for any order of whole covers by the referee's finite-depth argument, `referee-R1/arguments.md`) |

**The individual round cannot be read from a finished stage** (narrowed by the referee). The completed six-law tower
reveals the common round through its size. Applying independent base renamings at each letter (a single simultaneous
letter renaming is not enough), any one of its laws goes to any other, hiding the founder and each law's individual
birth round. The five-law pattern already has inequivalent laws at height one. The lower bound below applies to a
permanent table indexed by distinction, slot and stamp; a synchronous pass can discard its member table and allocate
anew on the next pass. This is PARENTS-FROM-HOLDERS-20261124-001 in this setting. It needs a count that grows without bound,
where the stamp of A247 (LEAST-RECORD-20261124-001) has three values.
