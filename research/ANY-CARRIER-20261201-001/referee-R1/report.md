# Referee R1 · Which crossing two-layer carriers can the meeting rule grow?

**Confirmed with fixes. No Block.**

No stage grown under the registered one-take meeting rule contains a crossing two-layer carrier with a four-law direct cover on each middle triple. Containment counts each raw law as a complete three-place law of the stage. The 12,816 searches cover **1,151 distinct carriers** under the stated relabellings. A hand proof also settles the pending mathematical question on the four-triple binding for **direct covers of any size**. For larger direct covers, the only minimal middle size left open is five.

## What holds

| Minimal middle size | Labelled bindings | Middle classes | Rows after the take count | Distinct carriers | Rows permitting a one-take order | Rows meeting the growth conditions |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 54 | 1 | 112 | 11 | 5 | 0 |
| 5 | 324 | 1 | 1,568 | 35 | 264 | 0 |
| 6 | 8,370 | 15 | 11,136 | 1,105 | 304 | 0 |
| 7 | 28,728 | 32 | 0 | 0 | 0 | 0 |
| 8 | 324 | 1 | 0 | 0 | 0 | 0 |
| **Total** | **37,800** | **50** | **12,816** | **1,151** | **573** | **0** |

**Minimal bindings and direct covers.** At either level, top word `000` has 64 underlying words on nine distinctions. A crossing law excludes a word if its three values agree. Complementation exchanges `000` and `111`. Making each group constant witnesses each unequal word. The two minimal-set problems therefore have identical incidence tables. Independently selecting subsets with a private excluded word for each retained law gave the 37,800 sets above. The 1,296 group and slot permutations partition them into exactly the 50 deposited classes, with the recorded representative and multiplicity in each. The deposited class summary and the separately recorded SAT count agree at every size. There are 324 minimal five-law covers and 37,422 minimal covers with six to eight laws. [Minimal-set recount](minimal_audit.json)

**Which carriers the enumeration represents.** Of the 17,550 four-law subsets on one triple, exactly 54 cover it. They are the 27 ways to choose two members per block, each with either parity. Fix a middle representative and the order of its triples. The pairs used within a block are specified by their *omitted* member. The equality pattern of those omissions completely determines their tuple up to a member permutation. Relabelling a pair can reverse its order, so the parity of any incident cover can change. Keeping every parity includes its image. Remaining member swaps and symmetries of the middle binding account for the duplicates. The 16 earlier layouts give five distinct carriers. The earlier 24-knot carrier occurs in two equivalent rows. [Pair and parity counts](pair_audit.json)

**The take count.** In any selection of at least two laws, the third and later holders within the selection must take that distinction. Ties in birth round are harmless because a loose distinction is dealt to only one birth, and a take requires an earlier second holder. The first two selected laws contribute no third holding. Therefore the selected excess over two holders is at most the number of laws minus two. For m four-law covers on D used members, each of those members has at least two holders. The inequality becomes 12m − 2D ≤ 4m − 2, or D ≥ 4m + 1. Outside first or second holders can increase the takes required. Seven and eight covers need 29 and 33 members respectively, beyond the 27 available. Ten of the 15 six-triple classes cannot reach 25 members. At sizes four to six, 1,811,840 pair-and-parity rows precede the count. Only the 12,816 that pass are represented in the role searches. For example, using the same member pair at each of the six shared blocks on the four-triple binding gives D = 12, below 17. [Counts before and after pruning](pair_audit.json)

**Deletion and binding.** From a non-minimal middle binding, delete whole triples until inclusion-minimality, retaining the complete raw cover of each remaining triple. A raw crossing law uniquely specifies its three blocks. The retained covers are therefore intact, and any stage containing the original laws contains the reduced laws. This argument uses containment in the original stage. Each of the 12,816 rows, with unused read distinctions free, realizes exactly `001 010 011 100 101 110`. The direct state check excluded `000`, and complementation excludes `111`. The other six words each have a group-constant witness for *any* crossing law list, so none of those 76,896 positive tests could distinguish valid covers from malformed crossing covers. Extra stage laws can further restrict this image. [Raw readings](top_audit.json) · [Altered-carrier controls](top_audit_controls.json) · [Canonical relation check](top_relation.json)

**Growth and opportunities to falsify it.** For complete ternary target laws, the roles partition the three holdings into first, second and later. FLOOR0 adds only enough fresh distinctions to reach three places, which follows here from that partition. A positive fresh minimum (FLOOR1), whole-stage conditions, a round cap and census constraints each restrict assignments. Outside mode permits either or both earlier holders to be outside, drops the common-holder meeting test, and admits a selection with every start outside. A real history projects to this setting by retaining rounds and roles. The source saves class totals and seven empty hit lists. It reports zero admissions and zero undecided rows. Individual negative cases were reconstructed from the representatives and enumeration rule. [Saved outcomes](record_audit.json) · [Predecessor’s history-to-roles argument](../../LAY-TWO-20261201-001/referee-R1/report.md)

