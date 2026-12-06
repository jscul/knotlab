# What it costs to split a finite meeting pattern

For each original connected component, remove the fewest distinctions that leave every surviving component with at most two thirds of the original names, rounded down. The same physical names, knots and enrolled roots were used for both splitting readings. Of 63 fixed archival views, 27 contained an enrolled root with ten positive step radii, representing 34 components. The registered calculation determined 30 minima and gave checked intervals for four. Subsequent checks determined two further minima and sharpened the two cubic intervals. Taken together, 32 of 34 observed components have exact counts. The table gives a count per finite component. [All 63 views and their comparison draws](../../artifacts/SPLITTING-COUNTS-20261206-001D/SPLITTING-COUNTS-20261206-001D-E001_balanced_splitting/certified_counts.json)

| Physical construction | Original names | Balanced deletion count |
| --- | ---: | --- |
| Open weave, 32×24 and 48×12 | 768, 576 | 23, 12 |
| Long closed weave, widths 6, 12 and 16 | 288, 864, 1,536 | 12, 24, 32 |
| Wide closed 24×24 weave | 576 | 45 |
| Chains with 96 and 256 written knots | 193, 513 | 1 each |
| Full knot tree of depth 12 | 8,191 | 1 |
| Cyclic chain of 24 ten-position dense cells | 360 | 4 |
| Ordinary named histories with eligible roots, including two founder views | 76–163 | 1, 2, 3, 4 or 5 |
| Ordinary weighted histories with eligible roots | 46 or 76 | 2 or 4 |
| Cubic construction, 12 and 28 complete rounds | 1,365 and 13,485 | [34,45] and [159,210] after the separate cubic certificate |
| Reached band, 3×16 with one written update | 288 per component | 2 in both components |
| Reached band, 24×24 with one written update | 144 per component | 2 in all seven enrolled components |
| Supplied band, 3×64 with four written updates | 5,760 | 48, sharpened from [6,48] |

The five-name count belongs to the accumulated parity history grown from the length-16 founder with a doubled interior meeting (archived case zero). Its recorded 99 names split into 65 and 29 after five deletions. An additional exhaustive test ruled out four. A separate complete component check found minimum 2 in each of the 41 omitted components of the 24×24 reached band as well. All 48 physical witnesses are retained. On the larger supplied band, at most 47 deletions leave at least 4,165 names together, above the cap of 3,840. A 48-name witness leaves 3,811 and 1,901. [Additional certificates](../../artifacts/SPLITTING-COUNTS-20261206-001D/SPLITTING-COUNTS-20261206-001D-E001_balanced_splitting/additional_certificates.json) · [Why the certificates hold](certificates.md)

The finite cubic counts separate the two rounds. Round 28 needs at least 114 more deletions than round 12, from 159−45. Their registered intervals were [17,70] and [25,362]. [Cubic bounds and physical witnesses](cubic_certificate/certificate.md)

Both chain sizes and the much larger knot tree cost one. The closed dense-cell cycle costs four. On the three narrow closed weaves, two entire width sections attain the minimum. On the wide closed weave their cost would be 48, while the certified minimum is 45. As a separate control, two or more equal connected pieces sharing only one common name have minimum one, regardless of copy count. This holds even when adding copies leaves every radius bounded. Each authentic one-update band component costs two, and the supplied four-update band costs 48. [Equal-copy control](../SPLITTING-COUNTS-20261206-001P/interpretation.md)

These contrasts concern the physical pattern of co-knotted names. The results give finite evidence about how evenly a component can be cut. No growth exponent was fitted. The four held-pair upper histories and the four archived raw and thinned lower views had no enrolled root reaching ten positive radii. Their scientific status here is ineligible.

## The first two degree-preserving draws

Take the first two unconditional exchange branches for each eligible original view, preserving the source's enrolled root identities. Of 54 draws, 15 retain ten positive radii in at least one such root and 39 lose them at every such root. The 15 draws contain 17 eligible components. Four have exact minima and the remaining 13 have certified intervals. A short draw contributes no balanced count. The table retains separate components when one draw has two. Each entry gives the minimum or its inclusive interval. [Counts and draw hashes](../../artifacts/SPLITTING-COUNTS-20261206-001D/SPLITTING-COUNTS-20261206-001D-E001_balanced_splitting/certified_counts.json)

| Observed source with a surviving draw | First draw | Second draw |
| --- | --- | --- |
| 96-knot chain | 1 on each of two components | 1 |
| 256-knot chain | [3,7] | [3,9] |
| Full depth-12 knot tree | [10,246] | [11,238] |
| Cyclic chain of dense cells | [18,40] | [18,38] |
| Reached 3×16 band | [3,8] | [3,7] and 1 |
| Reached 24×24 band | [9,173] | [7,164] |
| Cubic construction at 28 rounds | No eligible root | [57,2106] |
| Supplied 3×64 band at four updates | [42,779] | [45,764] |

For the 256-knot chain, tree and cyclic dense-cell control, both draws provably cost more than the corresponding written pattern. Most draws lost the originally required reach. The two draws per physical view do not estimate the frequency of any cost. The larger radial null comparison has its own roots and inference rule.

## Verification

A separate computation rebuilt components by joining the surviving names of the written knots. It checked all 34 original deletion witnesses, all 17 eligible null witnesses, and 54 supplemental witnesses, including both cubic cuts. It regenerated and matched the original compact names, all root eccentricities and all 54 paired seeds, exchange receipts and unordered roster hashes against the radial run. Direct subset enumeration checked 150 connected control graphs, and four small open and closed weave controls gave matching exhaustive minima. The observed run and the null run each completed all 63 case records without errors. One solver call requested a budget of 8,000 conflicts and returned unknown at its next internal budget check, after 8,107. It contributed no lower bound. [Verification record](../../artifacts/SPLITTING-COUNTS-20261206-001D/SPLITTING-COUNTS-20261206-001D-E001_balanced_splitting/verified_summary.json)

The raw records list every removed physical name, exact surviving component sizes and primary lower-bound calculations. The frozen registration, integer section profiles and additional exact checks are independently replayable. [Observed rows](../../artifacts/SPLITTING-COUNTS-20261206-001D/SPLITTING-COUNTS-20261206-001D-E001_balanced_splitting/observed/results.jsonl) · [Null rows](../../artifacts/SPLITTING-COUNTS-20261206-001D/SPLITTING-COUNTS-20261206-001D-E001_balanced_splitting/null/results.jsonl) · [Registration](preregistration.md)
