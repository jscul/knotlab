# Comparing every unused output

The saved stage contains three unused completed outputs in every tested
history. They are the eligible product `X`, the deferred advance to
`A(2,8)` and the current guide `G`, which has yet to be used. The claim
of one additional advance leaves the list and all signed witnesses
unchanged. Its finish adds a fourth candidate, `Z`. The unchanged rule
offers only `X` among these candidates as a partner to the earlier
output `H` at each stage.
[Instrument](../instrument.md) · [Saved comparison](../../CANDIDATE-BINDINGS-20261211-001/extra.md).

## Actual prefixes and comparisons

The five-knot histories use the following original names. The six-knot
histories add one to each displayed name. The two earlier lists, actual
making knots, and both new writes are preserved in the record. The saved
writer names preserve identity, even when the deferred advance is written
before another knot with a smaller name.

| T | H | G | X | Deferred advance | Z |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 77 | 127 | 129 | 157 | 159 |
| 8 | 149 | 277 | 279 | 323 | 325 |
| 16 | 315 | 503 | 505 | 581 | 583 |

The reader checks the offered pair at every prefix, including the claim
and the finish of `Z`, for 1,835 checks in total. Finding names outside the earlier lists with one
incident knot, excluding the original thirds and requiring that knot
to be a finish, gives exactly the writer's unused completed outputs.
Tracing the finish back through its private name recovers the two inputs.
The private name of the pending advance is already in the pattern at
the intermediate stage and fails the finish test.

| Stage | Scan of the original thirds | Scan of every current name |
| --- | --- | --- |
| Saved choice, all T | `X` wins against every rival | `X` wins against every rival |
| After the additional claim, all T | `X` wins against every rival | `X` wins against every rival |
| After the finish, T = 4 | Wrong unique choice of `Z` | `X` and `Z` tie in their comparison |
| After the finish, T = 8 or 16 | Wrong unique choice of `Z` | Wrong unique choice of `Z` |

The `T=4` tie gives no overall winner in the all-name scan. The guide
and deferred advance never pass. `Z` passes against both despite its
refused pair with `H`. The record distinguishes those false matches from
comparisons in which one of the two candidates was actually eligible.

## Witnesses and the unilateral control

At `T=4` and the five-knot start, write `(87,85,158)` and then
`(158,1,159)`. The maker of `X` and the maker of `Z` share 87, the
arriving `A(4,20)`, so their comparison omits it. The remaining input
of `Z` is 85, or `A(3,17)`. It loses a possible letter when 5, the
initial A, is held opposite `a`. With every name available, 37,
or `B(2,14)`, is a second witness for that same input. The remaining
input of `X` is 125, or `V(4,20)`. Its three witnesses are 71
`R₁(2,14)`, 79 `R₁(4,0)` and 81 `V(4,0)`, all outside the
original thirds. At `T=8,16` the analogous V input already has a
forced letter under the earlier word, so it fails the requirement that
both letters be available before trying a probe.

| Unilateral scan after the finish | Successful inputs in order G, X, deferred, Z |
| --- | --- |
| Original thirds, every T | 0, 1, 0, 2 |
| Every name, T = 4 | 0, 2, 0, 2 |
| Every name, T = 8 or 16 | 0, 1, 0, 2 |

Keeping both inputs while testing each candidate alone makes both
`X` and `Z` pass in every final stage. The stipulated exactly-one
unilateral control with original thirds selects `X` in all six cases.
This is a bounded control on these same states.

## Reproduction

The checker uses the literal physical constraints, testing feasibility
and the loss of a letter for both signs. It retains the exact witness
names and verifies that both signs give the same set. Every pair is
compared independently with the inherited chooser, with its maker order
reversed. Shuffling the knots and renaming every distinction preserve
the unused lists, actual offers and signed witnesses. There are 72
primary pair comparisons per scan. The one-start `T=4` pilot took
0.27 seconds. The retained run took 6.39 seconds and reached 26,808 KiB
peak resident memory under a 256 MiB virtual memory cap. [Checker](check.py) · [Results, names and signed witnesses](results.json).

```bash
(ulimit -v 262144
.venv/bin/python -B research/UNUSED-PRODUCTS-20261211-001/replay/check.py)
```
