# Exact static degrees through three shared-pair generations

The displayed six-name history has exact degrees **4, 7, 8** at heights one, two and three in both $\mathbb F_2$ and $\mathbb F_3$. The equal-size chains have degree **4** at all three sizes. The tree uses the frozen pins, with the two visible seed names zero and four visible letters of weight two at each last knot. The chain uses mixed pins that enforce transmission of a pair’s parity, with opposite parity requirements at its ends.

| Knots | Hidden names | Displayed tree, $\mathbb F_2$ | Displayed tree, $\mathbb F_3$ | Equal-size chain, both fields | Odd-only tree, $\mathbb F_2$ | Odd-only tree, $\mathbb F_3$ |
| --- | --- | --- | --- | --- | --- | --- |
| 3 | 4 | 4 | 4 | 4 | 4 | 4 |
| 7 | 12 | 7 | 7 | 4 | 6 | 6 |
| 15 | 28 | 8 | 8 | 4 | 6 | 8 |

The exact allowed relation was checked at each physical birth by eliminating its two spent names. Direct SAT checked that the exhibited pin at each final stage was missing and that every single-letter change of it extended. For the three-knot tree, the complete final reading had 760 allowed words and 264 missing words. `knotlab` confirmed K1–K3 on that reading. [Small results](results.json) · [Height-three results](height3.json)

## Static identities and their lower certificates

Calculations use the Boolean quotient $x_i^2=x_i$. For a local forbidden tuple $b$, the generator is $\delta_b=\prod_{b_i=1}x_i\prod_{b_i=0}(1-x_i)$ on the hidden names in that copy. A row is $x^M\delta_b$ with $M$ disjoint from the local names. Its degree is $|M|+|b|$. Overlapping factors may be removed by Boolean reduction because $x_i\delta_b=b_i\delta_b$ on the local names. The highest degree in a nonzero product of $\delta_b$ with a multilinear polynomial on the other names is the sum of their degrees. These facts justify the row list for the stated degree convention. The checker tested the overlapping-factor identity on all six-bit tuples in both fields.

Small instances use direct sparse elimination on expanded coefficient rows. At a positive degree the output gives one identity on the original forbidden-tuple products. Each term records the zero-based physical knot index, local forbidden word, squarefree multiplier and field coefficient. At a negative degree the output gives a functional with value one on the constant monomial and value zero on every allowed product. The checker evaluates the functional on all rows and independently re-expands each positive identity. Searching by elimination does not change the static certificate being measured. [Algebra](algebra.py)

## Exact contraction at height three

For the larger tree, fix each of the eight last shared pairs to one mixed word. The six-name penultimate copy then gives a two-name clause on its incoming pair. Keep its original charge of six for multiplying that clause. Original products below the degree bound restrict to zero or to an available product in this smaller system, so a dual there proves a lower bound for the full tree.

A smaller-system identity also lifts. Replace each contracted forbidden-tuple indicator by the sum of the four original indicators with the same incoming tuple and both outgoing pairs mixed. This sum is the contracted indicator times the product of the two mixed-pair indicators. Write the last two-name equations as $xy$ and $(1-x)(1-y)$. Drop a monomial containing $xy$ by using the first equation. Replace $ym$ by $(1-x)m$ using their difference whenever $\deg m\le D-2$. For the lifted product the terms with either outgoing pair doubled vanish, and all its other terms have degree at most $D-2$. Thus these operations preserve the permitted charge and reduce the lift to the smaller identity. The replay records the correction terms and verifies the resulting identity directly on the full 28-name system. The original degree-eight identities contain 444 products in $\mathbb F_2$ and 1,030 in $\mathbb F_3$.

There is also an integer certificate at degree seven. On four bits $t_1,\ldots,t_4$, use the two incoming pair states $(0,t_1t_2)$ and $(0,t_3t_4)$ at the seed and the four successive states $(0,t_i)$ at their children. Fix the physical last pairs mixed. All original knots above the four penultimate copies hold except at $t=1111$, which is omitted. A surviving degree-seven penultimate product pulls back to a polynomial of degree at most three in the $t_i$, and vanishes at $1111$. Its alternating sum on the four-bit assignments is zero. Give the other 15 assignments the negative of those alternating signs. Their total weight is one, giving a dual over every field. The replay checks its integer values on all 1,159 degree-seven contracted products. The degree-eight upper certificates were checked in the two specified fields.

## Replay

From the repository root with the existing `.venv` containing PySAT, run these commands under a 512 MiB memory cap.

```sh
prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B research/GROWN-DEGREE-20261211-001/controls/check.py --pilot
prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B research/GROWN-DEGREE-20261211-001/controls/check.py
prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B research/GROWN-DEGREE-20261211-001/controls/check.py --larger --degrees 6 7
prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B research/GROWN-DEGREE-20261211-001/controls/check.py --larger
```

The first pilot took 0.006 s. The height-three pilot took 0.15 s. The main run took 6.38 s and 25,452 KiB peak RSS. The separate height-three run took 0.35 s and 40,564 KiB. These static certificate checks use the chosen six-name histories and pins. They leave the general upper bound, proof reuse, and eight-name comparison to the separate arguments.
