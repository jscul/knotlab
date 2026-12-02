# Referee R1 on each knot copying its cover

**Confirmed with fixes. No Block.**

## What holds

**Theorem 1 and Proposition 2.** Give every held distinction its founder group and one slot digit per round. In a completed power, two laws lie on the same three current blocks exactly when their words agree in all but the last letter. The possible last letters are precisely the first cover $R$. An old knot $w$ appends its own last letter to persist, and offers $w$ followed by each letter of $R$. Starting at the retained knot, connectedness by shared distinctions lets the waiting proposals finish. Thus a first cover containing the founder grows exactly the **law set** $R^r$ if it is connected and the gate passes every birth through round $r$. A disconnected two-law test retained just the founder for three rounds, with zero refusals. Unused slots need no held distinctions.

With refused births left out, the three new block owners identify exactly one parent. Aligning places by founder group, the laws on those blocks are a subset of that parent's read cover, including its own slot triple. Induction gives containment in $R^r$. Each line of descent can change strictly at most $|R|-1$ times. This proves a restriction on what can be inherited. Whether some pruned stage can be strict remains open. [Proof under review](../proof.md) · [Named checks](told_exact.json)

**The ten told first covers.** The independent build matched all ten ordered archives, including the failed trial where the archive saved it. The exact gate read 1,618 attempted births and accepted 1,614. The registered `read_law_sat` replay accepted all 463 of the requested prefixes for the built six-law cover P6, the five-law class F5, and P6 less one law. That single-process run took 622 seconds and peaked at 36 MiB. Independent majority and single-law deletion checks gave the following outcomes. [Prefix and name checks](told_exact.json) · [Registered replay](told_registered.json) · [Power readings](coverage.json)

| First cover | Round-three result or first refusal |
| --- | --- |
| P6 and S6, the two strict six-law classes | Each held 216 laws, all needed. All 36 and 6 crossings bound. |
| F5 and C7, the five- and seven-law strict classes | All 125 and 343 laws needed respectively. All 25 and 5, or 49 and 7, crossings bound. |
| P6 less one law | Its complete 125-law power, top free, 0/25 and 0/5 crossings bound. |
| P6 with a spare law | Its complete 343-law power, all crossings bound, 141/343 laws needed at the top. |
| T7 and N7, the two seven-law refusal controls | Round-three attempts 53 and 92. The earlier written rule using slot zero refused 86 and 45. |
| K27, all possible laws, and Q4, four laws meeting once plus a disjoint fifth | Round-one attempts 12 and 3 respectively. |

**The first-cover weightings.** All 6,000 offered-law seed rows and all 2,833 class-table rows matched. In the order *bound / strict at height one / in a recorded grown class*, the 2,000-seed binding stop gave **1,781 / 165 / 18** (17 F5, one S6). The other seeds never bound. Gate off gave **2,000 / 164 / 17**, and every law offered gave **1,764 / 0 / 0**. On seeds 0–499 the counts were 445/32/3, 500/33/3 and 439/0/0. The 18-law class marking one member per block occurred 215 times at the binding stop and 230 times on full offers. Setting marked members to one and the others to zero satisfies its laws while making all three majorities zero. [Seed and class comparisons](rates_offer.json)

All six one-distinction cells matched at 200,000 samples each, including the class histograms. At old-distinction weights 0.3 and 0.6 the five-knot strict counts were 214 and 41, all F5. At six knots they were 62 and 43, with one P6 and zero catalogue hits respectively. At seven knots they were 5 and 5 with zero catalogue hits. These are per attempted sample, with the knot count supplied. A hit requires *some* strict split into blocks. The 214 and 41 five-knot hits had 428 and 82 strict splits. The study did not select a unique block history by this test. [Sampling counts](rates_one.json)

