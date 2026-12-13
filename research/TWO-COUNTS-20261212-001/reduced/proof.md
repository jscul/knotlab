# The size of the part that acts

**Standard statement.** At any finite stage of the unchanged law, if the component of the selected pair has at most 18 available names, the two measured fractions determine the **whole missing relation on that component**, respecting all the given names. Consequently the complete next pair measurements are determined on the whole system. There is no bound on history length or on the sizes of the other components.

**Nearest known result.** The [earlier threshold](../../READ-THE-NEXT-SIX-20261212-001/exchange/threshold.md) identifies the separate components. Within one, enumerate the following superset of reduced descriptions and test all coincidences and symmetries of the measurements. This is a finite inverse, separate from the [history bound](../tree/check.md).

## Why the descriptions cover every age

Use the incidence tree in the [physical calculation](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus). Remove fixed incidences. The remaining components give independent factors of the missing relation. The [fixed-bit proof](../hidden/proof.md#the-sign-of-an-entire-parity-class) and [second derivation](../review/main.md#the-separate-bound-by-component-size) give these rules.

* A surviving physical knot with a fixed one removed becomes a two-place odd equation. Otherwise it retains its even equation and the forbidden rows zero and the complement-change mask. Call this table $C$. An internal bit changes under complement exactly when its branch contains an odd number of available names. Every available letter changes. At arity two such a restrictive table cannot have two nonfixed bits. At arity three any nonzero mask would leave two allowed rows agreeing at one place. Thus a three-place $C$ has only the single zero exclusion.
* Combine each maximal connected part of ordinary equations into one parity table $P$. For $b$ blocks and $t$ two-place odd knots in that part, with $c$ further attachments to $C$, the block degrees sum to $b+t-1+c$. The total parity target is $t+(b+t-1+c)-b=c-1$ modulo two. All interior bits are uniquely determined. A two-place $P$ therefore transmits opposites between two $C$ tables, equality from a $C$ to an available letter, or requires opposite letters in the isolated pair. Suppress those transmissions, retaining the signs. No adjacent $P$ tables are needed.
* At $C$ with $r$ exposed letters, $l$ internal links and $h$ changing internal links, $r+2l+h\le8$. Each physical incidence uses at least two original names because every new connection is on a cycle, and an odd one costs at least three. An exposed letter delivered by a suppressed equality costs at least one. The inequality is necessary, and no sufficiency claim about reachability is used.

All retained sites have at least three places apart from the isolated pair. Each nontrivial subtree at an internal link has at least two exposed letters. For an even number $n$ of available letters, choose a site with no incident branch carrying more than $n/2$. Walking into any overweight branch finds one. Two possible centers require a link splitting the mass in halves. Three are impossible because each site has at least three places. In [the generator](shapes.py), at each site the exposed letters fill the unused mass. Recursively list its branches in nondecreasing order, breaking a central tie by comparing the two halves. A proper branch strictly decreases in mass. These choices and the conditions above exhaust the necessary descriptions, including some not certified as reachable. See the [frozen question](question.md).

## Matching and independent evaluation

[The check](test.py) uses integer transfers for the two fractions, expanding a direct opposite link by an odd binary equation. Compress only classes of zero exchange loss, which are true symmetries of the entire missing relation. Use the [whole-pattern isomorphism test](../tree/check.md#one-map-for-the-whole-pattern) to take one representative per measured pattern, one map to it for each further match, and generators of every internal symmetry of the representative. Hashes index candidates only. A labelled structural symmetry proves equality. Otherwise evaluate the two **entire** missing functions on the matched names. The second method represents all words by bit masks, chooses internal values by summing equations from the leaves, and reverses the bit at each direct opposite link. The root parity is checked last. Through twelve names we additionally compared masses and the numerical answer on every one of 54,915 named pairs by this method, including the common $00,11$ count.

| Available names | Descriptions | Measured patterns | Additional matching descriptions | Internal generators |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 1 | 1 | 0 | 0 |
| 4 | 2 | 2 | 0 | 0 |
| 6 | 7 | 6 | 1 | 4 |
| 8 | 29 | 21 | 8 | 20 |
| 10 | 129 | 69 | 60 | 62 |
| 12 | 730 | 283 | 447 | 301 |
| 14 | 4,501 | 1,208 | 3,293 | 1,279 |
| 16 | 30,360 | 5,657 | 24,703 | 6,510 |
| 18 | 215,939 | 27,683 | 188,256 | 33,785 |
| Total | 251,698 | 34,930 | 216,768 | 41,961 |

Of the 258,729 comparisons, 12,223 used structural symmetry and 246,506 compared full functions. Every comparison was exact and none differed. [Output by size](through-eighteen.jsonl) · [additional literal controls](../orientation/check.md).

To make a rule on this range, take the component by $d<1/2$, find a matching measured representative and look up the update at the image of the selected pair. Transport the answer back by that same matching. All matchings agree because the entire component relation agrees. Retain all unaffected entries and assign $1/2,1/2$ across independent parts. A precomputed lookup may store just output numbers. Neither the true missing words nor a true description is an input to that rule. This is a finite computation without an efficiency bound. One may even infer all subsequent permissions on the descendants of this small component by reconstructing its relation once and applying the law. That assertion allows the reconstruction as temporary state. Repeatedly using the two-number table alone requires the size condition at each step.

## Reproduction

In this directory run

~~~bash
set -eo pipefail
timeout 520s prlimit --as=1073741824 -- python3 -B test.py 18 --literal 12 | cmp - through-eighteen.jsonl
~~~

Pilots through sizes 10, 14 and 16 took 0.05, 1.52 and 12.24 seconds respectively. Through 18 the run took 163.41 seconds and 88,904 KiB peak resident memory. No complete enumeration at 20 was run. The unrestricted [pair result](../transfer/proof.md) and the [remaining three- and four-name questions](../joint/proof.md) address the gap in a different way.
