# Referee report on bond distance between members of a grown round

**Confirmed with fixes. Block on the closing claim that all frozen gates passed and on using the copied sets as pair certificates. The finite P1 and P2 verdicts stand.**

Every distance agreed with a direct, independent optimization. The main defect is in the witnesses attached to those numbers. A second defect affects the interpretation. A cheapest path can require another member born in the same round, even when its cut attains the least bond distance.

| Scope | Verdict | Why |
| --- | --- | --- |
| Recount of the closed study | Successful | All 2,636 finite distances reproduced |
| Parity on the two chosen starts | Retire the finite recount | All 953 held pairs solved directly |
| Bond distance under another law | Not assessed | One law was tested |
| G1, Space from a law | Obstruction learned | Witnessed steps alone do not determine held bond distance in these rounds |

## What holds

The weighting is one count per unordered member pair in its own round, including every symmetry copy. Three mutually sharing start knots contribute 558 pairs in rounds 2–6. Four contribute 395 in rounds 2–4. The loose reading covers 401 pairs. A barred *set* avoids the start knots and first sum, collectively $S$. Its cut can still include a distinction held by $S$.

| Claim | Independent result |
| --- | --- |
| Frozen P1, held | 875 of 917 eligible pairs attained $W_S+1$. The other 42 saved one, 18 in round 5 and 24 in round 6 of the three-start family. |
| Frozen P1, loose | 314 of 365 attained the barred path bound including both endpoint charges. Of the 51 departures, 24 were in round 4 and 27 in round 5 of the three-start family. There were 48 savings of one and three of two. The same 36 round-two pairs were separated in each reading. At four starts, all 371 eligible held and 95 eligible loose pairs met their bounds. |
| Frozen P2, held | $B\ge 2s$ at all 953 pairs. Both $B=2s$ and $B=s+1$ picked out exactly the 27 newest offshoot–pure-sum pairs. |
| P3, path comparison | $B=W+1$ at 867 pairs, one less at 63 and two less at 23. With the start counted as one knot and the frozen internal-link discounts, 923 attained $W^\circ+1$. The other 30 saved one, in counts of 12, 12 and 6 at three starts in rounds 4–6. |
| P3, one step and means | All 222 one-step pairs gave the cheapest common parent's places minus one. The values 2, 4, 5 and 7 occurred 27, 90, 99 and 6 times. Mean $B$ fell at the final step in five of eight rounds. At three starts in round 6 it reached $143/8$ at four steps and fell to 15 at seven. |
| P3, loose versus held | The difference ranged from 2 to 8. It equalled the sum of the two endpoint charges at 344 of 401 pairs, including all 231 pairs whose two archived witnesses were paths after relabelling. Both unbarred path bounds were attained at 293 pairs. |
| P3, least sets | Of the 86 held departures, exactly 74 admitted a least set meeting $S$. For loose departures the count was 84 of 108. These are existence counts checked by constrained optimization, including ties. Across all four readings, barring $S$ and excluding every qualifying four-knot chain cycle at three starts left **zero** departure witnesses of optimal size. The archived held witnesses, correctly relabelled, were paths at 701 pairs. All 55 with the stated three- or six-cycle count contained the whole start. |

**Mechanism of P1's failure.** For all 42 held and all 51 loose barred departures, some cheapest path attained the optimum after adding one five-place pure sum per unit saved. The loose reading includes the two endpoints in the initial set. In each addition three places already had holders inside, so the cut changed by $5-2(3)=-1$. We tested every tied cheapest path as needed to establish existence. The chain cycle comprises $E_i^r,E_i^{r+1},P_{(r+1)e_i},P_{re_i}$. The three offshoots on the bypass are consecutive knots on the same chain. The pure sum meets its own offshoot and the two adjacent pure sums on this route. At four starts the corresponding change is zero. A chain cycle can still occur there together with the start, as it does in three recorded loose round-three departure witnesses. [Path checks](path_claims.json) · [Optimality and counts](recount.json)

**Hand items 3–6**

