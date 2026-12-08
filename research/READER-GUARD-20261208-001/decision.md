# Are the reported depth-two credits and joins built from valid parts?

## Final report as sent

**Every counted join is, but most of the reader's own depth-two credits are not; and no join's output goes one layer up on the stored readings.**
- **The guard.** A part-by-part guard passes all 52 distinct joins counted through the pairing ladder (67 counting the archived join on each of its 16 tapes). Of the reader's own depth-two credits it passes 4 of 25 distinct ones; 21 fail, mostly because an operand of a parent closing is read directly on the panel.
- **The cap-48 credit.** The reader's cap-48 credit of the join at birth 96 fails the same way.
- **The corrections.** They are published (Not a block). No reported join changed.
- **One layer up.** On 11 compatible pairs of joins on one tape, the merged stored readings never give a full panel, and in 10 of them they cannot even hold together. None of 123 later writes on a join's output passes with the join's reading as a part. Outputs are reused as operands only through earlier depth-one closings.
- **A reading choice.** Under a looser reading that admits a fresh name born on a closing's output as a part (A472), one refused credit would pass (spare bits 94 at 1/2, seed 19, birth 316).

Computed, refereed (confirmed with fixes). [Finding](finding.md) · [Referee](referee-R1/report.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · guard and one layer up | **Status:** Successful · computed, refereed (confirmed with fixes) | Joins all valid; 21 of 25 distinct reader credits not; no layer-up on stored readings |
| Local direction · reading depth two | Narrowed | Count joins through the ladder or the guard, never through the reader's own depth |
| Broader exploration · newness compounding (depth three) | Obstruction learned | No two joins' readings combine; outputs are reused only at depth one |
| G18 · how newness compounds; G17 · typical and rare meeting patterns | Obstruction learned (computed) | Depth two recurs on stopped lowers; depth three does not form on the stored readings |

**What was run.**
- **The guard.** Run on every stored reader credit at depth two (40, 25 distinct) and every ladder-paid join (67, 52 distinct), deriving each part from the item itself. [Guard](guard.py)
- **One layer up.** Every pair of joins on one tape was tested, and every later old write holding a join's output. [Layer up](layer_up.py)
- **The referee** reproduced all 108 verdicts and every layer-up count with its own code.

**Next step:** Research directions. The coordinator picks.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Follow fresh births in the guard, then in the ladder; re-read the 1/2, 7/10 and one-law cells | 2/3 · could move the zeros under A470 and on one law | 3/3 · minutes | Settle the reading A472 names first. Then let the parent search follow a fresh operand to its birth pair and rerun all 108 items → stop if birth 316 fails, else after those cells | Alternative · deferred |
| 2 | What closes each merged panel | 1/3 · incremental | 3/3 | First birth and knot per pair by bisection, every passing pairing (not only the best), and a size control on unions of unjoined readings → the table | Alternative · deferred |
| 3 | Joins by hundred births on stopped lowers, to 1,000 births | 2/3 · whether a stopped lower makes joins finitely often (G17) | 3/3 | Band the joins in hand by old writes on three upper-born names, then eight closed 94 tapes to 1,000 births → the banded rate | Alternative · deferred |
| 4 | One free join and one supplied join, then the third write | 2/3 | 2/3 · prescribed births, a scaffold | Replay the archived ten births after a free join where the words agree → one passing write or five closed panels | Alternative · deferred |
| 5 | Four constituents, closed rule, the depth-three readiness test | 3/3 · the barrier: a depth-three join on a tape | 2/3 | On the lower alone, count join readings on disjoint constituent pairs with a full merged panel → 32 tapes, or stop at 16 with under 8 pairs | Alternative · deferred |
| 6 | A lower that keeps growing under the upper | 3/3 · removes the stopped lower | 1/3 | Append A454 births to a closed 94 tape at birth 150 and continue → stop if no new join pairs with an old one | Alternative · deferred |
| 7 | The A454 construction's eight births, carried over | 2/3 | 3/3 | As in the A454-alone close | Alternative · deferred |

These directions and ratings are the advisor's (Fable 5.2, extra-high effort, read from the study's files). My checks:
- **The fresh-carrier gap.** I confirmed the advisor's finding that birth 316 passes the item tests, both closings' omissions and four-to-three with parents one fresh birth back, and that birth 384 fails four-to-three. Whether such a carrier is a part is a reading choice: it is now registered (A472), and the archived form refuses it. I would settle that before running #1.
- **Its mechanisms for the depth-three failures** (outputs that are operands of each other, base knot 0 on the panel) cover five of the eight pairs it settled. They are unverified by me, though they agree with the referee's 10-and-1 split.
- **Where I differ.** I would put #5 or #3 before #1: #5 aims at the barrier (G18) and #3 at G17's question, while #1 refines counts.

**Corrections:** One, Not a block, published earlier today with this study's first commit. The reader's own depth-two credits (21 of 25 distinct) and its cap-48 credit of birth 96 fail the guard. The records that cited them are corrected; no reported join changes. [Corrections log](../../docs/CORRECTIONS.md)
**Goals:** G18 and G17 checkpoint (obstruction learned, computed).
**Assumptions:**
- **A464:** its history names the defect's three routes.
- **A472 is new:** a depth-one part is a closing whose operands each have a lower cause (a reading).
- **A468 and the goals doc** no longer cite the cap-48 credit.

**Scaffolds:**
- **The guard's reading of a part (A472).** It is the archived form; a looser reading changes one verdict.
- **The stored readings.** The layer-up result is about them; sub-panels and other readings were not searched.
- **What should replace them.** A reader without the inherited depth, checked against the guard.

**Advisor:** Fable 5.2 reviewed the guard and the layer-up results. It found the fresh-carrier gap that the referee's wider search shared, and the arithmetic slip, and it wrote the directions. [Hivemind](../../docs/ADVISOR_HIVEMIND.md)
