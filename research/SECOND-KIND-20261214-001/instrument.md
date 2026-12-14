# Does the law ever make a second kind of relation? Instrument

**Frozen before the evidence-bearing runs.** The coordinator selected the advisor's direction 2 from
[the previous study's close](../GROW-INSIDE-20261214-001/decision.md), with direction 1 (the law's form) only as far as it
bounds the answer. Disclosed pilots: 300 births under each weighting below and 20 targeted samples, seed 999; all gave
two classes, and the 69 brute-force checks agreed.

## What a second kind would be

A **closed set** is the closure of a six (its names and every name issued by a birth paying two of its names), while no
birth has paid one of its names with a name outside it. By [the interface lemmas](proof/interface.md) a part reads a
closed set only through which pairs of its root's two paid names it allows, and so through at most four classes: its
parity (two classes) or, in addition, "its root can be made constant". **Rank one** means at most two classes. A
**second kind** is a closed set read through three or more. The theorem there proves rank one whenever the root paid
two names of one six; the open case is a root that crosses two sixes.

## The checker

`code/second.py` follows every closure, records crossings, and at each survey counts, for every closed set that has
had at least one birth inside it and shares a part with outside names, the distinct nonempty fibers of the part's missing
words over the set's words, from the implementation's blocks (`classes`). Wherever the part has at most 16 compressed
variables it also counts them by full expansion (`classes_brute`); the two must agree.

## Runs and predictions

* **Plain**: uniform name then uniform partner, seeds 501 to 505, 2,000 births, survey every 50.
* **Same-six**: each birth, with chance one half, a uniformly chosen pair of names of one six of issue in one part,
  otherwise as plain; seeds 511 to 515, 2,000 births, survey every 50.
* **Cross root** (targeted at the open case): from the seed pay (1, 2), then cross 3 with 9, and follow the closure of
  that six; each later birth pays a uniform pair of its names with chance *q*, otherwise a uniform pair of names outside
  it, in one part. *q* = 0.5 and 0.8, 300 samples of 40 births each, seeds 531 and 532.

*P1: every surveyed closed set is read through exactly two classes, in all runs (the advisor's "rank one everywhere").*
*P2: every brute-force count agrees with the block count.*

**Stop.** A closed set with three or more classes, confirmed by expansion, is a second kind: STOP the search and
characterize it. Otherwise report rank one on these samples, with the cross-root case still unproved and the
conclusion unverified until refereed.

**Scaffolds.** The weightings beyond the plain one, the cross-root start and its inside chance, the survey times, and the
closure as the reading of "a relation the law made".