1. **Item 3.** For a joined set with $n$ knots and $e$ internal meetings, summing their places counts each internal meeting twice. Substituting $c=e-n+1$ gives cut size $\sum(\mathrm{places}-2)+2-2c$. A cheapest path has no extra meeting between nonconsecutive knots because all charges are positive. Its cut therefore gives $B\le W+1$ when the rest is joined. The path with the two endpoints included obeys the corresponding loose bound. Gate (vii) checks the joining condition.
2. **Item 4.** Use the roster proof's labels. A sum $P_x$ holds in its label all original entries and the first $x_i$ entries of each chain. The label of $E_i^r$ omits original entry $i$ and adds the first $r$ entries of chain $i$. A start $R_i$ has the same omission and no added entries. Except between two starts, a meeting changes one entry. The labels of two members differ in $2s$ entries. A path using a meeting between starts costs at least $t+1+t$. This cannot improve on $2s$ for two sums or a sum and an offshoot, and the witnessed steps attain $2s$. For two newest offshoots their chains attain $2t+1=2s-1$. There were 920 ordinary cases and 33 exceptions.
3. **Item 5.** From round two the common parent of the specified offshoot–pure-sum pair has three places. Removing it leaves each older knot a route to a current member with a loose distinction. Its singleton cut therefore gives the upper bound 2, attained at all 27 pairs.
4. **Item 6.** The cut of $S$ is $2m$. Adding a knot of $p$ places with $a$ meetings inside changes its cut by $p-2a$. For the four hand-built sets in the order printed, their cuts have sizes 7, 9, 10 and 10 against cheapest path cut sizes 8, 10, 12 and 12. Both parts are joined in all four cases. [Named examples](recount.json)

**Frozen gates**

| Gate | Finding |
| --- | --- |
| (i) Random controls | The closing run accepted 218 joined patterns in 300 attempts. It tested 218 distinction-pair readings and 267 knot-pair readings, of which 49 were second, loose readings of the selected knot pair. The literal target was 300 **joined** patterns. Continuing the identical draw stream required 401 attempts. The independent optimizer agreed with exhaustive parity supports and joined sets on all 1,030 queries across those 300 accepted controls, including barred queries. Sixteen of the original 218 distinction queries had a two-place optimum. This gate tests cut optimization, including sizes below the canonical knot's minimum of three. |
| (ii), (iii), (v), (vi) Rosters, steps and meetings | The roster sizes were 6, 9, 13, 18, 24 for three starts and 8, 14, 24 for four. The ball formula gave 1 at radius zero in all five three-start rounds and 7 in all three eligible radius-one cases. Every birth matched its exact parents, places and loose distinctions. All 953 meeting counts matched item 4. |
| (iv) Returned sets | All 1,202 directly solved archived sets passed. Of 1,434 copied sets, 1,362 failed for the pair printed beside them. Applying the start permutation first made all 2,636 pass. |
| (vii) Cheapest paths | The original code checked one cheapest path per reachable pair and barring choice. We checked all 1,578 unbarred paths and all 2,442 barred paths. Every one gave a held cut of the stated size. The 620 unbarred and 824 barred paths in the loose study population also passed with the endpoints included. |
| (viii) Symmetry | The histories admit all 6 or 24 start permutations. Every direct score agreed with its representative, including all 121, 222 and 253 non-representatives in the three symmetry-reduced rounds. |
| (ix) Exact devices | All 920 archived comparisons between the plain and bounded, rooted programs had equal values. Direct optimization reproduced every one. |
| (x) Canonical knot test | The closing run recorded 400 eligible unbarred tests, 248 held and 152 loose. It skipped the 247 eligible barred readings. All 647 passed independent projection. For every finite witness we found exactly one parity restriction on the cut, with full freedom after any one distinction is forgotten. |

The freeze and closing commits contain identical solver source. The README gained 59 lines, all appended after the freeze. The P1 failure threshold stayed at one pair and was applied. The earlier hand counterexample had already displaced the draft prediction. The freeze also disclosed a round-four counterexample to the contracted-start score. The probe computed optima for timing and printed aggregate timings and counts. The commit comparison verifies the recorded thresholds. The 218 accepted controls were known by the freeze, while the written gate still required 300. The checkpoint that received an unwarranted pass was G. [Controls](controls.json) · [Certificate audit](certificates.json)

