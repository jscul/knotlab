# Same ordering, different next possibilities

**Standard statement.** Two binary relations reached by 483 allowed joins from the same seed admit one labelling with identical pair disagreement counts, identical weak orders of transposition losses and identical actions at identical prices. After a common action their next count tables are nonisomorphic. The unmarked laws of the next two anonymous payments also differ.

**Nearest known result.** The [earlier count-only examples](../PAIR-FORECAST-20261215-001/inverse.md) allow unequal orders. [The exact inverse](../OLD-MEETS-NEW-20261212-001/general/proof.md) knows the numerical losses. The new examples agree on every comparison and tie while differing at six of 24 numerical levels.

## How to hide a change from the order

A group must sometimes contain both letters. In such a mixed group of odd length s, the share of words that stay mixed on flipping one chosen letter is \((2^s-4)/(2^s-2)\). It is \(2/3\) for triples and \(14/15\) for fives. Moving groups between joint requirements changes which simultaneous flips work. If these changes are small compared with the existing differences, they need never reverse a comparison.

[Exploratory question](trade.md) · [Histories and bijection](arms/histories.json) · [Proof of reachability](arms/proof.md) · [Independent physical replay](replay/README.md)

All requirements below describe **missing** words. The changing part consists of X, four mixed triples, Y, four mixed fives, A, a loose pair, B, nine mixed sixes, and L more loose pairs. Three restrictions each require exactly one zero among their outward bits and their bit at a common parity equation. The first has A and X as outward groups, the second B and Y, the third the L pairs. The three bits at the parity equation together have even parity.

**In the other opening exchange only the roles of X and Y.** Match X to X, Y to Y, and every other group to its copy. The hidden attachment of these groups changes. For L=20 the changing part has 128 names. The other parts are 61 equal parts of 26, 37 mixed-even sixes and two opposite pairs. Both openings have 1,940 names and the same 28,510 eligible pairs. Each history has strictly positive probability.

## Exact comparison by counting parity settings

At B take the nine mixed-six parities three at a time, then take the three results together. At each operation reverse the three incoming bits, reject the all-zero result and output the parity of the reversed triple. Reverse the final output on entry to its one-zero requirement. At A, X, Y and each loose pair, the outward bit at its one-zero requirement is its parity. Reject two or more outward zeros at any one site. The remaining bit there is one if an outward zero occurred, zero otherwise. Test the common parity.

For each retained setting of the group parities multiply these counts. Internal bits are forced.

| Group | Words at parity zero | Words at parity one | Words allowing a chosen flip from each parity |
| --- | ---: | ---: | ---: |
| Loose pair | 2 | 2 | 2 |
| X | 648 | 648 | 432 |
| Y | 405,000 | 405,000 | 378,000 |
| Each six inside B | 30 | 32 | 30 |

The loose and mixed-six rows follow by enumerating the words in that group. In X and Y any untouched group can supply either parity equally often. This gives half the free count and the single-letter flip shares above. The [direct sum](modes.py) has 10,566 settings in either opening at L=20. Their sums give the same missing count in the changing part, 144902335348800989901619200000000. Multiply by the common factor \(20757600^{61}30^{37}2^2\).

For a pair in two different groups, including two separate sixes or loose pairs, each group can be complemented independently without changing its parity. Disagreement in the missing list therefore has probability one half. For a pair inside a six or loose pair, weight its ordinary disagreement by the marginal of that group's parity. These marginals are unchanged because both X and Y give equal mass to either parity. Inside X or Y, a third untouched mixed group removes any dependence of a two-place count on the exterior. Thus all missing disagreement fractions agree. As the total agrees, every allowed disagreement count agrees by subtracting the corresponding missing count from \(2^{1939}\).

For a pair in distinct groups, also require the setting with both parities flipped to be retained. In settings passing this extra test, replace the two group counts by their last-column entries. Divide their summed product with all untouched counts by the original total. This gives the double-flip probability h. Complementation of either group divides the successes equally between equal and unequal letters, so the loss on exchange is \((1-h)/2\). Inside one mixed group or loose pair exchange loses nothing. Between distinct mixed groups within X or within Y use the square of the respective flip share for h. An untouched group can always adjust parity. The same product rule holds between the groups in a common 26-name part, where the shares are \(1,2/3,14/15,14/15,30/31,30/31\). At least one untouched odd group adjusts parity. Across separate parts, exchange loses exactly half by fixed parity and complementation.

Sort the resulting rational numbers **within each opening**. The [exact certificate](modes.json) and [independent incidence calculation](replay/physical.json) agree. Each pair lies at the same rank in both openings. All ties and strict comparisons are retained. The following are all ranks at which the loss changes, numbering the least as zero. Values are rounded only for display.

| Rank | X beside A | Y beside A |
| ---: | ---: | ---: |
| 12 | 0.301336 | 0.286002 |
| 14 | 0.314887 | 0.323301 |
| 15 | 0.347144 | 0.358097 |
| 17 | 0.373787 | 0.367776 |
| 20 | 0.471619 | 0.465746 |
| 22 | 0.475533 | 0.479728 |

The order fails to match for this construction at L=19. The right-hand loss for X against B passes a fixed value and changes rank. At 20 it stays just above that value. The next choice L=21 again matches, with the same prediction failure at 506 payments. The first success of a particular construction gives no global minimality.

