# Literal correlations with almost hidden and fully hidden makers

The exact counts cover 4,368 visible pairs across the 16 prefixes of two legal eight-place histories. In one order the maker `X` has one visible name at seven knots and zero at eight knots. Under uniform complete physical assignments, the smallest same-maker correlation in the census is about 0.0153846 and the largest different-maker magnitude is about 0.000481572. These meet the proposed 0.006 and 0.0016 bounds throughout the controls.

The histories use a seed, one doubled child, and a crossing `X`. Four later knots take a single name apiece from `X`. The last two names of `X` are spent together, either before the four single uses or after them. The final physical roster is the same. Every prefix passes exact K1–K3 on the available names. Both weightings give the same final pair correlations across these two orders. For successive weighting the input pairs stayed fixed, so moving independent writes also preserves the product of conditional probabilities for any complete assignment of this roster.

## Exact physical counts

For every assignment to the hidden shared names, count the allowed visible completions separately at each knot. The local calculation retains the count and the sums of a single visible spin and of the product of two visible spins wherever those are defined. Multiplying the counts gives the weight of the hidden assignment. Replacing one count by a two-spin sum gives the same-maker numerator. For different makers replace both counts by the respective one-spin sums. The code uses integers before dividing by the total. It includes the actual pinned local rows when no name is visible, and includes both completions when both extend at a one-name holder.

| Knots in early order | Visible names at `X` | Complete assignments | Minimum same-maker correlation | Maximum different-maker correlation |
| ---: | ---: | ---: | ---: | ---: |
| 7 | 1 | 153,270,069,022 | 0.01538843 | 0.00048134 |
| 8 | 0 | 4,981,296,833,234 | 0.01538849 | 0.00048157 |

The two-knot comparison independently iterates all 4,226 physical assignments. It verifies the count method and the successive moments on every visible pair. Uniform weight over the 2,176 **distinct visible words** gives same-maker correlation $1/34$ and zero correlation between the two makers, even though they share two names.

## Successive completion

Encode a bit by the spin $1-2b$. Its pair correlation is twice the chance of agreement minus one. Literal enumeration over the four input words checks the conditional expectation of a new spin, $(s_i+s_j)/66$, and of a product of two distinct new spins, $(1+s_is_j)/66$. This gives the recurrences $(\rho_{iy}+\rho_{jy})/66$ for an old name $y$ and $(1+\rho_{ij})/66$ within the six fresh names. In the eight-knot control the largest correlation with zero shared names is approximately 0.000010703. With one shared name it is 0.000236739, and with two it is 0.000466200.

The recurrence bounds all distinct pairs of physical names between zero and $1/65$, starting with the seed. For different makers whose names are currently visible, the earlier visible name differs from both inputs of the later maker. Their correlation is therefore at most $1/2145$. If an input belongs to the earlier maker it contributes at least $1/66$ before the factor $1/66$. Every other input contributes at most $1/2145$, since that input and the earlier visible name were both available at the earlier prefix. For zero shared names this gives an upper bound $2/(66\cdot2145)$. For one it gives the interval $[1/66^2,(1/65+1/2145)/66]$, and for two the interval $[2/66^2,2/(66\cdot65)]$. These comparisons use visible names on both sides. The finite complete-assignment comparisons above use the same physical tapes.

## Reproduction

The small three-knot pilot took 0.36 seconds and 15,456 KiB peak RSS. The full run took 0.50 seconds and 18,920 KiB with a 512 MiB address-space cap. Run from the repository root and add `--pilot` for the small case.

```bash
/usr/bin/time -f '%e s %M KiB' timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools python3 -B research/VISIBLE-MAKERS-20261211-001/controls/check.py
```

[Exact counts and rational correlations](results.json)
