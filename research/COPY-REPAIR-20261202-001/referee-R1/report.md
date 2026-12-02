**Confirmed with fixes. No Block.** Repair produced 13 covers that gained a named law and bound their own crossing with every law needed. All 13 had unchanged descendants one round later. Four also had changed descendants. The coordinator's existence question is answered. Eventual settling remains open. [Counts](counts.json)

| Scope | Verdict | Evidence |
| --- | --- | --- |
| Independent replay | Successful | All 920 round-two runs and 15 saved continuations matched |
| Repair after a refusal | Confirmed | A class strict through height three appeared at round three |
| Inheritance | One round observed | Every reader copied 9 of the 13 covers unchanged |
| G18 Comparing growth laws | Recursion unestablished | The rule supplies copying and repair |

**Next step:** STOP at the requested referee review.

| Direction | Payoff | Concreteness | First step and stop | Status |
| --- | --- | --- | --- | --- |
| Correct the summaries | 2/3 | 3/3 | Apply the findings below and verify the counts | For the record owner |

### Fixes

The summary locations are the [G18 checkpoint](../../../docs/RESEARCH_GOALS.md), [lesson 12.3](../../../publication/knotlab/INTUITIONS.md#123-whether-it-happens-again-one-pattern-up) and [A345's “Rests on it” sentence](../../../docs/ASSUMPTIONS.md#a345--the-repair-rules-offer-triggers-and-stops).

1. **Narrowing — round-two scope.** In the decision's opening, G18 and lesson 12.3, specify **760 of 920 runs**, from the 38 starts refused at round two. Of 7,020 covers, 3,200 differed from the cover read. Of these, 2,061 kept a repair law absent from the told start. Read alone, 13 were least binding (0.63%), 579 bound with a spare law and 1,469 were unbound. None of those 760 stages was strict. The full panel had 41 strict stages. Delete “at W_offer's rate or below” from the decision's G18 row. The earlier 165/2,000 counts founder seeds under a different schedule. [Recount](recount.json)

2. **Narrowing — the strict class.** Replace “never in a strict class that grows” in `decision.md` lines 6–7, 61 and 100–102, the sent summary, lesson 12.3 and A345 with “none of the 13 at round two.” Their seven classes all differed from their own start and had spare laws in their previously checked complete second layers. At round three, in the six-law founder class numbered 106, arm B, seed 7, **the parent that produced the unheld-slot class lost three copied laws and kept two repair offers**. At line 27, correct “one cover of 495” to **one of 40 in its stage**. That stage needed 16/253 laws at the top. The class supplied alone needed 216/216 and bound every crossing at height three, as the earlier referee found. Its occurrence by repair is new here. [Parent trace](replay_round3.json) · [Earlier review](../../COPY-COVER-20261202-001/referee-R1/report.md)

3. **Narrowing — the later rate.** Replace “4 new least covers among 414 it changed (1.0%, no rise)” at `decision.md` line 23. Of 495 covers in the 12 continuations from the 38 starts, 186 differed from the input. **Four of 151** with a kept repair law became newly least. The 414 counts readers outside the 81 reading an earlier least hit. Across all 15 continuations the repair denominator is 158. Selection for an earlier hit prevents a round-to-round rate inference. [Counts by sample](counts.json)

4. **Narrowing — the stop and inheritance.** Replace “met in both readings” and “feeding back has ended” in `decision.md` lines 8–9 and 60–62. Carry the one-round limit into G18, A345 and lesson 12.3. The 13 witnesses refute “only parts or unbound.” **71/81 reading knots** copied the same named slot triples. Every changed reader lost a copied law. The rule continued to read its output. The control starting from P6 less one law, arm B seed 6, copied 7/7 unchanged, then only 32/49. A244's copier made by growth and A333's upper relations serving as fresh input remain undemonstrated. [Lineages](replay_round3.json)

5. **Not a block — controls and labels.** Correct `decision.md` lines 31–37 and 131. In arm A the two seven-law controls and P6 less one law never triggered through round two. The all-27-law start triggered with zero offers. The four-law pattern with a disjoint fifth kept one round-one offer. In arm B, P6 less one law gained one law on seed 3, completing the known S6 class, strict through round three. The strict starts P6 and F5 never repaired. Founder-only arm A cannot trigger. In `README.md` lines 26–34 and `decision.md` lines 53, 95–96 and 110–111, distinguish founder covers (different on seeds **4, 7, 9, 10**) from least outcomes (rescanning **4, 7**, one pass **none**). A later cover counts as new only if it still holds a law absent from the told start. Just 47/49 counted in the seed-6 control above. [Controls](controls.json)

**What could have failed.** Lesson 12.3 should distinguish arm A's missing copy, including a birth that never met a held distinction, from arm B's unbound crossing in the current whole stage. Arm B left every crossing bound with spare laws in **61/80** least-start and **239/300** spare-start runs. Before repairs, the same copies bound every crossing for **1/8** and **15/30** starts. An intact locally binding copy suppresses both triggers. [Control readings](controls.json)

Of 160 parents with missing copies at round two, **zero** could reach any of the four catalogue classes with arm A's one addition. Only **eight** could with any number of additions, even before enforcing the gate or offer order. This checks all 1,080 named forms against the laws already copied and the permitted offers. The catalogue miss gives little evidence for retiring repair rules generally. An accepted addition was new by construction on these starts. Needing every law was the discriminating local test. [Eligibility](controls.json)

**How checked.** Separate code recounted the archive and rebuilt births, both repair schedules, local single-law deletion tests, whole-stage readings and parentage. Every saved non-timing run field matched. The registered `read_law_sat` agreed with the independent gate on 122 prefixes, including 37 refusals. No study script was imported. Timed pilots preceded the runs. [Rebuild](replay_rule.py) · [Comparisons](replay_compare.py) · [Gate checks](replay_validation.json)

**Not run:** Round three for the other 905 runs, round four, or a different parent repair order.  
**Corrections:** Four narrowings and the control and label fixes above.  
**Goals:** G18 retains the one-round inheritance finding.  
**Assumptions:** A244 and A333 stand. A345's result needs its round and sample specified.  
**Scaffolds:** The supplied block record, one-pass offers, birth order and arm-specific tests delimit the result.
