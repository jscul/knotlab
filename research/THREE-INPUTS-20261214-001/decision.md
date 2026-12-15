# Can one later permission need three contributions?

**Yes, and any number: for every *k* there is a legal order in which one later birth is refused only when all *k*
separately grown contributions took the second way.** Each contribution is then decisive: with the others all on the
second way, switching any one of them back makes the birth legal. Matched histories share every later birth and every
unpaid name. The construction was checked on two engines for *k* = 3 to 12 (4,096 histories at 12), replayed literally
from the eight-place primitive by the referee for *k* = 3 to 6, and proved by the referee for every *k*. It costs five
births per contribution. The rule stays monotone, as the previous study proved it must, and it carries one bit. A
deeper monotone rule also occurs: with four contributions a birth is legal exactly when (the first or the second is on
the first way) and (the third or the fourth is), each contribution decisive at 3 of the 8 settings of the others, and the
referee found a birth legal only when three contributions all took the first way (both replayed literally). Random
common births never produced joint control in 349 trials; the constructions reach it by making every other block of the
part allow one parity only.

[The question](context.md) · [Design](instrument.md) · [All results](results.md) ·
[Referee report](referee-R1/report.md) · [The proof](referee-R1/parity_proof.md)

## What was found

* **The mechanism** (read off the previous study's two-contribution witness). A contribution grown the second way and
  paid out at both its outward names allows only one parity ("narrows"); grown the first way it allows both. The probe's
  two names sit in one join's closure, whose probe two-flip exists only at even parity. When every other group of the
  part is held at odd parity, the part's total forces the closure odd and the probe's names fall into different parts.
  One contribution still allowing both parities absorbs the difference.
* **Every *k*.** Before the probe there have been 9*k* − 4 births, so the total parity is *k* mod 2; the *k* − 2 spare
  pairs and *k* − 1 narrowed joins are odd, each second-way contribution is odd, and 3*k* − 3 odd groups leave the
  closure odd at all-B (the referee's proof). Under a variation in which neither way narrows, the effect disappears for
  every *k* tested, as the proof says.
* **What the choices did.** All 24 join pairings and probe choices work at *k* = 3, with the seed's spare names paid or
  not; issuing four contributions from all four seed births fails (a region of the seed separates); leaving out one
  narrowing birth of another join makes the probe legal everywhere. The rival check: in the all-first-way history,
  taking the probe rather than a legal rival removes a later pair, including one on a freshly issued name.
* **Prior work.** FREE-CAUSE ([cost/proof.md](../FREE-CAUSE-20261212-001/cost/proof.md)) already gives, for every
  *k*, a loss that occurs only when all *k* earlier decisions take one value, with the paid responses differing. What
  this study adds is the same along one shared sequence of births, where every later birth and unpaid name is matched
  (the advisor's pointer, after publication).
* **Not shown.** How often free growth makes joint control (the random search found none, but it shows only that the
  precondition, every other group narrowed, was not met under that weighting); a majority on a common sequence (none in
  the referee's 434,186 tests on one tape); organization that deepens by paying the jointly permitted birth and building
  on it.

**Intuition.** A permission held open by several independent histories stays open while any one of its keepers holds
on; the law can make the number of keepers as large as you like, but each keeper can only let go. In
the literature's terms the rules are monotone Boolean functions of the contributions, built here as an "or" of any
width and an "and" of two "or"s; a [monotone formula's](https://en.wikipedia.org/wiki/Circuit_complexity#Monotone_circuits)
depth is the next measure of organization to test. This is an intuition, not evidence.

**Update after the second referee check (R2).** Both of the advisor's tapes pass literal replay, and the referee built a
third: a birth legal only when three contributions all took the first way, an "and" of three. So a shared sequence of
births reads more than an "and" of two "or"s; a majority is still open.

## Decision

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · one permission needing *k* contributions | **Status:** Successful · refereed with fixes | Every *k* (proof), *k* = 3 to 12 on two engines, literal to 6 |
| Local direction · joint control on a common sequence | Continue | Width is unbounded; depth beyond "and of two ors" untested |
| Broader exploration · joint control under free growth | Searching | Random births never met the precondition |
| G5 Dynamics and G18 Comparing growth laws | Capability gained | One refusal can require arbitrarily many independent earlier choices |

**STOP** on the question as asked: three contributions can jointly control one birth, and so can any number. Open:
whether the rule can deepen (an "and" of three, a majority, or a second level built on a paid jointly permitted birth),
and how often free growth makes any of it. What would change this: a common-sequence pattern outside "or" and "and of
two ors" would extend it; a proof that none exists would bound organization on common sequences at depth two.

**Next step:** Research directions — #2 recommended, not started (awaiting the coordinator)

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | A catalogue of patterns at three inputs | 2/3 — Substantial | 3/3 — Ready | Classify every pair among the 20 monotone three-input rules on tapes from a small grammar (expand, join siblings, narrow, keep or pay spare pairs) → a majority or a three-fold "and", or the declared depth | Alternative · deferred |
| 2 | Paying the jointly permitted birth: does a second level add a third clause? | 2/3 — Substantial | 2/3 — Testable | Use a two-contribution witness as level one; build level two from names that meet only where its probe was legal → a pattern outside "and of two ors", or the declared list exhausted | Recommended · awaiting go-ahead |
| 3 | How often free growth narrows every other group of a part | 2/3 — Substantial | 3/3 — Ready | Under uniform name then partner, log at each cut the least number of groups allowing both parities per part → a rate at the declared sample | Alternative · deferred |
| 4 | Loss against renewal of a permission with *k* keepers | 2/3 — Substantial | 2/3 — Testable | Per part, count groups allowing both parities gained (each crossing birth issues one) against narrowings → the declared runs | Alternative · another line's (survival) |
| 5 | A law whose closures narrow at either value | 2/3 — Substantial | 2/3 — Testable | "Odd or weight four" at depth five → a closure narrow at both values, or none | Alternative · another line's (law changes) |

These are the advisor's directions (Fable 5.2, extra-high effort, at this close), with its ratings; it rates #2 at 3/3
if positive with about two chances in five, which weighs to 2/3, and it ranks the catalogue first. Its "every-*k* proof"
direction is left out: the referee's proof covers it. My checks:

1. The advisor's two predicted witnesses (the "or" with untouched sixes in the part, and the "and of two ors") both held
   on both engines in this close; the catalogue is the cheap test of its conjecture that nothing deeper occurs on a
   common sequence.
2. A common sequence fixes every later birth in every history, so it cannot pay a birth that is legal in only some of
   them; depth by building on a jointly permitted birth needs histories whose paid births differ, as PRODUCTIVE-CHOICES
   uses. That is why I recommend #2: it is the only direction that could show organization deepening rather than
   widening, which is the owner's question 3 ("can that repeat").
3. The random search's zero is not a rate: it shows the precondition was not met under its weighting (the advisor's
   point). #3 measures the precondition directly.
4. #4 and #5 belong to Codex's survival and law-change lines.

Where we differ: only in order. The advisor puts the catalogue first because it could change this study's claim; its
first step (the two witnesses) is done, so I put depth first.

**Corrections:** None. The referee's fixes (the four-seed failure counts, the scope of the search, the menus differing
across histories) were taken in before publication.

**Goals:** G5 and G18 checkpoint (capability gained); no goal change.

**Assumptions:** A601 records the construction's choices as this study's scaffolds.

**Scaffolds:** The prelude (which sixes are contributions, the seed's names 7 and 8 kept), the A/B variation, the join
cycle, the four-birth narrowing of the other joins, the probe's position, and for the search its weighting and caps.
Varied: join pairings and probe choice (24 of 24 work at *k* = 3), spare timing (all work), variation C (no effect, as the
proof predicts), one narrowing birth removed (no effect), all-seed issuance (fails). The existence of a *k*-contribution
permission is about the law: the tapes are legal orders, samples in A347's sense, and the proof covers every *k* of this
family. Its frequency under free growth is not known. The model is not expected to replace the construction; the open
question is whether free growth makes such orders on its own.
