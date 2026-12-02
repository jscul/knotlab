**Confirmed with fixes. No Block.** The independent replay matched every saved field in **11,680 rows across 36 panels**. N7’s central cover returns in every order with its own law kept. The four-law explanation covers 12 of the 20 refusals. For the other eight, six laws are necessary and sufficient to force an unheld triple from the starting stage and offer.

| Scope | Verdict | Evidence |
| --- | --- | --- |
| Strict covers under arm G, which retries offers | Zero returns by name or class | Four patterns at height two, 500 seeds each. P6 and F5 at height three, 40 each. |
| N7, a central law and six one-place changes | Central cover alone returns | 28/28 central holes and 0/172 other holes in each arm. |
| A244, a copier made by growth | Untested | No separate input meets a copier and leaves two copies. |
| G18, Comparing growth laws | Local effect established | Neighbouring laws change which additions pass. |

The replay rebuilt the stage, hole, pool, both schedules, gate and majority readings without study imports. It checked the independent gate against direct projection on all 256 stages with two slots per group. For G seeds 1–100, P6 gave **0 exact returns and 55 containments** against 0 and 11 for its founder. N7 gave **14 and 16** against 0 and 0. [Code](replay.py) · [Replay](replay.json) · [All counts by cover](counts.json)

**Next step:** Research directions — selected #1.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Correct the refill claims | 2/3 | 3/3 | Supply replacements and witnesses → delivered below | Selected · checked |
| 2 | More height-two G seeds | 0/3 | 3/3 | Test whether a strict target can end a run → none can | Alternative · deferred |

### Corrections

1. **Narrowing — N7 forcing.** In `decision.md` at “each wrong triple,” limit the four-law argument to offers changing two places. The lemma holds because setting its conclusion to 000 forces the other three distinctions to 111, violating a premise. For a representative three-place change, **0/12,341** four-premise choices and **0/123,410** five-premise choices force an unheld triple. Renaming covers the other seven. Six premises using two neighbouring covers suffice. All 64 correct subsets pass and stay unbound, all 192 correct single additions pass, and **0/1,280** wrong additions pass. At the six other holes, 24 of 42 compatible class members fail the gate. Each remaining member stays unbound with a particular extra offer admissible at every prefix. Neither arm can end there by name or class with the own law kept. [Certificates and order checks](forcing.json)

   “Fixed by the rest” describes the offer process. Each missing law still permits 000 with the other 48 laws present. The `zero` and `own` central controls are identical. Change “needs the hub law kept” to “guaranteed with the hub law kept” (1/28 returns without it, seed 126). Change “tower binds nothing” to “its prescribed upper majorities are free.” Its underlying knots bind. Qualify the sent summary, G18 checkpoint and lesson 12.3 likewise.

2. **Narrowing — the stop.** Clarify the README’s “each once.” G later kept a refusal in 255 runs. Suppressing retries lost 28 containments. B tried each offer at most once and exhausted the pool in 645/5,200 runs. Replace “maximal set” in the decision opening and G18 checkpoint with “no single eligible addition passes.” At every F5 hole all 27 laws together pass, while G stops with 14–18. Of 1,464 compatible hole/class-member pairs for the strict patterns at height two, 398 fail the gate and all 1,066 others admit another offer. The stopping rule precludes class return. The founder-alone obstruction was already known. [Terminal checks](gate_controls.json) · [Earlier copying study](../../COPY-COVER-20261202-001/decision.md)

3. **Narrowing — containment.** In the decision’s bias and STOP paragraphs, A346 and G18, bound the two-block claim to the tested conditions. Each seed selects the hole by remainder and shuffles the pool. The middle column retains the template’s offer eligibility with only the founder’s law constraining the gate.

   | Containments per 500 paired seeds | Founder | Eligibility matched | Full template |
   | --- | ---: | ---: | ---: |
   | P6, six laws | 43 | 42 | 256 |
   | S6, other six-law pattern | 44 | 47 | 312 |
   | F5, five laws | 21 | 16 | 16 |
   | C7, seven-law strict pattern | 11 | 10 | 86 |

   Every P6 and S6 hole gains over its founder. For C7’s holes with zero, one and two neighbours sharing two blocks, the counts are **1/72 vs 2/72**, **27/286 vs 9/286** and **58/142 vs 0/142**. F5 has no such neighbour. With eligibility fixed, keeping only those neighbours reproduced every full-template named result in 2,400 paired G runs. Removing them reproduced every local-only result. [Per-cover counts](counts.json) · [Matched eligibility](gate_controls.json) · [Neighbour removals](neighbours.json)

4. **Narrowing — strict stages and rates.** Replace “no strict refill under either” and “with a refill of another class” in the decision, its tower row and `docs/OBJECTS.md`. B returns F5’s class at seeds 136 and 500, both strict, neither by name. Foreign classes account for **19/19 P6, 19/19 S6 and 14/16 F5** strict stages. Only 13, 14 and 16 respectively have refills least on their own. F5 matches the founder’s final named set in all 500 pairs despite 172 different first offers. Replace “about two standard deviations” and “at founder-alone rates” with the paired least counts. P6, S6 and C7 together give 82 against 112, with 15 template-only and 45 founder-only. [Strict rows and paired counts](counts.json)

5. **Narrowing — copying and prior work.** Replace “neither copying rules … nor the gate alone carries a strict pattern” in the decision’s G18 and sent summaries. The earlier explicit copying rule carries all four supplied strict patterns through height three. The earlier laying rule already adds implied knots without changing allowed states. For direction 1’s “in the same slots” on intact N7, each two-place change implies its slots in two other covers. Each three-place change implies nine triples and repeats its slots in **zero** other covers. One refill supplies no round-by-round repetition or feedback under A333. [Earlier copying](../../COPY-COVER-20261202-001/decision.md) · [Laying rule, Lemma 2](../../TAKE-UP-20261202-001/proof.md) · [Twenty intact-stage checks](gate_controls.json)

**Not run:** All-order checks for strict patterns at height three, growth choosing its own hole or pool, two simultaneous holes, or copying a separately supplied pattern.

**Corrections:** Five narrowings. The recorded counts stand.  
**Goals:** G18, Comparing growth laws.  
**Assumptions:** A244 and A333 supply the interpretation. A346 supplies the test conditions.  
**Scaffolds:** Built stage, hole, blocks, retained law, pool and schedule. Arm B also reads the block majorities.
