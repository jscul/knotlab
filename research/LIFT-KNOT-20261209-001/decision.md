# Does the knot law reappear one level up?

## Final report as sent

**In form yes, in content no. Legal writes carry a knot's fact onto six fresh names, which then form an implied knot of the parity kind, every part free; but it is the same fact as the knot, written on three pairs that share no name, not a new law.** A knot K = (u1, u2, u3) seen from a fourth name r says the distinctions of the pairs (ui, r) are not all equal. Three copies of a four-name parity stage on those pairs write that onto six fresh names, which miss exactly the 16 words whose three distinctions are all equal. Every write passes the archived gate. An implied knot is a set the stage constrains as a whole with every part free.

Computed, refereed (confirmed with fixes; the referee reproduced all 736 runs and derived both halves by hand). [Finding](finding.md) · [Frozen instrument](instrument.md) · [Referee](referee-R1/report.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · three copies on one knot's pairs | **Status:** Successful · computed, refereed (confirmed with fixes) | 288 of 288 grown seen runs exact; a copy is refused exactly where the incidence test fails (a theorem for first writes); 9 of 11 bases grow |
| Local direction · a law reappearing going up by copies | Stop on this route | The six names copy whatever the base says on K + r; laying again carries the same fact once more |
| Broader exploration · something new going up | Continue elsewhere | The five-name kind has no knot behind it, unlike the lift; its least stage and its rate are next |
| G18 · how newness compounds; G17 · typical and rare meeting patterns | Capability gained (computed + refereed theorem), not newness | The gate admits a knot's fact written on three pairs sharing no name; nothing new in content |

**What was run.** 11 bases (prefixes of four stored histories under law A and the walk law, earliest and at 300 births), all 16 parity stages through both entrances, three copies seen from r and on K's own pairs: 736 runs, and a control. The referee reran all of them with its own code and compared the incidence test with the gate on all 2,478 held pairs of the base stages.

**The frozen predictions** (the advisor's, before the run): five held (every grown seen run exact, 0.97; growth exactly where incidence passes, 0.97; own mode grows on every base, 0.70; own mode's 24 words, 0.95; and the earliest bases, known before the freeze). Two failed: every base grows in seen mode (0.80; two bases have a pair that takes no fresh third), and K deleted leaves the six names full (0.90; on four law-A bases K + r without K is itself a four-name implied knot, a second cause that the copies carry too).

**Next step:** Continue with #1, the coordinator's named follow-on.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | The five-name kind's rate by law, and its least grown stage, in two legs side by side | 3/3 | 3/3 | **Rate:** sets per hundred names by law to name 600, from the 219 sets' completing births plus pins on pairs with a name ≥ 100 at reads 400 and 600. **Least stage:** the parity-stage encoding with five names and the kind's three signed classes, 6 to 11 names, with an order and the forced space; known answers 5 names unsat, the closure study's 14-name stage and a 14-name stage built by hand from the 12-name even stage → cells through 11 names and the rate table, or a cell over an hour | Selected · starting |
| 2 | Not-all-equal on three distinctions sharing no name, natively, with no copy laid and no knot behind it | 3/3 | 2/3 | A two-pin census on names under 100 at read 200 on the 16 stored histories, the lift's stages as the known answer → one found (then its closed cause), or none | Alternative · deferred |
| 3 | Facts held twice: written knots the rest of the stage implies | 2/3 | 3/3 | One SAT call per written knot, by law and age, and K + r without K on every valid (K, r); known answers (11, 12, 13) on law A seed 2 at 300 births and the four-name set on seed 0 at 59 → after the table; park if under 1 in 100 and level | Alternative · deferred |
| 4 | From the native five-name kind to a full class: the least added legal writes | 2/3 | 2/3 | On the 14-name closed stage inside its pattern, up to 6 added knots through the gate → 6 knots, or a cell over an hour | Alternative · deferred |
| 5 | The closure study's #3 and #5 (the least pattern behind a native set; leftovers) | 1–2/3 | 2–3/3 | As in that study's table | Alternative · deferred |

These directions and ratings are the advisor's (Fable 5.2, extra-high effort, read from the study's files). It does not propose a second level of the lift, which by the derivation is the same knot again. My checks:
- **#1's encoding needs the change it names.** `parity_sat.build` reads the four names of S with a fixed loop over four bits (`parity_sat.py` 46); five names need that loop widened.
- **#2's known gap holds.** None of the kinds study's 8,167 six-name implied knots misses more than five pairs of words; the lift's kind misses eight. I counted this on `KINDS-UP-20261208-001/implied_knots.json`.
- **#3's two known answers are the referee's.** I found no earlier census of written knots implied by the rest in the tracker's titles or in the findings; the parity-stage study noted one unneeded knot, (3, 4, 6), on its 12-name stage.
- **Where I differ.** None in order. #3 costs one SAT call per knot and could ride along with #1's rate leg on the same histories; I keep it separate so #1 stays one question.

**An intuition, not evidence.** In the literature's terms the lift is a concatenation: an outer constraint (the knot) read on the checks of inner parity codes (the copies). Concatenating never adds an outer constraint, which is the dictionary in one line. The cheapest test of something new is a set of this family whose outer constraint the base does not already hold, which is what #2 looks for.

**Corrections:** None to published records. The draft's "the knot law one level up" headline and "about the model" sentence were replaced before publication on the referee's report.
**Goals:** G18 and G17 checkpoint (capability gained, not newness).
**Assumptions:** A482 new (scaffold): the lift's copies laid by hand on chosen pairs.

**Scaffolds:**
- **The copies laid by hand** (A482). Read under A347 as a sample with a legal growth. Not varied; the model is expected to replace it with a count of lifts the laws grow unprompted.
- **Which stage, entrance and base.** Varied (16 stages, both entrances, 9 grown bases on two laws); the result does not change, and by the derivation it cannot. So the gate's admission of the lift is about the model; the choice to lay it is the scaffold.
- **The post-run control** was chosen after the run, with an incidence filter added; the referee widened it to all 32 stage-entrance runs.

**Advisor:** Fable 5.2 set the design's reading (a dictionary, not a second law) and the frozen predictions before the run, and foresaw the refused copies and the control's failure. At the close it pressed the wording, found the unreported second cause under K and wrote the directions. [Hivemind](../../docs/ADVISOR_HIVEMIND.md)
