# The weave-heights bound on even patches

Epic `EVEN-BOUND-20261129-001`, 29 November 2026. Written before the frozen checks of this study (README.md,
`evenbound.py`). It extends the weave-heights proof (`proofs/WEAVE-HEIGHTS-20261118-001A/WEAVE-HEIGHTS-20261118-001A-P001_heights/proof.md`,
refereed), from patches of the endless six-regular weave to every patch whose distinctions off the selvage hold an even
count of six or more knots. Where a step is that proof's word for word, it is cited and the hypotheses it uses are
named. The steps not in that proof are Lemmas A, B and C and the adapted Lemma 5, each resting on known results
(cited where used).

**Notice, 29 November 2026 (referee R1, [report](referee-R1/report.md)).** The proof was confirmed, including its
citations at their sources (Chepoi's Theorem 8.1; a second proof of Lemma 5 from Januszkiewicz and Świątkowski's
Corollary 7.9; Izmestiev for Lemma C with a boundary). Wording corrections:
- Lemma B: "bounds a smaller disc" should read "bounds a closed subdisc, possibly the whole patch".
- Lemma 1: the height is on distinctions, and each knot's equal pair can be shared or on the selvage. The same
  increments on even triangulations are Bodini and Rémila's. Thurston treats regular-grid tilings.
- Section 6: the kept-ruler study's ten-knot example at a cycle of seven is this section's patch up to relabelling, so
  there are two examples, one for each half.
- "What is proved and what is not": bond distance above steps plus one and unbonded pairs occur on finite patches of the
  endless six-regular weave; on the whole endless weave every pair attains steps plus one.
- "What it adds": this extends the earlier finite-weave bond bound to every finite even patch, and no earlier statement
  with this population and conclusion was found. At least six gives the no-level-knot property, which yields the
  identity once evenness supplies the oriented costs.

## Setting

Knots are three-place not-all-equal knots; values are 0 and 1. For a finite set T of knots, V is the set of its
distinctions and E the set of its **pairs** (two distinctions in a common knot of T); G = (V, E) is its pair graph.
**Steps apart** s(x, y) is the distance in G. **Bond distance** b(x, y), for x ≠ y, is the least size of a bond holding
both, minus one, and infinite when none does; a bond is a set of distinctions whose projected allowed states pass the
canonical K1–K3 test. The **count** of a distinction is the number of knots of T at it.

An **even patch** is a finite set T of knots such that:
- (a) its knots are connected through shared pairs;
- (b) every pair lies in at most two knots;
- (c) the knots at each distinction are connected through shared pairs (no split distinction), so they form one cycle
  or one path, each knot sharing a pair through the distinction with the next;
- (d) V − |E| + |T| = 1 (Euler count 1);
- (e) every distinction whose knots form a cycle (a distinction **off the selvage**) has an even count of at least six.

The **selvage** is the set of pairs in one knot. A distinction whose knots form a path is **on the selvage**.

## Three lemmas not in the weave-heights proof

