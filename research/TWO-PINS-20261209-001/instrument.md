# Do two pins force a parity, built and natively?

**Question.** The five-name parity kind says a sign of one pair forces the exclusive-or of three names, every part free. Its least growable stage has 10 names ([least stage](../FIVE-LEAST-20261209-001/decision.md)). Lay two such stages in a row. The second is laid through its own pinned pair onto a held pair of the first, made of one name of the first's pinned pair and one name of its triple (the middle name). Then the first stage's pin, together with a pin on the two other triple names, forces the second's parity: "a = b and x = y force x′ ⊕ y′ ⊕ z′". Does this hold on the seven names, every six-name part free, as a legal growth, under every choice of the build? Does it occur on grown histories? And is it a new rule one level up, or the same fact moved (the knot lift was the second)?

## Part 1: built ([build](build.py))

**The first stage F.** Fewest-knot ordered least stages, one per renaming class:
- eq_same on 10 names: stages 6, 9 and 20;
- eq_opp on 11 names: stages 1241, 1467 and 2262;
- neq on 11 names: stages 4468 and 7131.

**The second stage G** must hold its pinned pair, and have an attachable order entering through it:
- the eq_same 10-name stages 6, 9 and 20;
- three eq_opp 11-name stages that hold (0, 1) and attach through it (162, 171 and 237);
- two neq 11-name stages that do (3642 and 6409; 6 of the 7,197 neq stages hold (0, 1)). No fewest-knot eq_opp or neq stage holds its pinned pair.

