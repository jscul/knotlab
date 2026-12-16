# How the two finite comparisons were checked

**What the calculation sees.** [The primitive](../EIGHT-MAKERS-20261211-001/seed/primitive.json) is unchanged. It allows odd words and both constants. The [canonical check](../EIGHT-MAKERS-20261211-001/seed/primitive.py) was replayed against its receipt. The primitive has missing nonconstant even words, forgetting any letter permits every remainder, and the constants are allowed. This is the finite starting knot. No new knot criterion or knot claim about a later reading is needed.

[Exact whole-word calculation](words.py) · [First freeze](design.md) · [Second freeze](test.md).

Keep the missing words as successive binary choices in descending living name order. An empty choice has value 0 and a completed word value 1. Equal suffix tables are stored once. At each payment hold every survivor fixed. For the given weight of the fresh six, intersect the old tables at **every** filling of the two payers that the new eight would allow. This is the complement of existentially finding an allowed old filling for the join. A constant six includes three fillings of opposite parities among its alternatives, so the intersection is empty. With a mixed six the two old fillings have parity opposite to the new six. Thus missing total parity flips, starting even, and no nonempty table can skip a living letter. The update uses all actual old letters, with no statistical independence assumption. A transposition preserves the table precisely when the old tables at 01 and 10 agree.

For each offer find two missing words differing on exactly its two names. This criterion follows from the same update since one of the mixed six parities needs precisely those two fillings. For every reachable choice of a first differing name, compare its two suffix tables. For a further sole difference one can either continue with the same next letter in both, or choose opposite letters there with a common remaining suffix. Identical nonempty tables contain no words differing only once, by parity. Taking the union and including both orientations finds the entire menu. For every priced pair the calculation also checks equivalence to a nonempty actual update, verifies both names live, and checks all surviving slots of its two origins. An explicit positive trial word in the receipt lists its ones. Reverse just the two marked letters for the second word. These settings witness possibility. No actual letter is drawn or retained as a message.

## Prices

With N eligible names and respective legal partner counts d and e, an offered unordered pair costs (1/d + 1/e)/N. Each eligible name contributes exactly 1/N over its ordered draws. The number of offers alone would give the wrong weighting in unequal menus. The chance of a refused payment is zero. A stop would take all mass when N is zero. Every reached priced cut here has eligible names, including on a refusal.

A named preparation specifies each unordered pair of living names. An origin record specifies only the two birth groups of each next payment, in chronological order. The seed has a single origin. Distinct groups of sizes m,n give mn slots and one group of size m gives m(m−1)/2. Every permutation of surviving names from one birth fixes the relation and the older record. A permutation carrying one paid slot to another extends to the next issue by matching its fresh names. Induction therefore prices a specified origin sequence by multiplying its successive slot totals. This does not identify arbitrary choices from different origins or orders. Where origins before the observation are supplied, that information is explicit.

For successive conditional prices p, accumulate the mass of each first departure by multiplying the probability of its preceding prefix by 1−p. Those departures plus the completed record sum to one. This charges other parts and interleavings, even if they could later lead to some other successful sequence. No claim is made about *eventual* occurrence. Multiplying the prices of tests performed on different copies would answer a different question.

## Reproduction and scale

The first pilot caught a traversal-order assertion while adding reverse partners. Processing the smaller names first before adding the reverse entries fixed it before recording results. The corrected one-order CO run took 0.02 seconds and 14,352 KiB. For twelve histories the linear estimate was 0.24 seconds, allowing 1.5 seconds for variation. The full run took 0.07 seconds and 25,048 KiB. The second pilot, ordinary OOO with all its separate tests, took 0.09 seconds and 32,136 KiB. Scaling to 24 gave 2.16 seconds and about 754 MiB without sharing. The full run took 1.47 seconds and 270,028 KiB. Both pilots preceded their respective full calculations. The pilot option is `--pilot`. From the repository root use

~~~sh
set -eo pipefail
r=research/COMBINE-AGAIN-20261215-001
prlimit --as=536870912 -- python3 -B "$r/separate.py" | cmp - "$r/separate.json"
prlimit --as=1073741824 -- python3 -B "$r/reuse.py" | cmp - "$r/reuse.json"
~~~

Separate proof arguments recover the conditions directly. An independent calculation instead tracks group weights and exact tables of attainable parities with their other living groups retained. The comparison of receipts checks eligibility, competition, slots and prices as well as the proposed permissions. These are finite exact checks. The mathematical arguments specify where the results apply.
