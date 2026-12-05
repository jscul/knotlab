# Independent payment replay

The complete continuation was a bounded miss under the registered 9/10 existing-name weighting. All eight source locks and 768 accepted continuation births replayed. The 116 signed loss readings occurred at 59 births across all eight histories. Of these, 75 direct readings occurred at 51 births across all eight. No reading had both surviving original inputs and three strict restorations through Q. [Source replay](source_replay.json.gz) · [Continuation replay](later_replay_0_1_2_3_4_5_6_7.json.gz)

The audit binds design `480ae3c608120f307caa37cc31348b387b278c50`, code `3326d9ce261d3d8dd80feb9f83a74b0788b94cd3`, donors `e7901c38b6db53d7c8e4b4181c33341c5aa3dd1b`, sources `ffce4f21f5d5a473a8d9edc598561c3afd1c6fc2` and continuations `fc18fbfec51c7dc89f395eb28b792bc6d3f6120f`. It checked private source eligibility on all 15,926 entries from the physical formation receipt, and independently checked each supplied signed loss with SAT. It used a separate MiniSat22 whole-stage check, Glucose4 projections and an original-input census. Coverage of the physical candidate roster belongs to the separate physical referee. No new growth draws were used.

| Group | J and M birth | Last birth | First J refusal, real drawn pair | First M/D refusal, real drawn pair |
| --- | --- | --- | --- | --- |
| 0 | 31, 34 | 130 | Reached end | Omit D b58, (2,21) |
| 1 | 8, 10 | 106 | b41, (18,27) | Omit M b23, (13,27) |
| 2 | 19, 22 | 118 | b24, (23,33) | Omit D b46, (10,23) |
| 3 | 9, 23 | 119 | b35, (17,28) | Omit D b77, (0,10) |
| 4 | 12, 13 | 109 | b23, (18,27) | Reached end |
| 5 | 6, 11 | 107 | b88, (24,28) | Omit M b38, (18,28) |
| 6 | 13, 18 | 114 | Reached end | Reached end |
| 7 | 20, 31 | 127 | Reached end | Omit D b49, (11,23) |

All first refusals in the table were for payment. The J comparison required the actually drawn pair. Each older failed comparison had no paying pair at the indicated birth. At enrollment, 21 earlier J attempts in group 0 failed on the same physical b6, after J b5. The physical write `(16,22,27)` used `(22,27)`. Its mapped pair `(22,28)` was unavailable. Both fixed writes and every retained actual payer through M passed for each selected source.

At **group 6 b99**, `N=(11,42,45)` contains holder 45. The exact drawn pair `(42,45)` was shared by the physical history and every paid comparison, mapping to `(43,46)` in J. The reading `(0,1,45,10)` went from 16 to 14, losing `0111` and `1000`. Each sign kept 34 of 34 original inputs with 45 flipped. Omitting D or J strictly restored both words through Q. Omitting M left both words impossible.

At **group 1 b70**, `N=(1,19,38)` contains holder 38 and used `(1,19)`. The reading `(1,5,38,13)` went from 16 to 14, losing `0000` and `1111`. Each sign kept six of six original inputs. All three literal omissions restored both words. With the old exclusions on `Q=(1,5,9,13)` reimposed, omitting D still restored both target words. Independent real states `0x4233c0bc61d` and `0x43c483f438e2` had Q words `0010` and `1101`. The omit-M paid history had already stopped at b23 and the J paid history at b41.

At **group 4 b23**, the registered J comparison stopped when actual pair `(18,27)` was unavailable. A separate check on that same sealed prefix found that the one other held pair `(26,27)` would also fail. On the paid names it introduces `(18,26,28)`, which removes required `010` and `101` on `(15,26,27)`. The preceding paid states `0x141401ff` and `0x80199ff` supply those words. Both words are impossible after the candidate append. The paid history ended at the registered refusal.

The archived indirect b101 case passed the independent six-state comparison and kept all five original inputs per sign. It failed direct incidence because `N=(4,33,60)` does not contain holder 35. The growth adapter also regenerated that old stream to b122, reproducing 390 raw offers with their refusals, payers and clocks. The prospective outcome has no full paid three-cut use, so the six-state endpoint was exercised on the archived case. [Archived calibration](audit373.py)

| Scope | Verdict | Why |
| --- | --- | --- |
| Independent direct-use test | **Status:** Failed | No full direct case in eight histories |
| Fixed two-write comparison | Unresolved | Three lawful histories, no strict direct use |
| Native growth exploration | Known alternatives | Separate payment and restoration conditions |
| G6 Growth of emergent information | No demonstrated advance | Direct deeper use remains open |

**Next step:** Research directions — No next action selected

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Test the fixed comparison's payment limit | 2/3 — focused | 3/3 — exact | Pin equal `a,r` on three laws → recover the required missing words | Alternative · deferred |

The logical mechanism is elimination of fixed Boolean values. The two replacement knots force `b=g=1−a` whenever `a=r`. A later real knot `(b,g,c)` would then forbid `a=r` with `c=1−a`, removing two required mixed words on `(a,r,c)`. MiniSat confirmed the loss in smaller stages with five and seven paid names and in the group 4 prefix. This explains a limitation of this fixed comparison wherever that later real write occurs. It gives no prediction about direct restoration in other paid comparisons.

**Corrections:** None.

**Goals:** Evidence for G6 stays bounded to this test.

**Assumptions:** The donor filter, weighting, and chronological caps are inherited from the sealed design.

**Scaffolds:** Fixed M/D and J paid comparisons and the registered replacement readings.
