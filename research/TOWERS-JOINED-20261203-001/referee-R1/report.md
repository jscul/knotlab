**Confirmed with fixes. No Block.** The gate, single-law counts, written-order probabilities and all 4,000 sample rows reproduce. Both proposed upper holdings work. The two towers described as spare can decide the upper top together. [Counts](counts.json)

| Scope | Verdict | Evidence |
| --- | --- | --- |
| Joined towers | Confirmed | Every stored scientific row reproduced |
| Interleaved upper holding | Confirmed | All 972 tower laws remain needed |
| Plain upper A and B | Confirmed | All 360 pattern laws reach O |
| G18 Comparing growth laws | Construction verified | Upper-pattern selection remains open |

**Single deletions at the upper top**, computed from the original tower distinctions. Holding counts include both levels.

| Separate P6² towers | Outside prefixes passing | Tower laws needed | Upper laws needed | Holding knots needed |
| --- | ---: | ---: | ---: | ---: |
| Three, one upper knot, prior result | 58/58 | 108/108 | 1/1 | 30/57 |
| Nine, P6 or S6 above | 177/177 each | 324/324 | 6/6 | 90/171 |
| 27, P6² above | 549/549 | 972/972 | 36/36 | 270/513 |
| 27, upper C held | 568/568 | 900/972 | 36/36 | 250/532 |

At nine the 81 spare knots are the anchors. At 27 the upper top was bound before its 19 holding births. **O = original upper C** needs 324 C-slot tower laws, 36 upper laws, 90 lower list knots and 10 upper list knots. Removing all 648 A/B-slot tower laws together preserves that equality. The original own-top check covered three towers. Every tower above retains 36/36 at its own top. The earlier three-tower fresh-pair control gives 0/108 at the upper top. [Deletions](law_counts.json)

S6² first fails at birth 14 on both (A[00], C[00], o) and (B[00], C[00], o). The tie o = C[00] appears at 19 in the hypothetical continuation. Both nine-tower upper patterns refuse the first further holding knot. The bottom-reading exclusion and the 19-birth holding were already known. [Gates](gate_counts.json) · [Prior proof](../../HELD-READING-20261203-001/referee-R1/proofs.md)

**Fixes**

| Verdict | Sentence and file | Change and evidence |
| --- | --- | --- |
| **Narrowing** | `decision.md` 23–26, 99–102, “the same pattern repeating” | The study writes the upper pattern again on one output per tower. Every allowed upper word therefore extends. Substitution shares whole blocks. P6 and S6 allow **126 and 130** output words despite matching deletion counts. All **84/84** first triples of outputs pass the gate. All have one-held proposal support, zero have held-pair support. [Comparison](interface_counts.json) |
| **Narrowing** | `decision.md` 18–19, 46–50, “costs … the towers at upper slots 9 and 14” | Either tower's 36 laws can be removed alone. **All 1,296** choices of one law from each together release the bound. These are the first and sixth B slots. [Witnesses](law_counts.json) |
| **Narrowing** | `chance.py` and `out/chance.json`, “rough upper estimate”. `decision.md` 61–73, “below about 10⁻⁴¹” | Keep log₁₀ **−84.9561, −72.7358, −69.0217, −62.3391** in table order for the prescribed next 19 accepted births beside one supplied P6². All 19 knots can come first under the one-held weighting, nine under the pair weighting. At one-held bias 0.3 the first-19 all-order probability is **at least 1.0845 × 18! × the written-order probability**. Remove the 40-birth estimate pending a bound over intervening histories. [Exact chances](chance_counts.json) |
| **Narrowing** | `decision.md` 29–31, “holds any reading” | No **new** distinction held either sign of the twelve tested readings. The four weightings reuse 1,000 seeds. Two stages reached three recipe knots. A planted 40-birth stage passed and held C. The sample has little power at the written recipe's scale. [Replay](sample_counts.json) |
| **Not a block** | `decision.md` 89–93, “about 1.1 × 10⁻⁵ … a birth” | For a first join of three of nine outputs at one-held bias 0.6, the chance is **1/88,200 per proposal** and **4/340,051 per accepted birth**. [Denominator](interface_counts.json) |

**Predictions.** With 103 interleaved holding births, all 139 upper prefixes pass the gate. The held-pair rule supports 116 of those births. The upper top needs **972/972** tower and **36/36** upper laws. O still needs **324/972** tower laws. Using A first in every pair restores all 972 but retains only **4/36** upper laws at the top. The best of 512 role choices on the original lists retain 26 towers. [Checks](prediction_counts.json)

Plain upper A and B distinctions give **360/360** pattern laws needed for O per assembly. One knot on three such outputs needs **1,080/1,080** for their original C readings. The one-held rule supports the full written order. This iterates at every prescribed finite depth. Parent-law deletion witnesses extend through intact children. A child-law deletion permits either sign of disagreement, and each of the nine C slots has a parent state where that disagreement breaks the equality. [Witnesses](plain_counts.json)

**Verification.** Fresh code rebuilt the knots, checked allowed words and used exact single-output composition for prefixes at 27. Factored deletions matched 48 whole-stage controls. All 76 birth probabilities and all 4,000 seeded histories were replayed. **Not run** — a full probability sum over orders or 40-birth placements, growth selecting an upper pattern, or a literal 81-tower simulation. [Recount](recount.py)

**Next step:** Research directions — No next action selected.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Upper-pattern selection | 2/3 | 2/3 | Compare patterns at a fixed weighting and horizon | Alternative · deferred |
| 2 | Weight the legal orders | 1/3 | 2/3 | Sum conditional products over accepted prefixes | Alternative · deferred |

**STOP.** The assigned finite checks are complete.

**Corrections:** Narrow repetition, deletion, chance and sample claims.  
**Goals:** G18 gains a checked written construction.  
**Assumptions:** A360's choice of lists affects the result.  
**Scaffolds:** Supplied towers, upper pattern, C-only reading, lists, birth order and weighting.
