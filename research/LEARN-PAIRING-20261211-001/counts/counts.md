# Literal multiplicities on the hidden pairing chain

Complete physical counts distinguish different placements of the same interior pairs before the common write. The distinct-word protocol has the same visible table for those placements. At two and three pairs, exact signed products under the physical protocol recover the matching, its adjacency, and its orientation from the named ends. The common write offers exactly the original mates on the old interior names. [Frozen comparison](../instrument.md) · [Exact counts and signed products](results.json)

## Two exact readings of each physical record

I intersected the allowed assignments of the literal six-name knots on all the physical names. I counted each remaining complete assignment in the bin for its visible word. These integer bins give the second protocol. Replacing each positive bin by one gives the first protocol. I also independently multiplied matrices over the four actual states of each hidden pair, using only the weights of a specified visible word in each local group. This gave the same count for **every** word. The separately computed SAT projection matched their support. [Checker](check.py)

| Interior pairs | Distinct allowed visible words | Complete satisfying assignments | Allowed visible words after the common write | Old interior pairs offered after the write |
| --- | ---: | ---: | ---: | ---: |
| 2 | 3,424 | 21,106 | 15,376 | 2 |
| 3 | 14,752 | 180,058 | 63,520 | 3 |

The whole offer list before the common write is complete. The post-write support was read afresh on the written knots. A direct additional SAT trial at $m=2$ gave 62,512 words for the offered mate pair `(8,9)` and all 65,536 words for the refused pair `(8,10)`. Canonical `knotlab` checks passed on the named full visible projections at $m=0$ before and after the common write, and at $m=1$ before it. The larger counted cases were checked by exact projections and the one-name erasure test. [Physical tables and permission controls](results.json)

## A table can preserve support and change counts

The visible names are listed as $0,1,\ldots,7$ for the two ends, followed by the interior names. In that order, the word `100000001000` has ten physical completions with pairs `(8,9),(10,11)` and nine when their order between the ends is reversed. At $m=3$ the corresponding word has fourteen completions before reversal and thirteen after. Exchanging just the first two of the three pairs also changes the completion count on a named word. These comparisons preserve the entire distinct-word table and the entire table after the common write. The physical probability of an observation with multiplicity $c$ is $c/Z$, with the same $Z$ in each reorder. The distinctions of order are differences in the probabilities of named examples. [Literal reorderings](results.json) · [Order proof](../order/proof.md)

Using the literal support and its transported counterparts, every wrong pairing has a visible allowed word that would be missing under that pairing. At $m=2$ the two wrong pairings share 480 missing words with the original and each would be rejected by 192 of the 3,424 allowed examples. At $m=3$ the 14 wrong pairings share either 1,104 or 840 missing words, leaving 528 or 792 rejecting examples. These intersections agree exactly with the alternating-component formula. The candidate list in this check has three and fifteen total matchings respectively. The stored finite rejection probabilities for the physical protocol add the actual completion counts of the rejecting words. These are exact finite tests, and the asymptotic sample bounds have a separate proof. [Overlap counts and witnesses](results.json) · [Pairing proof](../proof/proof.md)

## Exact signed products and end orientation

Summing all local assignments gives $T=2J+\operatorname{diag}(1,0,0,1)$ and the end vector $(9,8,8,9)$. I summed the signed products independently from the complete counts, then checked the corresponding transfer with a signed local factor inserted at each measured name. This verified every pair of named letters, including pairs within an end, between ends and involving an interior name. The products are invariant under exchanging both spin conventions. [Transfer entries and exact numerators](results.json)

| Interior pairs | Physical denominator | Mate numerator | Adjacent interior numerator | Nonadjacent interior numerator | Named end with nearest interior numerator |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2 | 21,106 | 1,314 | 162 | — | 154 |
| 3 | 180,058 | 11,210 | 1,386 | 162 | 1,314 |

On these exact words the threshold $1/32$ recovers mates. After grouping the recovered mates, $1/250$ recovers adjacency among the groups, including the named ends. Following the adjacency from the named left end recovers the input order in every tested physical ordering. In the distinct-word protocol the same-mate signed sums are 384 and 1,056, with denominators 3,424 and 14,752 respectively. Two names from different interior groups have zero signed product, and reordered histories have identical signed sums because their named supports agree.

For the larger cases I used exact integer $T$ calculations at $m=8,32,128,1024$. The adjacent interior minima exceed 0.00769 and all farther interior maxima are below 0.000906. For fixed earlier group and increasing separation, the product numerator decreases with the exponent of its other message, so it suffices to check the nearest nonadjacent case at each position. The named end's nearest correlation in these cases exceeds 0.00729 and its second-nearest is below 0.000856. The center and finite ends therefore pass the same thresholds in these checks. The general gaps and sample bounds come from the separate proof. [Exact transfer tests](results.json) · [Order proof](../order/proof.md#witness-counts-specify-adjacency)

## Parity control and scope

When a primitive admits odd weight alone, the literal count on each allowed word is $2^{m+1}$, and the visible word has the required total parity. At $m=2,3$ the physical totals are 16,384 and 131,072 over 2,048 and 8,192 visible words. The two protocols coincide, all signed products between distinct names vanish, and the future interior menu is complete. [Parity controls](results.json)

Each result includes the physical rows and the ordered visible names. The packed base64 field in the results gives one little-endian unsigned 16-bit count per visible word, with the first listed name as the low bit of the word's index. These checks use complete enumerations at $m=2,3$ and exact transfer calculations for the stated larger sizes. They address the supplied chain family. The off-chain multiplicity control is separate. The pilot took 0.68 seconds under a 384 MiB address-space cap. The full check took 19.88 seconds and peaked at 54,704 KiB under the same cap.

```sh
prlimit --as=402653184 .venv/bin/python -B research/LEARN-PAIRING-20261211-001/counts/check.py --pilot
prlimit --as=402653184 .venv/bin/python -B research/LEARN-PAIRING-20261211-001/counts/check.py > research/LEARN-PAIRING-20261211-001/counts/results.json
```