**Lemma A (a disc).** An even patch has a pair in one knot, and the union of its knots is the literature's closed
topological disc, whose boundary (the literature's word) is the union of the pairs in one knot. The 2-complex (V, E, T)
is simply connected. (Uses "at least six" in (e), to exclude a closed pattern.)

*Proof.* By (b) and (c), every pair lies in one or two knots and the knots at each distinction form a cycle or a path.
So the union of the knots is the literature's compact surface, connected by (a), whose boundary is the union of the
pairs in one knot,
with Euler characteristic 1 by (d). If no pair lay in one knot, the surface would be closed. Every pair would lie in two
knots, so 2|E| = 3|T|, and summing counts would give Σ_v (6 − k_v) = 6V − 3|T| = 6(V − |E| + |T|) = 6. Then some count
would be below six, against (e). So the boundary is not empty. A compact connected surface with nonempty boundary
and Euler characteristic 1 is a disc (the literature's classification of surfaces), and a disc is simply connected. ∎

**Combinatorial Gauss–Bonnet (the literature's).** For a triangulated disc with V_i distinctions off the selvage and
V_b on it, Σ_{off} (6 − k_v) + Σ_{on} (3 − k_v) = 6. *Proof.* The selvage is one cycle, so it has V_b pairs, and
2|E| = 3|T| + V_b. With V − |E| + |T| = 1 this gives |T| = 2V − V_b − 2, and Σ_v k_v = 3|T|. Then
6V_i + 3V_b − 3|T| = 6V_i + 3V_b − 6V + 3V_b + 6 = 6. ∎

**Lemma B (flag).** In an even patch, every three pairwise co-knotted distinctions form a knot of T, and no four
distinctions are pairwise co-knotted. (Uses "at least six" in (e).)

*Proof.* Let a, b, c be pairwise co-knotted. The three pairs form the literature's simple closed curve in the disc of
Lemma A. By the literature's Schoenflies theorem it bounds a smaller disc D′, triangulated by the knots of T in it. The
inside of D′ misses the boundary of the patch. A distinction inside D′,
off its boundary curve, lies off the selvage of T with all its knots in D′, so its count is at least six. Gauss–Bonnet
for D′ gives Σ_{inside D′} (6 − k_v) + Σ_{v ∈ {a, b, c}} (3 − k′_v) = 6, where k′_v ≥ 1 is the number of knots of D′ at v.
The first sum is at most 0, and each term of the second is at most 2. So every k′_v = 1, and D′ is the single knot
{a, b, c}, which is in T.

If four distinctions were pairwise co-knotted, all four triples would be knots of T by the first part. Each of the six
pairs would lie in two of them, so by (b) in no other knot. By (a), T would be these four knots, with no pair in one
knot, against Lemma A. ∎

**Lemma C (three classes).** An even patch has a map c : V → Z/3 that gives the three distinctions of every knot three
different classes. It is unique up to permuting the classes. (Uses "even" in (e).)

*Proof.* Give the distinctions of one knot the classes 0, 1, 2. If a knot {a, b, x} has its classes and a knot
{a, b, y} shares the pair {a, b}, y must take the class of x, the one class that a and b leave. Classes so pass across
shared pairs. They are consistent if passing them around every closed sequence of knots, each sharing a pair with the
next, returns the classes it started with.

Around a distinction v off the selvage, the knots at v form a cycle of k_v knots. The distinctions co-knotted with v
alternate between the two classes other than c(v), so the passing returns to the start exactly when k_v is even, which
(e) gives. Passing is single-valued at each distinction, since by (c) the knots at it form one cycle or one path.

A closed sequence of knots is a closed path in the disc that avoids the distinctions. The disc minus its distinctions
deformation retracts onto the graph of knots joined across shared pairs (the literature's dual graph), and passing
across a pair and straight back returns the classes. So passing is a homomorphism from that space's fundamental group
to the permutations of the three classes. The fundamental group is generated by closed paths around the distinctions
off the selvage. The disc is simply connected (Lemma A), and removing a distinction on the selvage removes a point of
its boundary, which adds no generator. Passing is trivial on each generator, as shown above. So it is trivial
everywhere, and c exists. It is fixed by the first knot's three classes. This is the literature's three-colouring of
triangulated discs with even counts off the boundary (after Heawood's theorem for triangulations of the sphere). ∎

## 1. Orientation and residues

Call a pair {a, b} a **forward step** a → b when c(b) = c(a) + 1 (Lemma C). Every pair is a forward step in exactly one
direction, and every knot is a forward 3-cycle, since its classes are 0, 1 and 2. A **height function** on T is
h : V → Z with h(v) ≡ c(v) (mod 3) and h(b) − h(a) ∈ {1, −2} for every forward step a → b.

**Lemma 1 (states are heights).** On an even patch, an assignment σ of values to V is allowed exactly when σ ≡ h (mod 2)
for some height function h, and h is then unique up to adding a multiple of 6.

*Proof.* The weave-heights proof's Lemma 1, word for word. It uses that every knot is a forward 3-cycle (here from
Lemma C), that the 2-complex is simply connected (Lemma A), and that G is connected (from (a)). In this generality it is
the literature's height function on the graph of knots joined across shared pairs, which the classes make two-coloured,
each state choosing one equal pair per knot (Thurston, "Conway's tiling groups", Amer. Math. Monthly 97 (1990)). ∎

## 2–3. Heights as difference constraints, and the cyclic criterion

Let D(s, t) be the least weight of a walk from s to t along pairs, a forward step weighing 1 and a backward step 2.

**Lemma 2, Proposition 3 and Corollary 4** hold on every even patch as stated in the weave-heights proof:
- Lemma 2: every walk from s to t weighs ≡ c(t) − c(s) (mod 3); h(t) − h(s) ≤ D(s, t) for every height function; and
  any g on a set S with g ≡ c (mod 3) and g(t) − g(s) ≤ D(s, t) extends to a height function.
- Proposition 3: a set S is constrained exactly when it holds m ≥ 3 distinct members s₁, …, s_m with
  Σᵢ D(sᵢ, sᵢ₊₁) ≤ 3(m − 2) (indices mod m).
- Corollary 4: every pair and singleton is free, and a bond B of m ≥ 3 members has a cyclic order of all its members
  with D-sum at most 3(m − 2).

*Proof.* The weave-heights proofs, word for word. They use only Lemma 1, the forward orientation, the definition of D,
and the connectivity of G. ∎

## 4. D(x, y) + D(y, x) = 3 · steps apart

**Lemma 5 (no level knot).** On an even patch, for every distinction x, the distance δ = s(x, ·) is not constant on any
knot. (Uses "at least six" in (e), not evenness.)

*Proof.* G has no four pairwise adjacent distinctions and every three pairwise adjacent ones form a knot (Lemma B), so
the clique complex of G is exactly the 2-complex (V, E, T), which is simply connected (Lemma A). The link of a
distinction v in the clique complex is the graph induced on its neighbours. By Lemma B two neighbours of v are
adjacent exactly when they form a knot with v, so the link is the path or cycle of the knots at v. A path has no
cycle, and a cycle of six or more distinctions has no induced cycle of four or five. So G is the literature's **bridged
graph** (Chepoi, "Graphs of some CAT(0) complexes", Adv. Appl. Math. 24 (2000), the same class as the 1-skeleta of
systolic complexes). In a bridged graph every ball is convex, and the literature's triangle condition holds: two adjacent distinctions at the
same distance t ≥ 1 from x have a common neighbour at distance t − 1. These are the citations of the weave-heights
proof's Lemma 5.

Suppose a knot {a, b, c} has δ = t on all three; then t ≥ 1.
- By the triangle condition, a and b have a common neighbour at distance t − 1. By Lemma B the common neighbours of a
  and b are the third distinctions of the knots on {a, b}, at most two by (b). One is c, at distance t, so {a, b} lies
  in a second knot {a, b, c′} with δ(c′) = t − 1. Likewise the knots across {b, c} and {c, a} exist, with third
  distinctions a′ and b′ at distance t − 1.
- a′ ≠ b′: otherwise a′ is co-knotted with a, b and c, and the knots at c would hold the cycle b–a–a′ of three, so c
  would have count three, or, on the selvage, a cycle in its path. Both are excluded.
- a′ and b′ are not co-knotted. Otherwise {c, a′, b′} would be a knot (Lemma B), and the knots at c would hold the cycle
  b–a–b′–a′ of four knots: count four at c, against (e), or a cycle in a path if c is on the selvage.
- So a′ and b′ are distinct, not adjacent, both at distance t − 1 from x, and c is adjacent to both. Then c lies on a
  shortest path between two members of the ball of radius t − 1 about x. By convexity c is in that ball, against
  δ(c) = t. ∎

**Lemma 6.** On an even patch, D(x, y) + D(y, x) = 3 s(x, y) for all distinctions x, y.

*Proof.* The weave-heights proof's Lemma 6, word for word. It uses Lemma 5 here, that every knot is a forward 3-cycle
(Lemma C), and simple connectivity (Lemma A) to integrate the two 1-forms to height functions. ∎

## 5. The bound

**Theorem (the even-count bound).** On an even patch, every bond holding two distinctions x ≠ y has at least
s(x, y) + 2 members. So b(x, y) ≥ s(x, y) + 1 whenever some bond holds them, and b is infinite otherwise: the law has no
shortcut.

*Proof.* The weave-heights proof's Theorem 7, word for word, from Corollary 4 and Lemma 6. ∎

## 6. Each half of (e) is needed

Both examples are patches satisfying (a)–(d) with one distinction off the selvage. Each was read by truth table
(this study's search, before the freeze).
- **An even count under six.** The knots 012, 013, 024, 034, 125 and 346 hold distinction 0 at a cycle of four.
  Distinctions 5 and 6 are three steps apart and lie in the bond {5, 6, 1, 3}: a shortcut. Evenness holds, so Lemma C
  and Lemmas 1 to 4 hold. What fails is the bridged-graph step of Lemma 5: the knots at 0 form a cycle of four, 1–2–4–3,
  an induced cycle of four in the link of 0.
- **An odd count of six or more.** The knots 012, 013, 024, 036, 047, 068, 078, 125, 369 and 4·7·10 hold distinction 0 at
  a cycle of seven. Distinctions 9 and 10 are four steps apart and lie in the bond {9, 10, 0, 5, 8}: a shortcut. Lemmas B
  and 5 hold, since every count off the selvage is at least six. Lemma C fails, and with it the height reading of the
  states (Lemma 1).

So neither "even" nor "at least six" can be dropped from (e). The kept-ruler study's ten-knot patch at a cycle of seven
is a second odd example. The two halves split the work only on a disc. "At least six" also makes the pattern a disc
(Lemma A), and a closed pattern can have even counts and the three classes: the literature's barycentric subdivision
of its six-distinction projective plane (counts 4, 6 and 10, no selvage) does (the pre-freeze reviewer's example).

## What is proved and what is not

- **Proved:** Lemmas A, B, C, 1, 2, 5 and 6, Proposition 3, Corollary 4 and the even-count bound. The bridged-graph step
  rests on the cited theorems, as in the weave-heights proof; its conclusions (convex balls, the triangle condition)
  are checked mechanically in this study. The section 6 examples were computed.
- **Not proved:** a converse. Patches outside the class can have no shortcut; the short-cause referee's seven knots keep a
  cycle of five and read exactly. The upper side is not treated either: bond distance above steps plus one, and
  unbonded pairs, occur already on the endless six-regular weave. Nor does the result say whether every odd count reads
  short somewhere.
- **What it adds.** Each ingredient is known:
  - heights of the triangular Ising antiferromagnet's ground states, and Thurston's height functions and extension
    criterion;
  - three-colourability of even triangulations;
  - convexity in bridged graphs.

  What is new is the statement about the law's own bonds. On a disc each half of (e) does one job: evenness gives the
  height reading, and at least six the metric identity.
