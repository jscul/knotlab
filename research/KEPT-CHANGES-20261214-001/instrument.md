# Is a change kept or healed? Instrument

**Frozen before the evidence-bearing runs.** Owner's request (14 December 2026): continue in the direction the
independent review of the causal-survival line (14 December 2026, delivered to the owner) recommended, withholding a birth
together with everything built from its six and asking whether what it separated stays separated. The law, weighting
and literal test are those of [the previous study](../PAYING-TWENTY-TWO-20261214-001/context.md). Disclosed prior runs:
the review's pilot on four histories of 800 births (seeds 41 to 44) and its literal and switched-pair counts on six
histories of 3,000 births (seeds 21 to 26). The runs below use fresh seeds.

## Definitions

* **Withheld set.** For a birth *h*, *W_h* is the smallest set of births containing *h* such that every later birth
  using a name issued by a birth of *W_h* is in *W_h*. The **replay** keeps every other birth on its own input and
  output names, in its order. It is always defined, since a kept birth never uses a name the replay lacks.
* **Common names.** Names alive both in fact and on the replay at the cut: alive in fact and not issued by a birth of
  *W_h*.
* **Labels.** *h* divides its acting part into resulting parts *A₁, …, A_m*. Every later name of the family, other than
  those issued by *W_h*, lies in a part descended from exactly one *A_i*; that index is its label. Two common names with
  different labels are apart in fact for ever, and the birth that first put their parts apart is *h* itself.
* **Direct kept set.** *K_h^dir*(*t*): pairs of common names with different labels that lie in one part on the replay
  at cut *t*. *h* is **directly kept** at *t* if it is nonempty. Once empty it stays empty, since a replay part never
  gains a name of another label. Record which way it empties: **healed** (the replay itself divides the labels) or
  **used up** (no common name of some label remains in a replay part with another label because the withheld births
  consumed them).
* **Whole kept set.** *K_h*(*t*): all pairs of common names apart in fact and together on the replay. It contains
  *K_h^dir*. The rest comes from later divisions: by withheld births (material) or by kept births (inherited).
* **Transfer.** A later loss *g* not in *W_h* is a **transfer** from *h* when some pair that *g* separates in fact lies in
  one part on the replay just after *g*. Its size is the number of such pairs.
* **Kept chain.** A sequence of losses each a transfer from the one before. Its depth counts losses.

Every replay checks at each step that each kept birth is legal and that the replay's division of the common names is
no finer than the actual one.

## Tasks and predictions

1. **Recorded history.** On the [83-birth tape](../CARRY-CAUSES-20261213-001/replay/check.md) take every loss from
   birth 16 on and follow *K^dir*, *K* and the transfers at every later birth.
   *P3b: the loss at birth 35 is directly kept through birth 83.*
2. **Proof.** An ordinary cross that shortens a mixed triple to an opposite pair: its direct kept set empties when the
   pair is redeemed, if not before.
   *P3a: true for every such release, by proof.*
3. **Random histories.** Ten fresh histories of 1,500 births from the seed under uniform name then uniform partner (seeds
   101 to 110), and two under uniform legal pairs (seeds 201, 202). For every loss with at least 240 later family births
   in the run, record *K^dir* and *K* at 60, 120 and 240 family births, how *K^dir* empties, the transfers within 240,
   and chain depths.
   *P2: at 60 family births K is nonempty for more than 80% of these losses, and K^dir for fewer than half.*
   *P5: the directly kept fraction is lower at 240 than at 60.*
   *P4: the deepest kept chain is deeper than the deepest literal chain on the same histories.*
4. **Scaffold comparison.** On the same histories, the literal test (single withholding, missing input ends it) and the
   switched-pair test (a uniformly chosen rival pair of the same part, same six; ends when a rival name is used or a
   kept birth becomes illegal).
   *P1: literal mean direct successors 0.08 to 0.13, switched 0.13 to 0.22.*

## Stop

STOP if every change empties *K^dir* within a bounded number of family births on all histories, or if what stays kept is
used up rather than kept by the replay's own permission. GO if a kind stays directly kept through 240 family births
with nonempty transfers, naming the proof needed next.

## Scaffolds and choices

The weighting and the seed start are those of the law under study. Chosen here: withholding with users as the test,
the labels as the reading of "what it separated", the horizons 60, 120 and 240, the run length 1,500, the uniformly
chosen rival pair, and the hand-built 83-birth tape for task 1. Each is recorded in the register. The instrument is
the review's independent implementation (`code/law3.py`, `code/engine.py`), which reproduces the recorded losses and
the whole single-omission table on the 35-birth tape. Runs are memory-capped and short.
