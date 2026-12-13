# Reading an independent mixed-even six

The reader finds the intended six after either first decision and after either second decision in the earlier-cross preparation. It is unique at each of those cuts. A separate legal continuation gives two equally usable sixes. In that control, even the unordered physical knots admit an exchange of the intended six and its rival. [Frozen instrument](../instrument.md)

## Reading from the whole relation

The reader receives only the projected relation and its available names. It obtains the missing list and tests all named pairs. For a pair of missing words with two changed letters, the two diagram paths have a common beginning, differ at the first changed letter, then differ exactly once in the remainder. Recording all the possible second changes yields all offered pairs in one pass. Single transpositions are a separate test. Swapping two letters preserves the missing list precisely when their `01` and `10` restrictions agree on all other letters. Transpositions with a common representative generate the transpositions within that class.

For each six-name component $G$, the checker compares the whole missing list with the product of its projection off $G$ and the 30 words of weights two and four on $G$. A genuine factor of this type is a complete component of possible meetings. With any supported outside word fixed, every pair in $G$ can change two letters of a word of weight two. A change on just one letter of $G$ would make its parity odd, so a meeting cannot cross to the other names. The component test therefore presents every candidate of the required type to the exact product check.

The controls separate the three readings. After the first choice in the earlier-cross preparation, `57–62` and `69–74` are each a class under letter transpositions within one larger component of 14 names. In a synthetic check, adding the two constant words to a recognized six's missing factor preserves all offers, components and transpositions. The product test rejects that factor. The six-name projection of the actual allowed list has all 64 words, and applying the specified product check to the allowed list fails. The two earlier preparations also passed a renaming check that changes the diagram's variable order at a second-decision cut. [Checker](check.py) · [Exact receipts](results.json)

## Saved first and second decisions

Each row applies to both choices of X and both choices of Y or Z where relevant. The two sequences with X moved past the thirteen preparations have equal full projected relations and give the same reading, with names fixed by birth roles.

| Cut | Earlier-cross component sizes | Earlier-double component sizes | Usable six after earlier crosses |
| --- | --- | --- | --- |
| Seven-knot beginning | 6, 26 | 32 | Original Q, `39–44` |
| First thirteen preparations finished | 26, 58 | 84 | None |
| After X | 6, 14, 16, 26, 26 | 26, 62 | Opposite S |
| After X and the next thirteen preparations | 14, 16, 26, 26, 58 | 26, 114 | None |
| After X and either Y or Z | 6, 14, 14, 16, 16, 26, 26, 26 | 26, 26, 92 | Unchosen later S |
| Next preparations with X held aside | 26, 110 | 136 | None |
| Y or Z alone with X held aside | 26, 26, 88 | 26, 114 | None |
| Y and Z with X held aside, either order | 6, 14, 14, 16, 16, 26, 26, 26 | 14, 16, 26, 26, 62 | S on X's own side |

The earlier-double preparation has no mixed-even six at these cuts. In the earlier-cross preparation, after choosing X on B the opposite S is `105–110`, and after choosing X on D it is `81–86`. Later, choosing Y leaves `189–194` and choosing Z leaves `165–170`. The delayed control takes both later writes and then refuses X with both of its input names still available. Its one usable six is on X's own side, whose proposed trial uses an external partner. In the earlier-double control the same three writes succeed. [Previous physical replay](../../CHOICE-FROM-CHOICE-20261212-001/replay/check.md)

## Rival sixes on both first decisions

The 14-name component after X is `49,50`, `57–62` and `69–74`. Taking `(49,57)` changes the component sizes to 6, 6, 12, 16, 26, 26 and releases `69–74` as a rival to the original S. All 15 internal pairs are offered in each six. One literal trial within each confirms K1–K3. Exchanging the two whole sixes exactly preserves the full projected relation.

From the same after-X state, taking `(57,58)` gives sizes 6, 16, 18, 26, 26. Taking `(49,59)` next gives 6, 6, 16, 16, 26, 26. The checker exchanges A with the original unchosen source, C with P, E with S, and the fresh T and W with their unchosen counterparts. It also exchanges the matching input pairs in the original Q. This permutation preserves the unordered physical knots and the projected relation and sends the intended S to E `69–74`. Both controls work for either first choice. The two sixes are therefore usable under the same reading, and their historical roles require information the reader was not given.

## Reproduction

The feasibility pilot used 144 available names. The detector agreed with 10,296 independent pair tests. It took 3.76 s including that cross-check and peaked at 64,968 KiB RSS. The full run took 8.31 s at 206,320 KiB peak RSS and records 46 snapshots. Both used a 512 MiB address-space cap. The original schedules, labels for historical scoring and two extra continuations are supplied. The detector returns every passing six.

```bash
checker=research/READ-THE-NEXT-SIX-20261212-001/replay/check.py
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$checker" --pilot
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$checker" > "${checker%/*}/results.json"
```
