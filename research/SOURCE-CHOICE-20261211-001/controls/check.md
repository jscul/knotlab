# Finite changes on three six-name histories

The same physical history can keep an earlier binding in its unrestricted projection and lose K2 when changes are measured from a particular solution. Individual physical distinctions can still change. The [checker](check.py) tested three histories using the same six-name rule. An exact Boolean decision diagram checked all 47 prefixes for K1–K3 as the births were made. A separate SAT encoding of the physical knots, with clauses excluding weights two and four, then read every word on selected earlier lists. Each history was held fixed while the unobserved continuation was free, fixed to zero, or fixed to one common assignment with opposite letters in the specified pairs.

| History | Knots and physical distinctions checked | Earlier list | Allowed with free or zero continuation | Allowed with opposite continuation |
| --- | --- | --- | --- | --- |
| Use all three seed pairs and both pairs of every new copy | 22 and 90 | Seed’s six names | 34 | 8 |
| Use `(1,2)`, then use seed name `3` with name `7` from the first birth, and continue with both pairs from each descendant | 17 and 70 | First birth’s eight available names | 160 | 80 |
| Use just the first new pair at each birth, leaving two names permanently unspent | 8 and 34 | First birth’s eight available names | 160 | 160 |

In the first two rows, `knotlab` returned `(true,true,true)` on the unrestricted relation and `(true,false,true)` with the opposite continuation. The third row returned `(true,true,true)` in both readings. The opposite-continuation computation also allowed either orientation of every terminal opposite pair. This gave exactly the same words on the measured early lists as fixing those pairs to their reference orientations.

In the history using two different makers, the seed still admitted its original 34 words. Its list contains `3` while `7` is created by the first birth. The first list containing both, just before they are used, is the first one with a proper tied pair. Every later list through 16 knots had an exhibited proper pair with unrestricted words `00,01,10,11` and words `01,10` with the opposite continuation. In the entirely paired history the corresponding test passed on every list through 21 knots. Exact whole-list tables through the fourth knot, with two complete further generations available, are in the [results](results.json). Very short zero cutoffs can remove `11` from a last-generation pair. The full-word comparisons use a cutoff with enough generations for the zero repair.

## Finite changes on the physical names

The all-zero assignment admitted a one-name change on all 194 physical distinctions in the three histories. In the opposite assignments, every physical distinction had an exact least change of size two except for the two shared names `3,7` of the attachment using different makers. Each of those had minimum size three, attained by changing `{1,3,7}` while holding the terminal letters fixed. The physical knot using `3,7` retains their opposite letters under this change, and the two earlier knots accept their changed weights. With the terminal pairs required to remain opposite, all 194 names could still change, including terminal names by swapping their own pair. Fixing the actual terminal letters gave the same minimum costs for all 112 remaining names. Every witness and every named distinction is recorded in the JSON.

Changing the *relation* of the attachment pair has a different cost. With the terminal pairs free, making the seed attachment match took 6 and 8 changes at two and three completed generations. The attachment using different makers took 5 and 6 changes. With all terminal pairs required to be opposite, both equal words were impossible in both histories. Releasing the parity condition on a single designated terminal pair restored both equal words for the attachment using different makers. In the permanently free control either equal word took three changes even with the terminal pair fixed opposite.

The zero repair was additionally replayed on each admissible full physical assignment of the tested two- and three-knot prefixes, including their spent names. For incoming weight two, it writes one new `1`. For incoming weight zero or one, it writes all new `0`s. The test preserved the entire old assignment and reached the specified zero continuation. In the permanently free control, all four settings of the terminal pair preserved each earlier full projection. A one-name repair also passed all 224 tests specifying the other five letters at a knot with a permanently unspent name.

## What the continuation contributes

The calculations themselves use finite knots and finite pins. In the stated paired continuation, an equal incoming pair and two opposite outgoing pairs give a forbidden weight of two or four. An equal pair therefore requires a later equal pair. A finite alteration changes only finitely many pairs, so each pair retains opposite letters if both outgoing pairs are eventually used at every descendant. A swap of the two members of a matched pair changes its letters while preserving their contribution at both incident knots. In the test using different makers, the extra change on name `1` is wholly in its two earlier knots. This explains why an individual change can persist when independent variation of a pair fails. The checked schedules are chosen examples. The general classification of orders and any assertion under a weighting on orders require separate arguments.

## Replay

Run from the repository root with the existing `.venv` containing PySAT. The pilot reduces the paired continuations to two generations and checks shorter prefixes. The cap is 512 MiB of virtual memory.

```sh
prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B research/SOURCE-CHOICE-20261211-001/controls/check.py --pilot
prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B research/SOURCE-CHOICE-20261211-001/controls/check.py
```

The [pilot](pilot.json) took 1.06 s and peaked at 33,324 KiB. The full replay took 1.84 s and peaked at 69,540 KiB.