## The fixes

1. **Block — pair certificates and the G verdict.** In [the closing decision](../decision.md), replace “All ten hold” with “The direct optima agree. Gate (i) accepted 218 of the required 300 joined controls, gate (iv) failed on the copied certificates, and gates (vii) and (x) had narrower original coverage.” Use the same verdict in the README results and in `gates.json`. In [the archive writer](../ruler_grown.py), transport each set to the displayed pair before writing it, validate it there, and derive its check flag there. At three starts in round 5 the loose witness for pair (35,37) is printed as {22,35,36}, which misses 37's loose distinctions. Relabelling gives {22,35,37}. This affects 574 of the 596 copied rows. Score (i) against accepted patterns, (vii) over all tied paths, and (x) over eligible readings with either barring choice. Keep the original gate verdict and the referee’s additional coverage distinct. [Direct replacement witnesses](bonds.json)
2. **Narrowing — the headline and “common past.”** Replace the [decision title](../decision.md) with “Held bond distance is at least twice the witnessed steps on the eight parity rosters tested.” Replace “What it counts is a route through the members' common past” and the corresponding cheapest-path sentences in the [README](../README.md), [notebook](../../../docs/KNOT_INTUITION.md), [goal evidence and checkpoint](../../../docs/RESEARCH_GOALS.md) and [ticket status](../../../tickets/RULER-GROWN-20261128-001.json) with “On 867 of 953 unordered pairs the held bond distance equals the cheapest path charge **plus one** in the history through that round. On the other 86 it is one or two below that value.” At four starts in round 3, $P_{(1,1,0,0)}$ and $P_{(0,0,1,1)}$ have $s=2, W=12, B=13$. A cheapest path uses another current member, $P_{(1,0,1,0)}$. The best older-only path costs 14. An older joined set still attains $B=13$. Every cheapest path uses a current member at 18 pairs. In round two $B$ even determines $s$ in both families, although $s$ alone determines $B$ in none of the eight rounds. Use the same finite headline for the notebook entry. Replace the G1 checkpoint’s last sentence with “At each tested round, equal witnessed step counts can give different held bond distances.” Replace “its mean falls again at the largest steps” with “Its mean falls at the last step in five of the eight rounds.” [Path evidence](path_claims.json)
3. **Narrowing — “P2 at every round.”** In decision direction 2 write “Test P2 for every round **from round two**.” In round one $P_0$ and $E_i^1$ have $s=1$. Exhausting all 127 or 511 nonempty sets gives $B=3$ or 4 at the three or four offshoot pairs. The frozen population begins at round two. [First-round values](recount.json)
4. **Narrowing — path and cycle language.** In README hand item 3 replace “For a path of knots” by “For a path with no extra meeting among its knots.” For example $R_1,R_2,R_3$ at three starts has an extra meeting, giving cut 6 instead of 8. In the decision's first intuition replace “a cheapest route … less two for each cycle inside” with “Minimize the sum of places minus two, plus one, minus twice the independent cycle count **of that same set**, over eligible joined sets with joined complement.” In the README's account of departures write “A pure sum with three places already inside gives a strict saving at three starts. At four starts the same addition leaves the cut size unchanged.” Containing the whole start also permits ties. At three starts in round two, both the first sum alone and $S$ give cut 6 at $P_{e_1},P_{e_2}$.
5. **Not a block — weighting and A321.** Replace “Every count below is over pairs of members, each pair counted once” in the README results with “Population fractions and step means count each unordered pair once per round and reading. Controls count patterns and queries. The original cut checks count returned readings, and the two ‘pairs read’ witness summaries count only direct solves.” The latter use 32, 54 and 23 representatives in the three reduced rounds. The decision and notebook specify the population weighting. Add “each unordered pair counted once” to the standalone goal evidence and checkpoint. In the [A321 history](../../../docs/ASSUMPTIONS.md) replace “wherever both least sets are paths” with “Among the 401 unordered pairs with a loose reading, both archived least sets were paths at 231 pairs after relabelling. The loose-minus-held difference equalled the two endpoint charges at all 231.” In “Rests on it” specify “the held arm of P1 and all of P2.” The loose arm uses its own definition.
6. **Not a block — prior work.** The requested objects gate exits 1 and names two missing records. Add this sentence in the README prior-work section, retaining the literal identifiers for the index. “The study of faithfully grown overlapping patterns, `OVERLAP-READ-20261111-001`, found different bond distances at the same three-step separation under not-all-equal. The parity study of ring growth, `RING-READ-20261118-001`, recovered grown knots from distinction bond distances.” The additional objects query retrieved the overlap result, including 239 pairs at bond distance four and 52 at three at the same three-step separation. The full-text search located both primary reports. The present contribution is the exact finite comparison for member pairs on these two parity starts. The [earlier counting theorem](../../../proofs/FRESH-COUNT-20261118-001A/FRESH-COUNT-20261118-001A-P001_free_count/proof.md) explicitly set aside the finite round with loose distinctions. The [short-bond proof](../../../proofs/BOND-NEXT-JOIN-20261117-001/BOND-NEXT-JOIN-20261117-001-P001_distance_reader/proof.md) supplies the parity-support argument, and the [roster proof](../../../proofs/WIDENING-ROSTERS-20261125-001A/WIDENING-ROSTERS-20261125-001A-P001_unit_transfers/proof.md) supplies the parent lists. [Overlap results](../../OVERLAP-READ-20261111-001/overlap_read.md) · [Ring results](../../RING-READ-20261118-001/ring_read.md)