## A common payment and all possible matchings

Pay one member of A and one member of X. For example pay (19,2562) in the first history and (19,2628) in the second. These numbers identify slots for the replay. The observer is given none of their ages. Both pairs lie at rank 15 and both have missing disagreement fraction one half. Their respective numerical losses are \(429589/1237494\) and \(2806571/7837462\).

Let Z count missing words before payment. Since either whole group complements independently, the numbers of common outside settings admitting both 00 and 11, or both 01 and 10, each equal \(Zh/4\). The new mixed six can have 30 even or 32 odd fillings. By [the join identity](../EIGHT-MAKERS-20261211-001/proof/identities.md) the new missing count divided by Z is \(62h/4\). The two ratios are

\[
    2931949/618747 \quad\text{and}\quad 17238480/3918731 .
\]

These are unequal. The next C always determines the allowed total by the [row-count argument](../PAIR-FORECAST-20261215-001/inverse.md). Hence even a completely fresh renaming of the two successor tables cannot match them. In the opening itself, no alternative simultaneous matching can make all the exact losses agree. Every increasing bijection between the two finite lists of levels must send rank 15 to rank 15.

The sizes of the parts receiving the six are **16 and 56**. A third name cannot join the six exactly when the three original names use three different directions at a one-zero requirement or at a mixed triple with its fourth parity place. This is the [four-row criterion](../TWO-COUNTS-20261212-001/reduced/normal.md#what-a-three-name-failure-now-means). In either opening the other two members of the hit triple are excluded. When A and X share a requirement, only the other A name and the nine names of the three untouched triples remain available to the six. With A and X apart, all forty names in the L pairs also qualify. This is a difference in the next possibilities themselves.

### An extra control on the paid pair

Giving the exact loss of the marked pair itself still need not price its consequences. The closing consultation suggested checking (19,86) on both sides, one member of A with a member of a loose pair at the large site. Its loss is \(95555/206249\) in both. Both missing masses change by the same factor \(469309/412498\). The large site excludes 38 names. The site at A excludes either all twelve names of X or all twenty names of Y. There are no further exclusions. Hence the new six belongs to a part of \(128+4-38-12=82\) or \(128+4-38-20=74\) names. The other survivors of this part and all unchanged parts are smaller, so these are even the different largest part sizes. This is a supplementary test with an extra magnitude. The primary comparison did not receive it.

[Marked replay](marked.py) · [Exact checks](marked.json). Using the independently constructed Boolean functions, all 126 old survivors were queried individually for both payments. The first history took 1.75 seconds. Both took 3.33 seconds under 512 MiB, as estimated.

## One anonymous observation

Let D ask whether both members of the second observed payment came from the first observed issue. Only positions within this window are recognized. The observer sees one realization, with no previous names, exact prediction, earlier sequence or membership in a specially selected pair supplied. Neither opening has been filtered by any condition on its future.

At the opening choose a uniform eligible name, then a uniform legal partner. For each eligible unordered pair p in an opening part of s names, let t(p) be the size of the part containing its new six. For total population N,

\[
 \Pr(D)=\sum_p \frac{2}{N(s-1)}\frac{30}{(N+4)(t(p)-1)} .
\]

The 30 counts the ordered pairs within the six. [Direct size calculation](prices.py) counts t(p) by the preceding three-name criterion at every one-zero site and every mixed triple. The other sites permit all triples through them. All eligible first pairs in all parts contribute. [Exact distributions](prices.json) · [Independent calculation using physical updates](replay/priced.json)

| Opening | Probability of D |
| --- | ---: |
| X beside A | 4678813587115142785553 / 6784053092648399230913250 |
| Y beside A | 135126206815083345341 / 196222801132642394360250 |

The difference is \(726137004893152/697144404626803228095>0\). No relabelling changes an anonymous probability. This separates unmarked future laws without conditioning on turnover. It does not establish different conditional odds after replacement, the frequency of such openings, or a general necessity of exact magnitudes. Any sufficient supplement must at least distinguish these two possibilities. Giving one differing numerical level does that for this comparison. Full numerical losses suffice by the earlier inverse.

## Reproduction

The exploratory filter considered 21 possible terminal specifications. It compares only selected inter-group scores and proposes candidates, never certifies them. Its pilot through L=10 took 0.062 seconds, giving a seconds-scale estimate through 256. The full run took 3.5 seconds. [Filter](search.py) · [Candidate list](search.txt)

The [normalized calculation](model.py) took 0.041 seconds at L=20. Direct parity counting at L=19 took 0.32 seconds. Three adjacent sizes cost about one second as estimated. With 96 names in the changing part the price pilot took 0.066 seconds. Cubic scaling to four measurements at 128 and 130 names suggested under one second. The two comparisons took 0.63 seconds. The analysis and replays are exact calculations. The controls at 19 and 21 test this family only.

~~~sh
study=research/ORDER-EXCHANGE-20261215-001
prlimit --as=268435456 python3 -B "$study/search.py" 256 | cmp - "$study/search.txt"
prlimit --as=268435456 python3 -B "$study/model.py" pair TTsix 20 diag
prlimit --as=268435456 python3 -B "$study/modes.py" 19 20 21 | cmp - "$study/modes.json"
prlimit --as=268435456 python3 -B "$study/prices.py" 20 21 | cmp - "$study/prices.json"
~~~
