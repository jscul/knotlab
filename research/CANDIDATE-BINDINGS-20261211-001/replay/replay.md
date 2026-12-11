# The two saved choices with their makers

The two candidates are the selected `X_T` and the deferred `A(2,8)`.
Their actual eligibility is scored against the union of offers from the
unordered reader. Each prefix replays the saved order, checking every
old pair before writing on it. The five-knot prefixes have 129, 279 and
505 physical knots at `T=4,8,16`. The six-knot prefixes have one more
each. The two earlier lists are `B(T/2)` and `B(T)` with their names kept
shared across the lists. The old relation is the projection of the whole
prefix onto their union. [Instrument](../instrument.md) · [Saved order](../../RELATION-RETURNS-20261211-001/partners.py).

## What the separate and joint readings allow

For either candidate the two physical writes use `(c,u,d)` and
`(d,a,r)`. Forgetting `d` leaves 14 words on `(a,c,u,r)`. Just when
both inputs equal the opposite of `a`, the output must do the same.
The relation with `d` retained has 18 words. The literal projection of
each actual making knot on its own three names has six words. The
four-name projections and the physical triples pass K1–K3 in knotlab.
Both possible exchanges of the two unordered input pairs preserve the
two groups of physical writes when the outputs and private names also
trade places.

| T | Earlier words | Old joint with isolated makers | Join of the old joint with each maker separately | One joint across both makers |
| ---: | ---: | ---: | ---: | ---: |
| 4 | 104 | 5,096 / 8,424 | 5,096 / 8,424 | 4,856 / 8,024 |
| 8 | 960 | 47,040 / 77,760 | 43,568 / 72,180 | 42,404 / 70,212 |
| 16 | 7,904 | 387,296 / 640,224 | 357,488 / 592,180 | 352,292 / 583,396 |

In each entry the first count hides both private names and the second
retains them. With corresponding names in the same order, the two
starts have identical joint tables on the earlier names and all four
inputs. Combining the two
isolated makers with the old relation admits either candidate exchange
at every tested size. Taking the actual joint with the old names and
one maker at a time changes nothing at `T=4`. The join of those two
projections already distinguishes the candidates at `T=8,16`.

In the full joint at `T=4`, the two exchanges send 160 or 240 allowed
public words to missing words, or 220 and 400 with private names
retained. At `T=8` the counts are 2,236 and 2,540 with private names
hidden, or 3,512 and 4,196 with them retained. The checks enumerate
every literal word with and without the private names at both sizes
and compare the exact swaps. At `T=16` the
checks enumerate the earlier names with all four inputs on the literal
prefix. The four final writes each introduce a private or output name
that is used by neither earlier constraints nor the other maker. Thus
their local completion counts multiply for each admitted input word.
This gives exact word and swap counts without enumerating the two
larger joint tables directly. [Exact counts and swap witnesses](results.json).

## The rule on the joint states

The procedure identifies `a` by the common name of the earlier lists and
both making groups. It fixes all the other earlier names opposite `a`
for the query. For each candidate, it asks whether taking a rival input
opposite `a` forces an input of this candidate opposite `a`. It checks
each rival input separately and requires a nonempty condition. With
either assignment of `a`, exactly the eligible candidate has a forcing
pair in the complete joint. The queries leave the private names free, so
retaining them gives the same decision. Renaming every distinction, reordering
triples and reversing the order of both candidate groups and their
inputs all reproduce the same decisions and forcing pairs after
transport by the renaming.

In each complete joint, giving the initial A input of the rival the
opposite letter of `a` forces the selected product's arriving input
`Y_T` opposite `a`. The earlier observed products can use their arriving
inputs as advance partners. Starting with the initial A, this carries
the required letter through those actual advances to `Y_T`. Giving the
other rival input that letter does not force `Y_T`. The reverse direction
forces neither input of the rival. All four premise tests are nonempty.

At `T=4` the selected product has no forced input without the rival
premise, and one of the two rival inputs is enough to reveal the
implication. At `T=8,16` the selected product's `V_T` input is already
forced without the rival premise. The earlier list includes two
interior R signals from the preceding return and its terminal H. They
supply the terminal R, the V stream and its continuation to the guide.
The rival premise still adds the separate requirement on `Y_T`. These
are comparisons on the saved advance rival, with the earlier lists and
both maker groups supplied.

## Reproduction

The [checker](check.py) uses literal not-all-equal constraints, a separate
count by projection and completion, and the unordered reader for scoring.
The one-start pilot at `T=4` took 0.31 seconds under a 256 MiB virtual
memory cap. The full recorded run took 15.95 seconds and 30,460 KiB
peak resident memory under the same cap. The [retained data](results.json) record the actual chronological
names, every implication matrix, the physical checks and both possible
candidate exchanges.

```bash
(ulimit -v 262144
.venv/bin/python -B research/CANDIDATE-BINDINGS-20261211-001/replay/check.py)
```
