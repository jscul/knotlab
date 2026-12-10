# Definitions and proofs (by hand)

The media are those of `MEET-STREAMS-20261210-001` and the ladder study (`LADDER-20261210-001`): blocks indexed by two
counts i, j; streams of finitely many kinds, each advancing a fixed pair of counts; meetings (IN1, IN2 → OUT) at one
index; seeds on stream blocks. Under a consistent sign the made blocks are exactly the forward closure of the seeds
(the meeting study's theorem), so everything below is about that closure. For the closure the two inputs of a meeting
play the same part.

## Words (the ladder study's, unchanged)

- A stream's **first block** is a made block whose predecessor in its kind is not made. A kind is made on none, all, or
  a tail of each of its courses (L1), so a stream is named by its kind and course.
- A first block that is not seeded is made by a meeting at its index whose two inputs are made there; it **rests on**
  the input streams of every such meeting.
- Every stream is **level 1**; a stream is **level k + 1** when the first blocks of infinitely many level-k streams rest
  on it.
- **A self-bearing set** (provisional; the advisor's word, "bears" being the converse of "rests on"): a set S of
  streams each of which bears the first blocks of infinitely many members of S. Every member of a self-bearing set is
  at every level (induction on k: S is inside level 1, and if S is inside level k, each member has infinitely many
  level-k streams resting on it). Levels are the iterates of one operator on sets of streams, Δ(S) = the streams on
  which infinitely many first blocks of S rest; a self-bearing set is a set with S ⊆ Δ(S), and since Δ is monotone its
  members stay at every level past the finite ones too. The union of all self-bearing sets is the made set's
  **self-bearing part** (the literature's dense-in-itself part, the perfect kernel of Cantor–Bendixson).
- **The converse fails.** A stream can be at every finite level without lying in any self-bearing set (the medium with
  B advancing (1, 2), below), so "levels without end" is claimed here as "a self-bearing set exists", not as "levels
  are unbounded".

## The medium

- **Counter V** (the meeting study's doubling): H advancing (1, 0), D1 advancing (1, 1), R1 advancing (1, −1), V
  advancing (0, 1); meetings (V, D1 → R1), (R1, H → V); seeds H(0, 0), D1(0, 0), V(1, 0). V is made exactly on
  {(2ⁿ, j) : n ≥ 0, j ≥ 0}.
- **Counter K** (the same with the two counts exchanged): W advancing (0, 1), D2 advancing (1, 1), R2 advancing (−1, 1),
  K advancing (1, 0); meetings (K, D2 → R2), (R2, W → K); seeds W(0, 0), D2(0, 0), K(0, 1). K is made exactly on
  {(i, 2ᵐ) : m ≥ 0, i ≥ 0}.
- **The fed-back pair:** A advancing (1, 1), B advancing (1, 3); meetings (A, V → B) and (B, K → A); seed A(1, 0).

No meeting of a counter takes A or B as an input, so the counters' made sets are as stated whatever A and B do. The
only meeting that makes B is (A, V → B) and the only one that makes A is (B, K → A); B has no seed and A one. V and K
each feed two meetings at one index, which the exactness theorem allows (each meeting's inner names are private and
its check reads only its own three blocks); `sat_check.py` writes each meeting with its inputs in sign order. Every
derivation of a block in [0, W)² stays in [0, W)² (R1 and R2 leave it and feed nothing), so the window closures are
exact here, not only lower bounds.

## Lemma 1 (each A stream keeps starting B streams)

Let an A stream have its first block at (iₐ, jₐ), course c = iₐ − jₐ. For every n with 2ⁿ ≥ max(iₐ, c) and
2ⁿ⁻¹ > −c, a B stream has its first block at (2ⁿ, 2ⁿ − c) and rests on the A stream (and on V's stream at 2ⁿ).

*Proof.* A is made at (2ⁿ, 2ⁿ − c), on its course at or after its first block (2ⁿ ≥ iₐ); V is made there
(2ⁿ − c ≥ 0); so the meeting makes B there. A block of the same B course before it is (2ⁿ − t, 2ⁿ − c − 3t), t ≥ 1.
B is made there only if the meeting fires at or before it on this course, which needs V, so 2ⁿ − t = 2^n′ with
n′ < n, t ≥ 2ⁿ⁻¹ and j ≤ 2ⁿ − c − 3·2ⁿ⁻¹ < 0, where V is not made. So the block is a first block. ∎

The B courses (3i − j = 2ⁿ⁺¹ + c) differ for different n, so the A stream has infinitely many B streams resting on it.

## Lemma 2 (each B stream whose course is not a multiple of 3 keeps starting A streams)

Let a B stream have its first block at (i_b, j_b), course b = 3i_b − j_b. For every m with 2ᵐ ≥ j_b,
2ᵐ ≡ −b (mod 3), and 0 ≤ x := (b + 2ᵐ)/3 < 2ᵐ⁻¹, an A stream has its first block at (x, 2ᵐ) and rests on the B stream
(and on K's stream at 2ᵐ).

*Proof.* (x, 2ᵐ) is on the B course (3x − 2ᵐ = b) at or after its first block (2ᵐ − j_b = 3(x − i_b) ≥ 0); K is
made there (x ≥ 0); so the meeting makes A there. Its A course is x − 2ᵐ < 0, not the seed's course 1. A block of the
same A course before it is (x − t, 2ᵐ − t), t ≥ 1; A is made there only if the meeting fires at or before it, which
needs K, so 2ᵐ − t = 2^m′ with m′ < m, t ≥ 2ᵐ⁻¹ and i ≤ x − 2ᵐ⁻¹ < 0, where K is not made. ∎

If b ≢ 0 (mod 3) the congruence holds for every m of one parity (2ᵐ mod 3 alternates 1, 2), and x ≥ 0 and
x < 2ᵐ⁻¹ (that is, b < 2ᵐ⁻¹) hold for all large m: infinitely many A streams rest on the B stream, on different
courses ((b − 2ᵐ⁺¹)/3). If b ≡ 0 (mod 3), the B course never meets K's streams at a block, and nothing rests on it.

## Theorem (levels without end, fed back)

The set S of all A streams and all B streams whose course is not a multiple of 3 is self-bearing: every member of S is at
every level.

*Proof.* By Lemma 1 every A stream has a B stream resting on it for every large n; the course 2ⁿ⁺¹ + c is not a
multiple of 3 for every n of one parity (for every n when 3 divides c). By Lemma 2 every B stream in S has infinitely
many A streams resting on it. S is not empty (the seed's A stream). ∎

**What carries each level to the next:** the same two meetings, (A, V → B) and (B, K → A), with each product fed back
as an input of the other. Nothing is added per level.

**What is supplied:** the medium (10 kinds, 6 meetings) and 7 seeds. The pair needs other inputs whose made set does
not repeat (the ladder's lemma L4: a made set that repeats in the literature's semilinear sense has no level-3
stream); here the two counters supply them.

## The same proof for other counters and other directions of B

Let the counters have ratio r ≥ 2 (D1 advancing (1, r − 1) and D2 advancing (r − 1, 1), so V is made exactly on
{(rⁿ, j) : j ≥ 0} and K on {(i, rᵐ) : i ≥ 0}; r = 3 is the meeting study's tripling), A advance (1, 1) and B advance
(1, s).

- **Lemma 1 (r, s).** An A stream with first block (iₐ, jₐ) and course c has a B child, a first block, at (rⁿ, rⁿ − c)
  for every n with rⁿ ≥ max(iₐ, c) and c > rⁿ⁻¹(r − s(r − 1)). (The earlier blocks of the B course that meet V lie at
  j ≤ rⁿ − c − s(r − 1)rⁿ⁻¹ < 0.) Its course is (s − 1)rⁿ + c ≡ c − rⁿ (mod s).
- **Lemma 2 (r, s).** A B stream with first block (i_b, j_b) and course b has an A child, a first block, at (x, rᵐ)
  for every m with rᵐ ≥ j_b, s x = b + rᵐ and 0 ≤ x < (r − 1)rᵐ⁻¹. (The earlier blocks of the A course that meet K lie
  at i ≤ x − (r − 1)rᵐ⁻¹ < 0.) Its course x − rᵐ is negative, so it is not the seed's.
- **Theorem (r, s).** If s(r − 1) > r, s is prime and r is a primitive root modulo s (rᵐ runs through every residue
  not divisible by s), the set of all A streams and all B streams whose course is not a multiple of s is self-bearing.
  Both lemmas then apply for all large n and m: c − rⁿ ≢ 0 (mod s) for every n outside one residue class modulo s − 1,
  and rᵐ ≡ −b (mod s) for every m in one residue class modulo s − 1. This covers (r, s) = (2, 3), (2, 5), (3, 5).

With s(r − 1) ≤ r, or when the congruences fail, a child can be preceded on its course by an earlier firing (a rival),
or the courses never meet the counters' streams at blocks, and these proofs do not apply; a set may still be
self-bearing, by another argument (below).

## Other geometries (the advisor's proofs, by hand; their child formulas checked on the closure by formula_check.py)

The rival argument above uses the counts of j per i. The advisor's replaces it by bounds on the courses: when every A
course stays on one side of a value and every B course on the other, and a grandchild's course lies beyond its
grandparent's, a rival before a far child would need a course outside the range.

- **One counter** (A (1, 1), B (1, 3), meetings (A, V → B) and (B, V → A)). On V's stream at i = 2ᵐ (m ≥ 1) A and
  B are both made exactly at the odd j from 2ᵐ − 1 to 3·2ᵐ − 3. The A courses are the odd c ≤ 1, the B courses the
  odd b ≥ 3; A course c starts B course c + 2ᵐ⁺¹ for every m with 2ᵐ > 1 − c, and B course b starts A course
  b − 2ᵐ⁺¹ for every m with 2ᵐ > b − 3. So all A and B streams form a self-bearing set: one counter suffices.
- **B advancing (2, 1)** over both counters (courses c = i − j, b = i − 2j). A course c starts B course 2c − 2ⁿ at
  i = 2ⁿ, B course b starts A course b + 2ᵐ at j = 2ᵐ, both at blocks with no congruence; A courses stay ≥ 1 and B
  courses ≤ 1, a rival needs an A course ≤ c − 2ⁿ⁻² or a B course ≥ b + 2ᵐ⁻¹, so every far child is a first block,
  and all A and B streams form a self-bearing set. The same argument covers A (1, 2) with B (1, 1) or (2, 1).
- **B advancing (1, 2)**: levels without end but no self-bearing set. A courses stay ≤ 1, B courses ≥ 2, far rivals
  are excluded as above, but a B course meets K's streams at blocks only when b ≡ 2ᵐ (mod 2). Along every child link
  but finitely many the 2-adic valuation keeps (A c → B 2ⁿ + c) or drops by one (B b → A (b − 2ᵐ)/2). A self-bearing
  set would need a member of least valuation with members below it, so there is none. The A stream of course 0 (first
  block (2, 2)) escapes the drop: its children B 2ⁿ are at level 2n + 1, so it is at every finite level, and the
  level after all of them is empty.
