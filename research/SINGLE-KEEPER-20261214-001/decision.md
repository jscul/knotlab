# Is a single keeper one birth or several births jointly?

**Several births jointly, in two of the 17 keepers; but what grows is the number of spare ways to one loss, not the
history the loss needs.** In free histories under uniform first name then partner, two lost meetings come back only
when several earlier births of one closure are withheld together: births 738 and 836 at seed 80 (neither alone), and a
unique least set of nine at seed 81 (the referee's exhaustive search of 8,425 sets). In each case the loss stands if any
one of several ways is kept, so the history it actually needs is the rest: six of nine inside births, and at most eight
of 26. Counted by the births that start the withholding, the least is one at every size. Of the 17 keepers found, 13
were keepers only because their withheld growth included the losing birth itself. Two are a single earlier birth.

[The question](context.md) · [Design](instrument.md) · [All results](results.md) · [Referee report](referee-R1/report.md)

**Intuition.** A closure that grows by itself can come to hold one fact, one parity it can no longer take, in several
redundant ways; withholding one of them leaves the others, so the fact stays. More growth adds more ways to the same
one-bit fact, not more of the history that the fact depends on. In the literature's terms the loss is an "or" of its
supports, and the size of an "or" is not the depth of what it computes. This is an intuition, not evidence.

## Decision

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · one birth or several | **Status:** Successful · refereed | Several jointly at 9 and 26 inside births; one starting birth in every case |
| Local direction · least withheld sets at sampled losses | Exhausted | Both large cases settled exactly |
| Broader exploration · a history the loss needs that grows | Searching | Needed history 6 of 9, at most 8 of 26 |
| G5 and G17 | Obstruction learned | Growth adds redundant ways to a one-bit loss in this sample |

**STOP** on least withheld sets at the sampled losses. Settled: 2 and 9 births, exactly, with one starting birth each; 13 of
17 keepers were the losing birth. Open: whether the history a loss needs grows along a free history.

**Next step:** Research directions — #1 recommended (the advisor's top-ranked), awaiting go-ahead

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | The needed history at the first exclusion | 2/3 — Substantial | 3/3 — Ready | From the referee's exhaustive search, the inclusion-minimal working sets and the largest failing set; then for each first-name narrowing by inside growth in the corrected census, the least set of inside births (closed under issuers, holding the narrowing birth) that still narrows the closure; control: closure 189 of seed 80 should first narrow at 738 with a kept set of six → needed set at most 8 in all four windows (STOP: one bit, bounded cause, growing spare ways), or a largest value rising by window (price it exactly) | Recommended · awaiting go-ahead |
| 2 | Does an exclusion need an earlier exclusion nested in it? | 2/3 — Substantial | 2/3 — Testable | On #1's events whose needed set holds an earlier narrowing of a nested closure, withhold that closure's least set alone and see whether the outer closure allows both parities again → never more than one nested need (STOP), or two or more at a level rate (exact chance next) | Alternative · deferred |
| 3 | Excluding growths with no excluding part, exactly | 2/3 — Substantial | 3/3 — Ready | Extend the SELF-ORGANIZE referee's enumeration from five to eight inside births, keeping growths that exclude a parity while no part closed under issuers does → none at 6, 7, 8 (prove the bound), or a family at each size with its chance | Alternative · deferred |
| 4 | Spare ways as survival | 2/3 — Substantial | 3/3 — Ready | Least withheld set at 50, 100, 200, 400 own births after the exclusion; pay the last two own names together, with and without the working set → a kept change with a widening margin, or healed | Alternative · another line's (survival) |
| 5 | Service weight m^α on #1 | 2/3 — Substantial | 3/3 — Ready | #1's census at α in {0, ½, 1, 2} → no rise at any α | Alternative · another line's (law changes) |

These are the advisor's directions (Fable 5.2, extra-high effort, at this close), in its order; it gives #1 about 15% for
a needed set that rises, #2 about 20%, #3 about even. I follow its ranking. My checks:

1. Its point that the "1"s were the losing birth held: rerun without it, 13 of 17 keepers have no working set.
2. Its reading of seed 80 matches the referee's literal replays: the 17 working closed sets all contain both 738 and 836.
3. Its "at most 8 of 26" rests on the referee's 18-birth failing set; the exact largest failing set is #1's first step.

**Corrections:** Two, Not a block: my progress note said the cause behind one lost meeting grows with the closure (it is the
spare ways that grow; the needed history is bounded in the sample); and UNAIDED-CONTROL's "24 single keepers" included 13
keepers whose withheld growth contained the losing birth ([log](../../docs/CORRECTIONS.md)).

**Goals:** G5 and G17 checkpoint (obstruction learned); no goal change.

**Assumptions:** None new; the keeper test is A607 (closure under use added to its history).

**Scaffolds:** The census's keepers (A607), closure under use, the losing birth excluded from candidates (after the fix),
the referee's exhaustive search at seed 81. The finding is about these two events in 100 histories.
