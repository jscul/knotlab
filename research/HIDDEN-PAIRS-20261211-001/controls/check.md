# Exact physical checks on hidden branching and named recovery

The checker enumerates all allowed six-letter words at each physical knot and sums over the four assignments of every shared pair, preserving the identity of its two names. Pinning visible letters gives integer completion counts. This weights a visible word by how many complete assignments realize it. For the two-knot control, an independent enumeration of all hidden letters gave the same count for each of the 256 visible words, and `knotlab` confirmed K1–K3 on the projected relation. Selected words on the six-knot switch also passed complete hidden-letter enumeration. [Checker](check.py) · [Physical count](physical.py)

Every prefix of the listed histories had an explicit missing word and an allowed all-zero word. At each prefix the physical roster check confirmed that a birth used two names occurring once at the same maker. For K2, fix one member of each shared pair and take the holder of the forgotten visible name as the root. Working towards the root, fill the other member of each pair towards its parent to make an odd total, then use the forgotten letter to make the root’s total odd.

## Agreement formulas and relabelling

The replay checked 1,020 exact individual-pair correlations on both six-knot arrangements and one 18-knot padded arrangement. The path and same-holder formulas agreed with the physical pin counts under two different choices of local pairing. In all three rosters, the decoder started with the labelled correlation matrix alone and recovered the full incidence, including both completely hidden holders in each six-knot arrangement and all six in the padded one. Applying a permutation to the names and shuffling the physical roster gave the same recovery on the renamed inputs. The replay separately recomputed 16 physical correlations per renamed roster. The input and recovery treat the physical seed and birth order as unobserved. [Named recovery](recover.py)

Direct sums verified 729 associativity trials on symmetric messages, the sign transmission test, and 3,973 combinations of conditioned count vectors. The conditioned identities were tested with integer counts. Their normalized forms were compared numerically. An exact expansion checked the coefficients $17,4,16,0,16$ when the $d$ terms are absent and confirmed that every monomial that changes under the switch uses $d$ from at least two parts.

## Two whole visible laws

To compare the switch $1,2\mid3,4$ with $1,3\mid2,4$, the replay grouped each part’s visible words by their exact four-entry completion vector. It paired the vectors under each arrangement and summed over the same middle pair. Group multiplicities account for every word, including words with zero completions. At depth three the four sets of 40 message types account for all $2^{64}$ visible words. A named word witnessing different counts was also tested directly against each full physical roster. The asymmetric padding adds one, two, zero and one knots to the four depth-two parts.

| Switch | Physical knots per history | Completely hidden knots | Visible words allowed in just one history, in each direction | Example completion counts | Squared Hellinger, approximate |
| --- | --- | --- | --- | --- | --- |
| Four bare pairs | 2 | 0 | 16 | 1 / 0 | $5.51724\cdot10^{-2}$ |
| Four single-knot parts | 6 | 2 | 0 | 36 / 34 | $1.83857\cdot10^{-5}$ |
| Four padded depth-two parts | 18 | 6 | 0 | 3,323,763 / 3,323,955 | $1.81533\cdot10^{-8}$ |
| Four complete depth-three parts | 30 | 14 | 0 | 192,249,380,147 / 192,248,330,387 | $4.99266\cdot10^{-11}$ |

The bare switch has 80 words absent from both supports and 290 complete assignments in each history. Its affinity is exactly $274/290$. The deeper cases have equal support and equal total counts, with different counts on specific words. The JSON retains integer totals, exact total variation and the named pins used for the examples. [Results](results.json)

## What the menu forgets

The two six-knot switches have the same 6,912 missing words and all 120 offered pairs. Their labelled incidences differ. Two further writes using the same named inputs retained equality of the projected relations and menus. Swapping two visible labels from different holders changed the missing list without changing the original 120 offers. A next write on `(11,12)` gave 153 offers on either switched arrangement and 57 on the changed partition. An equal-size chain with a visible name at every holder also gave the original complete menu on the same label set. The single present menu loses both the partition and the number of completely hidden holders on these examples.

## Commands

```sh
prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B research/HIDDEN-PAIRS-20261211-001/controls/check.py --pilot
prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B research/HIDDEN-PAIRS-20261211-001/controls/check.py
```

The pilot took 0.31 seconds and 37,044 KiB peak RSS. The full replay took 2.48 seconds and 37,164 KiB under the 512 MiB cap. The checked incidences, word counts and menus are finite. The uniform recovery and sample bounds are established in the separate proofs. [Pilot](pilot.json)
