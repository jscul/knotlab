# One height-three crossing with all 216 tower laws needed

The first nine distinctions of each of A, B and C have their positive layer-two readings held at once. The stage takes 502 births. Every prefix passes the registered gate and every birth shares a distinction with an earlier knot. The three top readings take all six not-all-equal words. Removing any one of the 216 tower laws allows three equal top readings. Thus the minimum number of spare tower laws for this question at height three is zero. [Construction and checks](search_check.py) · [Counts](search_counts.json)

## The construction

Number the 27 words in each group from 0 to 26 in ternary order. A fitting tower row is the pair `(A[p], B[p])` with first letter 0 or 2. Use the 18 fitting rows in increasing order. Let `o` be the C output and let `j` be the last two letters of a row, read as a number from 0 to 8.

For `j = 3u + v`, write `H[j]` for the four C words with first letter 0, second letter in `{u,u+1}` and last letter in `{v,v+1}`, with letters taken modulo three. If all four have one value then two bottom majorities and their majority have that value. A fresh pair for `H[j]` receives one knot on that pair and each of the four words, and one knot on the pair and `o`. A fitting tower row already has the four input knots. Lay its knot with `o`.

Use two closed lists of ordered pairs. Their only common pair is one fresh pair `S` for `H[0]`. For each successive step of the first list, lay a knot on `o` and the first members of the two consecutive pairs on steps 1, 3, 5 and so on, and use their second members on steps 2, 4, 6 and so on. In the second list start with second members and alternate. Include the final step returning to `S` in each list.

- The first list starts at `S`. For each of the 18 fitting tower rows, append its pair and then a fresh pair for `H[j]`. Order the tower pair as `(B[p], A[p])` at even `j` and `(A[p], B[p])` at odd `j`. Return to `S`. There are 37 steps.
- The second list starts at `S`, visits four further fresh pairs for `H[2], H[3], H[7], H[8]` in that order, and returns to `S`. There are five steps.

The row knots permit at most one member of each pair to equal `o`. If each pair had such a member, the first odd list would rule out the first member at `S`: taking it there forces the second member at the next pair, then the first at the following pair, and ends by forbidding the initial choice. The second odd list rules out the second member at `S` by the same argument. Thus some pair has both members opposite to `o`. Its four C words equal `o` by its input knots, forcing the C reading to equal `o`. For a fitting tower row these are four actual tower laws.

Hold A and B using the earlier construction with all 27 certificates on each group. Each certificate chooses two of three bottom blocks and two of three members independently inside each chosen block. Number certificates in the order of these three choices, each pair in increasing lexicographic order. Give each certificate its own fresh pair, four input knots and one output knot. Use the two lists `0,1,…,12,0` and `0,13,…,26,0` with the same alternating member rule. Each part takes 163 knots and can extend every word on its group. [The 27-certificate construction](../../HELD-READING-20261203-001/referee-R1/proofs.md)

The birth order is the 18 fitting tower rows with `o`, the knot on the three outputs, the 163-knot A part, the 163-knot B part, the 92 C input knots on fresh pairs, their 23 knots with `o`, and the 42 steps of the two C lists. Within each A or B part, first lay the knots on the fresh pairs and its output, then its two lists, then the four input knots per pair. With 238 distinctions the terminal gate examines 28,203 pairs and 2,218,636 triples. [Prefix and deletion checks](search_counts.json)

## What the deletions distinguish

A fitting row can serve as the pair whose members both oppose `o`. If a tower law supplying its four-word certificate is removed, the other three words need no longer force that C reading. The ordering of the tower pairs lets the A and B readings in its group agree when this row agrees. On opposite sides of a single agreeing row the forced first- and second-member choices on the long list are reversed. With the stated row order, the other two members at the bottom majority containing that row then oppose one another. The two other bottom majorities of the nine-member block also oppose one another. The deletion checks find a failure of the C holding for each of the 72 laws beneath the two crossings meeting the block.

The 502 births give an existence result for this crossing under the rule allowing a birth on one previously held distinction. No drawing frequency or minimum number of births was measured. The 72-law bound applies when the C output is fresh and its holding survives each affected deletion. The 502-birth construction breaks that holding on all 72 deletions.

| Parts and C pair order | Births | Tower laws needed at the top | Affected deletions that break C holding | Gate |
| --- | ---: | ---: | ---: | --- |
| Nine private certificates on every group | 184 | 144 | 0 of 72 | Every prefix |
| The tower pair at word 001 replaces one private C pair | 179 | 148 | 4 of 72 | Every prefix |
| The two interleaved C lists alone | 175 | 216 | 72 of 72 | Every prefix |
| Interleaved C lists with nine certificates on A and B | 286 | 180 | 36 of 72 | Terminal stage |
| All 27 A and B certificates with the A member first in every tower pair | 502 | 152 | 72 of 72 | Terminal stage |
| All 27 A and B certificates with the A and B roles ordered as above | 502 | 216 | 72 of 72 | Every prefix |

The fixed-role control shows why a discrepancy in the C holding alone does not prove that a deletion releases the tower top. The 502-birth construction with alternating roles has 424 births sharing a previously held pair and 78 sharing just one earlier distinction. Its output triple stays bound when the written output knot and all tower laws are removed. Individual necessity of all 216 laws here concerns the three original tower top readings. [Exact counts](search_counts.json)
