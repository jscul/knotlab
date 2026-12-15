**Confirmed with fixes.** A jointly allowed birth can issue a name used by another jointly allowed birth, and its payment can enable that next permission with both queried names still unpaid. Seed 120 gives a witness in 27 histories where the gate itself was paid. The hand example's level-three pair also has the reported truth table, but already has it before the preceding payment. At level four, a different example counts exactly the histories where its two names survive. These mechanisms give different meanings to a recorded level.

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · repeated permissions | **Status:** Successful for the named readings | Complete fixed truth tables and rival controls |
| Local direction · fixed paying rule | Continue as a controlled comparison | A rival change can remove the effect |
| Broader exploration · choices under free growth | Unresolved | The supplied rule consults all matched histories |
| Long-term goals · G5 Dynamics and G18 Comparing growth laws | Capability gained | Earlier payments can change which surviving names may meet |

**Next step:** Research directions — No next action selected. **STOP** at the independent referee brief.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Repeat an enabling payment on the same history | 2/3 | 3/3 | Require successive gates to use a name from the preceding actual gate and lose permission under its rival with both names unpaid → first longer chain or declared search exhausted | Alternative · deferred |
| 2 | Bring in another independent contribution | 2/3 | 2/3 | Supply a legal additional gadget → its new choice changes a reading with the earlier gate values held fixed | Alternative · deferred |

The first direction would establish how many successive permissions need the preceding payments. The controls below give it a concrete test. The second asks whether the amount of information can grow. The study records a failed four-gadget construction.

**Corrections:** Narrowing for the causal interpretation of the hand and automatic levels, the eight-level success rate, and the population from which candidates were selected.  
**Goals:** G5 and G18 bear on this comparison. The referee made no change to either goal.  
**Assumptions:** The information bound concerns the selected readings for a fixed construction and seed.  
**Scaffolds:** Gadget preparation, matched names, selective payment, rival rule, and choice of the next gate. The referee varied both the rival and whether it was paid unconditionally.

### What the fixed permissions say

Each gadget has two contributions, each grown in way A or B. Its first gate is legal exactly when at least one contribution took A. Every count below gives one vote to each raw A/B history. A legal pair has two unpaid names and two missing words that differ on exactly those names. A missing word on the unpaid names has no filling of the paid names that satisfies the eight-place primitive. [Incidence replay and per-history answers](fixed_incidence.json)

| Reading at the specified stage | Legal exactly when | Legal | Both unpaid but refused | A name already spent |
| --- | --- | ---: | ---: | ---: |
| Two gadgets, (20,219) | G2 and not G1 | 3 | 13 | 0 |
| Two gadgets, (26,219) | not G1 | 4 | 12 | 0 |
| Three gadgets, each of G1, G2, G3 | Either contribution in its own pair took A | 48 | 16 | 0 |
| Q = (20,327), after G3 | G2 and not G1 | 12 | 52 | 0 |
| R = (328,36), after Q | G3 and Q | 9 | 27 | 28 |
| (36,37), after R | G2 and not R | 39 | 0 | 25 |
| (330,38), after R | Neither G1 nor R | 7 | 57 | 0 |

**The negative reading at level two.** Name 219 is issued in every history. In every history that accepts (20,219) or (26,219), G1's rival issued 219. Which pair issued it changes its legal partners. When G1 was paid, every missing word after the two specified payments has parity on 219–224 equal to the sum modulo two of letters 8 and 14. Flipping 219 with 20 or 26 violates that equation. Where G1's rival was paid, a different equation holds, and explicit missing words witness the positive entries. The law thus enforces the resulting permission even though the comparison supplies which birth to pay. [Parity derivation and witnesses](parity.md)

Two interventions preserve the level-one truth values and leave both target pairs unpaid. Substituting (124,125) for the first rival makes both pairs illegal in all 16 histories. Keeping the original rival (22,23) and paying it in every history makes (20,219) read G2 alone and (26,219) legal throughout. All substituted payments were legal. Holding the full continuation common by always paying both original rivals gives the same answers as the second control. [Interventions](fixed_incidence.json)

For these completed gadgets, the matched missing words with a contribution grown in way B are a subset of those with it grown in way A. Each common payment tests both permitted old assignments to its paid pair. This operation preserves inclusion. An existing two-word witness therefore survives a change from B to A on any common legal continuation. The two displayed readings lose a witness on such a change. This proves the common-sequence exclusion for these gadgets and their fixed matching. [Proof of inclusion](parity.md)