The class key takes the lexicographically least law list under all 1,296 group and slot relabellings. Of all 80,730 five-law covers, 1,566 bind the three majorities, **324** need every law, and precisely those 324 form the F5 class. All hold nine distinctions and are faithful. The four catalogue classes have 324, 108, 324 and 324 named forms for F5, P6, S6 and C7. Of 38 sampled strict classes, 30 completed round two, 28 of those bound with spare laws and 2 were strict. Reading the full square separately for all 38, including the eight stopped builds, confirmed that just F5 and S6 have strict squares. Of 56 sampled spare-law controls, 26 completed, zero strict. A spare outer law allows an entire corresponding cover to be omitted while the other intact covers still bind the top, so that control cannot yield a strict complete square. [Class and split checks](rates_classes.json) · [All 94 representatives](coverage.json)

**Leaving refused births out.** The ten stop-at-first-refusal trials never presented a changed pattern to a later round. Of nine first covers followed through round three under skip, eight reached a round that could read an earlier deletion. T7 first lost laws in round three. All 19 recorded arms on the eight gate-picked covers were replayed. None bound its round-three top. For the six-law first cover numbered 106 in the class table, copying kept 123 laws with 7 and 24 refusals in rounds two and three. Ordinary writing kept 123 with 7 and 51 refusals. Writing the extra proposals last kept 125, including all 123 copied laws. In the three matched orders the regained counts were **2/27, 0/40 and 3/32**, for the six-law cover and the seven-law covers numbered 1217 and 64 respectively. The two additional T7 arms ended with the same 279 laws by name, 64 refusals and 28 laws needed at the top. Of 49 covers, 26 bound alone. In the stage 33/49 crossings bound at the first reading and 2/7 at the next. Across the nine first covers there were 0 strict endpoints in 21 arms. [All arms and set differences](skip_arms.json) · [T7 readings](skip_t7.json)

All 30 round-two spare-law census rows matched. **157 of 296 covers were unchanged**. Of 139 edited covers, 37 still bound with a spare law and 102 were unbound. Zero became least binding, and 23/30 whole stages nevertheless bound their tops. Enumerating all deletions that preserve the parent's own law gives a sharper denominator. Only 138 edited covers even contained a faithful least candidate and only 73 contained a candidate of one of the four grown classes. These are upper bounds on opportunities under the gate and the actual order. The sample tested one order per class. [Census](skip_census.json) · [Eligibility by first cover](coverage.json)

## The fixes

1. **Narrowing — state both hypotheses at the point of claim.** Replace “From a told first cover, it grows exactly that cover's tower (proved, if the cover is connected)” in `decision.md:199` with **“If the first cover contains the founder and is connected by shared distinctions, and the gate accepts every birth through round $r$, the stage at that round is exactly $R^r$.”** Apply the same qualification at `decision.md:8,16,163`, the G18 checkpoint in `docs/RESEARCH_GOALS.md:6274`, A344 in `docs/ASSUMPTIONS.md:7152`, and “from a first cover the rule grows exactly that cover's tower” in lesson 12.3 at `publication/knotlab/INTUITIONS.md:6272`. T7 is connected and stops. The rungs rows “Every cover is a copy of the first” and “Strict at every height from a strict class that grows” (`decision.md:114–115`) should read **“Intact rounds repeat the first cover. After skips, each read cover is a part of it”** and **“P6 and S6 are strict at every height. F5 and C7 were checked through three.”** In the heading “Starts where no tower should arise stay without one” add *strict*. Two controls grow their entire power. Q4 has an additional limitation as a control. Its disjoint fifth law cannot become a legal birth from the founder even with the gate off.

2. **Narrowing — restore the premise of the pair obstruction.** In `proof.md:69`, replace “A pattern connected by shared pairs (T7, N7) holds a self-forcing set from round 3” with **“A pattern connected by shared pairs and using at least two slots in every group holds a self-forcing set from round three.”** Both named controls qualify. The pair-connected cover `{(0,3,6),(0,3,7)}` has only the laws on two common distinctions and one distinct third member per law, at every height. Set the two common distinctions and one third member to zero and all other members to one. This breaks just the chosen law. The predecessor already gives this counterexample. At `proof.md:66–71`, the sufficient condition concerns a specified target height, or every height if quantified over all of them. A faithful target with no law implied by the others has faithful parts. Putting an implied law last exhibits a bad permutation of a target. Applying that argument to the copying schedule would also require that law to be outside the retained starting set and legally deferrable. [Predecessor scope check](../../ONE-HELD-20261202-001/referee-R1/census_notes.md)

