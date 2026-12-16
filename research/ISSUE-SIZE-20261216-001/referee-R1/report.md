# Referee report R1: ISSUE-SIZE-20261216-001

Independent referee. All numbers below come from my own code, written from the law as the brief and the records state it. The law in the brief agrees with the records (`four.md`, `outputs.md`, `JOINT-FUTURES-20261215-001/products.md`): payment rule, legality, the original eight (missing even words of weight 2, 4, 6) and the weighting (uniform eligible first name, then uniform legal partner, so a legal pair i, j has probability (1/e)(1/d_i + 1/d_j)). I found no difference.

## Verdict

**Upheld with fixes.** I reproduced every finite number exactly: claim 1, the claim-5 comparison with every competitor, and the claim-6 construction at r = 1 and r = 2. I checked each proof step of claims 2 and 3 against its hypotheses, and tested the load-bearing ones by direct computation. The claim-4 criterion survives an exhaustive finite test on four names.

I found one substantive problem, in claim 7. The ordinary comparison process matches the law only on the registered construction. Off it, every version (with associations, without them, and with the pre-review "seed link") first gives different parts from the law at the **third payment from the original eight**. Under the free draw it gives different parts within 40 payments in 63 of 100 sampled histories. The review's "correction" of the seed control moved the comparison rule **away** from the law: on the path (1,2),(3,4),(5,9),(6,21) the law keeps all 24 names in one complete part, as the pre-review version did. Two summary passages overstate what the ordinary process shows. None of this touches claims 1 to 6.

## Fixes

**F1, Narrowing (claim 7): the ordinary process reproduces the law only on the registered construction.**
- `decision.md`, paragraph "**Intuition.**". Replace "An ordinary process that explicitly retains sibling groups, their associations and how they split reproduces the finite comparisons and this recurrence. Omitting the associations releases the older pairs too soon. Logical compatibility derives those instructions here, while the simpler explanation supplies them. There is no claim that all their predictions agree." with: "On the registered construction, an ordinary process that retains sibling groups, their associations and how they split gives the same parts, menus and prices as the law, and its own draw renews the releases in the same way. Omitting the associations releases the older pairs too soon. Off the construction the two soon differ. From the original eight the ordinary process, with or without associations, first gives different parts after three doubles of the original group (origin-record price 1/88). Under the free draw it differs within 40 payments in 63 of 100 sampled histories. It encodes the two couplings this construction uses; it does not explain the law's couplings in general."
- `decision.md`, "Final report as sent". Replace "Ordinary growth given the associations and explicit splitting instructions reproduces that renewal. This shows how repeated opportunities can explain the effect." with: "On the registered construction, ordinary growth given the associations and explicit splitting instructions makes the same releases at the same prices, and its own draw renews them. Off that construction it departs from the law within a few payments. Repeated opportunities suffice to explain the renewal."
- `renewal.md`, Theorem paragraph. Replace "The ordinary process with the [specified association and splitting instructions](design.md) has the same capability." with: "The ordinary process with the specified association and splitting instructions has a capability of the same kind under its own draw. Its parts agree with the law's only on the registered construction."
- `outputs.md`, end of "An ordinary process can make these releases", after "...no transmission theorem for a varying earlier answer.", add: "Off the registered paths the comparison rule departs from the law at once: after three doubles of the original eight the law keeps the last two original names coupled to two issues, and the rule separates them."

**F2, Narrowing (claim 7; correction to a reported review result): the seed-control change.**
- `prices.md`, paragraph "Review caught an off-path issue...". Replace "Review caught an off-path issue in an early draft of the ordinary comparison. The original eight shortened by one double is still the original group. A second double there cannot start a link for an intact issued six. The check now tests (1,2), (3,4), (5,9), (6,21) from the seed, requiring the last original pair 7,8 separate and no pending link." with: "Review brought an early draft of the ordinary comparison into line with its registered definition. A second double of the original eight is not a double of an intact issued six, so it starts no link. On the path (1,2), (3,4), (5,9), (6,21) from the seed, the comparison rule now separates 7,8. The law itself keeps all 24 names in one complete part there (7 has 23 legal partners). The earlier draft with the seed link agreed with the law on this path; the registered rule does not. The path lies off the registered construction."
- `review/output.md`, third section. Replace "The former implementation installed an erroneous seed link and left one part of size 24." with: "The former implementation installed a seed link outside the registered definition and left one part of size 24. That is also what the law gives on this path, so the registered comparator departs from the law here."
- `decision.md`, "**Checks.**". Replace "an off-path initial-group condition in the simpler comparison" with "an implementation of the ordinary comparison that did not follow its registered definition off the construction (the registered rule departs from the law on that off-path history)". In "Corrections:", replace "an off-path condition in the ordinary control" with "brought the ordinary control into line with its registered definition; on that off-path history the registered control departs from the law". Because this changes a claim that has left its session, it belongs in `docs/CORRECTIONS.md` (verdict: Narrowing, judged against claim 7).

