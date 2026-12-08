# Is there a full parity class on four names at a stage, under law A and the walk law?

## Final report as sent

**No. No stage of 24 stored histories (8 under law A, 16 under the walk law, at 9/10) forces the exclusive-or of any set of names, so there is no four-name full parity class on them, and no forced parity of any width.** A four-name implied knot (constrained as a whole, every part free) with four missed pairs would be a full class.
- **The exact census agrees, in 192 windows.** No four-name fact reaches four pairs.
- **Facts wholly inside one window sit on the first hundred names.** Every later window holds at most 4.
- **The facts stall at three pairs.** Of 28,338 in-window sets followed, 45 gained a third pair and none a fourth.
- **The three-pair facts.** Every one of the three-matchings class (1,075 at name 600, both laws) has one outside name knotted with all six of its pairs.
- **The laws are not separated** on the frozen rule (p 0.87 and 0.50).

Computed, refereed (confirmed with fixes). [Finding](finding.md) · [Frozen instrument](instrument.md) · [Deviation](deviation.md) · [Referee](referee-R1/report.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · a four-name full parity class, no reader | **Status:** Successful (a clean negative) · computed, refereed (confirmed with fixes) | No forced parity of any width at any stage of 24 histories; the exact census and brute force agree |
| Local direction · four-name facts read from the states | Continue, narrowed | Facts form early and stall at three pairs; the stall has a structural reason |
| Broader exploration · something new going up | Obstruction learned | These laws grow no parity fact; whether any reachable faithful stage holds one is open |
| G18 · how newness compounds; G17 · typical and rare meeting patterns | Obstruction learned (computed) | The richest four-name facts are early, three pairs at most, each held by one outside name |

**What was run.**
- **The census.** For every pair inside a cohort window, pin it equal, then unequal, and list the exclusive-ors forced; read each set found in full. It ran on 96 law-A windows (wide) and 96 walk-law windows (narrow, by the recorded cut).
- **Checks.**
  - Brute force on names 0 to 39 of one history per law.
  - Known answers from the 16-to-12 census.
  - Lives across reads.
  - A whole-stage check of forced exclusive-ors, run by the referee and replicated here on all 24 histories.
- **The referee** reran brute force on ten more name sets, rechecked all 60,652 rows and recomputed the decision.

[Census](stock.py) · [Decision](analyze_ff.py) · [Whole stage](wholestage.py)

**The frozen predictions.**
- **Held:**
  - no four-pair set;
  - at least 30 in cohort 0 on 6 of 8 histories;
  - 1 to 15 in the later law-A windows;
  - no three-pair set later;
  - a three-pair set on 4 of 8;
  - the walk law's later total above law A's;
  - its cohort-0 median above law A's;
  - the (2, 2) share higher under the walk law;
  - the assertions.
- **Failed:**
  - both cohort-0 medians (588 and 1,004 against 50 to 200 and 70 to 300);
  - the walk law in later windows on 6 of 8 (4 of 8);
  - three times law A's later total (2.2 times).

**Next step:** Research directions. The coordinator picks.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| A1 | Fixed parities of whole stages, every size at once | 3/3 if a parity is found; 2/3 likely | 3/3 | Sample states per stored stage; test leftover parities by SAT → full span, or a fixed parity | Done in this close: full span on all 24 histories |
| A2 | The advisor's 22-name stage with a full class: check, least size, legal order | 3/3 if reachable; 2/3 likely | 3/3, then 2/3 | One gate call → a reachable stage, or exclusion to a stated size | First step done: not faithful (three unwritten triples lose a pair); the parked exact search is the route |
| A3 | Parities fixed under one pin, any number of names | 3/3 / 2/3 | 3/3 | The rank of the census's samples per pin in cohort 0 → the table by number of names | Alternative · deferred |
| A4 | Implications among pair distinctions (reading a fact up) | 2/3 | 3/3 | Stored rows plus knot lists → the share that are compositions; the longest chain by read | Alternative · deferred |
| A5 | Sets under one third, counted from knot lists by law | 2/3 | 3/3 | Assert agreement with the census → the rate of new ones after name 200, by law | Alternative · deferred |
| A6 | Leftovers: rows across cohorts, the walk law wide, pattern bars | 1/3 | 3/3 | Stored rows → the tables | Alternative · deferred |

These directions and ratings are the advisor's (Fable 5.2, extra-high effort, read from the study's files). My checks:
- **A1 is already answered.** The referee ran it on the 24 histories and I replicated it ([wholestage.json](wholestage.json)): every last stage has full span. The advisor's credence of 0.85 holds, and "some stage has a fixed parity" (0.10) did not occur.
- **A2's first step fails.** The 22-name stage does hold the odd full class on {0, 1, 2, 3} with every part free, but `growth.faithful` refuses it. The unwritten triples (5, 15, 16), (5, 17, 18) and (5, 19, 20) each lose 011 and 100. The advisor's credence of 0.8 fails. The exact search (PARITY-STAGE, parked) decides existence by size.
- **"Every three-matchings set has one outside name on all six pairs" holds.** All 1,075 at name 600 do (the advisor's 0.9); the one set of class (0, 2, 2) does not. By the advisor's hand argument, every write holding two of their names is then refused for good. I have not checked that argument.
- **"None ended" is forced.** By the advisor's argument, a set with two or more pairs can never end on a faithful stage, so the zero is a passed control, not a finding.
- **Where I differ.** I would run the parked exact search before A3 and A4, since A2 failed on paper. Its encoding is built and checked.

**Corrections:** None to earlier records. The finding's draft ("facts sit on the first hundred names" without the in-window limit, "0 to 7", "357 against 78" as a law contrast) was narrowed before publication on the referee's report.
**Goals:** G18 and G17 checkpoint.
**Assumptions:** A480 is new: counting four-name facts in windows of 100 names by birth order.

**Scaffolds:**
- **The windows (A480) and the read points.** "No full class" does not depend on them: the whole-stage check covers every stage of the 24 histories. "Facts sit on the first hundred names" holds inside windows only.
- **Both arms conditioned on not stalling.**
- **What should replace them.** The whole-stage span, which needs no window.

**Advisor:** Fable 5.2 checked the exactness argument before the freeze, added the assertions, the brute-force check and the two decision cells, and set the predictions. At the close it pressed the coverage, gave the structure of the three-matchings sets and the 22-name stage, and wrote the directions. [Hivemind](../../docs/ADVISOR_HIVEMIND.md)
