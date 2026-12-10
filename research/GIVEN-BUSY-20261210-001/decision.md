# How much does a set of later names still hide once the oldest busy names' word is known?

## Final report as sent

**One name that the set's word nearly fixes makes about half of the set's wide facts visible to four-name parts. What decides how much a name explains is how fully the set's word fixes it; age and knots add only a small, steady excess.**

- **The pilot measure was dropped.** Holding the word of any ten names sharing a knot with the set left it hiding little, busy old or not, because those names fix most of the set. The mean also counted facts that holding makes up. The frozen measure counts only the set's own refused words that small parts see once a word is held.
- **One name.** The busiest old name explains 0.26 to 0.74 of the set's facts beyond four-name parts (median 0.53, at least 0.30 on 15 of 16). The set's word fixes it almost fully (0.84 to 1.00 bit). On 12 of 16 histories this is more than any copy of one of the set's own names could explain.
- **The ruling quantity is how fully the set's word fixes the name.** Over about 100 names per history, the Spearman correlation of what a name explains with the bits it shares with the set is 0.78 to 0.97. The 243 names fixed above 0.9 bit explain a median 0.40, and the rest 0.03. The names fixed that fully are old and busy (95% older than the set) under every rule.
- **Given that, knots and age add a small, steady excess.** The partial correlations have a median of 0.15 for knots and 0.18 for age, positive within every band of fixed bits. They are larger beyond five-name parts.
- **Down to pairs.** Holding the old names the set fixes most brings about four fifths of its facts down to its pairs. The young and quiet orders do much less at matched bits and at matched names. On the referee's two histories, names chosen only by how fully the set fixes them do as well as the busy old ones.
- **A bound** (the stand-in advisor's lemma, checked by hand). What B's word explains beyond m-name parts is at most H_m − H_{m·|R_B|}. So one name explains at most H_m − H_{2m}, and E₂ = 0 at one name is forced on 7 of 16 histories.

Counts are under these growers' weighting at 9/10, on 16 fresh stored histories at 1,200 names, for names 100 to 115. Correlations are over the scanned names' stated mix. Computed and exact; refereed, confirmed with fixes. [Finding](finding.md) · [Frozen instrument](instrument.md) · [Referee](referee-R1/report.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · what one name's word explains of a set's wide facts | **Status:** Successful · computed, refereed (confirmed with fixes) | 16 histories, 1,602 single names, five orders; every number recomputed exactly where checked |
| Local direction · the old busy names as the set's reference | Mixed (frozen rule) | They explain the most because the set's word fixes them most; knots and age add a steady but small excess |
| Broader exploration · emergent information as what a set fixes outside itself | Continue | A set's wide facts are largely the values of a few outside names its word fixes. Whether that holds as the stage grows is G6's next question |
| G6 · growth of emergent information; G18 | Capability gained (G6: a bound and a reading of where a set's wide facts sit); G18 checkpoint (the names a set fixes are the oldest under every rule) | The set's facts beyond four-name parts are explained by single nearly fixed outside names, up to the lemma's bound |

**Next step:** Research directions. The coordinator picks. #1 is my recommendation and the stand-in advisor's.

Ratings use the owner's grading: Payoff is the raw value of a positive answer, Concreteness the chance of reaching an answer.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Does a set's hidden information grow as it fixes the same few old names? (G6) | 3/3 | 2/3 | Time A_7000004 at 300 and 600 names: H₂ to H₈ (from R alone), and i, E₂ and E₄ for the four names S's word fixes most at each size and for the four fixed most at 1,200. If at most 10 minutes a history, run 8 law-A and 4 walk-law histories at 150, 300 and 600 names (about 30 minutes on 8 processes). → **Yes** if the four explain at least 0.85 of H₄ from 300 names on, on at least 9 of 12, and each doubling's gain in H₄ over its gain in i stays within ×1.5 on at least 8 of 12. A steady rate would explain the level-and-locality study's shrinking gains. **No** if the share is below 0.6 at 300 or 600 on at least 6. Three doublings give weak power | Alternative · deferred |
| 2 | How a set's facts split by width, and how close names come to the bound (G6) | 2/3 | 3/3 | Time H₂ to H₁₆ on A_7000004 from R alone (12,870 eight-name parts). Add E₄ for S's own 16 names, greedy sets of 2 to 6 of them, and 100 equal-weight sign choices, all without the solver; then all 16 histories → report the width split and each scanned name against H₄ − H₈. "The names are the width profile" if names fixed above 0.9 bit sit within 0.1·H₄ of their bound on at least 75% (advisor's credence 0.35). "Outside names compress" if busy old reaches 0.95·H₄ with at most half the words of the best own-name set on at least 10 of 16 (0.5) | Alternative · deferred |
| 3 | Which outside names a set fixes, law by law (G18) | 2/3 | 3/3 | Greedy explaining set on A_7000004 from 40 candidates: the scan's top 20 and the 20 busiest old names. Add names until E₄ reaches 0.95·H₄, then until E₂ reaches 0.8·H₂ (cap 256 words), recording birth, knots, knots with S and steps apart from S. Deletion overlap against a deletion matched on knots with S and birth. If at most 15 minutes, all 16 → stop when the four rules agree on at least 3 of 4, or their medians separate | Alternative · deferred |
| 4 | The fewest names that bring a set's facts down to pairs, where steps apart take many values (G1) | 3/3 | 1/3 | On a radius-6 patch of the six-regular weave, rings of radius 1, 2, 3 (6, 12, 18 names): least B with E₂ = H₂ by greedy search (cap 2¹⁴ words); time radius 3 first → stop if B's size does not grow with the ring; if it does, repeat on law-A sets of 6, 12, 18. Low odds: greedy may not find the least set, the cost grows exponentially in B, and the patch's free border adds facts | Alternative · deferred |
| 5 | Leftovers, as one | 1/3 | 3/3 | Near young without busy young's names; orders sorted by single-name i within each class; matching on the least informative word of B; E₂ at 3 to 5 bits on histories every order reaches; old against young at i above 0.9 under equal weight over all names → after the table | Alternative · deferred |

These directions are from a stand-in advisor, Opus 5.5 at maximum effort; Fable 5.2 and 5.1 were at their usage limit, and John has used Opus 5.5 at maximum as the advisor before. My checks:
- **#1 is reworded** from "its four busiest old names" to "the four names S's word fixes most", with the busiest old names as one arm. The referee's order by i alone matched or beat busy old on its two histories.
- **#1's premise holds in the record.** The lemma bounds a name's share by H₄ − H₈, which is unread; #1's first step reads it.
- **#2's cost** is from R alone, so no solver is needed. Its first step is part of #1's.
- **#3 is partly done.** The referee's equal-weight count on 2 histories (20 of 25 and 22 of 24 nearly fixed names old) leans "the oldest under every law". The walk law's busiest names hold more knots with S, so its incidence differs.
- **#4 links to G1** only as a tool: on these growers the busy names keep the explaining set small whatever steps apart say. This is consistent with the level-and-locality obstruction.
- **Where I differ.** None in order.

**An intuition, not evidence** (the stand-in advisor's; the literature's terms, from memory). Holding B is a nondeterministic check: B's word is the certificate, and S's m-name parts are the checks. E_m(B) = H_m exactly when R is covered by |R_B| pieces, each fixed by its own m-name parts. For single names (m = 1) the pieces are products, and the least cover is the literature's rectangle cover of nondeterministic communication. For pairs a classical theorem gives the exact form: a word set is fixed by its pairs exactly when it is closed under the three-word majority (the bijunctive relations of Schaefer's theorem). So E₂(B) counts refused majority votes that need words from two of B's classes. The lemma is this setting's trade between certificate size and check width. Cheapest test: #2's own-name certificates against busy old.

**Corrections:** none. The pilot's ten-name measure was dropped before the freeze. The referee's and advisor's fixes are applied in the finding before publication.

**Goals:** G6 moved (a bound, and where a set's facts beyond four-name parts sit: in single outside names its word nearly fixes); G18 checkpoint (the names a set fixes most are the oldest under all four rules).
**Assumptions:** One new scaffold entry, A493 (holding a word, the union form, four names as the main width, the scan's mix, the cap).

**Scaffolds:**
- **Inherited:** the growers; 1,200 names; S as names 100 to 115; support bits with equal weight on words.
- **Holding a word as the operation.**
- **The union form, with four names as the main width.** Tested at five names by the referee: the excess for knots and age grows there, and its sign stays.
- **i as the matching count.** Tested at matched names: the contrast holds.
- **The scanned names and orders.** Tested by the referee's order by i alone: names chosen by i do as well, so the busy old result is about i, not about the order's choice.
- **The cap of 128 words.** It biases the last-point read only.

The model replaces none of these yet. The width and the cap would go if the whole split by width (#2) were read.

**Advisor:** The stand-in advisor (Opus 5.5) found the pilot's mixing (the identity hidden(b) = H + i(b) − seen(b)), gave the union form, the single-name scan and the predictions before the freeze, and at the close gave the bound lemma, the copy bound and the directions. [Hivemind](../../docs/ADVISOR_HIVEMIND.md)
