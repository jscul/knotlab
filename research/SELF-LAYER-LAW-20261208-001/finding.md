# One law forms paid joins of every depth by itself, almost surely infinitely often once five names exist, though none appeared in the run

**Under the walk law (A477), one random law that writes both of the weave's births and the upper's old writes, with its old
third found by a walk from the paying pair, every attachable pattern (Theorem 2) recurs infinitely often on one history,
almost surely once the fifth name is born; so paid joins of every finite depth form by themselves: the law prescribes
nothing, and an observer only fixes the pattern to look for (proof; refereed, confirmed with fixes).** The law stalls only by filling the four triples on its
first four names, with chance exactly 486/1175 at the registered weighting (b = 9/10, s = 1/2) and 2/69 at b = 1/2;
otherwise it never stalls. The chance per attempt is tiny: a protected depth-two attempt succeeds with chance at most 10^(−85.7) on any exterior
(the referee's upper bound; the proof's lower bound is about 10^(−725)), and a run of 32 histories to name 500, read
against the first 100 names, showed no depth-two join, as predicted. [Proof](proof.md) · [Contract](contract.md) · [Run](cells.json)

## Why the walk

Step 1 counted, in the 53 distinct known paid depth-two joins, how far each old third lies from its paying pair: four
steps hold 45 with their ancestry as written and five hold all; the archived depth-three join needs six
([steps](steps.md), corrected after the advisor's review). A law with a fixed bound of r steps hosts the every-depth
construction only to depth r − 2 (computed to depth five), and with a third drawn uniformly within r ≥ 2
steps this proof's race bound fails (a fan of K² pairs two steps from a fresh name swamps it; the advisor's
counterexample); whether such a law still recurs is open. Law A's third, uniform over all
names, costs each needed old write about 1/n. The walk removes all three: a name ends the walk with chance exactly
deg/(2P), its own partners over twice the held pairs, whatever surrounds it (Lemma 1), and the walk's random length reaches
any number of steps.

## The proof in brief

- **Race.** Until something touches a protected set D, the chance that the next touching write is the prescribed one is at
  least its weight over (1 + b/2)·Σ_D deg, a ratio in which the number of held pairs cancels and every degree is frozen
  (Lemma 2).
- **Launch.** At a fresh name y, the first write touching y is a fresh name z on a pair of y with chance at least
  (1 − b)/(1 + b/2). The exterior then holds (y, z) once and no pair of other names meets both.
- **Gate.** Each write of the pattern is admitted whatever the exterior, by the two-name lemma of ALMOST-SURE-JOIN-SUPPLY
  (two faithful sides sharing two names, with the incidence condition on each).
- **Repetition.** Fresh births never stop once five names exist (RANDOM-UPPER-JOIN's fresh-payer connectivity), each attempt
  succeeds with chance bounded below after any past, and the conditional Borel–Cantelli lemma gives infinitely many
  successes.
- **Joins.** The every-depth construction of FIFTH-JOIN-TAIL is attachable, and its paid obligations transfer to the whole
  stage as in RANDOM-UPPER-JOIN's growing exterior. A planted control writes the whole depth-three pattern (132 writes) on
  a walk-law stage, every write admitted by the archived gate (`planted_control.json`).

## The run (computed)

| Arm | Histories (seeds to 16 growing) | Births read after name 100 | Rows at nominal depth two | First failing rung | Joins |
|---|---|---|---:|---|---:|
| b = 9/10 (registered) | 16 of seeds 0–35 (20 stalled at birth 3) | 960–1,049 | 32 | full panel 28, no pairing 2, table 1, compatible 1 | 0 |
| b = 1/2 | 16 of seeds 0–15 (none stalled) | 502–551 | 1 | compatible 1 | 0 |

Read against the first 100 names to name 500 with the frozen reader, the pairing ladder's rerun and the recheck, as
ONE-LAW-CHANCE read law A; the reader credited only depth one (3,527 and 629 closings). All four predictions held (no joins
at 9/10, 0.85; none at 1/2, 0.7; 31 of 32 rows failing at the full panel or earlier on the registered rerun ladder, against
at least 0.85, though 27 of 32, 0.84, on the frozen ladder; 6 of the first 18 seeds stalling at 9/10, within 5 to 13). The zero does not test the theorem, whose chance per attempt is far too small
for 400 names.

## What this does not show

- **How often.** No almost-sure rate per birth, no waiting time, no frequency of joins among patterns (a rate in
  expectation follows, by the advisor's hand argument); every attachable pattern recurs, so the theorem shows no
  preference for joins, and joins of other ancestry recur exactly when their tapes are attachable.
- **Paid on a walk-law exterior.** The transfer of the paid obligations to the whole stage is cited; the referee computed
  four of them (the lost word on a full panel, the eight causes, the two parent closings) on a walk-law exterior growing
  between the pattern's writes, and all held; the sibling, four-to-three, fixed-original and matched controls were not
  computed.
- **Permanence.** A join paid at its observation time may stop being paid after later writes on its names.
- **Law A.** The proof does not hold as written for law A or for a third uniform within a fixed reach.
- **The run's reach.** One window of 400 names per history, read through the reader's stored readings (A464).
- **The stall count.** Seeds 0–499 stalled 239 times against 207 expected (2.9 sd), a fluctuation: seeds 0–9,999 gave
  4,168 against 4,136 (the referee; seeds 500–999 gave 178 against 207).