**F3, Not a block (claim 2): "almost surely" at four fresh names, but slowly.**
- `decision.md`, first bullet under Foundations. After "The last such use is refused on odd.", add: "The approach is slow. In a sampled run under the free draw (2000 histories, seed 7), 4% of even draws had still not paid a distinction after ten million payments. The fraction falls by a factor of about 0.59 for each tenfold increase in payments. The proof gives probability one but no useful rate."
- `four.md`, end of "Why an even draw almost surely exposes...": add "The bound gives probability one but no useful rate."

**F4, Not a block (claims 3 and 6): known tools should be cited once.**
The recurrence is the second Borel–Cantelli lemma for independent trials. Independence comes from the standard device of driving each part with its own sequence and choosing among parts by current size (as in time-change embeddings of urn processes). The direct-use bound is the subcritical branching argument: an expected offspring weight of at most 10/23 forces extinction. The permanent agreement uses a positive supermartingale, 2^(−W/(q−2)), with a gambler's-ruin exit bound. The records claim no novelty for these tools, but the program's rule asks for one citation each. Proposed sentence, at the end of `renewal.md`'s direct-use section: "The two probability steps are standard: the recurrence is the second Borel–Cantelli lemma for independent trials, and the extinction is the subcritical branching bound with mean offspring weight at most 10/23. What this adds is that the trials are actual released parts of one growth law."

**F5, Not a block (claim 4): scope of the four-output change.**
`four.md`, "Finite decision for arbitrary supplied binary inputs", after test 2, add: "On four old names this change affects only the two whole parity classes: no other table with full one-letter erasures contains a whole eight-word class. Its content for even blocks of size at least four inside larger rosters rests on the proof, through the claim-2 argument applied to each private piece, not on an exhaustive check."

## What I checked and how

**Engines (all my own code, exact rational prices).**
- `brute.py`: explicit sets of missing words on individually named names.
- `wt.py`: tables over the weights of exchangeable groups. Untouched slots of one issue, and the names of a symmetric start, are exchangeable, so a table depends only on each group's weight.
- `mdd.py`: a reduced, hash-consed decision diagram over group weights, ordered by birth, so equal tables are equal nodes.
- `brute_np.py`: full arrays on individually named names (no symmetry assumed), up to 24 names.

The weight tables agree with explicit word sets on 240 seeded random histories (`validate_wt.py`). The decision diagram agrees with explicit word sets on 180 histories (up to 12 names) and with weight tables on 80 histories of 8 payments (`validate_mdd.py`). Menus, degrees, eligible counts and the whole missing tables all agree.

**Claim 1 (exhaustive on the record).** `claim1.py`, original names pooled as one group. At q = 4 the first five payments cost 4/525 on both starts; all six cost **32/18375 on even and 0 on odd**. Before the last payment there are 14 eligible names; the two trial names have degrees 5, 5 on even and 1, 3 on odd. At q = 6, both cost 3/269192 (last price 2/23). At q = 8, both cost 256/37488825 (last price 16/187). At q = 10, both cost 200/43595937. Each value matches the authors' `facts.json` entry for the same quantity.

