# The laying rule against the refusing rule: proofs

`TAKE-UP-20261202-001`. Hand proofs, with their finite inputs computed. Words are the glossary's. A **law** is a knot
read under not-all-equal (its three distinctions are not all equal). Revised after the advisor's review of 2 December
2026 (`docs/ADVISOR_HIVEMIND.md`): Theorem 3 needs only T7 itself, Theorem 1 is limited to readings of the allowed
states, Theorem 5 is extended, and section 6 is new. Revised again with the referee's report (`referee-R2/report.md`):
Theorem 1's scope (A339's fourth reading), Lemma 3a, the copy's orders, and boundary cases.

## Setting

A **stage** is a set of knots (three-element sets of distinctions) read under not-all-equal; its **allowed states** are
the assignments of 0 and 1 to its held distinctions that leave no knot all equal. The registered gate (KNOTS-ALONE's
`read_law_sat`) calls a stage **faithful** when some state is allowed, no distinction is frozen, no two distinctions are
tied (every pair takes all four words), and the triples missing a word, among those whose pairs are all free, are
exactly the knots.

The **refusing rule** (GROW-COUNT-20261111-001, rule "free") grows from one knot: each birth is a knot on a pair of
distinctions an existing knot holds, with its third distinction old or the next new one. A birth is kept only if the
new stage is faithful.

The **laying rule** has the same births. After a birth it reads the new stage. Suppose some state is allowed, no pair
is tied, and every triple that misses a word without being a knot misses exactly 000 and 111. Then the birth is kept,
and a knot is laid on each such triple: an **implied knot**, since the stage already implies its relation. Otherwise
the birth is refused. Its **bounded forms** keep a birth only if it lays at most k implied knots (the second form of
the study is k = 1; k = 0 is the refusing rule).

## 1. Shapes of a missing word set

**Lemma 1.** On a stage read under not-all-equal, take a triple whose three pairs all take every word. The words it
misses are none, or exactly one of {000,111}, {001,110}, {010,101}, {100,011}.

*Proof.* Exchanging 0 and 1 on every distinction keeps every state allowed, so the missing set is closed under
complement and is a union of the four complementary pairs above. Name them by the position that differs from the other
two: none (000, 111), or position 1, 2 or 3. If two or more pairs were missing, the words left would lie in at most two of the pairs.
If those are "none" and "p differs", the two positions other than p are always equal, a tie. If they are "p differs"
and "q differs", positions p and q always differ, a tie. ∎

So the laying rule refuses exactly the births the refusing rule refuses, except those whose only fault is triples
missing exactly {000,111}, on which it lays knots. A triple missing one of the other three pairs is a bond of another
shape: a not-all-equal relation with one distinction exchanged. No knot of this law can hold it, and the rule refuses
the birth.

## 2. Laying an implied knot changes nothing the states read

**Lemma 2.** An implied knot is not all equal on every allowed state of the stage before it was laid. So laying it
leaves the allowed states unchanged, together with every frozen distinction, tie, missing word set and reading defined
from the allowed states alone, including block majorities and which of them are bound.

*Proof.* Its triple misses 000 and 111. ∎

**Consequences.**
- The set of relations a stage implies depends only on its allowed states. Laying their knots one at a time, in any
  order, or all at once, ends at the same stage.
- In a stage grown under the laying rule, an implied knot is implied by the knots born before it, which stay. Deleting
  it changes no allowed state, so no reading of the allowed states needs it. Two readings that are not of the states
  alone do count it: faithfulness (deleting it leaves a bond with no knot) and the pairs it offers later births.

**Theorem 1 (the readings that need each law cannot tell the rules apart).** Read "needed" as any reading of the
allowed states alone that asks of each law individually whether deleting it changes something: the top, a middle
triple, or the states. A stage grown under the laying rule in which every law is needed laid no implied knot. Its
history (the sequence of its accepted births) is then a history of the refusing rule, with every prefix faithful.
Conversely, every history of the refusing rule is a history of the laying rule that lays nothing. So the stages with
every law needed that the two rules can grow are the same. (The attempts in between can differ: on one five-law stage a
further proposal is refused by one rule and kept, laying two knots, by the other; the referee.)

*Proof.* If an implied knot was laid, it is needed for nothing (above). If none was laid, every birth's new stage had
no tie and no triple missing a word other than its knots, so it was faithful. The converse is immediate. ∎