**Timing at levels three and four.** All 64 values for R are identical immediately before and after paying Q. Substituting Q's rival (334,335) in every history also gives those same 64 values. R uses a name issued at G1 and a name that existed before G1. After Q, (327,328) does acquire the reading “G3 and not Q” because Q spends 327 wherever it is paid. The fresh-name pair (20,345) reads “G2 and not Q” with 36 legal histories, 16 refusals with both names unpaid and 12 with 20 spent. [Before, after, and always-rival comparisons](payment_effect.json)

All 25 refusals of (36,37) after R have a direct explanation. The G2 rival spends both names in 16 histories and R spends 36 in nine more. The pair meets in all 39 remaining histories. The alternative (330,38) provides stronger evidence that paying R can change a permission. It goes from 16 legal histories to seven, with both names still unpaid throughout. Paying R's rival in every history instead preserves all 16 permissions. A separate parity certificate explains the 27 refusals of R with both names unpaid and gives explicit witnesses for its nine acceptances. [Payment comparisons](payment_effect.json) · [Three-gadget parity certificate](parity_three.md)

### What repeats under the automatic rule

After three initial gates, the algorithm applies the same selection test and makes one paid birth per history per added level. It evaluates permission across a prepared family of 64 histories, identifies a function of the newest gate and one earlier gate, and uses the seed to choose a representative pair and a rival. The two arguments must each matter on the gate combinations that occur. Earlier gates can satisfy relations among themselves. For example, R implies G2, so the fixed histories never test the combination G2 false and R true. The observed reading establishes neither a unique expression nor a minimum number of payments needed to realize it. [Study's selection rule](../code/auto.py)

| Rival policy | Seeds, equal weight per seed | Further levels requested | Built at least one | Reached the requested count |
| --- | --- | ---: | ---: | ---: |
| Two names from one eligible six | 1–8 | 6 | 8/8 | 6/8 |
| Two names from one eligible six | 101–120 | 8 | 20/20 | 9/20 |
| Any eligible pair | 1–5 | 6 | 2/5 | 0/5 |
| Any eligible pair | 101–120 | 8 | 3/20 | 0/20 |
| Two names from one eligible six, next gate must be unpaid in all histories | 101–120 | 8 | 20/20 | 0/20 |

The eligible sixes are the designated starting six and the sixes issued by previous gate payments. The broader rival policy also has eligibility restrictions. On seeds 101–120, 11/20 reached at least seven further levels under the one-six policy. The eight-level cap was reached by less than half. These are frequencies under specified seed and selection rules. [Restricted-rival runs](../results/auto_ref_inside_live0_101_121_8.json) · [Broader-rival runs](../results/auto_ref_any_live0_101_121_8.json)

I changed just the immediately preceding payment, paying its saved rival in all histories, for each of the 107 added readings across those 20 restricted-rival runs. A reading changed in at least one history in **74/107** cases. In **32/107** there was a change with both tested names still unpaid under both policies. **28/107** selected pairs used a name from the immediately preceding six. Each of the nine eight-level runs contained at least one reading that survived the intervention in all 64 histories. Seed 105 had seven consecutive readings that changed, then an eighth that survived. These are comparisons against the particular saved rival. An unchanged answer under that intervention alone does not establish invariance under every legal rival. [Per-payment controls for both policies](preceding_payment.json)

**A product of the gate itself.** In seed 120 of the original one-six comparison, (20,333) reads G2 and G3. The next gate H = (34,335) reads G1 and that answer, so H is paid in the 27 histories with all three level-one gates true. H issues 351 in each of those histories. The next pair (334,351) has both names unpaid and is legal in all 27. Paying H's rival (339,342) there issues the same six, leaves both names unpaid, and refuses (334,351) in every one of the 27. Across all 64 histories the pair reads “not G3, or H” and accepts 43. A literal replay confirms the switch on the all-A history and gives the same refusal under both payments on AABBAA. [Saved seed and gate tables](../results/auto_ref_inside_live0_101_121_8.json) · [All 64 interventions](preceding_payment.json) · [Literal controls](literal_seed_120.json)

**A fresh name can also come from the rival.** In seed 113 of the all-histories-unpaid comparison, (339,20) reads G2 and not G3. Call that answer P. The next pair (14,345) reads G1 and not P. Each pair uses a name from the immediately preceding six. Forcing the preceding rival changes 36 of the first pair's answers and nine of the second pair's answers with both tested names unpaid. Yet the first pair is accepted only when G3's rival issued 339, and the second only when P's rival issued 345. The gate payments in those comparisons *remove* permission. The next recorded reading in this run survives the intervention in all 64 histories. [Saved seed and gate tables](../results/auto_ref_inside_live1_101_121_8.json) · [Intervention by gate](preceding_payment.json) · [Literal controls on all eight gate settings](literal_seed_113.json)

Counting each added gate once per saved run across all five sets of seeds gives 195 readings. Of these, 66 use a name issued immediately beforehand. In 13 of those 66, the next pair is legal in some history where the **gate itself** issued that name. Six of the 13 have a history where paying the rival instead removes that permission. No saved run has two consecutive added readings that each pass even the 13-of-66 test. This is the limit of the evidence for repeated use of products from actual gate payments. [Issuer and rival comparison for every reading](preceding_payment.json)

Under that additional restriction, all 20 seeds started, one reached five further levels, and none reached six. Of 39 selected readings, 32 changed under the preceding-rival intervention with both names unpaid in at least one changed history. Twenty-five of the 39 used a name issued immediately beforehand. This comparison measures how much of the original depth persists when prior spending cannot disqualify a queried pair. [Independent replay](auto_replay.json)

The original implementation starts its survey with names unpaid in the all-A history and considers one representative per pair of name groups with matching menu membership across histories. Other histories can still use names spent in all-A. Counting all physical pairs outside the contributions at the end of the two hand tapes finds 18 and 130 nonconstant pairs respectively omitted by that initial roster, including (7,8) in both cases. The additional comparison restricts the roster to names unpaid in every history. Candidate counts and seeded choices refer to the specified representative rule. [Survey implementation](../code/depth.py) · [Full-roster comparison](fixed_incidence.json)

The implementation also uses the *first* smallest set of earlier gates that determines a reading. Several sets of the same size may work. Of the 11 restricted-rival seeds in 101–120 that stopped before eight, six still had a candidate on the union of unpaid names under the original tie rule. All 11 had a candidate on the all-A roster if an equally small set including the newest gate was admitted. Conversely, six of the nine runs that hit the cap still had a candidate under the original rule. These counts concern candidate availability at the stopping point. In 7/107 selected readings both gates named by the implemented test were above level one. [Independent candidate counts and alternatives](auto_replay.json)

**Information.** Fix the seed and the rule. All eight triples (G1,G2,G3) occur. Each later selected reading is a function of earlier gates by its selection test, so induction makes it a function of this triple. There are at most 256 Boolean functions on those eight settings. The construction can add payments and change permissions without adding a fourth independent input to its selected readings. The full history retains more information. For instance, (75,87) remains unpaid in both the all-A three-gadget history and the history with only the first contribution switched to B. All three gates are true in both, yet this pair meets only in the first. [Full-roster replay and private-name control](fixed_incidence.json)

### Independent coverage

The literal replay started at names 1–8, admitted the two constant words and all odd-weight words, joined a new copy at each paid pair, and quantified the two paid names away. Every one of the 592 payments on the two-gadget histories and 3,712 on the three-gadget histories was checked before execution, including each private choice and every gate or rival actually paid. The literal solver compared all 14 stored representative pairs after G2 on the two-gadget tape, all 33 after Q on the three-gadget tape and all 52 after R. It made 14,906 checks of missing words against the unprojected primitive clauses. All fixed rivals were legal in every history at their specified payment. One additional literal history from each of the eight gate settings confirmed R's reading both before Q and with Q's rival paid everywhere. [Literal replay script](literal_births.py) · [16 histories](literal_two_gadgets.json) · [64 histories](literal_three_gadgets.json) · [Q intervention](literal_before_q.json)

The second check reconstructed the incidences from the primitive copies, using earlier referee code independent of the study's main engine. It checked the fixed payments, complete final menus, and the interventions reported above. Across the original four sets of seeds and the additional all-histories-unpaid comparison, it independently replayed 73 runs. It reproduced all 219 initial permissions as the three expected two-input rules, all 195 additional gate readings, the recorded candidate counts, and each selected pair's membership in its recorded class. No study module was imported. Automatic histories were checked with incidence, while the exhaustive literal replays cover the two hand tapes. The four-gadget attempt, free-growth frequencies, branches with new inputs, and unbounded depth were outside this review. [Fixed incidence script](fixed_incidence.py) · [Hand payment controls](payment_effect.py) · [Automatic payment controls](preceding_payment.py) · [Automatic replay](auto_replay.py)

As a separate implementation check, reproducing the exact seeded draws required the study engine's order of names. The draw audit used the earlier KEPT-CHANGES referee implementation for this ordering and checked its menu membership against the independent incidence computation. It reproduced all saved draws. [Seeded draw audit](auto_rng.py) · [Results](auto_rng.json)

The authors' second engine produced the same two-gadget gate values, rule tables and class counts under the all-histories-unpaid restriction. It chose different representatives for two classes. Its three-gadget run ended with a memory error. The complete 64-history literal and incidence checks reported here used separate implementations. There was no decision note at review time. [Two-gadget second-engine output](../results/levels_law3_g2_g2_two_gates_live.json) · [Three-gadget run log](../results/levels_law3_g3_four_memoryerror.out)
