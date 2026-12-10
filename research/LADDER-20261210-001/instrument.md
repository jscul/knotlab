# A ladder: streams, sources of streams, sources of sources: pre-registration

Epic `LADDER-20261210-001` (`MEET-STREAMS-20261210-001#3`, the coordinator's go-ahead, aimed at the owner's question
of unaided recursion; goals G5, G17), 2026-12-10. Code by the thread. The canonical K1–K3 test is unchanged.

## The question

In media of streams and meetings read with no order (MEET-STREAMS: implying equals the forward closure of the seeds),
build three rungs, each exact: rung 1 a stream; rung 2 a source (a stream on which infinitely many stream starts
rest: a gun); rung 3 a source of sources (a stream on which infinitely many sources rest). Or give a refereed bound for
why rung 3 cannot be reached in this class. Definitions in [proof.md](proof.md).

## In standard terms

Monotone signal systems on the integer grid (the literature's signal machines with signals that never stop, freezing
cellular automata): rung 2 is a gun, rung 3 a breeder-like object. Only the made set is read: two guns that make the
same blocks cannot be told apart.

## Prior work in the program

`scripts/track.py objects "source of sources stream that keeps starting streams" --until 2026-12-10 --exclude LADDER-20261210-001 --limit 3`

`scripts/track.py objects "gun breeder signal machine levels" --until 2026-12-10 --exclude LADDER-20261210-001 --limit 3`

- `GROWN-RECURSION-20261205-001` (unrelated in setting: grown sources and readings in ordered growth; here a source is a
  stream of a fixed made set).
- `TWO-PATTERNS-20261126-001` (a relative: lasting patterns in growth).
- `MEET-STREAMS-20261210-001` (the source: the media, the meeting, the exactness theorem, the doubling counter).
- `RING-IN-BALANCE-20261123-001` and `SOLE-PAYMENTS-AND-SUCCESSOR-COUNTS-20261122-001` (unrelated: rings and counts in
  growth).

## Design (seen before the freeze; the advisor's construction for rung 3)

- **Rung 2:** H(0,0), G(0,5), V(2,0) with (V, G → R), (R, H → V): V streams at 2 + 5m.
- **Rung 3:** the doubling counter (V streams at 2ⁿ) plus a gun (P, Q, E, L) whose E streams start at heights 1 + 3k,
  and (V, E → Z): Z starts at (2ⁿ, 1 + 3k) exactly when n ≥ 1 and k < 2ⁿ (proof.md), so every E stream is a source and P
  is a source of sources.
- **Control:** the counter replaced by a gun (V streams at 2 + 4m): only the four lowest E streams are sources.

**Seen before the freeze** (pilot, `rung3_check.py`, `levels.py`, `ladder.py`): all three media have a consistent sign;
the Z claim holds for every (n, k) read up to W = 2048; the Z children of E at k = 0, 1, 2, 3, 5, 10, 20 grow by one per
doubling of W from 128 to 2048; the control keeps 4 E streams with four or more Z children at every W from 128 to 2048,
and E streams above k = 20 never have more than 3; rung 2's V streams at 2 + 5m and SAT equal to the closure at W = 24.
A first rung-3 attempt of the thread's (zigzags between consecutive counter streams) filled: its reflections across
different counter streams made the streams dense.

## Advisor (Opus 5.5 standing in for Fable)

Its construction and its predictions (Z starts 26, 28, 56, 116, 232, 468 at W = 30 to 512; E streams with four or more
Z starts 4, 8, 16, 32 at W = 64 to 512; the control 4 at every W ≥ 32) were all met in the pilot before the freeze. Its
bounds L1 to L3 are by hand (proof.md). It defined start, rests on and level; "lane" and "wall" are avoided.

## Predictions (frozen)

| # | Prediction | Credence |
|---|---|---:|
| P1 | SAT equals the closure at W = 30 on every stream block, for rung 2, rung 3 and the control | 0.95 |
| P2 | The referee's own closure reproduces the Z claim to W = 1024 and the control's 4 | 0.9 |
| P3 | L1 and L3 hold as stated (the referee) | 0.7 |

## Runs and stop rule

`ladder.py` SAT checks (running before the freeze; read after it); `rung3_check.py` to W = 2048 (seen). Stop: the
two-table report.
