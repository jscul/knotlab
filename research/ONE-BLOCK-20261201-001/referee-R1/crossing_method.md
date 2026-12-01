# Crossing triples on nine free readings

Take three groups of three lower readings. A crossing triple picks one reading from each group and excludes 000 and 111 on those three readings. The upper readings are the three group majorities. Every unequal upper word occurs by setting each group constant. Complementing all nine readings exchanges the equal upper words. The crossing triples therefore bind the upper readings exactly when they exclude all 64 middle words giving upper 000.

## Why every binding family has the sign

Name the three slots of each group. Two different crossing triples without the sign agree in zero or two groups. Join triples that agree in two groups. Consecutive such agreements must vary the same group. If they varied different groups, the first and third triples would agree in precisely the remaining group. Thus a connected part either contains a single triple or has two fixed slots and varies the third group. Distinct parts use disjoint slots in each group.

There are at most three parts. Three parts occupy one slot each in every group, so all three are singletons. Two parts can each contain at most two triples because the other part needs a slot in the varying group. One part can contain at most three. To realize four sign-free triples requires two parts of size two varying different groups. Conversely, two disjoint pairs each sharing two blocks can always be placed by putting the two varying pairs in different groups.

For each part, set one slot common to its triples to one. Choose different groups for these ones. A single part has at least two fixed groups, two parts each offer at least two groups, and three singletons each offer all three. Set all other readings to zero. Every triple now sees exactly one one and every group has majority zero. This gives a direct witness against binding without the sign.

There are 1, 27, 189, 387 and 162 sign-free crossing families with zero through four triples respectively. All 162 families of four realize the two-pair description. Counting all 134,217,728 subsets of the 27 possible crossings gives 54 binding four-triple sets. They each use six readings, with every pair sharing one slot. Another 17,334 four-triple sets have a sign and allow both equal upper words. At size five, 378 binding families use all nine readings. Among these, 324 require every triple. There are also 324 minimal six-triple bindings using just seven readings. In one example the six choices of slots are 000, 001, 010, 011, 100, 211. The slot names indicate which reading a triple uses in each group. Deleting those triples in order restores 1, 4, 4, 1, 4 and 4 middle words with upper 000. [Finite counts and literal grouping controls](crossing_patterns.json)

A stronger necessary condition is two jointly placeable blocks through which signs occur. Every one of the 1,216 families with a sign through just one specified slot admits upper 000. Of the families having signs through exactly two specified slots, 60 of 384 bind when those slots are in the same group, and zero of 1,554 bind when they are in different groups. The six triples `(A0,Bi,Ci)` and `(A1,Bi,Ci)` for `i = 0,1,2` attain the two-block minimum. If A has zero majority, one of A0 and A1 equals zero. Its three triples then need at least one one in each pair Bi,Ci. Groups B and C cannot supply three ones while both have zero majority. For the finite check, forbid any pair agreeing in exactly one slot outside the proposed set of sign-bearing slots and extend each family by larger compatible indices. Group and slot permutations cover every choice with the same three slot counts. [Counts by sign-bearing slots](crossing_patterns.json)

## How compatible grown triples were counted

Each lower block keeps its three raw distinction names. A second triple that uses a raw name of the first must use the same whole block wherever the name occurs. A compatible pair can share zero, one or two blocks. For a sign the two other blocks of each triple avoid all raw names in the other triple's two other blocks. The independent counter indexes triples by each raw name and each whole block to find these three sets of partners.

For each sign pair, extend only by triples compatible with every chosen triple. Anchor the first triple in the three named groups. Assign its other distinct blocks to any group with fewer than three members, checking that no triple has two members assigned to the same group. This lists every grouping up to permutation of groups and of slots inside a group. Discard an extension if no grouping survives, or if the extended family contains a sign pair earlier in the fixed index order than its seed. Any family containing a sign appears once from its least sign pair, with its remaining triples added in increasing order. Check each legal grouping for a word with upper 000. Count a concrete family once if **any** grouping binds.

The separate count of compatible families without a sign includes all two-block agreements, all disjoint pairs, and the following triples of laws. Either all three laws are disjoint, just one pair shares two blocks while the third law is disjoint from that pair, or a single pair of blocks occurs in all three laws. For families of four, count disjoint pairs of two-block agreements. This gives the unconditional maximum as well as the maximum through a sign. These are counts of partial group assignments. Unused slots in the free-reading test may take either value.

