# Expanding the construction into individual histories

[Construction and counts](../balance/proof.md) · [Independent projection of every short step](parts.md)

## Two tapes from the same beginning

The [generator](assemble.py) uses the [two seven-meeting histories](parts.json) already verified by separate projection. Names start at one and are never issued again. The last two issues of either preparation are the released sixes. Apply the second preparation to a waiting six, 137 times. Retain all other survivors of every application. This gives 139 sixes waiting at step 966. Each pays a first pair. In its new four and six, the second payment is either two from the four (middle), one from each (low), or two from the six (high). These are relabelings of the [literal local checks](../balance/replay.md).

Run from the repository root. Either command emits the complete list of actual unordered payments. Position is growth order. No names appear in the observer's data.

~~~sh
r=research/COUNT-DEPENDENCE-20261215-001
python3 -B "$r/review/assemble.py" --print-payments middle
python3 -B "$r/review/assemble.py" --print-payments mixture
~~~

The script checks availability, the common prefix, the unchanged groups on exactly the same names, final population, disjointness, and the number and sizes of all factors. It does not infer the rule from availability. Legality uses the [short projection check](parts.py) and the product proof. Retaining a queue and taking the earliest waiting six for the next split is just one way of constructing the example. Taking the most recently released one instead gives the same parts and a different list of payments. Both schedules use 1,244 payments on each side and leave the same 3,038 names in the unchanged factors within each comparison. [Compact receipts](assembled.json) store the SHA-256 of each compact JSON list without a trailing newline. The two tapes need not have the same probability.

## Independent check on the unchanged factors

The [exterior calculation](remainders.py) holds the unmarked letters fixed, using every feasible weight independently inside each group. It tests all values of the distinct marked letters. Every tuple of unmarked weights has a common named realization, and the mixed condition is checked on each trial. All reversals have even size, so the odd total parity need only be tested at the base word. For each actual pair, triple and quartet the calculation records one single answer or three two-move answers, caching only repeated membership tests on identical classes of positions. In particular, it makes no assumption that a group of four behaves like a group of six when all four letters are marked.

The resulting counts for a 24-name common factor and a 22-name common factor agree with the two separate combinatorial checks. Substituting the three local counts verifies the two full totals and the unequal contributions. [Results](remainders.json)

## Check costs

A three-copy assembly pilot took 0.021 seconds. Scaling linearly by 1,244/20 payments gave two seconds with margin. The full check took 0.029 seconds. The remainder pilot with four groups of four took 0.069 seconds. Allowing two cases, up to (7/5)⁴ as many weight tuples and six times the number of named quartets gave a four-second allowance. It took 0.50 seconds. Both ran under address-space caps of at most 1 GiB.

~~~sh
prlimit --as=536870912 -- python3 -B "$r/review/assemble.py" | cmp - "$r/review/assembled.json"
prlimit --as=1073741824 -- python3 -B "$r/review/remainders.py" | cmp - "$r/review/remainders.json"
~~~