**Claim 2: proof read step by step, with the hypothesis each step uses.**
1. Two-filling identity. Opposite payer fillings give an ordinary quartet (weight 2) and equal fillings an exceptional quartet (weights 1, 3); a constant issue is excluded. Uses full one-letter erasures and q = 4.
2. Label equation (1). Uses the whole-class input and the proof's pairing.
3. Cases 1 to 5 preserve the description. Uses q = 4. My recursion does not use this description, so it is an independent test.
4. The union of variable families is one complete part (r ≥ 2 on both sides; r = 1 on even). Tested: all 288 differing parts reachable within 9 payments are complete on the drawing side, up to 20 names (`claim2_complete.py`).
5. Reducing pairs make up a fraction of at least 1/(2r) when c ≥ 12r. Cauchy–Schwarz plus sets of at most six names; uses step 4 and the weighting.
6. For c < 12r there is a prescribed reduction within three services, with chance at least C(12r+4, 2)^(−3). Uses cases 1 and 3.
7. The union is served infinitely often (chance c/N per draw, N growing by 2). Uses all names being eligible.
8. r never increases; at r = 1 a cross between sets is refused on odd. Uses case 4.
9. The pairing serves only the proof; growth receives none.
10. Reverse support inclusion. Tested: odd draw, even rival, D_n = 0 for every n ≤ 10.

The step that carries the conclusion is 6 plus 7: with probability one, a fixed positive chance recurs infinitely often. I found no gap.

**Claim 2: exact recursion** (`joint.py`, `claim23.py`). Draws are from even; D_n is the probability that some payment within n is refused on odd. The recursion folds parts that are identical on both sides and fully eligible into one counter. With folding turned off I get the same values for n ≤ 7, and no common part ever had partial eligibility.

D_1..D_5 = 0, D_6 = 64/24255 ≈ 0.0026, D_7 ≈ 0.0080, D_8 ≈ 0.0155, D_9 ≈ 0.0243, D_10 ≈ 0.0338, D_11 ≈ 0.0437.

**Claim 2: sampled tail** (`mc_state.py`, free draw, 2000 histories, seed 7). The fraction not yet distinguished at n = 10^2, 10^3, ..., 10^7 is 0.617, 0.357, 0.215, 0.133, 0.077, 0.043. That is a steady power law, about n^(−0.23). The differing part stays at 2 to 10 names throughout.

The rate the proof implies: at r = 1 the chance per three services is at least 120^(−3), and services number about (c/2)·ln n. That gives only n^(−ε) with ε near 10^(−7). The observed decay is far faster, so it is consistent with probability one; sampling alone could not separate it from a small positive limit, and the proof does.

**Claim 3: proof read step by step, and tested.**
1. A connected preparation with positive price on both starts. My version is (1,2),(3,4),(5,11), origin record (0,0),(0,0),(1,2). Its origin prices are 1, 1/28, 6/11 on both starts, product 3/154.
2. The tracked form (2) and its four updates. Tested on 40 seeded histories of 25 payments after that cut (seed 5, `claim3.py`), on both tables with the four.md bookkeeping. The form held at 1000 of 1000 steps. The check is not vacuous: it fails on a wrong parity offset and on keeping a doubled group tracked (`claim3_negative_control.py`).
3. Equal menus with at least three tracked groups. Equal at 967 of 967 steps. No refusals.
4. W gains q − 4 on a cross and q − 3 from a tracked to an untracked name, and loses at most q − 2 on a same-group hit. Re-derived from the update rules.
5. Bad-hit chance at most (q − 1)/(g − 1), which is at most 1/8 once W ≥ 41. Uses g ≥ W and the fact that all tracked names are partners.
6. Mean multiplier (7/8)·2^(−1/2) + 1/4 ≈ 0.87 < 1, and the exit bound follows. Arithmetic checked.

**Claim 3: a concrete agreement event and its probability.** The event: the three-payment prefix above; then 19 hits on tracked names with no double inside a tracked group; then W never below 41. Lower bound: 3/154 × ∏_{t<19} (10 + 2t)/(15 + 2t) × (1 − 2^(−2)) ≈ **3.7 × 10^(−4)**, on each start and on the coupled agreement. Per-hit bad chance is at most 5/(15 + 2t), since g ≥ 16 + 2t. The "forever" part rests on the supermartingale argument, whose ingredients I verified as above.

**Claim 3: finite separating test.** I followed the records' recipe: cross the two odd-sized tracked groups, then run simultaneous free-class tests per `products.md` (`claim3_separate.py`). From the cut this gives a 17-payment continuation that **even pays throughout and odd refuses only at its last payment**. From three later cuts (each after four more crosses) the same recipe separates in 28 to 29 payments. A breadth-first search from the cut found no separation within 4 payments (5689 distinct continuations); that is a capped search, not a negative. Exact D_n from four names at q = 6 is 0 for every n ≤ 7. Odd draw, even rival at q = 6: D_n = 0 for n ≤ 6.

