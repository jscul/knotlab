# Three levels with no order: a stream, a stream that keeps starting streams, and one on which infinitely many of those rest; a made set holding the third cannot repeat

**The question (the coordinator's ladder, from the owner's question of unaided recursion).** In media of streams and
meetings read with no order ([the meeting study](../MEET-STREAMS-20261210-001/decision.md): what seeds imply is exactly
the forward closure of streams and meetings, given a consistent sign), build three levels, each exact: a stream; a
stream on which infinitely many stream beginnings rest; a stream on which infinitely many of those rest. Or give a bound.

## Words and definitions ([proof.md](proof.md), with the referee's precisions)

The frozen instrument and proofs say "start", "source" and "rung"; the program's glossary already uses "start" (the knots
a growth begins from), "source" (the growth records' generator) and "rung" (lesson 12.3's repetition, tower and
recursion). Here:
- a stream's **first block** is a made block whose predecessor in its kind is not made (a kind's indices made at every
  step form a stream with no first block; streams are named by their indices);
- a first block that is not seeded is made by a meeting at its index; it **rests on** the input streams of every meeting
  that makes it (seeds are on stream blocks);
- every stream is **level 1**; a stream is **level k + 1** when the first blocks of infinitely many level-k streams rest
  on it. A level-2 stream is the made-set reading of the owner's generator (a stream that keeps starting streams); a
  level-3 stream keeps starting streams that each keep starting streams.
- "Rests on" is read from the closure, which equals what the seeds imply only under the meeting study's hypotheses (a
  sign); without one, SAT forbids hundreds more blocks (the referee's negative control).

## The three levels (proved; computed checks agree; refereed)

- **Level 1.** One seed knot: one stream, nothing rests on it.
- **Level 2, a gun.** Two streams advancing i (H at j = 0, G at j = 5) and a V stream advancing j between them: V meets G
  and starts an R stream (advancing i, lowering j), which meets H five steps on and starts a V stream there, and so on.
  V streams begin at i = 2 + 5m for every m, resting on H: H keeps starting streams at a fixed step (the literature's
  gun). SAT equals the closure on a 30 × 30 window.
- **Level 3** (the advisor's construction). The doubling counter of the meeting study (V streams at i = 2ⁿ); a gun whose
  E streams (advancing i) begin at (2, 1 + 3k), resting on its stream P; and one more meeting, V with E making a Z stream
  that no meeting reads.
  - **Exact claim:** a Z stream begins at (2ⁿ, 1 + 3k) exactly when n ≥ 1 and k < 2ⁿ. Z blocks on the indices with
    i + j = c are made from every such meeting towards smaller i, so a meeting begins a Z stream only when no meeting with
    larger i has the same c; the nearest such rival is at n + 2 (2 has order 2 modulo 3) and exists exactly when k ≥ 2ⁿ.
  - **So every E stream keeps starting Z streams** (at every 2ⁿ > k): every E stream is level 2. **P is level 3**:
    infinitely many level-2 streams rest on it.
  - **Checks:** the claim holds for every (n, k) the referee read on regions holding every rival (7,513 pairs at size
    2048); the made set equals the hand description block for block to size 2048; each E stream's Z children grow by
    one per doubling of the size; SAT equals the closure on two 30 × 30 windows. (Counting E streams with at least four
    Z children in a window, 4, 8, 16, 32 at sizes 64 to 512, is a window's reading; in the endless medium every E stream
    is level 2.)
- **What the E streams are.** They keep starting streams only through the counter's V streams, and their children sit
  at i = 2ⁿ, which never repeats: they are not guns. Level 3 here is a stream that keeps starting streams that each keep
  starting streams, not a source of guns.

## Repetition and the third level

- **In this construction.** Replace the counter by a second gun (V streams at 2 + 4m): the rival of a meeting at
  (2 + 4m, 1 + 3k) is three steps of m on and exists exactly when k ≥ 4, so only E₀ to E₃ keep starting streams (and E_k
  for k ≥ 4 start no Z stream at all, the referee); P is level 2, not 3. The four are four residue classes modulo 4
  covering every c exactly (the literature's exact covering systems): no fifth fits.
- **In every medium of the class (the referee's lemma L4, by hand).** If the made set is a finite union of arithmetic
  sets (repeats in the literature's semilinear sense), only finitely many streams are level 2, so none is level 3. A
  stream that keeps starting streams can have a repeating made set (the gun); one that keeps starting such streams
  cannot. Not repeating is not enough: the doubling counter never repeats and has only two level-2 streams. That a
  separate non-repeating part such as a counter is needed is shown only here (and the counter is itself level-2
  material: the advisor notes it is a gun whose two outer streams advance different counts).

## Bounds (by hand; the referee proved L1 and L3 and made L2 precise)

- **L1, one first block per kind's indices.** On the indices a kind can hold from one block, its made blocks are none,
  all, or every block from some step on. So at most linearly many streams begin in a window, for every medium of the
  class. A count of first blocks cannot certify level 3: the control, which reaches only level 2, has more of them than
  level 3 in every window read (2,222 against 1,557 at size 1024).
- **L2, densities of guns.** Guns along streams of one direction w with children of one kind T, c_k children per p_k
  steps, satisfy Σ c_k/p_k ≤ |det(d_T, w)|. So infinitely many guns of one kind need unbounded periods; the control
  attains the bound.
- **L3, level 3 needs a meeting with two made inputs.** If every meeting that makes a first block has an input on a
  seeded stream, only finitely many streams are level 2.
- **A first attempt that filled** (`pilot/design_b_*.py`, the thread's): carriers advancing (1,1)
  and (−1,1) between consecutive counter streams; their meetings with every counter stream they cross composed into small
  shifts and the made set became dense.

## What this answers

- **The ladder: three exact levels**, from the seeds alone once the medium is given (the medium itself is supplied: nine
  kinds, five meetings, middle blocks on H and E).
- **Not new in kind.** Each level uses new kinds and one more meeting; nothing carries one level to the next, and
  nothing at level 3 is fed back (Z is read by no meeting): three built layers, not lesson 12.3's tower or recursion.
  What is new at level 3 is what a configuration makes: P makes streams that each keep starting streams, a fact of the
  made set and of no smaller part.
- **What it takes.** A made set holding a level-3 stream cannot repeat (L4); in this construction the non-repeating part
  is the doubling counter.

## Classification

| Result | Class |
| --- | --- |
| The level-2 and level-3 constructions and the control | samples (supplied media, possible under the structure), exact by the closure theorem |
| The Z claim; the control's four | about the samples (proved; refereed) |
| L1, L2, L3, L4 | the structure of this class of media (by hand; L1 and L3 proved by the referee, L4 the referee's) |

## Predictions (frozen)

| # | Prediction | Outcome |
| --- | --- | --- |
| P1 | SAT equals the closure at W = 30 for level 2, level 3 and the control | Holds (the referee: also on [−4, 26)²) |
| P2 | The referee reproduces the Z claim and the control's 4 | Holds (to size 2048; endless, exactly k < 4) |
| P3 | L1 and L3 hold as stated | Holds (proved by the referee; L1's reading of counts narrowed) |

## Nonclaims

- The media are supplied samples; how often media holding a level-3 stream occur under any weighting is not asked.
- "Infinitely many" is proved by the arithmetic; windows only check it.
- The advisor's level-4 sketch was not run.
- No claim about time, space or living things; "gun" and "breeder" name the literature's pictures only, and a breeder's
  quadratic count is impossible in this class (L1).
