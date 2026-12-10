# Lemmas (by hand, with the checks that support them)

Notation. A stage S is a set of not-all-equal knots on names; its states are the assignments every knot allows; S is
faithful when each knot shows exactly its six mixed words and every other triple all eight (no pair is then tied). For a
triple u, Mono(u) is the set of S's states on which u is 000 or 111. Since the states are closed under the global flip,
u shows 000 exactly when it shows 111.

## L1. What one added knot implies

Let S be faithful, t an unwritten triple, and suppose S + t loses no mixed word on any triple (the order-free study's
"order-only" case; its Lemma 3 calls the other case structural). Then the unwritten triples u ≠ t that S + t implies are
exactly those with Mono(u) ⊆ Mono(t), and S + t with all of them written is faithful.

*Proof.* The states of S + t are S's states outside Mono(t). A triple u keeps every mixed word (the hypothesis), so it
shows six words exactly when it loses both one-colour words, that is when Mono(u) ∩ (states outside Mono(t)) is empty,
that is Mono(u) ⊆ Mono(t). Writing those triples as knots removes no state. Every knot then shows six words, and every
other triple keeps a one-colour word, hence both by the flip, and all six mixed words: eight. ∎

## L2. The gate never shows a knot being implied

The order-free study's Lemma 2: an order of single writes passes the archived gate exactly when no knot is implied by
the knots written before it. So under any growth law that uses the gate, a knot is never written after knots that imply
it. Implied knots exist in faithful stages (L4 below has nothing else), but step-by-step reading can never show one as
brought about by others; it shows only stages in which no knot is yet implied by the earlier ones.

## L3. Implying only adds

If X ⊆ Y are sets of knots, every triple X implies, Y implies: Y's states are among X's. So in the fixed structure, more
knots never take away a consequence; what can break is faithfulness itself (a lost mixed word or a tie, the structural
case), never an implied knot.

## L4. Complete three-part stages

Let the names split into parts P, Q, R of sizes p, q, r ≥ 2 and let every crossing triple (one name of each part) be a
knot. Then:
1. A state is allowed exactly when some part is all 0 and another part is all 1. (A crossing triple is one-colour v
   exactly when every part holds a v; so a state is allowed exactly when, for each v, some part holds no v.) So the
   states number 2(2^p + 2^q + 2^r − 3): two uniform parts of different values and the third free, less the six states
   with all three parts uniform, each counted twice.
2. The stage is faithful: from those states a crossing triple takes the six mixed words; a triple with two names in one
   part X takes all eight (X free, the other two parts uniform of either value); three names in one part likewise (p,
   q or r ≥ 3).
3. Every knot is implied by the others. If a crossing triple (a, b, c) were one-colour v with the other knots kept, every
   other name a′ of P would be not-v (the knot (a′, b, c)), likewise every b′ of Q and c′ of R, and the knot
   (a′, b′, c′) would be one-colour.
4. No further triple can be added keeping the stage faithful. For u = (x, x′, y) with x, x′ in X and y in Y, and any
   other y′ in Y: a state with (x, y, y′) = (v, v, not-v) has Y mixed, so it is the free part and X is uniform, so
   x′ = v and u is one-colour; adding u removes every such state and the mixed word (v, v, not-v) of (x, y, y′).
   Triples with three names in one part: checked by enumeration only, at the sizes below.

*Checks.* By enumeration of every state (`p1.py`) at (2,2,2), (2,2,3), (3,3,3), (2,3,4) and (4,4,4): faithful, the
state count, every knot implied by the others, removing one knot leaves the removed triple implied, and no triple can be
added.

The 6-name whole of the order-free study (8 knots, 18 states, each implied by the other seven) is K(2,2,2).

## L5. Endless chains are read from windows

A repeating chain has blocks B_i (i an integer) of b names each, a fixed set of knots inside each block and a fixed set
between each block and the next. Suppose every state of one block (allowed by its inner knots) extends to some state of
the next block and to some state of the previous one. Then every state of a finite stretch of blocks extends to a state
of the two-way endless chain (extend block by block outwards; only neighbouring blocks share knots). Hence:
- the endless chain's states, restricted to any finite stretch, are exactly that stretch's own states, so its words on
  any triple, and so its faithfulness and its implied knots, are read exactly on finite stretches;
- for a triple t inside blocks 0 to W − 1, let R_k be the set of states of blocks k to k + W − 1 that extend to an
  endless state on which t is not one-colour. Then R_0 is read directly and R_{k+1} is the set of windows one block on
  that continue a window of R_k (any window continues forward, and backward extension is free). A shifted triple u_k
  inside blocks k to k + W − 1 is implied once t is added exactly when no window of R_k makes u_k one-colour; t's
  addition loses no mixed word there exactly when every mixed word of every triple of the window appears in R_k.
- R_k takes finitely many values, and R_{k+1} depends only on R_k, so the sequence repeats from some k₀ with some
  period; whatever holds for k up to the first repeat holds at every distance.

Code: `extend.py` (extension both ways), `transfer.py` (R_k until it repeats), `verify_hits.py` (every carrying template).
Triples spanning more than W blocks are not read by windows of width W; the study reads W = 3 and 4.

## L6. A chain carries copies, never anything new

On a repeating chain the knots t implies at distance k are fixed by R_k, which is eventually periodic (L5). So what one
added knot implies along a chain is, from some distance on, the same few patterns repeated with a fixed period. A medium
that carries something new at every distance cannot be a repeating chain. (Prior work: the program's Lemma S of
`TWO-ENDS-20261117-001`, ultimately periodic path lengths along blocks, is the same finite-state argument.)

## The fuse (by hand)

Blocks (a_i, b_i, c_i); knots (b_i, b_{i+1}, c_{i+1}), (c_i, a_{i+1}, c_{i+1}), (a_i, a_{i+1}, b_{i+1}). If block i + 1
is one-colour v, each of a_i, b_i, c_i lies in a knot with two names of block i + 1, both v, so each is not-v: block i is
one-colour not-v. So Mono(t_{i+1}) ⊆ Mono(t_i) for the block triples t_i, and by induction Mono(t_k) ⊆ Mono(t_0) for
every k ≥ 1. Every block state extends both ways (`extend.py`), and t_0's addition loses no mixed word at any distance
(`transfer.py`, period one), so by L1 and L5 adding t_0 implies every later block's triple. The chain is three-part: in
each block the three names lie in three different parts, and the parts rotate by one place from block to block.

## The stream (computed, every distance)

Blocks (w_i, x_i, y_i, z_i); knots (w_i, y_i, x_{i+1}), (w_i, x_{i+1}, y_{i+1}), (x_i, x_{i+1}, z_{i+1}),
(y_i, w_{i+1}, z_{i+1}), (z_i, y_{i+1}, z_{i+1}). Every block state extends both ways. With t = (w_0, y_0, z_0): R_k
repeats from k = 1 with period one (windows of three blocks: 266 in all, 214 at k = 0, 222 from k = 1); at every k the
window's implied triples are exactly (y_k, w_{k+1}, x_{k+2}) (and t at k = 0), and no mixed word is lost; windows of four
blocks agree. So adding one knot implies exactly one knot at every distance (up to triples spanning more than four
blocks), the copies share no name, and none is implied by the previous copy (`nest.py`: each copy's one-colour states
are not within the previous one's on 6 blocks); each is implied by the seed directly.
