# Checking the old measured patterns against the new descriptions

All 251,698 earlier descriptions match a normalized description through 18 available names. Every one of the 34,930 normalized patterns is reached. At each size there is one normalized description per measured pattern, and the counts agree with the earlier census. [Earlier counts](../../TWO-COUNTS-20261212-001/reduced/through-eighteen.jsonl)

| Available names | Earlier descriptions checked | Exactly matched patterns |
| ---: | ---: | ---: |
| 2 | 1 | 1 |
| 4 | 2 | 2 |
| 6 | 7 | 6 |
| 8 | 29 | 21 |
| 10 | 129 | 69 |
| 12 | 730 | 283 |
| 14 | 4,501 | 1,208 |
| 16 | 30,360 | 5,657 |
| 18 | 215,939 | 27,683 |

The check enumerates the original reduced descriptions in their original order. It separately enumerates the normalized descriptions and keeps one representative per exact measured pattern. For each original description, the hash of the sorted row data selects candidates. The full measured isomorphism, including every weighted pair of classes and their internal entries, decides the match. The first hit on each normalized representative is the corresponding earlier representative. The receipt records which complete candidate keys were covered and a digest of the exactly matched representatives. [Frozen comparison](question.md) · [Executable checker](cross.py) · [Receipt](cross.json)

## Independent literal check

On the smaller sizes the checker evaluates the local parity and exclusions directly on exterior words. It gives the two ends of a link between restrictive sites opposite values. At a one-zero site it requires exactly one zero. At an invariant four-place site it requires even parity with the all-zero row removed. These tests use no expansion to calculate the literal word set.

The checker compares the number of missing words and all pair counts with those from the expanded tree. It also intersects the missing list with each of its three two-letter flips on every named triple. The result agrees with the refusal from the normalized arm partitions. For the first exact match of each earlier representative on these sizes, the lifted name correspondence gives equality of the two complete literal lists. Permutations inside a zero-loss class preserve the list because its defining transpositions do.

Through 14 names this checks all 1,590 normalized descriptions, 132,402 pair readings, 511,556 triples and 1,590 complete word-list lifts. Of those triples, 146,894 are refused. At sizes 16 and 18 the check uses the exact pair matrices and their named isomorphisms.

## Sign and expansion controls

The one-zero site joined to an invariant four-place site has five free two-name arms. With opposite values at the join it has 320 missing words and 24 refused triples. There are $1\cdot4+2\cdot3$ permitted choices for the five attachment bits, each with $2^5$ exterior fillings. If the join is changed to equality there are $1\cdot3+2\cdot4$ choices and 352 words. The equality control still has 24 refused triples, so the word count distinguishes the sign choices.

For the six-port one-zero site, the trivalent chain and the branched expansion give identical literal lists. There are six placements of the zero, each with $2^6$ fillings of the free pairs, giving 384 words. Choosing names in three distinct arms gives all 160 refusals. Exchanging the named pairs `(0,1)` and `(4,5)` preserves the full word list in both expansions. The literal checker also compares all 66 pair readings and 220 triples with the contracted description.

## Reproduction

The pilot through ten names, including the sign and expansion controls, took 0.07 s at 20,072 KiB peak RSS. The full run took 104.07 s at 340,320 KiB peak RSS. Both used a 512 MiB address-space cap.

```bash
checker=research/OLD-MEETS-NEW-20261212-001/bound/cross.py
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=536870912 -- \
  python3 -B "$checker" --last 10 --literal-through 10 > /dev/null
/usr/bin/time -f '%e s %M KiB' timeout 400s prlimit --as=536870912 -- \
  python3 -B "$checker" --last 18 --literal-through 14 > "${checker%/*}/cross.json"
```

The measured comparison covers the two enumerated classes through 18 available names. It concerns alternative descriptions of finite components.
