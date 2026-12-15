# Is there a guard inside one part that lets depth accumulate?

**A guard can store depth, but free growth does not build one: the depth of dependent losses equals the depth of a
prepared nesting of doubles, and growth only spends it.** A loss that acts on a one-odd guard of n sixes (exactly one
odd, built by the record's physical recipe) has more later losses that each need it as n grows, about 0.03 per spectator
six: 2.08 and 1.73 on average at 64 groups under the two build orders (the referee's corrected counts). Laying the doubles
before the cross raises that to about 0.5 per spectator, and with two levels of doubles the losses form a tree three
generations deep (15, 9, 0.4 at 16 groups); past the prepared depth each next generation dies. Free histories reach parts
with 50 or more untouched sixes after birth 400, but over 320,000 free births the referee found no guard of four or more
sixes, only six of three. The record already bounds direct one-odd returns (they contract by at most 47/126), so a guard
does not rebuild itself.

[The question](context.md) · [Design](instrument.md) · [All results](results.md) · [Referee report](referee-R1/report.md)

**Intuition.** A one-odd guard is a stored decision: n groups that must share one odd value. Spending it, one cross,
releases the other groups each with a small chance to need it; preparing the groups first turns each into a smaller guard
of its own, so the loss tree branches once per level of preparation. The law lets a history hold depth that a later
growth can unfold, the way a folded structure unfolds, but it does not let growth fold it. In the literature's terms the
dependency tree is a branching process whose offspring law is set by the preparation level, supercritical inside the
prepared depth and extinct beyond it. This is an intuition, not evidence.

## Decision

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · fan-out on a one-odd guard | **Status:** Successful · refereed with fixes | Above one at 64 groups (2.08, 1.73); free histories reach the width |
| Local direction · depth from a guard | Stored, not grown | Generations follow the preparation's nesting and stop past it |
| Broader exploration · organization without supplied choices | Exhausted for this law and draw in this thread | Free growth makes no guard of four or more; direct returns contract (record) |
| G5, G17 and the north star | Capability gained, obstruction learned | Depth can be stored and unfolded; free growth neither stores nor rebuilds it |

**STOP** on question 3 under the existing law and draw in this thread. Settled: a loss on a wide one-odd guard has more
than one dependent loss on average, and a prepared nesting gives a tree as deep as the nesting; free growth makes no
guard of four or more sixes in the sample, and the record bounds direct returns. Open, for the law-change and survival
lines: whether another draw or law rebuilds levels as fast as growth spends them.

**Next step:** Research directions — none in this thread's line; the remaining directions are another line's

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Levels rebuilt against levels spent, by draw | 2/3 — Substantial | 2/3 — Testable | The chance that a released six has its three pairs doubled before its first cross, under service weight m^α and a partner draw favouring the same six → a ratio under one everywhere: this mechanism does not lift depth | Alternative · another line's (law changes) |
| 2 | Depth bounded by the log of width for lines through separated parts | 2/3 — Substantial | 2/3 — Testable | Extend the REBUILD-SPLITS charge past its listed tables to a prepared daughter → a bound, or a daughter with near-certain links | Alternative · another line's (survival) |
| 3 | Spare ways as survival | 2/3 — Substantial | 3/3 — Ready | As ranked at SINGLE-KEEPER | Alternative · another line's (survival) |

These are the advisor's directions (Fable 5.2, extra-high effort, at this close), in its order; its first ("prepare
before the cross", with its second step of three generations) is done above. It rated that step 2/3 at about 60% and a
self-rebuilding guard under 5%; the result matched the first and not the second. I follow its ranking. My checks:

1. Its claim that the first count's spectator tag and small-n counts were off held: the referee's complete counts are
   0.17, 0.19, 0.54 and 0.45, 0.90 and 1.15, 2.08 and 1.73.
2. Its prediction of 0.3 to 0.5 successors per prepared spectator held (about 0.53), and its reading "depth is stored and
   spent, not accumulated" is what the generations show.
3. Its free-growth check (guards, not just untouched sixes) was the referee's: six three-six guards and none larger in
   320,000 births.

**Corrections:** One, Not a block: my progress note said free growth reaches "the size the mechanism needs"; it reaches
parts with many untouched sixes, but the mechanism needs a one-odd guard, and none of four or more sixes appeared
([log](../../docs/CORRECTIONS.md)). The referee's count and tag fixes were taken in before publication.

**Goals:** G5 and G17 checkpoint (capability gained, obstruction learned); no goal change.

**Assumptions:** A611 records the prepared guard and its draws as this study's scaffolds.

**Scaffolds:** The hand-built guard (a sample in A347's sense, reachable from birth 35), the expansion order (both
tried), the choice of X_n's groups, the family-restricted draw (exact for first names, the referee notes), the first-use
window, the 10n horizon, the preparation levels and the seeds. The stored-depth result is about the law under these
choices; that free growth builds no wide guard is about this draw in the sample.