3. **Narrowing — distinguish the two written rules and the order of common proposals.** At `proof.md:60–64`, the earlier written substitution retains $(w,0)$, where zero denotes the founder law. Copying retains $(w, \mathrm{last}(w))$ from the second round on. Both name the same completed power when they finish. The present `--fixed` and extra-last controls also keep each distinction's slot. Replace “The reading makes a difference only under refusals” (`proof.md:77`, also `decision.md:28`) with **“Without refusals the completed stages agree. The order of births can already differ.”** Even for P6, the present fixed and copying rules differed on 12/30 named round-two prefixes. In `decision.md:65–67`, the agreement for T7 under skip is an observed equality of final named stages for the same-slot control. The earlier slot-zero rule kept 276 with its top free. [Prefix comparisons](told_exact.json) · [Earlier written control](../../SELF-COVER-20261202-001/referee-R1/report.md)

   Replace “The copying rule's stage is a part of the written rule's when both take the same order” (`decision.md:106`, also lines 29–31 and 182–184) with **“In the three extra-last comparisons the arms started from the same round-two stage and processed the complete copying trace before any extras. All copied laws therefore remained.”** Ordinary writing and copying on class 106 had just 119 of 123 laws in common. Even preserving the order of **all 118 common attempts**, moving one legal extra first displaced four copied laws with zero waits. In `proof.md:95` qualify the superset of proposals by *the same parents, starting stage and record*. Generalizing Proposition 2 to a union of covers also requires the same founder slots and owner naming. [Order counterexample](skip_reordered.json)

4. **Narrowing — separate the stopping decision from the scheduling decision.** In the README control row “Every law offered”, and in `decision.md:75,86`, say that full offers scan in passes while the binding stop rescans from the beginning after each eligible attempt. Extending the very same binding-stop order to exhaustion gave **1,781** bound and zero strict. The archived full-offer order gave **1,764** bound. The two full-offer schedules differed on 636 named endpoints and 588 endpoint classes. Replace “with the gate off it gives the same rate, so the stop, not the gate, picks the strict covers” (`decision.md:185–186`) with **“The paired samples had 156 strict outcomes in common, nine gate-only and eight gate-off-only. The gate changed which seeds counted.”** The eight gate-off-only outcomes each had four laws and failed faithfulness. Binding with the gate off is forced on exhaustion because the full pool binds. [Paired controls](rates_offer.json)

   The **zero strict** full-offer result is forced more generally. Among all 134,217,728 subsets of the 27 laws, the largest least binding cover has eight laws. The 37,800 least covers fall in 50 classes. Each of the 48 faithful classes has an extra law sharing a distinction for which the augmented cover is faithful and every law can be broken alone. Its every subset is then faithful. If an exhaustive offer order ended at that least cover, the extra law would have passed when eligible, a contradiction. This supplies the missing reason independently of the sampled 14–18 laws. [Exhaustive counts and extension witnesses](least_sizes.json)

5. **Narrowing — state which four classes.** Replace “it would have to favour the four grown classes” (`decision.md:177–179`) with **“The four recorded classes exhaust the earlier five- to eight-law census with all nine slots held. Their named forms account for 1,080/37,746, or 2.86%, under uniform weighting of all labelled least covers of those sizes.”** The pool of offered covers can leave a slot unheld. The earlier census already gives a six-law example `(i,3+i,c)` for each $i$ in {0, 1, 2} and $c$ in {6, 7}. Offering its five nonfounder laws first reaches it at the binding stop. With the unused reading free, all 6, 36 and 216 laws are needed at heights one through three, and all crossings bind. It was absent from the 2,000 seeds. Seven of the 38 sampled strict classes themselves left slots unheld, accounting for 35 seeds. The measured 18 remains correct. In the G18 rate sentence give both old-distinction weights and describe F5's three checked heights. [Class checks and explicit offer order](rates_classes.json) · [Earlier census](../../ONE-HELD-20261202-001/referee-R1/census_notes.md)

