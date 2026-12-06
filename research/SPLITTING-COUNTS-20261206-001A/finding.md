# Step balls on the archived lowers

**Four steps often fill these lowers, and the exceptions include paid sources.** Of the 256 enrolled 27-name lowers, the maximum first-fill radius over all centres is 3 for 14 rosters, 4 for 221, and 5 for 21. Of the 6,912 centres, 4,798 fill at 3, 2,069 at 4, and 45 at 5. Each of the two native thinned 80- and 81-name paid source rosters needs 5 from some centres. Their unthinned predecessors need at most 4. [Roster-by-roster CSV](../../artifacts/SPLITTING-COUNTS-20261206-001A/SPLITTING-COUNTS-20261206-001A-E001_step_balls/rosters.csv.gz) · [All centre counts](../../artifacts/SPLITTING-COUNTS-20261206-001A/SPLITTING-COUNTS-20261206-001A-E001_step_balls/centres.csv.gz)

One step joins two distinctions written in the same knot. Steps apart count the fewest consecutive co-knotted pairs. Each three-place knot supplies three unordered pairs, and a repeated pair still costs one step. A ball includes its centre at radius zero. An unconnected whole has no finite fill or diameter. Its components have their own first-fill radii. The table reports minimum, median and maximum first-fill radii across centres when the whole roster is connected. [Glossary](../../publication/knotlab/INTUITIONS.md#glossary) · [Per-radius and component data](../../artifacts/SPLITTING-COUNTS-20261206-001A/SPLITTING-COUNTS-20261206-001A-E001_step_balls/balls.json.gz)

| Archived lower or control | Appearing names / written knots | Whole first-fill radii or exact distribution |
| --- | ---: | --- |
| Enrolled 27-name family, 256 lowers | 27 / 28–36 | Diameter 3, 4, 5 on 14, 221, 21 lowers |
| The same 256 lowers before thinning | 27 / 39–73 | Diameter 3, 4 on 207, 49 lowers |
| J donor and alternate with the most held pairs | 27 / 31 and 35 | 3, 3, 4 on both |
| Three native PAIR-GROW ordered traces, all 715 retained prefixes | 3–81 / 1–311 | 27 disconnected. Of 688 connected prefixes, 192 need more than 4 from some centre, up to 6 |
| Two native 39-name checkpoints just after an independent knot | 39 / 120 and 101 | Two components of 36 and 3 on both. Component diameters 3 and 1 |
| Native height-three retained stop, stream 1 | 36 / 112 | 2, 3, 3 |
| Native completed unthinned rosters, streams 0 and 2 | 81 / 311 and 292 | 3, 3, 4 on both |
| Native completed thinned rosters, streams 0 and 2 | 81 / 170 and 80 / 165 | 3, 4, 5 on both |
| First paid prefix at 47 names and its preceding prefix | 47 / 140 and 139 | 3, 5, 6 on both |
| Next two paid prefixes, then the ten paid prefixes through 51 names | 47 at births 141–142, then 48–51 at births 143–152 | 3, 4, 5 followed by 3, 4, 4 |
| All alternate thinning endpoints from the 292-knot lower | 79–81 / 158–176 | All 1,428 connected. Diameter 4 on 327, 5 on 1,101 |
| Native height-four stopped lower, with its historical stopped control | 36 / 99 and 63 / 169 | 2, 3, 3 and 2, 3, 4 |
| Supplied copies before and after the paid bridge | 53 / 62 and 63 | 3, 5, 6 on both |
| Supplied copies with routes barred through original 11 | 52 centres / same 62 and 63 knots | Before, two 26-name components with diameter 4 each. After, 5, 7, 9 |
| Closed width-nine six-regular one-pair weave | 81 / 162 | 6, 6, 6 |

The first paid original at 47 names adds one co-knotted pair, `(10,63)`, at birth 140. Each of its 47 centres keeps its own first-fill radius, even though four centres (`10,38,41,63`) change earlier ball counts and the same upper changes from 2,048 to 2,046 allowed words. The payoff of that lower write is established by the old signed and paid comparisons. The fill radii alone cannot distinguish those two stages. The supplied bridge adds `(21,47)` and likewise leaves every unrestricted first-fill radius unchanged. When routes through the shared original `11` are barred, that bridge joins the two previously separate components. [Paid boundary](../GROWN-LOWER-SUPPLY-20261206-001D/trace_51.md) · [Supplied bridge](../GROWN-LOWER-SUPPLY-20261206-001Q/paid_check/analysis.md) · [Per-centre record](../../artifacts/SPLITTING-COUNTS-20261206-001A/SPLITTING-COUNTS-20261206-001A-E001_step_balls/balls.json.gz)

Every centre of the closed weave sees **1, 7, 19, 37, 61, 79, 81** distinctions at radii 0 through 6. The archived constructor writes 162 knots, six per distinction and two per co-knotted pair. Its 243 pairs agree with the six independent modular shifts of the literature's triangular lattice with periodic identifications. The two independent step counts also agree on all 6,561 ordered pairs. The comparison is at a fixed size. [Archived weave constructor](../../experiments/SPACE-ORDER-20261117-001A/SPACE-ORDER-20261117-001A-E001_weave_phases/weaves.py) · [Exact weave check](../../artifacts/SPLITTING-COUNTS-20261206-001A/SPLITTING-COUNTS-20261206-001A-E001_step_balls/summary.json)

The two groups of 128 lower families use the same height-two lower selection law beneath six coarse knots. Their later upper proposal labels are defensive and stratified. The corresponding diameter counts at 3, 4 and 5 are `5/107/16` and `9/114/5`. The higher originals grow in sorted shared-pair units, drawing uniformly from the current eligible pool and discarding unfinished-unit attempts at the registered retry stop. Earlier ordinary upper growth chooses a held pair uniformly and uses fresh and existing thirds with weights 0.1 and 0.9. The 1,428 alternate endpoints use thinning on one already grown predecessor. The 214 paid histories refer to just three original source rosters, while the thirteen paid boundary prefixes follow one history. The archive preserves these identities separately. [Lower and upper proposal rules](../WEIGHTED-PASSING-20261205-001A/preregistration.md) · [Higher PAIR-GROW rule](../GROWN-LOWER-SUPPLY-20261206-001B/preregistration.md) · [Physical rows, retained birth positions, sources and aliases](../../artifacts/SPLITTING-COUNTS-20261206-001A/SPLITTING-COUNTS-20261206-001A-E001_step_balls/archive.json.gz)

The complete census has 18,171 archive aliases for 17,005 distinct literal rosters and two supplied conditioned variants. It contains 450,486 physical-roster centre rows. The bitset and independent queue checks agreed at all 421,400 centres of the 15,743 distinct co-knotted pair readings. The entire run took 18.24 wall seconds and 18.23 CPU seconds. The independently resolved ball and radius counts took 9.54 seconds. The finite census keeps every recorded source roster, selected growth prefix, named transfer and alternate endpoint in its declared scope. Intermediate thinning orders and hypothetical proof rosters are outside that scope. [Group distributions, all named rows and timing](../../artifacts/SPLITTING-COUNTS-20261206-001A/SPLITTING-COUNTS-20261206-001A-E001_step_balls/summary.json)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt, all-centre step balls on the archived lowers | **Successful** | Exact counts and physical labels retained |
| Local direction, whole fill in at most four steps | Refuted on this archive | Some 27-name lowers take five and the first paid source takes six |
| Broader exploration, separating hidden roles | Known alternatives | The marked source comparison uses distinct signed and causal tests |
| G18, Comparing growth laws | Obstruction learned | Fill radii coincide at adjacent paid-boundary rosters |

**Next step:** Full pivot — No next action selected for this census.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- |
| 1 | Compare fill to maximum rooted shortest-step count | 1/3 — Connects the radius to a standard finite calculation | 3/3 — Exact pair checks agree | Use (B(v,r)) and the greatest reachable step count → stop at the archived cases | Alternative · complete as an interpretation |
| 2 | Compare hidden splitting with paid sources | 3/3 — Tests a more specific dependence | 3/3 — Fixed companion registration | Use the registered signed roles → stop at the held-history predictions | Alternative · handled separately |

**Corrections:** None.

**Goals:** G18, Comparing growth laws. The reported counts concern the finite meeting patterns.

**Assumptions:** The archived rosters and their explicitly set proposal laws determine the census. Each centre is counted once per distinct physical roster.

**Scaffolds:** The fixed cohort, three named higher growth streams, same-predecessor thinnings and supplied pair controls bound the result.