**The pair (p, q) and the laying.** Only pairs F holds are used, in both orientations.
- **Pin-triple:** p is one of F's pinned names and q one of its triple (the middle name). The seven names are F's pair, F's triple without q, and G's triple.
- **Triple-triple** (the advisor's added laying): p and q are both in F's triple. The seven names are F's five without q, and G's triple.
- **Refusal control:** an eq_same least stage laid on every held pair of F that fails the incidence test.

**The laying.** G is laid in its stored attachable order. Every write goes through the archived gate on the whole stage, with at most one fresh name, paying a held pair; the old thirds are routed inside G. So each built stage is a legal growth under law A's rule and the walk law's.

**Recorded per build:**
- admitted, or the refusing write;
- the seven names' allowed words, and whether every six-name part is free;
- the sign pattern (s₁, s₂, c) when the missed words are exactly a ⊕ b = s₁, x ⊕ y = s₂ and x′ ⊕ y′ ⊕ z′ ⊕ a = c;
- the seven names' words with F's knots deleted, and with G's deleted;
- whether the words on the names of both kinds equal the join of the two kinds' own words, agreeing on the shared pair;
- G's order;
- whether the whole built stage is attachable on some held pair (the first six pairs, 60 seconds each).

**Expected, by derivation (the advisor's, stronger than first written).** G shares only p and q with F, so the names of both kinds allow exactly the join of the two kinds' words; this needs no lemma and no gate. Eliminating the middle name leaves three conditions, each at one value, and every name lies in one: 112 of 128 words, every six-name part free. Deleting either stage leaves a four-name part of one kind, so the seven names are full; that is forced too. Only admission uses the two-name lemma: incidence on F's pair (recorded) and on G's (inside the attachable order). So the 112, the free parts and the signs are logic, true for any two relations sharing two names. What is about the model is that the gate admits the laying, and which stages hold the pairs it needs. The build is one way of laying. Parts 1 and 1b check the derivation; the law cannot matter there, since admission depends on faithfulness and incidence alone.

## Part 1b: planted on both laws' stages ([plant](plant.py))

Four built stages are each laid, in an attachable order of the whole, onto five held pairs passing the incidence test (drawn with seed 1) of stored-history stages at 300 births. The stages are law A seeds 0 and 2 and walk-law seeds 1 and 3. The four built stages are:
- eq_same 6 + eq_same 6 on (0, 4);
- eq_same 6 + eq_opp 162 on (0, 4);
- eq_opp 2262 + eq_same 6 on (0, 2);
- neq 7131 + eq_opp 162 on (0, 4).

Every write goes through the gate. Recorded: admitted, and the seven names' words and six-name parts on the planted stage.

## Part 2: native ([census](two_native.py))

The 16 stored histories at read 200 (the pinned-parity census's), each in one process.

**Two-pin facts.** Two pins, P₁ (a ⊕ b = s₁) and P₂ (c ⊕ d = s₂), are added as clauses. The forced spaces under P₁, under P₂ and under both are computed exactly (the pinned-parity census's method). The two-pin facts are the dimensions of the two-pin space above the span of the single-pin spaces.
- Each fact is labelled by its least-weight candidate, from 400 states sampled under both pins:
  - a **two-pin unit**: u tied to a, the building block of B394's "a = b and c = d force x = y = 1 − a";
  - a **two-pin tie** between two free names;
  - a **two-pin parity**: x ⊕ y ⊕ z ⊕ a, this study's relation.
- Each labelled fact's set (the pins' names and its own) is read exactly: its allowed words, and whether every part with one name fewer is free.

**Also recorded:**
- each fact's value;
- **B394-type pairs:** two units at 1 − a (ties of free names to a pin name, value 1) under two equal pins, and whether the two share a knot (B394's carrier);
- for each seven-name two-pin parity that is an implied knot, a middle name, i.e. a name m making it two kinds in a row ((a, b, x, y, m) and (a, m, x′, y′, z′) both kinds). A native one with no middle name would be new in the sense of not being two kinds in a row.

**The pin pairs:**
- **(a) Kinds in a row.** Two native five-name sets on one history whose pinned pairs share a name, the second's other name lying in the first's triple. The seven names are read directly: 112 words, every part free.
- **(b) Seeded.** P₁ is each native set's pin (one per unordered pair and sign); P₂ is each pair of its triple, with both signs.
- **(c) Control.** 60 pin pairs per history, drawn uniformly with seed 1 from pairs of disjoint pairs of names 0 to 99, signs uniform. This is a baseline for unrelated pin pairs, not a match for the seeded arm (the advisor).

## Seen before the freeze (timing checks)

- **Part 1:** of 1,158 choices, 512 use a pair F holds (368 pin-triple, 144 triple-triple). All 512 are admitted write by write and read 112 words with every six-name part free. On all 512, deleting either stage leaves the seven names full, the words on both kinds' names equal the join, and the whole built stage is attachable on some pair. All eight sign patterns occur. The refusal control (6 held pairs failing incidence, on two eq_opp stages) is refused at the first write, all 6.
- **Part 1b:** 80 of 80 plants are admitted and read 112 words with every part free.
- **Part 2 on walk-law seed 1** (mended reader): 10 seeded pin pairs, all with new dimensions. Two of them carry a B394-type pair with a carrier knot, and 86 are five-name implied knots "two pins force a unit". 13 of the 60 control pin pairs have new dimensions, among them one implied knot (a unit). No kinds in a row on this history. Law-A seed 6, the largest, runs in about a minute.

**What the layer is, before the run (the advisor's reading).** It is not the kind moved: deleting either stage empties it, and it has three conditions where a knot, the kind and the lift have two. It is not a new rule either. Three conditions is also the form of two knots in a row (the one-pair four-name set) and of the five-name "two pins force a unit" sets, with a three-name parity in place of one name. By A347's letter it counts as a level, as two knots in a row do. Genuinely new would be a native seven-name set of this form with no middle name, or two kinds whose closed causes share no knot.

## Decision

- **Part 1:** whether every admitted build reads the layer, and what the choices change.
- **Part 1b:** whether the plants pass on both laws' stages.
- **Part 2:** per law, the kinds in a row and their seven-name readings; the native two-pin facts by type, as implied knots or not, seeded and in the control.

A "none" in the census is a count over these pin pairs only, and is unverified until refereed. The report keeps two questions apart: what the layer is (a new rule one level up, or the same fact moved), and what is about the model rather than the build.

## Frozen predictions (the advisor's)

| Prediction | Credence |
|---|---:|
| Part 1: every pair-held build admitted, 112 with parts free and a pattern (pin-triple), full with either stage deleted, no refusal | 0.97 (seen) |
| The refusal control refused at its first write | 0.93 (seen) |
| Part 1b: 80 of 80 admitted at 112, parts free | 0.97 (seen) |
| Kinds in a row: 8 rows under law A (seeds 0, 2, 6, 8: 4, 1, 2, 1), none under the walk law, 2 dropped for a shared name | 0.9 |
| Every kinds-in-a-row row reads at most 112 | 0.99 |
| A_s0's two rows with first set {5, 9, 12, 15, 78} and A_s8's row read at most 104, not implied knots | 0.85 |
| At least one of the other five rows reads exactly 112 with every part free | 0.55 |
| All five do | 0.07 |
| A seeded two-pin parity that is an implied knot, law A | 0.6 |
| The same, walk law | 0.1 |
| None in the control on all 16 histories | 0.9 |
| Control pin pairs with new rank between 0.10 and 0.40 of the 60, on 13 of 16 histories | 0.7 |
| Seeded units that are five-name implied knots: between 0.35 and 0.8 of all seeded units | 0.7 |
| A B394-type pair (both pins equal, two units at 1 − a), seeded, on 8 of the 10 histories holding a kind | 0.8 |
| A B394-type pair in the control on at most 2 of 16 histories | 0.75 |
| Every seeded implied-knot parity has a middle name (is two kinds in a row) | 0.85 |
| A neq 11-name stage holding its pinned pair with an order through it exists | 0.5 (seen: 3642, 6409) |

**Compute.** Part 1 seconds; Part 1b under a minute; Part 2 seconds to a minute per history. Under ten minutes of wall time in all, each process capped at 8 GB.
