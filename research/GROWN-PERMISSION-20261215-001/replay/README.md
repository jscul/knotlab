# Direct replay of the same-input permission change

The two earlier choices can change a later permission while the intervening payment spends the very same two names. The effect is mediated, for continuations internal to the new issue, by whether the missing relation admits odd parity on that issue.

## Source and legal rivals

The literal seven-payment replay from the eight-name seed leaves two independent mixed even sixes and the unchanged 24-name factor. The comparison uses one of the released sixes. The other six and the 24-name factor stay present as independent factors. Fixing any of their missing assignments gives the same local calculation.

Within the chosen six, number the original names 1 through 6. Spend \((1,2)\) to leave \(A=(3,4,5,6)\) and issue \(B=(7,\ldots,12)\). Reserve \(p=(3,4)\). The second payment \(q\) avoids \(p\) and issues \(C=(13,\ldots,18)\). Every one of the 28 candidates is legal. The observed answers only vary with its suppliers, with one AA pair, 12 AB pairs and 15 BB pairs.

| Type and representative \(q\) | Swapping the names in \(q\) preserves the source | \(I\) bases on \((3,11),(3,13)\) | \(00,11\) at one exterior of \(p\) | \(01,10\) at one exterior of \(p\) | Attainable missing parity on \(U\) after \(p\) | Offers across \(F,G\) after the fourth internal payment |
| --- | --- | ---: | ---: | ---: | --- | ---: |
| AA, \((5,6)\) | Yes | 1,800 | 900 | 1,920 | 0 and 1 | 36 |
| AB, \((5,7)\) | No | 0 | 0 | 1,860 | 0 | 0 |
| BB, \((7,8)\) | Yes | 360 | 864 | 1,856 | 0 and 1 | 36 |

The \(I\) counts refer to distinct complete base words in the local missing relation. The next two columns count complete exterior settings. The choice \(b=11\) survives in every comparison. All six possible choices for the name from \(C\) are equivalent by the full permutation symmetry of that issue. AB \((5,7)\) and BB \((8,9)\) are disjoint rival payments and give opposite answers on odd support in \(U\).

The literal projection on \(p\) issues \(U=(19,\ldots,24)\). Odd mixed \(U\) needs the old equal fillings at a common exterior. Even mixed \(U\) needs the old opposite fillings. No value on \(U\) is assigned. Every one of its 64 words appears in the **allowed** projection in each opening, including the shared all-zero physical assignment. Thus no deterministic report of the six letters in an allowed word can separate the two possibilities.

## Common settings and controls

The four later payments are \((U_1,U_2)\), \((U_3,U_4)\), \((E_1,E_2)\), and \((U_5,E_3)\), making \(E,F,G,H\) respectively. Every prefix is legal at either supported entrance parity. The later pair \((F_1,G_1)=(31,37)\) is present at both comparisons. All 36 offers across the two intact sixes exist just before the fourth payment at either parity. After it, there are 0 offers at even entrance and 36 at odd entrance. The calculation reprojects the complete local source, including its original exterior names, and verifies at each prefix that every fixed exterior gives exactly its separately calculated parity-conditioned table. Entire internal menus agree with the union of the supported tables at every checked cut.

The explicit complete exterior comparison keeps the shared names fixed and matches the other old names in order. AA and AB share 1,860 supported local exteriors, all even for \(U\). AA has another 900 odd-supporting and 60 even-supporting exteriors. All shared exteriors in the primary and adverse comparisons have identical conditional parity. The difference lies in additional supporting settings. A deliberate weaker test for equal input support would accept AB, since it has 930 exteriors allowing \(00\) and 930 allowing \(11\) individually. The two sets are disjoint. The required common-setting test refuses AB.

With \(p=(9,10)\) in \(B\), the old-swap and auxiliary \(I\) answers are unchanged. All three choices now support the old equal fillings together, all admit odd \(U\), and all retain the 36 later offers. Those two earlier indicators therefore fail as general substitutes for \(R\). Renaming all internal labels and reversing the chosen order of slots in \(U\) both preserve the reported outcomes.

AA and BB initially agree on the internal response. As an exterior control, apply the established four writes and take its final offered trial on the separate intact six \(C\). The literal continuation retains exactly the old exteriors supporting odd \(C\). It leaves \(U\) even-only in AA and leaves both \(U\) parities in BB. After this outside intervention the same \(U\)-internal test refuses its last candidate in AA and offers it in BB. The original binary sufficiency concerns internal payment lists with the whole exterior left unchanged.

## Four original names suffice

Spend two disjoint pairs from \(U\), issuing two independent descendant schedules. Keep \(U_5,U_6\) in every test. The direct projected table records the weight of these two unused names and the two entrance parities. Prepare both four-payment reports and take the first \(F,G\) trial. It retains exactly rows where the first source is odd, leaving the following sectors.

| Original \(U\) parity | Surviving sectors \((\text{loose weight},p_1,p_2)\) | Second \(F,G\) trial |
| --- | --- | --- |
| Even | \((1,1,0)\) | Refused |
| Odd | \((0,1,0),(1,1,1),(2,1,0)\) | Offered |

The composition uses directly verified mixed parity slices and their exact nonempty fifth-step projections. It takes 11 legal internal payments before the last trial and spends only \(U_1,\ldots,U_4\) from the original issue.

When a whole internal sequence including its last trial uses at most three original names of \(U\), at least three remain untouched. In a backwards filling of any terminal witness, reassign two untouched names to opposite letters so that the original \(U\) stays mixed for every hidden completion. A third untouched name adjusts total parity as needed. The same adjustment applies to all completions since the original parity is fixed at a supporting exterior. These untouched names enter none of the later constraints. Thus an internal legal sequence of this kind works at either entrance parity. The four-name comparison is sharp for this particular internal access bound.

## Reproduction

The literal calculation tries each possible assignment to the two hidden inputs. Counts of ones within an issue suffice because the actual joins are invariant under permutations of its unspent names. Multiplying binomial coefficients restores named counts. No reader's measurement decides which payment is taken. The prescribed histories establish existence, without an assertion about their frequency under a free draw. [Code](check.py) · [Exact evidence](check.json)

~~~sh
timeout 25s prlimit --as=536870912 python3 -B research/GROWN-PERMISSION-20261215-001/replay/check.py --pilot
timeout 45s prlimit --as=1073741824 python3 -B research/GROWN-PERMISSION-20261215-001/replay/check.py
~~~

The even-slice and AA pilot took 0.03 seconds. The extended total took 3.25 seconds at 25.4 MiB.
