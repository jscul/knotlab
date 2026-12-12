# Two fresh releases on the ordinary 21-knot source

The first joint birth has size **179** for all three size pairs `(96,96)`, `(48,144)` and `(144,48)`. The release ages are respectively `(95,95)`, `(47,143)` and `(143,47)`. The number of straight attaining births changes from 32 to 22 or 18. Each is checked using its two actual deletion parents.

## Physical source and phase replay

The replay builds the 21 original knots with 60 distinctions. Each of the 12 spent knots meets one original once and another twice, with the directions and loose supplies of the original design. It verifies the local projections and runs the complete first three ordinary cuts under parity and not-all-equal. In both laws, sizes 2, 3 and 4 have 12, 24 and 56 births. The 12, 24 and 44 straight words at those sizes each match a distinct birth by the two true parents. The later replay uses the established identification by connected subsets of the unrolled tree. [Physical source and identification](../../GENERATORS-20261120-001/meeting.md)

For a size $m=2Sj$, the period consists of $j-1$ ordinary returns followed by one exceptional return, all spaced by $S$. The checker enumerates all $m/2$ phases at sizes $m-1,m,m+1$, identifying reversal. It searches directly for identical consecutive blocks containing the exceptional mark. At $m-1$ all phases remain in the emitting product. At $m$ each begins the fresh packet and both deletion parents are in the product. At $m+1$ both parents of every continuing phase are in the fresh packet. These checks use the first release of each periodic word at its given size.

## Longest overlap and attaining births

The overlap test intersects exact sets of contiguous words at all phases and permits reversal. No two-name forward word can match a reversed one. For spacings 8 and 12 the longest common word has 13 original names. The spacing 12 and 16 control gives 21. Increasing the length by one yields an empty intersection in every tested case.

In the identified tree, a descendant contains a lifted copy of its ancestor. Conversely, a connected subset can be reached by deleting leaves outside it one at a time. Two embedded packet paths in a joint descendant have connected intersection, so its size is at least $m+n-L$ for the measured maximum overlap $L$. Joining a suffix to a prefix along that overlap attains the bound. For every straight join, deleting one endpoint leaves a parent with the first packet only and deleting the other leaves a parent with the second only. The exact output gives a word of each orientation along with its two deletion checks.

| Spacings | Release sizes | Longest overlap | First joint size | Straight births | All attaining forms enumerated |
| --- | --- | ---: | ---: | ---: | ---: |
| 8 and 12 | 32 and 48 | 13 | 67 | 4 | 1,440 |
| 8 and 12 | 96 and 96 | 13 | 179 | 32 | |
| 8 and 12 | 48 and 144 | 13 | 179 | 22 | |
| 8 and 12 | 144 and 48 | 13 | 179 | 18 | |
| 8 and 12 | 48 and 48 | 13 | 83 | 6 | 3,888 |
| 12 and 16 | 48 and 64 | 21 | 91 | 4 | 2,464 |
| 12 and 16 | 96 and 96 | 21 | 171 | 14 | |

Size $q$ corresponds to age $q-1$. At fixed sum 192 the staggered releases give the same joint age 178 as the simultaneous pair.

## Uniqueness of the attaining unions

At size $m+n-L$ the descendant is the union of two lifted paths sharing a longest word. The common word is centered on one common marked original. Its immediate possible extensions differ at each end. At the left end the shorter-spacing continuation has type `t` and the longer one has type `r3`. At the right end the respective types are `s` and `r1`. Every maximum overlap starts and ends at `v`, with the neutral direction through its interior.

Let $C=(j-1)(k-1)+1$ for the registered clocks. There are $C$ pairs of periodic mark positions with the same mark, counting the ordinary pairs and the one common exceptional pair. For each such pair the overlap can start in any of $m-L+1$ positions in the first packet and $n-L+1$ in the second. These choices determine both phases. The two opposite-end placements give straight births, for $2C$ in total.

For a branched union, every knot of degree three is an endpoint of the overlap. A left one has neighbors of types `t,r3,r1`, and the continuation inside the overlap is `r1`. A right one has `r3,s,r1`, and its inside continuation is `r3`. Either branch recovers the entire fixed-length common word and distinguishes the continuation of each packet. On a straight union, assigning the packet identities to the opposite endpoints would give a common word of length $\min(m,n)>L$. Thus each union determines its placement up to the admitted reversal and has just one occurrence of each packet. The total at spacings 8 and 12 is $C(m-12)(n-12)$.

The exhaustive small checks use names lifted along nonretracing paths from the common starting knot and identify unions by their labeled tree codes. They also enumerate every packet-sized subpath in each union and test every leaf deletion. At `(32,48)` the 1,440 unions have respectively 4, 212 and 1,224 classes with two, three and four parents. Every class has a parent for each packet separately. Four individual deletions at shared endpoints give a parent carrying neither packet. The other exhaustive rows use the same checks.

In the separate third-mark variant at `(32,48)`, replace `b1` by `b2` in the spacing-12 return and use that mark in its release test. Only the ordinary marks can align. The longest overlap remains 13, and the first joint size remains 67. The counts fall from four to two straight births and from 1,440 to 720 attaining unions. Both clocks still pass the first-release phase checks for their respective return words.

## Reproduction

Run from the repository root using the project's Python environment. Under a 512 MiB address-space limit the small pilot took 0.12 seconds and 41,492 KiB peak RSS. The full replay took 2.67 seconds and 90,128 KiB peak RSS.

```bash
/usr/bin/time -f '%e s %M KiB' timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools OPENBLAS_NUM_THREADS=1 .venv/bin/python -B research/RETURN-AND-REVISION-20261212-001/clocks/check.py --pilot
/usr/bin/time -f '%e s %M KiB' timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools OPENBLAS_NUM_THREADS=1 .venv/bin/python -B research/RETURN-AND-REVISION-20261212-001/clocks/check.py
```

[Exact results and straight witnesses](results.json)
