# Does the A454 law alone make depth-two joins ready?

## Final report as sent

**Not in these windows, and the archived joins could not have grown under it. Under the A454 law alone no ready depth-two join appeared at 40 checkpoints on four readings of three stored histories, and only 3 to 18 depth-one closings were credited per history (against 351 to 369 under the A461 weighting at the same base of 100).** The one pair of parts that an A454 close named (seen at four checkpoints) was refused at the first separation check; the referee ran the rest of the test on it and its joined reading has no state on the base alone. Every closing that built the archived depth-two and depth-three joins is illegal under A454, and so are 4 of their 7 fresh births on 47 originals. This is a small-window zero; the advisor's legal eight-birth construction was then planted and its last close is not ready (PLANT-WEAVE-JOIN-20261208-001). Computed; refereed, confirmed with fixes. [Finding](finding.md) · [Contract](preregistration.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · the A454 law alone against its own base | **Status:** Successful (computed) · refereed, confirmed with fixes | Legality settled; census and probe filled and reproduced; no ready close |
| Local direction · compounding under A454 | Open, with a lead | A by-hand legal construction should give a ready close; untested |
| Broader exploration · comparing laws on compounding | Narrowed | Were a ready close present, A454's equal slots would draw it a thousandfold more often per write; presence was 0 of 4 readings here against 4 of 5 under A461; the windows cannot rank the laws by draws |
| G18 · comparing growth laws; G17 | Obstruction learned | The archived joins are not A454 histories; A454's menu rarely names originals |

An *A454 move* is a fresh name on a pair held once, or a *close*: an old knot at a name with exactly two once-held partners and an odd count of three or more, joining those two partners. A *ready* write is READY-DEPTH-TWO's seven-step test (A471). [Glossary](../../publication/knotlab/INTUITIONS.md#glossary)

**What was measured (computed).**

| Reading | Closes read | Credited depth-one closings | Closes naming two live outputs (per checkpoint) | Ready closes |
|---|---:|---:|---|---:|
| A454 seed 0, base 100 | 289 | 3 | 0 | 0 |
| A454 seed 1, base 100 | 307 | 7 | 0 | 0 |
| A454 seed 2, base 100 | 293 | 13 | 0 | 0 |
| A454 seed 0, base 200 | 259 | 18 | 0 to 2 | 0 |

Legality of the archived upper births on the archived stage: 3 of 10 on 47 originals (births 3, 6, 7, all fresh) and 6 of 22 on 139; the closings 4, 8, 10 (and 14, 18, 20, 22) make two new held pairs, where an A454 close makes one. [Legality](legality.json)

**Per-write chance.** If a ready close were present, A454's equal slots would draw it with chance about 1/M per draw, about 1e-3 at a thousand names, against about 1e-6 per ready write under the A461 weighting at 9/10; this compares weights, not observed rates. The other thread's refereed result that lower old-third chances let depth-two joins form fits the same picture: the weighting sets the rate per write; whether ready writes are present is set by the menu.

**Not shown.** No proof either way about A454; four readings, widths to 1,150. Depth-one credits under A454 are rarer both because its closes rarely name base names (a factor of about 2) and because, class by class, they are credited far less often (about 4), likely from its sparser lower; the first version said only the menu differs, which the referee refuted.

**Next step:** Research directions — selected: #1, awaiting the coordinator's pick.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Plant the advisor's eight legal A454 births and test the last close | 3/3 · the first A454 positive control, and existence of a ready close under A454 | 3/3 · `Growth.replay` asserts legality; census and probe exist | On seed 0 find a stretch of six selvage originals meeting the counts, append the eight births, run the census and the probe on the last close → a ready close, or ten stretches with the first failing step | Selected · awaiting go-ahead |
| 2 | Three more births: an output that can be named again | 3/3 · whether joins compose under a local law | 2/3 · depends on #1 | Add a fresh name on a part's free name, one on it, and the close → ready with four-to-three, or the failing step | Alternative · deferred |
| 3 | How often the pattern occurs: restarts at close weights 1, 2, 3.74 | 2/3 · a rate under A454's weightings (G17) | 3/3 · no solver needed | 10⁶ restarts from the planted prefix under equal slots; calibrate on the sixteen samples → a rate per stretch with its interval | Alternative · deferred |
| 4 | A moving base and the protected-opportunity argument | 3/3 · infinitely many ready closes on one history | 1/3 · a proof to adapt | List the names the pattern must keep untouched; try the template of `ALMOST-SURE-JOIN-SUPPLY` → a proof, or the far birth that spoils it | Alternative · deferred |
| 5 | A reader-free loss test on closes on three newer names | 2/3 · separates the reader from the law | 2/3 · a search per close | For each close, an assignment of originals whose word with one free name is lost → about 810 closes classified | Alternative · deferred |
| 6 | A454 plus one permission | 2/3 · which single change makes the archived order legal and joins appear | 2/3 · a new rule to register | Equal slots plus a fresh name on a twice-held pair, or plus old writes making two new pairs → which permission alone | Alternative · deferred |
| 7 | Leftovers | 1/3 | 3/3 | The four refused pairs through the later steps; READY's write with two held pairs | Alternative · deferred |

These directions and ratings are the advisor's (Fable 5.2, extra-high effort, reading the records); my check of each follows. **#1** is the obvious next step and cheap: `Growth.replay` asserts every birth's legality, so the construction is checked by running it; until it runs, "A454 can make a ready close" is the advisor's by-hand claim. **#2** depends on #1. **#3** and **#4** turn existence into a rate and a recurrence statement (G17, G18). **#6** meets the other thread's work on A461's chance from the other side; check overlap before starting. Where I differ: none on the order.

**Intuition, not evidence.** A454's selvage is one cyclic list of names: a fresh birth inserts a name between two neighbours, a close deletes its centre, like bracket matching on a stack. Two parts can be joined only once they are neighbours on the selvage, after every name between them has closed, so locality is a cost in closes, not a wall. The second exact discriminator: an A454 close makes one new held pair; every archived closing made two (the advisor's reading, checked on the legality table).

**Corrections:** Two Narrowings, logged: my message to John said that under A454 alone "no depth-two join is ever ready in these windows" and that its local rule "never produces one" (the count is right, the second is not shown); and after the referee: the like-for-like A461 counts are 351 to 369, not 105 to 436; "only the menu differs" was wrong; "four part pairs" was one pair; and one actual close did name two live outputs, with a base-name third. [Corrections log](../../docs/CORRECTIONS.md)
**Goals:** G18 and G17 get this checkpoint (obstruction learned, computed).
**Assumptions:** No new entry. A454 (the law), A464 (the reader), A466 (the base, swapped 100 to 200 once) and A471 (readiness) are used as registered.
**Scaffolds:** The base swapped once (100 to 200): no ready close either way. The stored weight-one samples are the start; another close weight (A457) was not tried (#3). The readiness test and the reader were not swapped.
**Advisor:** Fable 5.2 once, at the close (extra-high; a first call was cut off by a network error and rerun). Not consulted before the probe, a deviation stated in the contract: the design was its own proposal at the previous close. It wrote the directions above, found that the test's later steps never ran on A454, gave the eight-birth construction, and corrected my comparison of the laws. [Hivemind](../../docs/ADVISOR_HIVEMIND.md)
**Referee:** R1 (a background Claude Opus subagent, extra-high effort) confirmed with fixes; all computed claims reproduced with its own A454 rule and solver; fixes folded in. [Report](referee-R1/report.md)