A339's joint, layered and strict readings all ask this of every law, so Theorem 1 covers each of them. Its fourth
reading, **strict up to forced laws**, excuses a law the rest of the stage forces, and there the rules differ: K27 at
height 2 passes it with all 729 laws forced and only the laying rule grows it (the referee). The same argument covers
every gate that keeps the pair rule's proposals, keeps every proposal whose stage is faithful, and lays only implied
relations.

## 3. Parts of a faithful stage

**Lemma 3 (closure).** Let S be a faithful stage and P a subset of its laws, read on the distinctions P holds. Then P
has an allowed state, no tie, and no bond of another shape, and the additional relations P implies on triples of its
own distinctions that are no knot of P are exactly the laws of S not in P whose three distinctions P holds and which P
implies.

*Proof.* (PAIR-TOWER's fast-gate argument, `order2.py`, already gives the six unequal words and the complementary
pair; this adds the shape of the missing words.) Every allowed
state of S, restricted to P's distinctions, is allowed by P. So every word a pair or triple takes under S it also
takes under P. S has no tie, so P has none. A triple that is no law of S takes all eight words under S, so under P too.
A law t of S takes exactly the six unequal words under S (Lemma 1, with its pairs free). Under P its missing set is
closed under complement and lies inside {000, 111}, so it is empty or exactly {000, 111}. It is {000, 111} exactly when
P implies t. ∎

**Theorem 2.** Let S be a faithful stage whose laws are connected by shared pairs, and take any order of its laws in
which each law after the first shares a pair with an earlier one. Under the laying rule, from the first law, birth the
laws of the order in turn, skipping any already held. Every birth is kept. Every implied knot is a law of S. The growth
ends holding exactly the laws of S.

*Proof.* By induction the held set is a part of S. When law j's turn comes, it shares a pair with an earlier law of
the order, which is held, born or laid. A law of S sharing a pair with a held law has at most one distinction not yet
held, so it is a legal birth, its new distinction named as the next new one. By Lemma 3 the new stage, a part of S, has
no tie and no bond of another shape, and the relations it implies are laws of S. So the birth is kept and the held set
remains a part of S. Every law of the order is born or laid by its turn. ∎

