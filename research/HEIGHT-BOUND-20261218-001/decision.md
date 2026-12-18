# A height bound: every knot within a logarithm of the seed as size grows, under every table-reading menu but the uniform pair draw

**Result** (author an Opus sub-agent to this thread's brief; advisor before calling the lemma proved and at the close;
independent referee). Lemma H, BOND-WIDTH-20261211-001's height argument in normalized form: charge each birth to an
earlier holder of one of its names; if C_n, n + 1 times the largest chance one knot is charged for the next birth, stays
bounded, a normalized potential is an exact martingale and the charge tree's depth is at most e·C·ln n plus a random
constant, almost surely. As size grows without bound, every knot is then within that many holder steps of the seed and no
fixed number of directions forms, in holder steps (nothing is settled at a fixed size; bond distance is not compared).
Proved at every state for the flip menu alone, the blind draw, the law's menu under the odd rule and joint-state weights;
proved under a measured condition for the law's menu under W0 (a full knot, present from birth 16 on its samples to
25,600 births) and for missing-word weights (never grown); resting on a measured linear count of names with a partner for
three-name flips, cap four and the menus without minimality (the witness draws' exponent is 0.994). The uniform draw over
allowed pairs escapes the bounded form under every charge rule (the referee's max-flow), but its growth shows no
concentration. The referee upheld every proof and number (174 of 174 checkpoint values) and narrowed five statements.

[Finding](finding.md) · [Paper section](paper_section.tex) · [Referee](referee-R1/report.md) · [Author's brief](brief.md) ·
[Advisor at the close](advisor_close_answer.md)

## Position

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: a height bound for every table-reading menu | **Status:** Partially successful | Closed as size grows for every draw but the uniform pair draw |
| Local direction: menus read from the table, for G1 | Retire | Reopen only for a law whose births favour its newest knots |
| Broader exploration: laws whose births gather on their newest knots | Unmapped | Only the rough weave does, and it has its own obstruction |
| Long-term goal: G1 Space from a law | Obstruction learned | No fixed number of directions as size grows, under every menu tried |

## Next directions

The ranking is the advisor's (Opus 5.5 at max effort standing in for Fable 5.2, as John asked); the table is in the report
below. My checks: the R exponents it cites (witness draws 0.0072 [0.0040, 0.0103]; F 0.0009 [0.0003, 0.0014]; blind
0.0006 [0.0001, 0.0010]) match `bench/out/summary.json`, and Eden on Z^4's 0.155 matches the finding's control table; its
eight checks were applied (the summary lines narrowed in place, the intuition restated in terms of R, "at its birth"
replaced by what was measured, "escapes the bounded form", the note on intervals above zero, the equal-slot weighting
A454 named in the paper section, G18 and G2 added to the goals). Its slopes of C* per factor of four and its class identity
for R are by hand and not checked. Direction 3, Payoff 3/3 and not taken, is recorded as a sub-goal.

**Corrections:** two logged (the linear count is not enough by itself; the advisor's 6/N_p is 8/N_p for the seed).
**Goals:** checkpoints for G1, G18 and G2. **Assumptions:** three entries (the charge rule; linear N_p on three-name
flips; the law's samples staying certified). **Scaffolds:** as in the finding.

## Final report as sent

Posted to John in the project thread, 2026-12-18 15:22 UTC:

> **The height bound holds, and its referee found no Block. Under every table-reading menu we tried for G1, every knot stays within a logarithm of the start as the structure grows, so no fixed number of directions forms.** This applies at all large sizes, not just the sizes we ran.
>
> The argument is Lemma H. It extends a result already proved in BOND-WIDTH. Suppose no single knot ever gets more than a bounded multiple of its fair share of the chance of hosting the next birth. Then, almost surely as the size grows without bound, every knot is within about a logarithm of the start, counted in holder steps (knots along the shortest chain).
> - **Proved outright** for the flip menu, the blind draw, the law's own menu under the odd rule, and draws weighted by counts of joint states.
> - **Proved under a condition we measured** for the law's own rule: it needs one knot with all its names available, and the law's samples have one from birth 16 on.
> - **Resting on a measured count** for three-name flips: about 5.5 names per birth can start the next one, steady to 25,600 births.
> - **Not covered:** picking a pair uniformly among allowed pairs. No way of charging births keeps that draw's bound, but nothing measured shows its births bunching up. Its knots stay as close to the start as on the other arms.
>
> So the advisor recommends parking this family for G1. It would reopen only for a growth law whose births gather on its newest knots. None of these menus does that.
>
> | Scope | Verdict | Why |
> | --- | --- | --- |
> | This attempt: a height bound for every table-reading menu | **Status:** Partially successful | Closed as size grows for every draw but the uniform pair draw |
> | Local direction: menus read from the table, for G1 | Retire | Reopen only for a law whose births favour its newest knots |
> | Broader exploration: laws whose births gather on their newest knots | Unmapped | Only the rough weave does, and it has its own obstruction |
> | Long-term goal: G1 Space from a law | Obstruction learned | No fixed number of directions as size grows, under every menu tried |
>
> **Next step:** Research directions, selected: #1 and #2
>
> | # | Direction | Payoff | Concreteness | First step → stop when | Status |
> | --- | --- | --- | --- | --- | --- |
> | 1 | Put the bound into the G1 paper, have a referee check only the changed text, then your decision | 2/3 Substantial | 3/3 Ready | Insert the section; update the abstract, first-page table and conclusion → no Block, then to you | Selected · awaiting go-ahead |
> | 2 | Make G19 the program's main effort: the drawn-choice study now running, then combining and repeating under free draws | 2/3 Substantial | 3/3 Ready | Finish the drawn-choice study as frozen → its stop | Selected · running |
> | 3 | Sub-goal: a law whose births gather on its newest knots | 3/3 Barrier | 1/3 Stated | A design note, no runs: test the laws on record with the charge measures → a design that passes, or a reason none can | Alternative · recorded as a sub-goal |
> | 4 | The pair draw: does its slowly rising charge still fall inside the lemma? | 1/3 Incremental | 2/3 Testable | The referee's exact computation at every doubling → a rise like a logarithm (then try to prove it), or a steady power (state it open) | Alternative · deferred |
> | 5 | Prove the count of starting names linear for three-name flips | 1/3 Incremental | 1/3 Stated | Deferred | Alternative · deferred |
>
> The advisor ranked these (Opus 5.5 at max effort). It gives #1 a 0.8 chance of passing its referee, and #3 at most 0.05 of fourth-power growth. I checked its cited numbers against the stored runs and applied its eight fixes to the record.
>
> **Corrections:** two logged. (1) Narrowing: I said that if the next birth can land on any of linearly many names, every knot stays within a logarithm. That needs no knot's share to grow as well. The uniform pair draw keeps the count linear while one knot's share rises. (2) Not a block: an advisor bound of 6 over the count is 8 over it for the start knot.
> **Goals:** checkpoints for G1 (obstruction learned) and for G18 and G2, since the lemma holds for any growth law with these holders.
> **Assumptions:** three new entries: how births are charged (a scaffold), the count staying linear for three-name flips, and the law's samples keeping a knot with all its names available.
> **Scaffolds:** the charge rule was varied on the pair draw, down to the best possible rule; the draw (six kinds) and the cap (three and four) were varied. The bound is about the model for every draw but the uniform pair draw.

## Correction: BOND-WIDTH's rule

BOND-WIDTH-20261211-001's height and ball results are for six- or eight-place knots that allow odd totals and both
constant words (the law's kind of rule), at two holders, under uniform first names with uniform partners and under
uniform legal pairs (its `balls/proof.md` line 3, `decision.md` line 9), not for the odd rule. Records here that cite it
as "the odd rules" are read with this rule; no result rests on it. Logged as Not a block in `docs/CORRECTIONS.md`.
