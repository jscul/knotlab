# Lemmas (by hand)

A block is an ordered triple of names (b₀, b₁, b₂); in a three-part stage its names lie in the three parts in that
order. "X is one-colour" means its three names are equal in a state; Mono(X) is the set of such states.

## Link

Link X → Y: knots (x₀, y₁, y₂), (x₁, y₀, y₂), (x₂, y₀, y₁). If Y is one-colour v, each xₖ sits in a knot with two
names of Y equal to v, so xₖ = not-v: X is one-colour not-v. So Mono(Y) ⊆ Mono(X), with the colour flipped. Every knot
holds one name of each place, so a stage built of blocks and links is three-part. The inclusion uses only the three
knots, so it holds in every stage that contains them (it is local).

## Meeting (the order-free study's Proposition 6)

Inputs x = (p, q, r), y = (p, q′, r′), output z = (p′, q′, r′), medium knots k₁ = (p′, q, r′), k₂ = (p′, q′, r). The eight
triples of {p, p′} × {q, q′} × {r, r′} split into the halves {x, y, k₁, k₂} and {z, (p′, q, r), (p, q′, r), (p, q, r′)}.
Suppose z is one-colour v. Then k₁ = (v, q, v) forces q = not-v and k₂ = (v, v, r) forces r = not-v, so x = (p, not-v,
not-v) and y = (p, v, v): if p = not-v, x is one-colour not-v; if p = v, y is one-colour v. So z one-colour implies x or
y one-colour, x with the opposite colour and y with the same: Mono(z) ⊆ Mono(x) ∪ Mono(y). Forbidding both x and y
forbids z. Local, as the link.

Neither alone suffices in general: with x forbidden, z can still be one-colour together with y. Whether the surrounding
medium closes that gap is a property of the medium; it is checked by computation (M1, M2).

## Balanced colours in the bounce medium

A link flips the colour (σ(X) = σ(Y) + 1 for X → Y); in a meeting, x flips it and y keeps it (σ(x) = σ(z) + 1,
σ(y) = σ(z)). With links IN1 → x, IN2 → y, z → OUT this gives σ(IN2) = σ(IN1) + 1 and σ(OUT) = σ(IN1) + 1. A sign σ on
blocks meeting all these exists exactly when every cycle of links and meetings is balanced. For the bounce medium with H
through a middle block: σ(V_{i,j}) = j, σ(D_{i,j}) = σ(R_{i,j}) = j + 1, σ(H_{i,j}) = j (mod 2), inner blocks between.
Check: V, D and R links flip (V: j to j + 1; D: j + 1 to j + 2; R: j + 1 to j, from (i, j) to (i + 1, j − 1)); H through a
middle block flips twice; G1 (IN1 = V, IN2 = D, OUT = R): σ(D) = σ(V) + 1 and σ(R) = σ(V) + 1; G2 (IN1 = R, IN2 = H,
OUT = V): σ(H) = σ(R) + 1 = σ(V) and σ(V) = σ(R) + 1. With H linked directly there is no such σ. (The pre-freeze draft
of this section had σ(D) = σ(V), from a wrong colour for y; the conclusion, that H needs a middle block, is unchanged.)

## The made set's lower bound (every distance)

Seeds: knots on H(0,0), D(0,0), V(i₀,0). By the link lemma, H(i,0) for all i ≥ 0, D(k,k) for all k ≥ 0 and V(i₀, j)
for all j ≥ 0 are forbidden one-colour. Induction: if V(a, j) is forbidden for all j ≥ 0 (a ≥ 1), then at (a, a) V and D
meet (G1), so R(a, a) is forbidden; by R's links R(a + t, a − t) for all t ≥ 0, in particular R(2a, 0); there R and H
meet (G2), so V(2a, 0) and then V(2a, j) for all j ≥ 0 are forbidden. Every inclusion used is local, so this holds in the
endless medium and in every window large enough to hold the steps.

## Exactness: the endless medium forbids exactly the closure (the upper bound)

Statuses. Give every ray block and middle block a status: M (one-colour, in the colour σ gives it) or N(k) (not
one-colour: the name in place k has the opposite of the σ-colour, the other two have it).
- **Link (checked over all 32 cases, `local_check.py`).** The three knots of X → Y hold exactly when: Y is N, or X is M
  (if Y is M then X is M); and when both are N their odd places differ.
- **Meeting (checked over all 128 cases, `local_check.py`).** With IN1, IN2 of status M or N(1) or N(2), some values of
  the six inner names satisfy the meeting's two knots and its three links exactly when OUT is not M, or IN1 or IN2 is M.
  (With an input of status N(0) some cases fail: x and y share the name in place 0.)

Construction. Let E be a set of ray and middle blocks, closed backwards: if Y ∈ E then every X with a link X → Y is in E,
and if a meeting's OUT is in E then its IN1 or IN2 is. Give the blocks of E status M; give the others N(k) with k
alternating 1, 2 along every ray (V by j, D by j, R by i, H with its middle blocks 1 and 2). Every ray link then holds
(both N: odd places differ; Y in E: X in E); every meeting has a completion (inputs never N(0)); every link and knot is
covered exactly once. So this is a state of the endless medium in which every block of E is one-colour and every other
block is not. Seed knots (on seed blocks' triples) hold when no seed block is in E.

Duality. The union of closed-backwards sets is closed backwards, so there is a largest one avoiding the seed blocks,
E*. Its complement F is the least set holding the seed blocks and closed forwards: X ∈ F gives Y ∈ F for X → Y, and
IN1, IN2 ∈ F give OUT ∈ F. Every block of F is forbidden (lower bound) and every block outside F is one-colour in the
state built from E* (upper bound). So **the endless medium forbids one-colour exactly on F**. For seeds H(0,0), D(0,0),
V(i₀,0), F is the doubling pattern: G1 fires only where a V column meets the diagonal, at (a, a), and G2 only where an R
ray meets row 0, at (2a, 0).

Faithfulness. On a split every set of crossing triples is consistent (the states with one part free and the other two
uniform and opposite show every mixed word), so the closure of the medium, with or without seeds, is a faithful stage
with the same states (GENERATORS-FIXED's L7, which carries over to endless stages). The made sets above are the closure's.


## After the referee (R1, confirmed with fixes; the text above is as frozen)

- **Hypotheses of the exactness theorem.** (1) A sign σ as above; (2) odd places 1 and 2 that can differ across every
  link (every stream is a path); (3) a meeting's inner names occur only in its two knots and three links, and a block's
  names only in its own links; (4) seeds are knots on stream or middle block triples. The sign is sufficient, not
  necessary (D advancing (1, 2) with H through a middle block has none, yet SAT equals the closure).
- **Windows and compactness.** The construction applies to every window directly, so the window runs test the theorem on
  windows; compactness adds only that the endless medium forbids what its windows forbid together. The referee tested
  the endless level with certificates that provably extend (12 × 12 core, 62 seed sets: exact).
- **Faithfulness of the bare medium** (the referee's proof): non-crossing triples by the split states; an extension
  lemma (box certificates extend to endless states; by hand, checked on 30 samples); every translation class of crossing
  triples within four sites certified one-colour (computed); a combination lemma for sites three or more apart (by hand).
- **Words.** "V column", "the diagonal", "row 0" above read: V's stream at i = a; D's blocks with i = j; the blocks with
  j = 0. "Bounce medium" is the code's name only.
