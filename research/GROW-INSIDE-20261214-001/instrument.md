# Does a condition grow when births keep landing inside it? Instrument

**Frozen before the evidence-bearing runs.** The coordinator selected this direction from
[the previous study's close](../DEEP-PARTS-20261214-001/decision.md) (the advisor's direction 1). Law and implementation
as there (`code/law3.py`, `code/engine.py`). Disclosed pilot: five runs of 30 births under each rule and 50 plain runs,
seed 1.

## The start and the runs

From the seed pay (1, 2), then (3, 4) inside the six surviving seed names. The part then holds a ten-name joint
condition on five variables (the four remaining seed names and the new six, 30 words: "if the new six is odd, the
four are mixed") beside one mixed six. The **condition** at each step is the widest joint block of the history
(`joint()` in `code/inside.py`; ties broken by word count).

An **inside run** makes 30 births, each paying two names of the current condition, chosen by one of three rules. Each
rule is a scaffold, a choice of which births land inside:

* **uniform**: a uniformly chosen pair of the condition's names (200 runs, seed 11);
* **newest**: two names of the most recently issued six in the condition (50 runs, seed 12);
* **oldest**: the two smallest-numbered names of the condition (deterministic, one run).

A run ends when no joint block remains (**dissolved**) or at the implementation's size limit of 22 variables per
block (**censored**, not a negative). Recorded after each birth: the condition's width in names, its variables, how many
of them are untouched sixes, its words, and a relation signature (variables, words, parities and per-variable counts,
sorted; an invariant under renaming, not a canonical form).

The **plain weighting** runs 30 births from the same start with a uniform name and then a uniform partner over the
whole family (2,000 runs, seed 13), recording whether each birth's two names lay inside the condition.

## Predictions

* *P1: under oldest and newest no run dissolves before 30 births or the size limit; under uniform at least a third of
  runs dissolve within 30 births.*
* *P2: while a condition holds, each inside birth adds exactly four names to it.*
* *P3: under newest the signatures stop changing within ten births (one nested form); under oldest a new signature
  appears at nearly every birth.*
* *P4: under the plain weighting the chance that the first ten births all land inside the condition is below 5%, and
  the widest condition in 30 births stays below 50 names in at least 90% of runs.*

**Stop.** STOP for this question if every rule dissolves its condition or bounds its width. GO if a rule keeps one
condition growing through 30 births with new relations, and name the proof (that the condition never factors) and the
cost under the plain weighting.

**Scaffolds.** The three rules, the start, the 30-birth length, the size limit, and the signature as the reading of
"kind of relation". The plain weighting is the law's own.