**Claim 3: "on two originals even still exposes odd almost surely."** Exact D_5..D_8 at q = 6 are 0.0763, 0.1614, 0.2377, 0.3028 and rising. Two sampled checks, both stopped once the differing part exceeds 7 groups, so both are censored:
- (300 histories, seed 21) 102 refused and 198 stopped early. At four names, 292 of 300 stopped this way. At q = 4 only 1 of 300 did, and 265 were refused.
- A check of the proof's mechanism (`mc_pieces.py`, seed 31): while the rival remained possible there were always at least two historical pieces. 0 violations in 200 histories (cap 7) and in 100 (cap 10).

I read the merger argument: at most five mergers, and at least 2/N chance per draw of a merger or a refusal. It is sound. It is also slow, which the censoring reflects.

**Claim 4 (exhaustive on four marked names).** `claim4.py`, `claim4_decay.py`.
- Tables: 742 nonempty tables with full one-letter erasures (56 are stopped starts), in 67 classes under renaming and complement. Record laws are invariant under complementing a table, and the relabelling was verified against direct computation.
- Criterion: implemented from the statement in `four.md` (30 partition-and-lock choices), and checked against a direct per-pair implementation on 300 random pairs.
- Verdicts over all 550,564 ordered pairs: at q = 4, 336,321 directional positives and 262,970 two-sided positives. At q = 6 there is one more of the first and two more of the second, exactly the whole even/odd pairs.
- Finite test: exact record laws to depth 6 at q = 4 and depth 5 at q = 6. **No positive verdict lost its shared positive-probability prefix at any depth** (0 violations).
- Negative verdicts: 145,760 pairs are separated by depth 2. At q = 4, the remaining 68,483 fall by a median factor of 0.19 per payment, while positive pairs hold steady (median factor 1.00). At q = 6 the same depth shows less (median factor 0.92).

What this establishes: a positive verdict is never contradicted up to these depths, and the negative verdicts' masses fall. A finite prefix cannot establish either infinite statement.

**Claim 5 (exact, every competitor).** `claim5.py`.
- Entrance from the original eight: 1/162807321600 by name and 3/134596 by origins; the last pair costs 1/14 among 278 offers.
- E = 39–44 is a separate factor with missing weights exactly {2, 4}. The parts are 2, 6 and 24.
- All five orders share the 22-payment prefix price. At the trial cut the local parts are 2, 2, 2, 2, 6, 80, with 94 eligible names (3179 offers locally, 3456 including the 26 outside names).
- (41, 53): **1/3713** (origin 4/3713) on 0123 and 0321. **0** on 1023, 0132 and 1032, where the trial names' degrees are 1/79, 79/1 and 1/1, so both names stay alive. **1/4740** consecutive-global, 1/1185 by origins.
- Substitute (80, 86): 1/3713 with multiplier 25 on all five orders. After it, the trial costs 1/4067 (global 1/5146) on the two successful orders and 0 otherwise.
- The 23-payment local origin record is 4294967296/6497181091446782816892303483610593233664030625. The from-eight global origin record is 3/75376068347256613590386190092372752283709440000. The first four local origin payments cost 8/819.
- The joint releases 61–66 and 73–78 as separate {2, 4} sixes; its new issue 139–144 admits weights 1 to 5. The substitute releases neither.
- **Swap: the full named tables of 0123 and 0321 are different nodes before the joint and the identical node after it.** All five pre-trial tables are distinct.

These match `releases.json` and `replay/receipt.json` for the same quantities.

**Claim 6.** `claim6.py`.
- The general-r recipe of `outputs.md`, built at r = 1 and r = 2 from a separate six: every one of the 23r payments has exactly the tabulated T, c, multiplier and price 2/(T(c − 1)), in a complete part.
- Joint prices at r = 2: 1/14105 and 1/13671. Residual parts: E_0, 2r released sixes, 6r − 2 opposed pairs, and one part of 4 + 68r names.
- Swaps: at r = 1 a swap in either unit refuses at payment 23. At r = 2, swaps in units 0 and 1 refuse at payment 45 (the first joint) and swaps in units 2 and 3 at payment 46.
- First-touch bound: 60s / (C(24s, 2) + 24s(c − 24s)) = 5/(2c − 24s − 1) ≤ 5/(24s − 1). At the actual designation cuts the designated names lie in one complete part (c = 28 at s = 1, c = 52 at s = 2), giving 5/31 and 1/11. The expected weights per daughter, 5/31 and 2/11, are both below 5/23, so 10/23 per parent holds.
- Independence in the recurrence. What is independent is each registered daughter's projected local family sequence, given the parent's projected history; global timings are not. Competition from all parts changes only the timing: the next part is chosen by current eligible counts, and inside a part the conditional draw is that part's own law. Every part is served infinitely often, since ∏(1 − T/(N + 4i)) = 0. So (1 − p_r)^k holds for candidates indexed in registration order, as the records say.

