# Copies tied at each height

`TIED-COPIES-20261203-001`, on the coordinator's go-ahead of 3 December 2026 after the owner's "Sure". An exploratory
study, not frozen. Results in `decision.md`, proofs in `proof.md`, outputs in `out/`.

## The question

A paper the owner shared (a claimed counterexample to the invariant subspace problem, said to be checked in Lean; not
verified here, used as inspiration only) builds a tower in which each stage is several copies of the stage before, and
the rule at each stage is the earlier rule acting in every copy plus a small change that ties the copies together.
Copies alone would each stay closed off; the change at each height is what leaves no part standing apart.

Our version. The copying law (COPY-COVER, A344) grows the first cover's tower R^h: each layer is plain copies of the
first cover, one under each knot of the layer above. Add a small change at a height that ties the copies of the layer
beneath to one another. Does the result still grow as a strict tower (every knot needed at the top, every crossing
bound)? Is it then true that no group of knots stands apart, in a sense chosen here, recorded as an assumption and
tested under another choice? Can the law make or carry the tie, or must it be written at each height?

## The pieces (scaffolds and samples)

| Piece | Used | Changed to | Program |
| --- | --- | --- | --- |
| "Stands apart" | The study's one-way analogy of the paper's notion: the rest never restricts the part, on parts closed under growth (copies and pairs of copies under first-cover laws; A348) | The same on any part (Proposition 1); two-way; the work reading (groups of the graph joining knots that share the need set of a crossing) | `apart.py`, `joined.py`, `slots.py`, `tied.py` |
| First cover | P6 (strict at every height) | S6, F5, C7 (the other grown strict classes) | `layer.py` |
| The tie | Exchanges of one knot (every one at height 2); two copies sharing two blocks resampled as one (W_shrink) | The whole layer sampled from copies' blocks, no tie written (W_shrink); joining knots (members from two pairs of copies) under W_shrink and under W_near | `exchange.py`, `pairtie.py`, `layer.py`, `mix.py`, `near.py` |
| Next height | The copying law | The written substitution; the written substitution plus a new pair tie, or plus joining knots (W_near) | `height3.py`, `joined.py`, `near3.py` |
| Weightings | W_shrink: candidate laws in a uniformly random order, each dropped while the rest still binds the crossings (seeded) | W_near: the plain stage plus J random joining knots, the joining knots offered last | `near.py`, `near3.py` |

W_shrink is a weighting of samples (A347: a sample is tested by being possible under the law; its rate is a note). The
exchange rule, the pair resampling and "a new tie at each height" are behaviour written into the rule: scaffolds.

## Commands

```sh
cd research/TIED-COPIES-20261203-001
../../.venv/bin/python -B pairtie.py P6 0 3 200 1          # one pair of copies tied (200 samples)
../../.venv/bin/python -B pairtie.py P6 0 3 100 2 --both   # all three pairs tied
for p in P6 S6 F5 C7; do ../../.venv/bin/python -B layer.py $p cover 100 3; done
../../.venv/bin/python -B layer.py P6 cover 200 2; ../../.venv/bin/python -B layer.py P6 any 20 1
../../.venv/bin/python -B exchange.py P6                   # every single exchange at height 2
../../.venv/bin/python -B mix.py P6 100 1; ../../.venv/bin/python -B mix.py P6 1000 2; ../../.venv/bin/python -B mix.py S6 300 3
for j in 3 10 30; do ../../.venv/bin/python -B near.py P6 $j 200 $j; done      # joining knots offered last
../../.venv/bin/python -B near.py P6 10 1000 11; ../../.venv/bin/python -B near.py P6 15 500 15; ../../.venv/bin/python -B near.py S6 10 500 12
../../.venv/bin/python -B near.py P6 15 300 101 --touch; ../../.venv/bin/python -B near.py P6 30 300 102 --touch   # W_touch
../../.venv/bin/python -B near.py P6 60 300 103 --touch; ../../.venv/bin/python -B near.py P6 100 300 104 --touch
../../.venv/bin/python -B autarky.py                       # which unrestricted copies an autarky explains
../../.venv/bin/python -B joined.py out/near_P6_10_10.json 143 95   # and the one-group rows of near_P6_10_11, near_P6_15_15
../../.venv/bin/python -B apart.py; ../../.venv/bin/python -B slots.py        # the allowed-state readings; Lemma 6's table
../../.venv/bin/python -B height3.py out/pairtie_P6_0_3_1.json 64 1 --gate   # about 10 minutes
../../.venv/bin/python -B near3.py out/near_P6_10_10.json 143 20 100 2; ../../.venv/bin/python -B near3.py out/near_P6_10_10.json 143 60 100 3
```

The referee's own code and counts are in `referee-R1/` (its strict 39-knot stage in `proof_witness.json`).

Timings: each `near.py` run of 200 takes about 20 seconds; `joined.py` about 15 seconds a row; `near3.py`
3 to 10 seconds a sample.