A latest selected law can hold at most one distinction with three or more selected holders. Repeatedly remove laws satisfying that condition. A nonempty remainder excludes the row by chronology alone. This settles **12,243** rows. The remaining **573** represent **61** distinct raw law systems, out of 1,119 overall when the reading is forgotten. An independent solver using first- and second-holder ages rejected all 573, with zero undecided. A separate sample of 50 across 25 strata also gave 50 exclusions. Allowing two takes admitted one tested row from each of the seven occupied middle classes. Under either fresh-count setting some target law must be born because two intersecting covers already put at least four holders on a member. Under FLOOR1, a latest target birth would make a fresh member with no other target holder, while every target member occurs at least twice. [Ordering and sample](role_audit.json) · [All 573 outcomes](role_audit_survivors.json) · [Relabelling of survivors](pair_audit_survivors.json) · [Two-take controls](role_audit_two_takes.json)

### Why two blocks per four-law cover are needed

Call a used member *internal to a cover* here if the cover supplies both its first and second holders in the whole history. The four laws in one parity cover meet pairwise on six distinct members. The two disjoint pairs of laws through a given block use its two members. Two laws in the same positive round that share a member must both take it. If the later of two laws does not take their shared member, the earlier is its first holder and the later receives it in the next round.

- If all four laws are starts, all six members are internal. If just one is born and its round is one, at most one member can have a take.
- If two laws share the latest positive round, both take their common member. Each receives its other two members from the two earlier laws. These four received members are internal and constitute both used members of two blocks. Three laws cannot share a positive round, since each would have to take two members.
- If one law alone occupies the latest round r ≥ 2, at least two others are in round r − 1. They both take their common member, so the fourth law supplied each of them in round r − 2. The latest law must take the member it shares with that fourth law. Its other two members and the two supplied by the fourth law again give two blocks with both members internal.

Thus each four-law cover needs two blocks in which it supplies both first and second holders of **both** its members. Different covers cannot use the same block for this purpose, since two pairs among three members intersect. Four covers need eight such blocks and their minimal binding uses six. Five or more covers need at least ten and have at most nine. Of 113,377 local round-and-take assignments checked up to the differences relevant to the proof, 65 obey the pair rules. All 65 give at least two such blocks. [Finite proof check and relaxed controls](obstruction_audit.json)

**Direct covers of any size.** For n raw laws on D used members, the same excess bound gives 3n − 2D ≤ n − 2, hence n ≤ D − 1, even with loose distinctions. Four middle triples use at most 18 members and allow at most 17 laws. At least three covers must therefore have four laws. They use all six blocks for their first and second holdings. In two blocks of the remaining triple, set the one member outside the other cover’s pair to one and everything else to zero. A law using neither one would require two takes. Every possible law therefore sees a one and also a zero from the third block. All three block majorities are zero, contradicting direct coverage. As a numerical cross-check, fixing the five-law cover in the only new minimal size pattern, 5 + 4 + 4 + 4, leaves 157,464 labelled choices. Exactly 6,912 pass the take count and none permits a latest-law removal order. [Mixed-cover count and example obstruction](four_triple_bound.json)

A six-triple binding permits at most 26 laws, so at least four covers have four laws. They require eight different blocks. A remaining triple has at least two of those blocks and the same zero-majority witness applies. Seven or more triples already require at least 28 laws. These are consequences of the bound and the two-block argument. The earlier stock-take already gave the 17-law bound. [Pair-rule and witness checks](obstruction_audit.json) · [Earlier stock-take](../../../docs/ADVISOR_HIVEMIND.md)

## The fixes

