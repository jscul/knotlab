# Is there a faithful stage with a full parity class on four names?

## Final report as sent

**Yes. A stage of 21 knots (20 suffice) on 12 names passes the archived gate and gives four names exactly the even words, with every part free, and the pair law can grow it one write at a time from a single knot. No such stage exists on 11 names or fewer, and none holds the odd class on 12.** A four-name implied knot (constrained as a whole, every part free) missing four pairs is a full parity class.
- **What it holds.** Names 0 and 3 are equal exactly when names 1 and 2 are, with no knot between them. It is the first full parity class the gate is known to accept, and the stage fixes no other parity.
- **Who found it.** The frozen series decided "none" up to 10 names and stopped at the hour on 11. The referee's independent encoding decided 11 and 12 and found the stage, which we replicated: gate, words, order and forced space.
- **What it is not.** It is a stage found by search, not grown by sampling, and its chance under either law is unread. No stored history fixes a parity.

Computed, refereed (confirmed with fixes; the decisive cells are the referee's). [Finding](finding.md) · [Frozen instrument](instrument.md) · [Replication](even12_replication.json) · [Referee](referee-R1/report.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · a gate-passing stage with a four-name full parity class | **Status:** Successful · computed, refereed (confirmed with fixes) | The even class on 12 names, growable; none on 11 or fewer |
| Local direction · something new going up | Continue | A full parity class is legal under the gate and reachable under the pair law |
| Broader exploration · new kinds of fact | Capability gained | A single exclusive-or tie between two disjoint distinctions, held by the whole |
| G18 · how newness compounds; G17 · typical and rare meeting patterns | Capability gained (computed) | The law allows a parity fact; whether it grows one at a measurable rate is the next question |

**What was run.**
- **The frozen series.** An exact SAT encoding of "faithful stage with the class on {0, 1, 2, 3}", for n = 5 to 11 per class, an hour a cell. It decided none up to 10 names.
- **The referee's runs.**
  - An independent encoding with lex-leader symmetry clauses.
  - Four solvers, a search with no SAT solver up to 8 names, and checked proof certificates up to 10 names.
  - It decided 11 and 12 and found the stage.
- **The replication.**
  - The gate and a full reading of all 220 three-name sets.
  - The words on the four names, and the forced space.
  - The grown order, and the 20-knot form.

[Encoding](parity_sat.py) · [Cell](search.py) · [Orders](orders.py)

**The frozen predictions.**
- **Held:**
  - the three-matchings control at 5 names;
  - no small stage;
  - 9 and 10 names decided;
  - a class on 12 names or fewer (0.17);
  - the found stage keeps the pair rules and has an order;
  - a faithful full class at some size (0.80);
  - a reachable one within 30 names (0.25).
- **Not met by the frozen search itself:** it found neither class (0.05, 0.06), because it stopped at 11 names on the hour cap.

**Next step:** Research directions. The owner picks.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Attachability and the two-law corollary | 3/3 | 3/3 | Run the self-layering study's planted control with the 21 (or 20) writes at a launch on stored stages; check the span after; grow on and re-read → the control passes and the corollary is written, or the first refused write | Alternative · deferred |
| 2 | The tie laid on two old pairs of a stored stage | 3/3 | 2/3 | Write the 8 outside names on 1,000 quadruples of old names; record the first refusal → one admitted (and which lower states it removes), or all refused with the refusing triple classified | Alternative · deferred |
| 3 | Least form by old writes, not names | 2/3 | 3/3 | The 21 single deletions; then every 12-name stage by blocking; then 13 names with fewer old writes → least old writes at 12, and 13 decided or capped | Alternative · deferred |
| 4 | The odd class at 13 and 14 names | 2/3 | 2/3 | The referee's encoding at 13, an hour a cell → an odd stage with an order, or 13 none and 14 capped | Alternative · deferred |
| 5 | Any fixed parity in many short histories | 2/3 | 3/3 | Span check on 10^6 histories to name 30, both laws → the first found with its closed cause, or a rate bound | Alternative · deferred |
| 6 | The exact chance of the stage under each law | 1/3 | 3/3 | Sum over grown sub-stages of the 20 or 21 knots → the two numbers, as a note | Alternative · deferred |

These directions and ratings are the advisor's (Fable 5.2, extra-high effort, read from the study's files and the two recurrence proofs). My checks:
- **"A knot it does not need" holds.** Without (3, 4, 6) the stage stays faithful, keeps the even class with every part free and grows in the same order: 20 knots, 10 old writes.
- **"Other fixed parities" is settled.** The forced space over the 66 states is exactly x0 ⊕ x1 ⊕ x2 ⊕ x3.
- **"Attachable: yes, by hand" is unverified.** #1 checks it. If it holds, the walk-law recurrence proof (refereed in the other thread) would make fixed parities form almost surely under the walk law. That corollary is the advisor's reading, not shown here.
- **Its chance estimates** (a proven lower bound near 10^(−148); a guess of 10^(−20) to 10^(−30) per attempt) are unverified.
- **"Rerun 11 names in your own encoding before closing."** Not done. The 11- and 12-name negatives rest on the referee's encoding and two solvers, as the finding says.
- **Where I differ.** None in order. #1 is the step that turns "the law allows it" into "the law grows it", which is the research goal.

**Corrections:** None to published records. FOLLOW-FOUR's decision said "These laws grow no parity fact; whether any gate-passing stage can hold one is open". The second half is now answered (one can), and the first still stands for the stored histories. That is an update, not a correction.
**Goals:** G18 and G17 checkpoint.
**Assumptions:** None new.

**Scaffolds:**
- **The size bound** and the hour cap per cell.
- **The four names fixed as {0, 1, 2, 3}** (no loss, by relabelling).
- **The referee's lex-leader clauses** for 11 and 12 names, sound by argument and by a closure check.
- **Cadence one and the single start knot** for the order.
- **About the model, not the scaffolds:** the existence of the stage and its order. They are properties of the gate and the pair law.

**Advisor:** Fable 5.2 reviewed the encoding before the freeze, set the predictions, and gave the three pair rules (held by the stage). After the referee's find it pressed the result, found the 20-knot form and re-ranked the directions. [Hivemind](../../docs/ADVISOR_HIVEMIND.md)