**Claim 7.** `ordinary.py`, written from the last paragraph of `design.md` alone. Drivers: `claim7.py`, `claim7_kinds.py`, `claim7_small.py`, and `brute_np.py` for the seed control.
- On every registered path (5 orders, joint, substitute, substitute then joint), the linked rule agrees with the law's parts. Without links the first difference is at local payment 14 (global 20), as reported.
- Exhaustive search over origin histories from the original eight: every version first differs at payment 3, (1,2),(3,4),(5,6), whose origin-record price is 1/88. This includes the pre-review version that also links a double of six survivors of the original eight. The law keeps 20 names in one part there, because the remainder 7,8 stays coupled to two issues; the rule separates 7,8.
- On the authors' seed-control path the law gives one complete part of 24, checked in three engines. The registered rule gives 2 and 22.
- Free draw, 100 histories of 40 payments (seed 11): the linked rule differs in 63 histories (first difference at median payment 7), the unlinked rule in 66. Mostly the rule separates a two-name remainder that the law keeps coupled. A doubled group of any size couples its remainder to the new issue, not only an intact six, and such couplings nest. Less often, doubling a three-name group makes the law release the new issue as a separate six while the rule does not.

So, given its best chance, the rule is not a simpler general explanation. It reproduces the construction because it encodes the construction's two couplings. A rule that tracked the law further would have to re-derive the law's nested couplings.

**Summary sentences.**
- The two bold sentences of `decision.md` and the bold lines of the final report are supported within their stated scope: even rosters of at least four, the odd-or-constant family from four fresh names, and the stated draw and observation. "Almost surely" at four fresh names is correct but slow (F3).
- The ordinary-process sentences overstate (F1).
- The review's seed-control description is wrong about the law (F2).
- The known probability tools are uncited (F4).

## Not checked

- Six names exhaustively: not run. There are about 2 × 10^10 tables with full one-letter erasures on six names.
- Claim 4's infinite statements; only finite depths were run.
- Exact D_n beyond n = 11 (q = 4), n = 7 (q = 6, four names) and n = 8 (two names): not run, over the time budget.
- The r ≥ 3 constructions: not run.
- The review's 2,268 transition cases: not rerun.
- The K1–K3 checks of the five supplied inputs: not rerun.
- The advisor was not consulted; no point remained that I could not settle.

## Rerun

From `/home/jscul/p-vs-np-contact-first/research/ISSUE-SIZE-20261216-001/referee-R1`, with `P="prlimit --as=8589934592 ../../../.venv/bin/python -B"`. Outputs are in `out/`.

```sh
$P validate_wt.py; $P validate_mdd.py; $P claim1.py
$P claim23.py 4 4 0 1 11; $P claim23.py 4 4 1 0 10; $P claim2_complete.py 4 9
$P mc_state.py 4 4 2000 7; $P mc.py 4 4 200 100000 1
$P claim23.py 6 4 0 1 7; $P claim23.py 6 2 0 1 8; $P claim23.py 6 4 1 0 6
$P claim3.py 40 25 5 4; $P claim3_negative_control.py; $P claim3_separate.py
$P mc_cap.py 6 4 300 100000 7 21; $P mc_cap.py 6 2 300 100000 7 21; $P mc_pieces.py 200 400 7 31
for n in 2 3 4 5 6; do $P claim4.py 4 $n; done; for n in 2 3 4 5; do $P claim4.py 6 $n; done; $P claim4_decay.py
$P claim5.py; $P claim6.py; $P claim6.py swaps2
$P claim7.py 3; $P claim7_kinds.py; $P claim7_small.py; $P brute_np.py
```

The longest single runs are `claim23.py 4 4 0 1 11` (about 5 minutes), `claim23.py 6 4 0 1 7` (about 8 minutes), `claim23.py 6 2 0 1 8` (about 16 minutes) and `claim6.py` (about 6 minutes).