| Verdict | Exact text and file | Change supported by the recount |
| --- | --- | --- |
| Narrowing | `decision.md:11`, “Carriers read (four-law covers, up to relabelling)” and the G18 checkpoint in `docs/RESEARCH_GOALS.md`, “12,816 carriers on every minimal middle layer of four to six triples” | Use “12,816 rows passing the take count on seven middle classes, covering 1,151 carriers under full relabelling.” Apply the same unit in the README and object-index population. The growth exclusion covers all the omitted rows by the take bound. |
| Narrowing | `README.md:14`, “a sub-collection of a grown stage's laws is again one” and `README.md:32`, “has none in any setting” | Say “a containing stage also contains the retained subcollection” and “has none in the registered one-take, next-round settings from starts with at most two holders per distinction.” Delayed dealing and two takes admit assignments on an earlier layout. |
| Narrowing | `README.md:39–41`, “family accepts the L16 layouts and the 24-knot carrier” and “one bound triple, no top” | The four fixed tests used three of the 16 layouts and the 24-knot carrier. The family-only branch checks only the occupied middle triples. **All 72** single-law deletions still pass that branch and break a required direct cover. The four intact fixtures pass an independent two-level test. The unfixed control requests *at least one* triple, permits an all-start solution and exited 124 without an answer. Pin one triple and require a birth to test the stated positive. [Control recount](record_audit.json) |
| Not a block | `bindcheck.py:25–28`, `r = s.check() == z3.sat` | Require explicit unsatisfiability for an excluded word and keep an undecided status separately. With one raw law deleted, both equal words occur. Substituting “unknown” on those two queries makes the original verdict accept it. The independent raw-state check settles the real 12,816 rows. [Verdict tests](top_audit_controls.json) |
| Narrowing | `decision.md:31–32,51–52`, “The grown first layers are mostly of these kinds” and “first layers growth does make are five-law covers” | Say “The named five-law cover occurs as a sufficient subset in 5,069 of 25,456 occurrences in the completed five-form panel.” Even allowing any grouping into three blocks of three, only 5,727 occurrences can themselves be direct covers of five or more laws. The panel contains 14 four-law occurrences. A prepared four-knot start also grows a four-law first layer in one round under FLOOR0. Deleting that birth restores both equal words. [Earlier panel and checked groupings](record_audit.json) · [Engine replay](role_audit_engine.json) |
| Not a block | `decision.md:19,49`, “need 12m − 2D takes” and “share only about two members apiece” | Write “at least 12m − 2D takes” and “6m − D ≤ 2m − 1 member uses across the covers, counting each member only after the first cover that uses it.” Every cover of the earlier 24-knot carrier shares three of its six members. |
| Narrowing | `decision.md:43,66`, “the four-triple case is running” and “about 4 × 10^5 classes before pruning” | Separate the unfinished solver from the settled four-triple question. Four five-law covers already exceed 17 laws. Before pruning they give **10,134** full relabelling classes, or 236,520 with the middle blocks fixed. The mixed case is excluded above. Point the remaining direct-cover question at the five-triple binding. [Five-law class count](five_orbits.json) |
| Not a block | `decision.md:21`, “37,800 minimal sets” and the credit at lines 78–79 | Credit the earlier free-reading table for **all 8,748** minimal bindings of sizes four through six, the earlier one-triple count for the 54 four-law and 324 minimal five-law covers, and the predecessor for the 16 layouts and 24-knot target. The complete counts at sizes seven and eight, the 50 classes, and the all-middle four-law exclusion extend those records. [Objects-index searches](record_audit.json) · [Earlier middle counts](../../ONE-BLOCK-20261201-001/referee-R1/crossing_patterns.json) · [Earlier direct covers](../../TWO-STACK-20261130-001/referee-R1/three_direct.json) |

## What was not run

The deposited combined solver had no verdict on the four-triple, arbitrary-cover case at review. The original all-27-triple attempt was reported undecided after 25 minutes. Neither combined run was restarted for this review. The mathematical exclusion on four triples is independent of their status. Five-triple middle bindings with larger covers remain open. Joint bindings without a direct cover on each triple, raw carriers using extra distinctions, changed growth rules and top bindings forced only on actual stage states are outside this exclusion.

## How it was checked

From the repository root, run the command below to regenerate the adjacent JSON tables. The script lists individual commands, times small prefixes before full recounts and runs the checks sequentially with one numerical thread and a memory cap. The counts use independent code. The altered-status test exercises the original verdict expression in isolation. Only the prepared-start replay reuses the recorded round engine, `pm.py`. [Rerun script](rerun.sh)

```sh
bash research/ANY-CARRIER-20261201-001/referee-R1/rerun.sh
```

| Scope | Verdict | Why |
| --- | --- | --- |
| Closed four-law study | **Successful** | Independent counts, growth checks and proof agree |
| One take per birth on four middle triples | STOP | The proof covers every direct-cover size |
| Larger direct covers | Open at five middle triples | The six-triple case also has too few available blocks |
| G18 · Comparing growth laws | Obstruction learned | Next-round dealing and first and second holdings explain the exclusion |

**Next step:** Research directions — selected #1 for a separate study.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Larger direct covers on the five-triple binding | 3/3 | 3/3 | Apply the 26-law bound and two-block test to the single middle class → obstruction or surviving choices | Selected · deferred beyond referee scope |
| 2 | Two takes per birth | 3/3 | 2/3 | Replay an admitted assignment using the changed rule → realized or refused | Alternative · deferred |

**Corrections:** The counting unit, control coverage, grown-family wording and proposed four-triple search need the edits above. No Block.  
**Goals:** Revise the G18 checkpoint to record 1,151 distinct carriers and the hand proof.  
**Assumptions:** A334 supplies the crossing reading. A336 and A338 specify the registered growth and its timing.  
**Scaffolds:** Nine disjoint blocks of three, direct covers, and starts with at most two holders delimit the result. The engine control uses a prepared start.
