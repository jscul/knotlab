# Definitions and proofs (by hand)

The media are those of `MEET-STREAMS-20261210-001` (blocks indexed by two counts i, j; streams of finitely many kinds,
each advancing a fixed pair of counts; meetings joining two input streams into an output at one index; a consistent
sign). By its exactness theorem the made blocks are exactly the forward closure of the seeds, so everything below is a
statement about that closure (`gridclose.py`).

## Definitions (the advisor's words, adopted after its consultation)

- **Start.** A made block (T, s) whose predecessor (T, s − d_T) is not made, d_T the counts T advances.
- **Rests on.** A start that is not seeded is made by a firing: a meeting at its index whose two inputs are made there.
  It rests on the two streams holding those inputs (each identified by its own start).
- **Levels.** Every stream is level 1. A stream is level k + 1 when infinitely many starts of level-k streams rest on it.
  A **source** is a level-2 stream (it keeps starting streams); rung 3 is a level-3 stream (a source of sources).

## Rung 1: a stream

One seed knot on V(2, 0): one stream, nothing rests on it.

## Rung 2: a source (a gun)

Kinds H, G advancing i; V advancing j; R advancing i and lowering j. Meetings (V, G → R), (R, H → V). Seeds H(0,0),
G(0,h), V(i₀,0). The V stream at i₀ meets G at (i₀, h): R starts and lowers j to 0 at i₀ + h, where it meets H: V starts
at i₀ + h; and so on. V streams start at i₀ + mh for every m ≥ 0 and rest on H (and R streams on G): H is level 2.

## Rung 3: a source of sources (the advisor's construction)

Kinds: the doubling counter (H, D, V, R with meetings (V, D → R), (R, H → V), seeds H(0,0), D(0,0), V(1,0)), which
makes V streams at i = 2ⁿ, n ≥ 0; a gun with P and Q advancing j, E advancing i, L advancing j and lowering i, meetings
(E, Q → L), (L, P → E), seeds P(2,1), Q(5,1), E(2,1); and Z, advancing j and lowering i, made by (V, E → Z) and read by no
meeting.

- **The gun.** E at height 1 meets Q at (5, 1); L starts and reaches P at (2, 4), where E starts; so E streams start at
  (2, 1 + 3k) for every k ≥ 0, each resting on P (and L).
- **Each E stream is a source.** A firing (V, E → Z) happens at (2ⁿ, 1 + 3k) whenever 2ⁿ ≥ 2 (E exists from i = 2). Z
  blocks on the indices with i + j = c are made from every firing on them, towards smaller i; so the firing at
  (2ⁿ, 1 + 3k) is a start exactly when no firing with larger i has the same i + j. Such a rival is (2^{n′}, 1 + 3k′)
  with n′ > n, k′ ≥ 0 and 2^{n′} − 2ⁿ = 3(k − k′). Since 2 has order 2 modulo 3, n′ ≡ n (mod 2), so the nearest rival is
  n′ = n + 2, which needs 3·2ⁿ ≤ 3k. **So Z starts at (2ⁿ, 1 + 3k) exactly when n ≥ 1 and k < 2ⁿ.** For each k this
  holds for every n with 2ⁿ > k: infinitely many Z starts rest on every E stream, so every E stream is level 2.
- **P is level 3:** infinitely many level-2 starts (every E stream) rest on it.

## The control: the counter replaced by a gun

With V streams at 2 + 4m (a gun: seeds H(0,0), G(0,4), V(2,0)) instead of 2ⁿ, the rival of the firing at
(2 + 4m, 1 + 3k) is at m′ with 4(m′ − m) = 3(k − k′), nearest m′ = m + 3 with k′ = k − 4. So Z starts there exactly when
k < 4: only the four lowest E streams are sources, P is level 2, not 3. **Rung 3 here needs a counter whose streams
never repeat; a gun in its place gives only finitely many sources.**

## Bounds (the advisor's, by hand, unverified; for the referee)

- **L1 (one start per course).** On the indices {s + m·d_T} a kind T is made on none, all, or every m ≥ m₀: at most one
  start. So in a W × W window at most Σ_T (|d_T,i| + |d_T,j|)·W streams start, for every medium of the class and every
  seed: counts of starts cannot tell the rungs apart.
- **L2 (densities of guns add up).** Guns whose children are of one kind and start along streams of one direction w own
  disjoint, eventually periodic sets of courses, so their densities satisfy Σ_k 1/p_k ≤ |det(d_T, w)|: infinitely many
  guns need unbounded periods (the literature's Kraft inequality for prefix codes is the same form).
- **L3 (rung 3 needs a meeting with two made inputs).** If every firing has a seeded input, a made stream gets children
  only where it crosses a seeded stream (once each) or runs along one (finitely many), so only finitely many streams are
  sources.