6. **Narrowing — qualify what deletion and the record establish.** Replace “in the runs tried no least binding cover arose” (`decision.md:123` and G18) and the pruning sentence in lesson 12.3 with **“Of 139 changed local covers in 30 spare-law starts, zero became least binding. Whether deletion can yield a strict whole stage is open.”** In `proof.md:100`, use *proper part*. T7's 26 intact least covers and its seven additional crossings bound through the stage explain why the local and whole-stage tests differ.

   For “The first cover must still be supplied” in lesson 12.3 and “Two ingredients must still be told” in `decision.md:11`, use **“This rule takes a first cover, told or sampled, and a supplied block record giving each distinction's parent, round and slot.”** The guide names only the first as supplied. A344's “The least that lets a knot read” should say *the record used here*. In `proof.md:118`, “independent random matching fails for P6 (13 of 100)” means **13 passed and 87 failed**. The earlier result identifies the required relative pairing on supplied blocks. It does not recover the whole history. At height two, interchanging the two digit positions preserves the power and fixes every retained distinction $(i,i)$, while exchanging the two possible block histories. In line 119 retain the predecessor's fixed-stamp, permanent-table qualification on the unbounded-count argument. [Earlier scaffold tests](../../SELF-COVER-20261202-001/referee-R1/report.md)

