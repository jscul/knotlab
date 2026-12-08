# Does the walk law keep more protected sets than law A?

## Final report as sent

**Yes for large sets, under both walks tried: at old-third chance 1/2 every short-walk history and 6 of 16 long-walk histories hold a protected set of eight or more names at name 500, against none of 16 law-A histories at 1/2 and none at 3/10, where law A writes about as many knots a name.** Old writes sit inside the largest sets in 65 and 21 of 160 rows against 1 of 460 under law A, and the walk's excess over a density yardstick grows with set size. The cause is not separated (where the third lies, how names are asked, how many old offers become writes). Computed, no reader; referee pending. [Finding](finding.md) · [Contract](contract.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · protected sets under two laws | **Status:** Successful (computed) · referee pending | Large sets under both walks, none under law A at two chances |
| Local direction · what keeps sets apart | Narrowed | Not density alone (the post hoc control), but locality is not isolated from the other differences |
| Broader exploration · frequency of patterns under one law | Open | A rate per name is the next question |
| G18 · comparing growth laws; G17 | Capability gained | First finite-size difference between the walk law and law A in the shape the recurrence theorem uses |

A *protected set* is a set of names, not the largest part, cut off from the rest by the two names of one held pair. [Glossary](../../publication/knotlab/INTUITIONS.md#glossary)

**What was measured (computed).** Six arms of 14 to 16 histories, read at names 250 and 500 (`analysis.json`); at 500: sets of eight or more names in 16 / 6 / 0 / 0 histories (short walk, long walk, law A at 1/2, law A at 3/10); median largest 13 / 6.5 / 3 / 6; at 9/10 median largest 3 and 2. Predictions P2, P3, P4 held; the advisor's P1 failed on its walk half (median one large set with two old writes, not three).

**Not shown.** The cause; joins inside kept sets; persistence beyond two reads; sets cut by other separators.

**Next step:** Research directions — selected: #1 (the coordinator's next pick was the rate; the advisor's leads change its content to a frequency per name).

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | The rate as a frequency: a positive share of names under the walk law, against finitely many under law A | 3/3 · a frequency per name, which the goals doc lacks (G17) | 2/3 · three lemmas to write for b < 1/3 | The lemmas (thinned indicators with exact chances; variance of order n; old writes a name bounded by 2b/(1 − 3b)); finite check: the share of names rooting each pattern of two to five writes against the product of exact chances → a proof ready for a referee with what blocks b ≥ 1/3 named, or a hole in lemma 1 or 2 | Selected · starting (the coordinator's direction 3, changed) |
| 2 | Each walk against a law A of its own density, then the cause on fixed stages | 2/3 · separates locality from density | 3/3 · existing growers | b = 0 as the instrument's control; law A at about 0.28 and 0.36; one arm drawing the third by partners whatever the pair; each b frozen on old writes a name from four pilot seeds → law A's counts follow old writes a name and each walk's excess is recorded by size, or both draws give one ending share | Alternative · deferred |
| 3 | What a protected set gives the rest: one ratio, no fact | 2/3 · the sealed set as a single number | 3/3 · a SAT check | On stored sets of four or more names, SAT that no word on the other names changes when the set is removed; each set's ratio → a failed assertion (report at once), else parts tied through two held pairs, stopping if none of three or more names takes more than one pair of words | Alternative · deferred |
| 4 | A weighting where kept sets hold old writes, then what is within them | 2/3 · kept sets that could hold a closing | 2/3 · a grid of growers | 16 histories at s ∈ {0.9, 1/2, 1/5} × b ∈ {0.2, 0.35, 0.5, 0.7}; sets of eight or more names with 0.2 old writes a name inside, graded by the exact conditions → none on 4 of 16 in any cell, or a closing inside a kept set | Alternative · deferred |
| 5 | Leftovers | 1/3 | 3/3 | Store members and root names; maximal sets; follow sets between reads | Alternative · deferred |

These directions and ratings are the advisor's (Fable 5.2, extra-high effort, reading the records); my check of each follows. **#1** replaces the coordinator's planned exact chances of the 132 planted writes: the advisor's reason checks out on the records (kept sets hold about 0.07 old writes a name against the planted pattern's 0.22, so that pattern lies far outside what runs reach), and a frequency per name answers what the goals doc says three times is missing; the lemma for b ≥ 1/3 is the open part. **#2** is the clean cause design. **#3** computes, as a side effect, the paid transfer the recurrence proof cites for a walk-law exterior. **#4** and **#5** follow. Where I differ: none on the order.

**Intuition, not evidence.** At b = 0 the walk law and law A are one law with nothing refused: each new knot is the child of a uniformly drawn knot, a random recursive tree, and the protected sets are exactly its fringe subtrees, n/(m(m+1)) of m names (the literature's fringe law, Aldous; the advisor citing from memory). A protected set gives the rest one number, the ratio of its states with the pair equal and unequal, and these ratios combine like a series–parallel network (along a chain of fresh births 1/2, 2/3, 3/5, 5/8, toward 0.618). Cheapest test: `fringe.py` on 16 histories at b = 0.

**Corrections:** One Narrowing, logged: I told the owner the long walk does not separate from the density control and that the effect is part density and part locality; on sets of eight or more names the long walk separates too (6 of 16 histories against 0 of 16), and the split into causes is not measured. [Corrections log](../../docs/CORRECTIONS.md)
**Goals:** G18 and G17 get this checkpoint (capability gained, computed).
**Assumptions:** A477 (the walk law) used, its stopping chance swapped (1/2 and 1/5). No new entry.
**Scaffolds:** The walk's stopping chance was swapped (1/2, 1/5): the large sets hold under both against law A, so at chance 1/2 they are about the walk-law class. The chance b was swapped (1/2, 9/10): at 9/10 sets stay small under both laws. The reading at names 250 and 500 and the cut by one held pair were not swapped.
**Advisor:** Fable 5.2 at the close (extra-high): it found the first draft's overclaims (the causal split, "the long walk does not separate", the largest set standing for all sets), gave the density yardstick and the directions above. [Hivemind](../../docs/ADVISOR_HIVEMIND.md)
