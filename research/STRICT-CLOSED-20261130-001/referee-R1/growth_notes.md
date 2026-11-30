# Strict-majority growth replay

The replay covered all 7,075 archived starts under ordinary growth and both cuts. The census has 61 three-law, 1,046 four-law and 5,968 five-law starts. Each is connected. Both cuts match all 342 closure rows and all 16 terminal tallies in the raw archive, and give the same 171 new closures with identical ordered supports. The six-round counts and the induction below settle eventual closure for this census. [Recount and comparisons](growth_recount.json) · [Raw closure archive](../../CLOSED-BY-CUTS-20261127-001/out) · [Earlier census membership check](../../CLOSED-BY-CUTS-20261127-001/referee-R1/census_membership.json)

| Closed census stages | Stages | At least nine distinctions | Stages with any eligible disjoint triple | Eligible triples | Strict hits |
| --- | ---: | ---: | ---: | ---: | ---: |
| Closed at the start | 230 | 211 | 0 | 0 | 0 |
| New closures with four or five laws, per cut | 32 | 29 | 0 | 0 | 0 |
| New closures with six laws, per cut | 117 | 117 | 68 | 282 | 0 |
| New closures with eight laws, per cut | 17 | 17 | 17 | 76,370 | 0 |
| New closures with nine laws, per cut | 5 | 5 | 5 | 108,068 | 0 |
| All new closures, per cut | 171 | 168 | 90 | 184,720 | 0 |

Every one of the 184,720 triples per cut admits `000` and `111`. Both cuts supply exactly the same cases. There were zero binding triples to test for birth necessity. For the 230 already closed starts, nine read distinctions would take eighteen places, with strictness allowing at most three of those places per imposed law. Six imposed laws are needed and every start has five or fewer. The same count excludes the 32 closures with four or five imposed laws.

The independent search checks disjointness, strictness, nonconstant majority and failure to be a function of any one knot. A sampled allowed assignment can give a witness of `111`. Every triple without one in those assignments is decided against the complete truth table. The scalar check independently matched the eligible counts and images on the supplied closure, the all-three-place eight-law closure from census entry 61, the eight-law closure with the largest candidate count and all five nine-law closures. The all-three-place closure has twelve distinctions and 880 eligible triples. [Scalar checks and supports](growth_verify.json)

## Why the funded round-six starts cannot close later

Each funded round spends every loose distinction present at its start. The live knots after that round are births of that round, with no distinctions shared between them. Any proposal joining two of them therefore uses a common older parent. Group the live knots by connection through such common parents.

Under each cut, every one of the 817 funded round-six starts decomposes into separate pairs in that grouping. There is one pair on 790 starts and two pairs on 27. Each pair has a one-parent birth with two loose distinctions and a two-parent birth with one loose distinction. The two share a single parent. The funded roster is the same for both cuts.

A new join takes one from each knot of a pair. A new offshoot takes the remaining loose distinction of the one-parent knot. These two births share that knot as their only common parent. A birth from another pair can share no parent with them. At the ordinary proposal stage each new knot therefore has demand one. The join gets one fresh distinction and the offshoot gets two under ordinary growth and retains those same counts under either cut. The new live pair again has the same parents-per-birth and loose counts. By induction the live pairs persist, and at least one loose distinction remains in every later round. The other starts have already closed or stalled by round six. Ordinary growth has at least one fresh distinction at each birth.

## The supplied closing birth and its census representative

The five-law start is `(0,1,2) (0,1,3) (3,6,7) (4,6,8) (5,7,8)`. Its single census representative is entry 1567, listed as `(0,1,2) (0,3,6) (1,3,7) (2,4,5) (4,5,8)` after renaming. In the supplied start the birth `(2,4,5)` takes one loose distinction each from `(0,1,2)`, `(4,6,8)` and `(5,7,8)`. Two of the source knots already share two distinctions, `0` and `1`.

The supplied closure has 94 allowed assignments. Both eligible disjoint triples take exactly the six nonconstant words, and each of the six laws is necessary for both triples. The allowed-word and law-deletion witnesses are recorded. The exact six-word relation passes the canonical test. [Supplied-closure witnesses](growth_recount.json) · [Scalar deletion checks](growth_verify.json)

All three growth laws instead produce `(4,5,f)` and a separate offshoot taking `2` in the first round. Their first two stages agree and are open, admitting `111` on all 1,632 and 1,795,268 eligible triples, respectively. The four later ordinary stages stay open. Under both cuts the third round leaves nine loose distinctions, then growth stalls because the third-round birth on `(14,16,18)` is short one distinction. All reported birth lists, stop statuses and reading counts match the raw study output. The two cuts make births with no fresh distinction elsewhere in the census, 315 under A129 and 363 under A130. [Built-start replay and census birth totals](growth_recount.json) · [Raw study output](../out/strict_closed.json)

## Reproduction and limits

The replay reuses the earlier independent ordinary growth rule, then applies each cut to its proposed fresh allotments. No original search or growth module was imported. The numerical truth-table comparison stops after the second grown round on the built start, matching the frozen distinction cap. The open-stage argument decides the rest of its formed stages and the open census stages. Simulated census rounds beyond six were outside this replay. The live-pair induction covers later rounds on these starts. Larger starting classes and other growth laws were outside this replay. [Independent ordinary growth rule](../../NAE-LAYER-20261127-001/referee-R1/growth_rule.py) · [Open-stage argument](../../ONE-RULE-20261130-001/referee-R1/local_strict_argument.md)

Run from the repository root. Each pilot uses the same configuration as its full check. The growth pilot covers 39 starts including large closures. Each command uses one process, a 3.5 GB address-space cap and one numerical thread.

```sh
ulimit -v 3500000
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ref=research/STRICT-CLOSED-20261130-001/referee-R1
.venv/bin/python -B "$ref/growth_recount.py" --pilot --output "$ref/growth_pilot.json"
.venv/bin/python -B "$ref/growth_recount.py" --output "$ref/growth_recount.json"
.venv/bin/python -B "$ref/growth_verify.py" --pilot --output "$ref/growth_verify_pilot.json"
.venv/bin/python -B "$ref/growth_verify.py" --output "$ref/growth_verify.json"
PYTHONPATH=tools .venv/bin/python -B -m knotlab check --cnf 'A B C; ~A ~B ~C' --loops A B --contact C --json
```