7. **Not a block — label the stopped outputs and credit the inherited results.** “Every cover laid was read” (`decision.md:65`) should say **“Every parent read the first pattern at the start of each reached, unpruned expansion round.”** The census on an interrupted round includes partial covers. In `copycover.py` the stop branch returns with the refused trial appended. Label it separately from held laws in `knots`. The accepted counts for T7, N7, K27 and Q4 are **101, 140, 12 and 3**, one below their saved trial sizes. In `classcopy.py` label “rounds completed” as *refusal-free rounds* or separately count rounds traversed under skip. [Trial and accepted counts](told_exact.json)

   The power is the group-preserving direct power of a ternary relation, called a tensor power of a three-part hypergraph with its parts fixed in the literature. Parallel substitution is an analogy for a round. Here copies share distinctions, consult stored blocks, and pass sequential gate checks. The laying-rule study already proved power faithfulness and, **if the base binds its majorities**, the projection of allowed states to the preceding layer. The one-distinction study already gave connected-prefix growth and the four-class results. In each of the four classes, some two groups determine each law uniquely. The earlier result then gives growth of the full law set at every height, independently of how far strictness has been established. The earlier written substitution already generated the same tower. This study adds recovery of the next pattern from the recorded stage, its different inclusion of the old stage, and the order-sensitive deletion comparisons. [Direct products, §2](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ICDT.2015.161) · [Lindenmayer's rewriting work](https://pubmed.ncbi.nlm.nih.gov/5659071/) · [Earlier power proof](../../TAKE-UP-20261202-001/proof.md) · [One-distinction growth](../../ONE-HELD-20261202-001/proof.md) · [Written substitution](../../SELF-COVER-20261202-001/proof.md)

## Interpretation and position

| Scope | Verdict | Why |
| --- | --- | --- |
| This study | Confirmed with fixes | Named powers, rates and skip counts reproduced |
| Copying with deletion | Containment proved | A descendant inherits a subset of its parent's cover |
| Recursion by growth | Open | The recorded rule prescribes copying |
| G18, comparing growth laws | Obstruction learned | The first cover supplies the repeated pattern |

The rungs table, G18 and lesson 12.3 give no positive claim of recursion. The input to each round comes from the previous one. With all births admitted, the resulting law sets repeat the supplied pattern. A244 asks for a copier made by growth that can meet an input. This study supplies copying as a law. In G18 and `decision.md:203`, replace “What's missing for recursion is a source of new laws between rounds” with **“A source of new laws is one proposed way beyond this deletion-only rule.”** Containment alone gives no necessity theorem about every rule meeting the recursion goal B338.

**Next step:** STOP on this referee brief. Apply the specified corrections to the source record and public summaries.

| Direction | Payoff | Concreteness | Completion condition |
| --- | --- | --- | --- |
| Correct the theorem summaries, controls and denominators | 3/3 | 3/3 | The cited sentences agree with the proof and the recount |

**Corrections:** Narrowings and wording fixes above. No Block on the conditional theorem, the deletion proposition or the measured rates.  
**Goals:** The G18 obstruction stands with the stated qualifications.  
**Assumptions:** A244 and A333 retain their interpretive status. A339 supplies strictness, A342 the birth proposal, and A343 the earlier written comparison.  
**Scaffolds:** A344 records the first cover and the continuing block record. The one-distinction weighting supplies the requested knot count.

## What was not run

Heights beyond three, five unrecorded extra-last arms, a sampler that chooses its own knot count, and growth with no supplied block record were not run. The original registered callable was used on the three specified full prefix traces and selected control boundaries. Elsewhere fresh replays used exact projection tests. The external rewriting reference supplies background only.

## How it was checked

The six local programs build the stages, order the proposals, name the powers, compute class keys, and test readings independently. The only reused study callable is the registered gate, with its not-all-equal law. For the reduced gate, constant or free groups witness all pair words and all mixed words on a triple across the groups. On a triple meeting fewer groups, choose the repeated group freely and the other groups opposite. For an all-equal query with a missing held pair, give the third group zero and in the other two groups give zero only to their queried distinctions. Every held law is satisfied. Only missing triples with all three pairs held require solving. Whole-stage strictness uses recursive block majorities, deletion of one law at a time and a separate query for each specified crossing. Sampling at nine distinctions uses exhaustive truth tables.

From the repository root, the following commands rerun the checks. The small runs time the same configurations before the full runs. Counts are in the linked JSON files.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 1700000
d=research/COPY-COVER-20261202-001/referee-R1
py=.venv/bin/python
"$py" -B scripts/track.py objects 'one held distinction substitution strict tower cover pattern shared blocks first layer' --until 2026-12-02 --exclude COPY-COVER-20261202-001
"$py" -B "$d/rebuild.py" --only P6 F5 P6-3 --gate registered --no-controls --rounds 2 --birth-limit 2
"$py" -B "$d/rebuild.py" --only P6 F5 P6-3 --gate registered --no-controls
"$py" -B "$d/rebuild.py" --only T7 --rounds 2 --birth-limit 2
"$py" -B "$d/rebuild.py" --audit-refusals
"$py" -B "$d/rates_replay.py" offer 50 >/dev/null
"$py" -B "$d/rates_replay.py" offer 2000
"$py" -B "$d/rates_replay.py" one 5000 >/dev/null
"$py" -B "$d/rates_replay.py" one 200000
"$py" -B "$d/rates_classes.py" --pilot >/dev/null
"$py" -B "$d/rates_classes.py"
"$py" -B "$d/coverage.py" --pilot
"$py" -B "$d/coverage.py"
"$py" -B "$d/least_sizes.py" --pilot
"$py" -B "$d/least_sizes.py"
"$py" -B "$d/skip_recount.py" pilot
"$py" -B "$d/skip_recount.py" record
"$py" -B "$d/skip_recount.py" arms --classes 106 1217 64 1101 142 11 48 89
"$py" -B "$d/skip_recount.py" census
"$py" -B "$d/skip_recount.py" t7
"$py" -B "$d/skip_recount.py" reordered
"$py" -B "$d/skip_recount.py" registered --limit 2 --output "$d/skip_registered_pilot.json"
"$py" -B "$d/skip_recount.py" registered
```