All 81 grown appearances with a sign attain their maximum through a sign on a full roster of nine disjoint, structurally strict blocks. For each appearance, the first maximum family and first legal filling examined suffice. Fillers may use any remaining stage distinctions, with no stage law holding two distinctions of the same block. The 32 maxima of two and 49 maxima of three therefore hold on actual full rosters. Every one of the nine lower majorities and three upper majorities passes the single-law ambiguity test on the displayed roster. For all 47,508 reading/law comparisons, two allowed raw states agree on that law and differ on the reading. The certificates use 3,782 pairs, with a pair often witnessing many comparisons. Every displayed grouping admits all eight actual top words. Each stage row contains the groups, crossing triples, and an allowed state for each top word. A hexadecimal raw-state mask has bit `i` set precisely when raw distinction `i` equals one. The certificate replay checks these states directly against the raw laws. [Full rosters and raw states](crossing_completion.json) · [Construction and certificate check](crossing_completion.py)

The fixed nine-reading count combines all families with the same surviving set of zero-majority words and counts their sizes separately. A literal pass over all 512 words checks the representative binding patterns. A further control partitions nine named blocks into three groups in all 280 ways. It compares every subset of each of five small inventories against the search, including a four-triple sign-free family, a six-triple minimal binding and a grouping obstruction. [Crossing families on stages](crossing_sets.py) · [All families on nine readings](crossing_patterns.py)

## Grown stages

Across 1,392 appearances of the registered meeting rule and 12 of the changed release, the 724,892 strict triples yield 28,252 sign pairs and 10,816 compatible three-triple sets containing a sign. No four triples fit together on one grouping. For a fourth without a sign one needs two disjoint pairs of two-block agreements. Only six such pairs occur, and no two occur disjointly on one stage. The unconditional maximum is zero on 24 appearances, one on 374, two on 386 and three on 620. No grouping binds from crossing triples on otherwise free readings. [Full round and stage counts](crossing_counts.json)

The same 15 of the 232 growing registered starts show the sign in each of rounds eight through twelve. Through a sign the maximum is two on 30 appearances and three on 45. On 26 of those 30 appearances three compatible triples can be placed together away from the sign. The 33 maxima of three reported in the original search comprise 29 registered appearances within its size cap and four changed-release appearances. The other 29 appearances in its search reach two through a sign, and 23 of these reach three elsewhere. The original plain search reached its limit on 15 of the 62 appearances. All 62 searches seeded by a sign finished, and the independent counts match them.

For example, in round eight from census entry 1565 all eight sign pairs stop at two. Three other strict triples use 27 distinct raw names. Their blocks, one triple per row, are shown below. Taking one row at a time across the columns gives three compatible crossing triples. Setting just the first slot of the first column, the second of the second and the third of the third to one gives upper 000. [Independent wide inventory](recount_wide.jsonl.gz)

| First upper group | Second upper group | Third upper group |
| --- | --- | --- |
| 2, 19, 20 | 6, 11, 27 | 12, 13, 18 |
| 17, 38, 39 | 24, 25, 67 | 31, 32, 66 |
| 45, 46, 61 | 47, 52, 53 | 54, 59, 60 |

Equal sign-pair counts leave the numbers of compatible three-triple sets free to differ. At round ten the 15 starts have 2, 4, 6 or 8 three-triple sets through a sign. At round twelve those counts are 330, 516, 702, 888 or 2,130. In the changed-release history, round six has ten signs and round seven has none. Rounds eight to twelve have 883, 2,763, 3,680, 4,556 and 5,860 signs. Their counts of compatible three-triple sets containing a sign are 0, 24, 24, 24 and 24.

On each of the 75 registered stages carrying the sign, its two sign-bearing blocks share two raw distinctions. The six changed-release stages carrying it have 1, 4, 6, 7, 8 and 9 sign-bearing blocks. Any two distinct ones share exactly two raw distinctions. That gives a second explanation of the crossing result. A grouping requires disjoint raw blocks, so it can contain at most one sign-bearing block, and binding needs at least two. The canonical checker confirms the six-word upper relations for both the sharp two-block example and the four-law parity example. The sign-free four-law control admits all eight upper words. [Canonical checks](crossing_patterns.json)

## Controls

| Raw laws | Strict triples | Sign pairs | Compatible sets of sizes 4, 5, 6 through a sign | Binding sets |
| --- | ---: | ---: | --- | ---: |
| Single five-law example | 2 | 0 | 0, 0, 0 | 0 |
| Two copies sharing a block | 16 | 8 | 0, 0, 0 | 0 |
| Built 24-law example | 28,606 | 58,275 | 3,960, 78, 8 | 8 |
| Built 36-law example | 1,224 | 960 | 16,608, 768, 128 | 128 |

The 136 binding sets in the two larger examples each comprise six triples using all nine lower readings. On the single five-law example the unconditional maximum is one. On the two-copy example it is two. On both built examples it is six. [Control counts](crossing_controls.json) · [Lower inventories](recount_controls.json)

From the repository root run `bash research/ONE-BLOCK-20261201-001/referee-R1/crossing_replay.sh` after the independent lower inventories have been generated. The samples of seed pairs in the timing files are evenly spaced in the sorted inventory. Each full search is exhaustive on the inputs it receives.
