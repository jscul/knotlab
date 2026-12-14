# Design and predictions

Written before each test was run; changes after a run are marked as deviations.

## Test 1: one changed contribution (matched histories)

A sample history of 20 births under uniform name then partner (seeded). The last birth's six *S*₁ is grown in two
ways that differ in one name: A pays (*u*₁, *u*₂) then (*u*₃, *u*₄); B pays (*u*₁, *u*₂) then (*u*₃, *v*₁), where
*v*₁ is the first name of the first inside birth's six. Names are matched by swapping *u*₄ and *v*₁, so both histories
have the same unpaid names under the matching. Both then join *S*₁ to another untouched six *S*₂ of the same part by
the same birth (*u*₅, *s*). Then 40 further births, each drawn uniformly among the pairs legal in A and paid in both
while legal in both (a drawn pair legal in A only is recorded and skipped). Legality is part membership (complete
menus). Recorded at every step: whether the two partitions differ, and whether they still differ after the names
descended from *S*₁ (its own names, and the sixes of every birth with an input descended from it) are removed.

Prediction (from L1 and L3, written before the classification was added; the first pilot only recorded *whether* the
partitions differ): legal births among names with no ancestry in *S*₁ never differ; differences, when they occur,
concern names descended from *S*₁.

## Test 2: two changed contributions (two by two)

The same, except that both sixes are grown before the join: *S*₁ in way A or B as above, *S*₂ in the same two ways
on its own names (*w*₁ the first name of its first inside birth). The join pays the fifth name of each. Four matched
histories AA, AB, BA, BB (first letter *S*₁'s way). Follow births are drawn legal in AA and paid in all four while
legal in all four. For every pair of names at least one of which descends from *S*₁ or *S*₂, its legality in the four
histories is a pattern of four bits, classed as: unchanged; set by *S*₁'s way alone; set by *S*₂'s way alone; legal in
exactly one or exactly three histories ("one-sided gate", the and/or of a property of each side); legal exactly in AA and
BB or exactly in AB and BA ("matching", legal exactly when the two ways agree or exactly when they differ). Names are
classed by ancestry: *S*₁ only, *S*₂ only, both, neither.

The matching pattern is the decisive one. A pair whose legality is set by whether the two contributions *agree*
carries a relation that neither contribution has alone; the one-sided gate is only a property of each side combined.

Predictions:

1. Right after the join, no matching pattern: by L2 the part is a parity-coupled product of the two remainders and the
   rest, so every pair's legality is a property of the first side combined with a property of the second (one-sided gate
   or one side alone).
2. Pairs with no name descended from either six are never changed.
3. After later births: no prediction on matching patterns. They would show that the law lets a joint product decide
   its later uses jointly; their absence over the sample would leave L2's picture standing beyond the join.

**Deviations (added after the first run of Test 2, before its scaffold reruns):** a second variation C, paying
(*v*₁, *v*₂) for the second inside birth; follow births aimed at the closures half the time; prefixes of 10 and 40; the
same test on the referee's independent engine of KEPT-CHANGES; and names classed by closure (born from a contribution's
own names alone) beside descent. The first run's result (no matching pattern) was known when these were added. The
proofs L4 and L5 were written after the runs.

Scaffolds: the matched pairs of histories, the one-name change as the variation, uniform name then partner for the
prefix and follow, prefix length 20, follow length 40, skipping pairs not legal in all histories, the seeds.