**Lemma 3a (the referee's).** In a stage whose knots each hold one distinction from each of three groups, every pair of
a triple the stage implies is held together by some knot. *Proof.* If the pair b, c of an implied triple (a, b, c) is
held by no knot, give 0 to b, to c and to the whole of a's group, and 1 to every other distinction of b's and c's
groups. Every knot holds a 0 from a's group, and, since no knot holds b and c together, a 1 from b's or c's group: it is
unequal. Yet (a, b, c) is all 0, so the stage does not imply it. ∎ So an implied knot always shares a pair with knots already held, and
in such stages the laying rule never joins two parts that share no pair. Whether its stages are exactly the faithful
ones connected by shared pairs, outside three-group targets, is not settled.

## 4. The substitution tower is faithful at every height

The tower (PAIR-TOWER-20261202-001, `tower.py`). T7 is the seven-law first layer grown from one knot. Its distinctions
fall in three groups of three slots each, and each law takes one slot from each group. In S_h, a distinction of group
g is a word of h slots of group g, and a law is a word w = (w_1, ..., w_h) of T7 laws, holding in group g the
distinction (w_1[g], ..., w_h[g]). S_1 = T7. The same construction applies to any pattern P of laws taking one slot per
group (`controls.py`).

**Projections.** For a set C of k positions, π_C sends a distinction of S_h to its slots at C, and a law w to w
restricted to C, a law of S_k. A law of S_h holds one distinction in each group, so π_C maps its three distinctions
one to one onto the three of π_C(w). Hence for every allowed state x of S_k, x∘π_C is an allowed state of S_h. On any
set A of distinctions on which π_C is one to one, the words A takes under S_h include the words π_C(A) takes under S_k.

**Theorem 3.** If T7 is faithful, then S_h is faithful for every h ≥ 1. The same holds for any faithful pattern with
one slot per group.

*Proof.* (The free-group construction is the PAIR-TOWER referee's, its fix 7; the advisor pointed out that it removes
the need for S_2.)
- **One group free.** Give one group any values, a second group all v, and the third all 1 − v. Every law holds one
  distinction from each group, so it is unequal, and the state is allowed. Choosing which group is free and the value
  v shows that every pair, and every triple with two or three distinctions in one group, takes all its words: the free
  group supplies any values on its own members, and the other members take the value of their group, either way.
- **Triples across the three groups that are no law.** If every position i gave a law (a_i, b_i, c_i) of T7, the triple
  would be the law of S_h with those letters. So at some position i it is a triple of T7 that is no law. π_{i} is one
  to one on it, and since T7 is faithful it takes all eight words under T7, hence under S_h.

So every triple whose pairs are free and which is no law takes all eight words. The laws, with their pairs free, are
knots that are bonds, and no distinction is frozen. S_h is faithful. ∎

**Theorem 4.** S_h is connected by shared pairs for every h. (The advisor's argument in PAIR-TOWER, checked there.)

*Proof.* T7 is connected by shared pairs; its pair-sharing laws form a tree (ℓ0ℓ1, ℓ1ℓ2, ℓ2ℓ5, ℓ5ℓ6, ℓ4ℓ5, ℓ3ℓ4,
the advisor's standing fact). Two laws of S_h that differ in one letter, at a pair of T7 laws sharing the slots of
groups g and g', hold the same distinctions of g and g'. Change one letter at a time along a path in that tree. ∎

**Corollary.** Under the laying rule, from one knot, S_h is grown for every h along any pair order of its laws. From
S_(h−1)'s copy in S_h (the laws whose last letter is the founder law), S_h is grown along any pair order of the rest
that extends the copy (each law sharing a pair with the copy or an earlier law; an order of the rest alone may start
at a law sharing nothing with the copy).
The copy is a part of S_h holding no other law of S_h on its distinctions, so it implies no knot it lacks.

*Inputs, and checks of the prediction.* T7 is faithful (registered gate, PAIR-TOWER `out/tower_h1.json`; again here,
`out/faith_h1.json`). S_2, S_3 and S_4 were also checked directly (`out/faith_h2.json` to `out/faith_h4.json`; S_4 has
2,401 laws on 243 distinctions, and every one of its 2,362,041 triples was read).

## 5. The readings at every height

The reading (PAIR-TOWER): blocks are the distinctions agreeing in all but the last slot, read by majority, layer after
layer. At layer k the readings are indexed by words of h − k slots in each group. The **crossing triples** at layer k
are the triples (one reading from each group) indexed by words of h − k T7 laws.

**Theorem 5.** At every layer k of S_h, the readings take exactly the allowed states of S_(h−k), read on the crossing
triples at layer k as its laws. In particular every crossing triple at every layer is bound, the top takes exactly the
six unequal words, and at each layer the seven crossing triples under one upper word alone (as constraints on any nine
values) bind the next layer's triple.

*Proof.* Layer 0 is S_h itself. Suppose the layer-k readings satisfy every crossing triple at layer k. Fix a word v of
h − k − 1 T7 laws. The seven crossing triples (v, ℓ), ℓ in T7, sit on the nine layer-k readings of the blocks under v
exactly as T7's seven laws sit on its nine distinctions. T7 binds its top: under its seven laws alone, the three block
majorities of any nine values are not all equal (PAIR-TOWER `out/tower_h1.json`). So the layer-(k+1) triple v is not
all equal. By induction the layer-k readings satisfy S_(h−k)'s laws. Conversely, pull an allowed state x of S_(h−k) back
by the first h − k positions: y(g, d) = x(g, d_1 … d_(h−k)). Every block below layer k is then constant, so the layer-k
readings are x. ∎

Checked at height 2: the nine middle readings of S_2 take exactly T7's 106 allowed states (`checks.py t5`).

So S_h meets, at every height, "every block read, every crossing triple bound, and the crossings alone binding the next
layer" (S_0 being one law on the three group readings). From height 2 it does not meet "every law needed" (at height 1
all seven are needed): deleting one law frees the top for 7 of 7 laws at height 1, 12 of 49 at
height 2 and 10 of 343 at height 3 (PAIR-TOWER), and under the laying rule the implied knots are needed for nothing
(Theorem 1). Applied to K27, the pattern of all 27 laws with one slot per group (faithful, binding its top), the same
theorems give a tower of every height in which, at height 1 and 2, no law is needed at the top (`controls.py`).

## 6. What one birth must be allowed to lay

Call a set C of laws **ρ-robust** when for every set X of at most ρ laws of C, the rest C − X implies every law of X.
An eight-law set of PAIR-TOWER (any seven imply the eighth) is 1-robust. ("At most" matters: with "exactly", a single
law would be vacuously 2-robust; the advisor's check.)

**Lemma 4 (the budget a birth needs).** Under a bounded form that lays at most k implied knots per birth, no growth
from a start holding at most |C| − k − 2 laws of a (k+1)-robust set C reaches a stage containing C.

*Proof.* Let e be the first birth after which, its implied knots laid, the held set contains at least |C| − k − 1 laws
of C. Before e it held at most |C| − k − 2. After e it holds C − X for some X of at most k + 1 laws, and C − X implies
X, so every law of X is implied and laid at e. (Each law of X has its distinctions held then: a law with an unheld
distinction could be made all equal by the free pairs and a free extension, so it is not implied; the referee.) So e
brings at least k + 2 laws of C, of which at most one is born: e lays at least k + 1 implied knots. For k = 0 this is PAIR-TOWER's eight-law-set argument. ∎

Put as a gap (the advisor's form): a stage grown by the bounded form holds all of C or at most |C| − k − 2 of it. The
start condition matters: a start one law above the cutoff that is not closed can finish C in one birth, and a closed
start can already contain C.

A union of ρ-robust sets is ρ-robust, so each stage has a largest; `robust.py` finds it by pruning, with one SAT call
per law and a bound on how many other laws may be broken.

**Lemma 5 (complete patterns).** The complete pattern K(m1, m2, m3) (every triple with one distinction from each of
three groups of positive sizes m1, m2, m3 a law) is (μ − 1)-robust and not μ-robust, where μ = min(m1, m2, m3).

*Proof.* A state making the law x all 0 has a_i ≥ 1 zeros in group i and breaks Π a_i + Π (m_i − a_i) laws. If some
a_i = m_i the count is at least m_i, with equality for a_j = a_k = 1; so μ is reached. If every a_i < m_i, the count is
at least 2 √(Π a_i (m_i − a_i)) ≥ 2 (μ − 1)^(3/2) ≥ μ for μ ≥ 2. So every state making x all equal breaks at least μ
laws, x is implied by C − X whenever |X| ≤ μ − 1, and a set X of μ laws containing x can free it. ∎

**Lemma 6.** S_h contains K(2^a, 2^b, 2^c) for all a, b, c ≥ 1 with a + b + c ≤ h.

*Proof.* T7 has, for each group, a pair of laws differing only in that group (ℓ3ℓ4 in group 0, ℓ1ℓ2 in group 1, ℓ0ℓ1
in group 2). Give a positions such a pair for group 0, b positions one for group 1, c positions one for group 2, and
fix the other letters. A choice of one law from each pair gives a law of S_h, whose group-g distinction depends only on
the choices at the positions assigned to g. The 2^(a+b+c) laws are all triples across 2^a, 2^b and 2^c distinctions. ∎

**Theorem 6.** S_h contains a (2^⌊h/3⌋ − 1)-robust set. So for every bound k, the bounded form with at most k implied
knots per birth cannot grow S_h from one knot once 2^⌊h/3⌋ ≥ k + 2, that is from height 3⌈log₂(k + 2)⌉; the refusing
rule cannot grow S_3. No fixed bound grows every height; the unbounded laying rule does (section 4).

*Proof.* Lemmas 5 and 6 with a = b = c = ⌊h/3⌋ when h ≥ 3, then Lemma 4 (one knot holds at most one law of the set,
below the cutoff since the set has at least (k + 2)³ laws). For h = 1, 2 the claim is 0-robustness, which any single
law witnesses. ∎

Computed (`robust.py`, exact implication by SAT). Every law the pruning removed is certified by its witness state,
checked by direct evaluation; every law of a set that remains is certified by a second solver with another cardinality
encoding. The largest 1-robust set of S_3 has 247 laws (PAIR-TOWER's union of eight-law sets) and S_3 has no nonempty
2-robust set; S_4 has a 2-robust set of 303 laws and no nonempty 3-robust set; S_5 has a 3-robust set of 5,451 laws and
no nonempty 4-robust set. (The referee reproduced these, and checked the 303-law set against all 45,753 pairs.)
So the second form (k = 1) cannot grow S_4 from one knot or from S_3's copy (which holds 12 of the 303; `checks.py
starts`), though it grows S_3 (`peel1.py`); at most two per birth cannot grow S_5, earlier than the hand bound's height
6. The hand bound is weaker than the computed one at small heights:
implied knots also come from structures other than eight-law sets (`checks.py eight`: two births at height 3 lay a knot
no eight-law set explains).

## What this does not show

- The laying rule permits the tower; it does not choose it. Theorems 2 to 4 say it grows every faithful stage connected
  by shared pairs, so "every height" says that the tower is faithful, not that the rule favours towers. The order of
  births and the substituted pattern are supplied. How often the rule finds layers when births are proposed by a
  weighting is measured separately (`rates.py`).
- Whether a bounded form with k = 2 grows S_4 is open: no nonempty 3-robust set, and the breadth-first order needs up
  to 6.
