# The labelled payer decision survives no radius from one to ten

Erasing the nine labels leaves an act-or-idle disagreement at every tested radius. At radius ten the uniform-seed histories have 33 conflicting rooted-view classes. Thirty-two still conflict after the two seed choices, and 13 conflict when both views omit part of the current roster. In one such late case, carrying the same otherwise lawful birth to the idle pair gives a different written successor even up to unlabelled isomorphism. [Counts by radius and scope](results/summary.json) · [Exact witness maps](results/witnesses.json.gz) · [Whole-roster and successor checks](results/audit.json)

| Step radius | Uniform classes | Uniform act/idle conflicts | After bootstrap | After bootstrap, clipped | Distinct-seed conflicts |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 12 | 8 | 8 | 8 | 9 |
| 2 | 123 | 12 | 11 | 7 | 13 |
| 3 | 390 | 14 | 13 | 8 | 15 |
| 4 | 866 | 17 | 16 | 9 | 18 |
| 5 | 1,614 | 20 | 19 | 10 | 21 |
| 6 | 2,694 | 23 | 22 | 11 | 24 |
| 7 | 4,166 | 26 | 25 | 12 | 27 |
| 8 | 6,090 | 28 | 27 | 12 | 29 |
| 9 | 8,203 | 30 | 29 | 12 | 31 |
| 10 | 10,349 | 33 | 32 | 13 | 34 |

The uniform census includes 160,458 historical payer occurrences at each radius, from six explicitly relabelled spellings of one labelled history through 578 written knots. One representative has 26,743 payer occurrences. Deduplicating identical labelled physical prefixes and payer identities leaves 160,431 occurrences. The 27 duplicates all come from the first two stages, which have one and three distinct labelled prefixes respectively. The distinct-seed control contributes another 26,743 occurrences at each radius and remains separate. The nested uniform sets through 98 and 242 knots have 11,478 and 43,902 occurrences at each radius. Their radius-ten conflict counts are 20 and 32. Every singly held payer, including the idle ones and the final menu, is present. [Complete physical payer and distance rows](results/pairs.jsonl.gz) · [Labelled sources and exact seed maps](results/sources.json.gz)

All disagreements concern whether to write. The uniform oracle has 1,950 fresh, 1,536 old and 156,972 idle occurrences per radius. Every selected old name is in the visible roster at every radius. Across the whole census there was no fresh-versus-old conflict, no conflicting orbit of two requested old names, and no selected old target moved by a payer-preserving automorphism. The timing control includes a small reflected roster in which an old target does move, so the checker can detect that failure. At radius ten a single-valued equivariant table tailored to the corpus could agree with at most 160,116 of the 160,458 uniform occurrences. Only 3,144 of the 3,486 enabled occurrences have an invariant exact action agreed on by their entire rooted class. [Lossless class and action-image table](results/classes.json.gz) · [Timing and automorphism controls](results/pilot.json)

Three finite examples separate the scopes of the failure.

- **The whole roster already has the conflict.** At two written knots, the uniform roster is (0,1,2), (0,2,3). The pair (0,1) can introduce a name, while (0,3) is idle. Swapping 1 and 3 fixes 0 and 2 and maps every written knot and the payer exactly. Both views already contain the whole roster at radius one, so this same pair witnesses the disagreement at all ten radii. [Mapped bootstrap witnesses](results/witnesses.json.gz)
- **A clipped view can share a whole-roster symmetry.** At 72 written knots, the fresh payer (26,48) and idle payer (35,37) each see 48 of 49 names and 71 of 72 knots at radius ten. A bijection on all 49 names also exchanges the rooted rosters. [Exact local and whole maps](results/audit.json)
- **A clipped agreement need not extend to the whole roster.** At 262 written knots, the fresh payer (109,154) and idle payer (109,110) each see 142 of 155 names and 239 of 262 knots at radius ten. Their induced rooted rosters are isomorphic and their full rooted rosters are different. The actual write is (109,154,155). Carrying its fresh action to the idle payer would write (109,110,155). Both single writes pass the archived disc test, preserve the six-closing count and have the full six mixed words on their new knot. Their complete 263-knot successors have different unrooted isomorphism keys. This compares two single writes at one recorded state. On the uniform representative there are 68 same-prefix clipped act/idle pairs through the prefix before the final menu. Fifty have a whole-roster symmetry and 18 do not. [Mapped radius-ten contrast and full successor keys](results/audit.json)

The producer took 78 seconds on one CPU and used 529 MiB at peak. The receipt audit independently reconstructed the full payer denominator, checked the class counts from all 1,872,010 radius cells, and matched the earlier referee's literal weave reconstruction at 98, 242 and 578 knots. The keys encode every written triple and the unordered root pair. Exact automorphism images are kept for the action comparison. The conclusion concerns reproduction of the recorded nine-label actions on these histories. The eight-ring census does not quantify all other rules that could grow a weave. [Receipt audit](results/audit.json) · [Producer](census.py) · [Exact rooted comparison](rooted.py)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — erase labels and extend the payer view | **Successful** | Exact disagreement at all ten radii |
| Local direction — recover this oracle from the unlabelled roster | Retire as an exact recovery rule | A whole-roster symmetry already exchanges an enabled and an idle payer |
| Broader exploration — growth with other available information | Known alternatives | The result is tied to the recorded nine-label actions |
| G1 — Space from a law | Obstruction learned | A longer reading alone can still choose a different lawful successor |

**Next step:** Research directions — No next action selected

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- |
| 1 | Visible equivalence and attainable successors | 2/3 — explanatory | 3/3 — exact | Compare the two successors of the fixed 262-knot case → stop on the separating invariant | Alternative · deferred |

**STOP.** The frozen census and its targeted check are complete. The fixed case follows the familiar symmetry obstruction to an invariant choice. Here the two equal local readings can also lead to different whole successor rosters.

**Corrections:** None.

**Goals:** G1 Space from a law.

**Assumptions:** The fixed nine-label oracle, an unordered payer, and induced views measured in co-knotted steps.

**Scaffolds:** The uniform and distinctly labelled seeds, the historical head table, and the finite 578-knot frame.