## What was not run

Later rounds, other start families and other laws were outside this referee study. Loose optima at three starts in round 6 and four starts in round 4 were outside the frozen loose population. The original mixed-integer solver was inspected and its saved values compared. Its execution was not used for the independent recount. The referee tested tied witness properties by exact feasibility without listing every minimizing set.

## How it was checked

The history replay used the archived ordinary growth engine and matched each birth to its parent set. The independent optimizer used Boolean membership, one cut indicator per distinction, an integer size bound, and clauses that exclude disconnected choices on either part. A feasible cut supplies the upper bound and infeasibility below it certifies the minimum. The full direct run took 48.6 seconds and peaked at 59,988 KiB. The projection check generated independent allowed flips from the wired meetings and verified the projected rank. A second check eliminated the forgotten distinctions in the parity equations. Wiring to the outside gives independent knot equations, so changing their constants only translates the allowed states. A projected full parity class passes K1–K3.

Run from the repository root. The scripts write only their adjacent JSON results.

```sh
R=research/RULER-GROWN-20261128-001/referee-R1
P=.venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ulimit -v 3145728
"$P" -B "$R/histories.py"
"$P" -B "$R/bonds.py"
"$P" -B "$R/controls.py"
"$P" -B "$R/audit_archive.py"
"$P" -B "$R/read_paths.py"
"$P" -B "$R/score.py"

git diff 8a63930db c620e3d5fa -- "$R/../README.md" "$R/../ruler_grown.py"
"$P" -B scripts/track.py objects-gate "$R/../README.md"
"$P" -B scripts/track.py objects 'parity projection minimal dependency member distances shortest path offshoots exposed distinctions grown roster' --until 2026-11-28 --exclude RULER-GROWN-20261128-001 --limit 8
rg -n -i '767|three.step|bond distances.*ring|largest junction' research/OVERLAP-READ-20261111-001/overlap_read.md research/RING-READ-20261118-001/ring_read.md
```

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Correct the closing record | 1/3 — Incremental | 3/3 — Ready | Relabel the copied witnesses and qualify the claims → all 2,636 archived sets validate against their own pairs | Selected · deferred to the record owner |
| 2 | Prove the held bound from round two | 2/3 — Substantial | 2/3 — Testable | Use the joined-set formula → proof or counterexample | Alternative · outside the referee brief |

**STOP** on the finite recount. The independent witnesses and exact replacement sentences are available here.

**Corrections:** Block on the archived certificate and all-gates claims. Narrowing of “common past,” the all-round wording, and the path interpretation.  
**Goals:** The G1 checkpoint has a finite numerical basis.  
**Assumptions:** A321 was checked against all 401 loose-reading pairs.  
**Scaffolds:** Two chosen starts, finite rounds, parity, and the choice of distinctions held by each member.
