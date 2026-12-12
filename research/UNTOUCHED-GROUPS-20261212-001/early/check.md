# Exact first loss between two untouched sixes

The first qualifying loss is at birth 4. It occurs in 32,400 of 8,680,905 named histories through that birth, with probability **$16/4641$ under either weighting**. Each of those histories has one loss birth affecting one pair of groups. The paired physical starts and the two draw rules are those of the frozen study. [Instrument](../instrument.md)

## Physical census

XY denotes the preparation with two earlier crosses and XX the one with two doubles. The checker keeps the full physical exteriors, draws only from the original six Q and its available descendants in XY, and applies the same actual pair to XX. At each birth it compares every unordered pair of older output sixes that remain entirely available on both sides of the birth. A loss requires `(36,36)` before and `(0,36)` after, in XY and XX order.

| Birth | Representative prefixes | Named prefixes | Candidate older pairs on representatives | Loss births on representatives | Affected pairs on representatives |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 1 | 1 | 0 | 0 | 0 |
| 1 | 1 | 15 | 0 | 0 | 0 |
| 2 | 3 | 675 | 0 | 0 | 0 |
| 3 | 18 | 61,425 | 1 | 0 | 0 |
| 4 | 155 | 8,680,905 | 29 | 3 | 3 |

At birth 4 the other 26 comparisons give 20 unchanged `(36,36)` and six unchanged `(0,36)`. For each of the 30 candidate comparisons in the census, the checker actually adjoins the eight-place knot and forgets the two used names for all 36 possible meetings, in each history before and after the tested birth. Across these 4,320 physical trial relations, K2 and K3 always hold, and K1 agrees with the two-completion offer test. K2 follows because all missing words have the same parity, so at least one of the two completions of any one-name erasure is allowed. K3 uses the all-zero state. On the specified history a second projection starts afresh from the unordered physical knots, including the trial knot. A raw-clause SAT check of the trial on names `(51,57)` confirms that, at the saved fixed exterior in each offering case, `01,10` extend and `00,11` fail. The same exterior and the listed mixed fresh word fail after adjoining the trial knot. The raw trial in XY after the trigger is free. [Exact checker](check.py) · [Saved assignments and verdicts](results.json)

## Both weights

Each representative stands for the product of its numbers of named draws. Permuting still-available names within one supplier preserves every prior physical knot and the identities of the older sixes. The checker covers all named offers at each cut. For any named unordered pair its weights are $(1/d_i+1/d_j)/N$ under uniform first names and $1/M$ under uniform pairs, with eligible-name count $N$, endpoint degrees $d_i,d_j$ and legal-pair count $M$. Both totals across prefixes are exactly one at every depth.

The three positive paths share the initial double on Q. They then use a second double on Q and a double on one of its children, in any order compatible with the child's existence. The last draw chooses one of the two remaining Q names and one of the four remaining names from the child that doubled. The full XY menus on these paths have sizes $6,10,14,18$ before the four draws, so both weights coincide. Each path represents $15\cdot6\cdot15\cdot8=10,800$ named histories and has weight

$$
\frac{15}{15}\frac{6\cdot15\cdot8}{45\cdot91\cdot153}=\frac{16}{13923}.
$$

All three sum to $16/4641$. The additional path beyond the two predicted orders doubles the **second** Q child. It writes `(39,40)`, `(41,42)`, `(51,52)`, `(43,53)`, and affects the sixes from births 1 and 3.

## Matched controls and repetition

The common first three writes are `(39,40)`, `(41,42)`, `(45,46)`. The old whole sixes `51–56` and `57–62` stay available across either fourth write below.

| Tested write | Before (XY, XX) | After (XY, XX) | Losses counted |
| --- | --- | --- | ---: |
| `(43,47)` on the common prefix | 36, 36 | 0, 36 | 1 |
| `(43,44)` on the same prefix | 36, 36 | 36, 36 | 0 |
| `(63,64)` after taking `(43,47)` | 0, 36 | 0, 36 | 0 |

The earlier individual loss also replays. Writing `(47,51)` on the common three-write prefix removes the offer `(43,57)` in XY while preserving it in XX. Its suppliers retain only two and six names, respectively. This birth has zero qualifying pairs of two whole sixes.

Taking `(43,47)` and then using `51–56` as the next source gives a second loss. Append `(51,52)`, `(53,54)`, `(69,70)`, `(55,71)`. Birth 4 changes the meeting of groups 2 and 3. Birth 8 changes the meeting of groups 6 and 7, whose names are `75–80` and `81–86`. The checker follows actual parentage from group 2 to both later groups. The four compared groups are distinct, and the script checks all 36 meetings before and after each loss. The exact chance of the specified eight-pair sequence is the product of the saved named-pair weights. The first four denominators are $15,45,91,153$ for both draws. The last four are $55,117,195,289$ for uniform first names and $135,165,211,273$ for uniform pairs. This establishes a finite two-loss continuation.

## Reproduction

Run from the repository root. The pilot checked the specified case and enumerated through birth 3 in 1.02 s at 65,032 KiB peak RSS. The full run took 12.48 s at 66,240 KiB peak RSS. Both used a 512 MiB address-space cap.

```bash
checker=research/UNTOUCHED-GROUPS-20261212-001/early/check.py
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$checker" --pilot > /dev/null
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$checker" > "${checker%/*}/results.json"
```

The unconditioned census ends at birth 4. The continuation to birth 8 is prescribed. The infinite question under either weighting requires a separate argument.
