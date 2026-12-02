# Each knot copies the cover it lies in

`COPY-COVER-20261202-001`, on the coordinator's go-ahead of 2 December 2026 (the advisor's direction 1 after
SELF-COVER: the cover pattern read from the stage). An exploratory study, not frozen. Results in `decision.md`, proofs
in `proof.md`.

## The question

SELF-COVER's rule grows the built strict tower, but the cover pattern is written into the rule. Here no pattern is
written: each knot reads the pattern of the cover it lies in and lays it on its own new blocks. Does a strict tower
still arise from one knot under the registered gate? Is a positive recursion (growth feeding its own output back in) or
repetition? Do starts where no tower should arise stay without one? Where does the first cover come from, and does the
answer survive another choice of it?

## The rule and its pieces (scaffolds)

The **copying rule** (`copycover.py`). A written record keeps, for every distinction, its block (the distinction it was
made from, and the round) and its slot in that block (0, 1 or 2). Round 1 lays a first cover on the founder's three
blocks. In each later round every knot present reads the laws on its own three blocks, as triples of slots, and lays
them on its own distinctions' new blocks: a distinction keeps its slot in its own new block, and the block's two other
members are new. Births are one-distinction proposals under the registered gate; a law that meets no held distinction
yet waits; the rule stops at the first refusal (or, with `--skip`, leaves the refused birth out and goes on).

| Piece | Used | Changed to | Program |
| --- | --- | --- | --- |
| First cover | Told: P6, S6, F5, C7 (strict); P6-3 (top free); P6+ (a spare law); T7, N7, K27, Q4 (gate-stopped) | Picked by the gate from offered laws until the founder is bound (W_offer, 2,000 seeds); grown by one-distinction births with the blocks read from the stage (W_one(b): five, six and seven knots, 200,000 samples per cell) | `copycover.py`, `firstcover.py`, `classcopy.py`, `grownfirst.py` |
| Block record (parent, round, slot) | Written | Not removed (see `proof.md`) | |
| Pattern each knot lays | Read from the cover it lies in | Written, the first cover's (`--fixed`, the repetition control) | `copycover.py --fixed`, `classcopy.py --fixed` |
| A refused birth | Stops the rule | Left out, and the rule goes on (`--skip`) | `copycover.py --skip`, `classcopy.py --skip` |
| Order within a round | The order read, laws that meet nothing waiting | The written rule with the laws the copy would not propose offered last (`--fixed-last`) | `classcopy.py --fixed-last` |
| The stop of an offered first cover | At the first binding (rescanning the order from the beginning after each eligible attempt) | Every law offered (`all`, scanning in passes: a different schedule as well as a different stop); no gate (`bound-nogate`) | `firstcover.py` |

## Commands

```sh
cd research/COPY-COVER-20261202-001
for r in P6 S6 F5 C7 P6-3 P6+ T7 N7 K27 Q4; do ../../.venv/bin/python -B copycover.py $r 3 1; done
../../.venv/bin/python -B copycover.py T7 3 1 --skip; ../../.venv/bin/python -B copycover.py T7 3 1 --skip --fixed
../../.venv/bin/python -B firstcover.py bound 2000; ../../.venv/bin/python -B firstcover.py all 2000
../../.venv/bin/python -B firstcover.py bound-nogate 2000
../../.venv/bin/python -B classcopy.py strict 2; ../../.venv/bin/python -B classcopy.py control 2 60
../../.venv/bin/python -B classcopy.py refused2 2 --skip
for i in 11 48 64 89 106 142 1101 1217; do
  ../../.venv/bin/python -B classcopy.py one:$i 3 --skip; ../../.venv/bin/python -B classcopy.py one:$i 3 --skip --fixed
done
for i in 106 1217 64; do
  ../../.venv/bin/python -B classcopy.py one:$i 3 --skip --stage; ../../.venv/bin/python -B classcopy.py one:$i 3 --skip --fixed-last --stage
done
../../.venv/bin/python -B grownfirst.py 200000
```

Timings on this machine: a told cover at round 3 takes 2 to 8 minutes (every prefix read by the registered gate); the
skip runs at round 3 take 1 to 25 minutes each; `firstcover.py` 1 to 3 minutes; `grownfirst.py` 3 minutes. The
`classcopy.py one:I` runs for 106, 1217 and 64 with `--stage` overwrite the plain runs' outputs with the same numbers
and the final stage added.
