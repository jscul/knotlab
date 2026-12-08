# Can the A454 law alone make a ready depth-two join?

## Final report as sent

**Not with the advisor's construction. Its eight births are legal A454 moves on 26 stretches of 12 stored A454 histories, but on none is the last close a ready or paid depth-two join.** Where both intended parts are credited (2 stretches), the parts' joined reading already fixes the centre before the last close, so the close adds nothing prime, and the intended word fails the complete-original sibling, so it could not have been paid at any stretch. The reader credits depth two on 2 other plantings, but those join two names that share a knot with a base name as third, and fail four-to-three. Lead 2 (three more births) was not run, since the close is neither ready nor paid. Computed; referee pending. [Finding](finding.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · the eight planted births | **Status:** Successful (computed) · referee pending | Legal on 26 stretches; no ready or paid close; the advisor's predictions checked |
| Local direction · a paid A454 depth-two join | Obstruction learned | The centre of an A454 close relays a value and cannot hold one; a partner can, and then the two operands share a knot |
| Broader exploration · compounding under a local law | Open | No hand construction of a paid A454 close is known; an exhaustive search of short continuations would decide small windows |
| G18 · comparing growth laws | Obstruction learned | The A454 close's parity rule blocks the archived join's shape |

*Planting* appends hand-chosen legal moves of the law to a stored history; the A454 replay asserts each one. A *ready* write is READY-DEPTH-TWO's test (A471); *paid* adds the archived standard's sibling, four-to-three and parent cuts. [Glossary](../../publication/knotlab/INTUITIONS.md#glossary)

**What was measured (computed).** 62 oriented stretches (31 distinct) meet the counts on 32 cuts; 50 orders on 26 distinct stretches are legal through all eight births. The reader at the last close: depth two 2, depth one 14, nothing 34. Both intended parts credited: 4 orders (2 stretches), where the joined reading forces the centre before the close (4 of 4) and the sibling of the intended word fails (4 of 4). The reader's two depth-two credits pass the panel, the causes, the sibling and both part cuts, and fail four-to-three. [Checks](checks_after_review.json) · [Scan](scan_summary.json)

**Not shown.** The parts are the reader's credited closings, one reading each; the reasons the parts at x1 and x4 go uncredited were not recorded; one construction and one order. No proof that A454 can never make a paid depth-two join.

**Known mathematics.** The intuition below uses Heawood's theorem on three-colourable triangulations (every vertex of even degree); A454's audit already checks a three-colouring (`accretion.py`).

**Next step:** Research directions — selected: #1, awaiting the coordinator's pick.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can any A454 close be a paid depth-two join? | 3/3 · decides the local law's compounding in small windows | 2/3 · an exhaustive search of legal continuations | Every legal continuation of up to ten births inside one stretch on a base of at most 60 names, graded by readiness, sibling and four-to-three → a paid close (then lead 2 on it), or the window exhausted with every close stopped at one of the two ties | Selected · awaiting go-ahead |
| 2 | The eight births with parts built from the lower knots on filtered stretches | 2/3 · separates "not read" from "not ready" | 3/3 · the planting exists | A check that the joined reading leaves the centre free for every choice of forcing knots, then stretches with counts that can leave it free → the first ready close with its sibling, or 20 such stretches with none | Alternative · deferred |
| 3 | Grade the ready-write probe's 36 writes by sibling and four-to-three | 2/3 · turns "ready" into "paid" under the A461 weighting | 3/3 · checks exist | The seven writes at a base of 100 first → each graded, with the tie that stops the unpaid | Alternative · deferred (that study's #5) |
| 4 | The least permission to add to A454's old write | 3/3 · which single change lets the archived join grow | 1/3 · a new rule to design and register | For each of the seven archived births that are not A454 moves, the clause it breaks → a registered rule with a planted paid join, or none short of A461's menu | Alternative · deferred |
| 5 | Counts along the selvage under equal slots | 1/3 · how often a plantable stretch exists | 3/3 · a table | Stretches per 100 names by the counts of x0..x5 on the 16 samples → the table | Alternative · deferred |
| 6 | Leftovers | 1/3 | 3/3 | Keep the reader's failure counts and the shrunk word; rerun mirrored orders at cap 48 | Alternative · deferred |

These directions and ratings are the advisor's (Fable 5.2, extra-high effort, reading the records); my check of each follows. **#1** is the clean decision for small windows and the right next step; its stop condition names the two ties already seen (the centre fixed by the joined reading, and two operands in one knot with a base name third). **#2** tests whether the reader's one reading per part hid a ready close; the advisor predicts ready at most on one in five stretches and paid on none. **#3** belongs to READY-DEPTH-TWO's line. **#4** meets the other thread's work on the upper law's weighting from the law's side; check overlap first. Where I differ: none on the order.

**Intuition, not evidence.** Closing a name of odd count leaves it in an even number of knots, Heawood's condition for a three-colourable triangulation (the literature's). Seen from one name: an A454 close costs a free centre nothing and removes only states where the centre's own knots had fixed it, so the centre relays a distinction and cannot hold one; a partner can, and then the two operands share a knot. The cheapest test is a brute force over every assignment for two, four and six names between the partners; the sibling failures on the four plantings (computed) agree.

**Corrections:** None. (My messages during the study stand; the first version's part cuts were the wrong births, fixed before the close and noted in the finding.)
**Goals:** G18 gets this checkpoint (obstruction learned, computed).
**Assumptions:** New entry: plant eight legal A454 births on a stored A454 prefix (scaffold). A454, A464 and A471 used as registered.
**Scaffolds:** The planted start (new entry) was varied over 16 samples, two cut sizes and both orders of each stretch: no ready or paid close under any. The construction itself (one order of births) and the reader's parts (A464) were not swapped; #1 and #2 would swap them.
**Advisor:** Fable 5.2 at the close (extra-high). It explained the failure (the centre is fixed by the joined reading; the sibling cannot pass at a close), predicted both checks, which then held on 4 of 4, and corrected the counting and the part cuts. Its earlier prediction that the last close would be ready on at least one stretch (credence 0.5) failed. [Hivemind](../../docs/ADVISOR_HIVEMIND.md)
