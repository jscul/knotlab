# Births that take a shared distinction outside their parents: the tower's first layer, and two?

`OUTSIDE-TAKE-20261201-001`, on the coordinator's go-ahead after the rule Q referee.

**Background.** Rule Q adds holders only by letting a birth re-read its own parent's shared distinction. It made no
strict first layer on any of the 12,319 stages grown from 1,000 sampled census starts (`HOLDER-LAW-20261201-001`,
refereed). Its referee found that the record already holds a law whose births take a shared distinction their parents do
not hold: the meeting rule MET of `PARTS-MEET-AGAIN-20261124-001`. In one round it binds strict majorities with a birth
needed on 6 to 18 of the 7,075 census starts, depending on its settings; none of these needs every law of the stage.

**The question.** Over six rounds, does this law make the tower's first layer (three strict block majorities bound by
exactly not-all-equal, a birth needed), and does it ever make two (the crossing reading, A334)?

**The law** (register entry A336, scaffold). MET, run by its own engine (`pm.py` of `PARTS-MEET-AGAIN-20261124-001A`)
unchanged. An offshoot also takes one distinction held two or more times at the start of the round, held by a knot its
parent meets and not by its parent. A join also takes one held by a common knot of its parents and by no parent.

| Form | Choice of the distinction taken | Ration | Role |
| --- | --- | --- | --- |
| MO | the oldest eligible | FLOOR0: fresh distinctions only as the arity needs | primary |
| MN | the newest eligible | FLOOR0 | second form |
| MC | by the parent's number of places, modulo the number eligible | FLOOR0 | a choice that does not read the start's numbering |
| M1 | the oldest eligible | FLOOR1: a fresh distinction at every birth | control on the ration |
| N1 | the newest eligible | FLOOR1 | control on the ration (the advisor's) |

All forms: a short member's groups are cancelled and it makes offshoots; release; the recorded closing (which acts only
under parity, so never here).

**Population.** 1,000 census starts sampled with seed 20261202, each counted once; up to six rounds each. Shares are of
funded starts (a birth at round 1).

**Reading** (`outside_take.py`), on every stage.
- **One layer.** The rule Q referee's exact reader (`HOLDER-LAW-20261201-001/referee-R1/strict_recount.py`): strict
  bound triples, those with a birth needed, those with every law of the stage needed. Then, per distinct set N of needed
  laws (a carrier), the advisor's standard: N alone forbids 000 on the three blocks, which holds exactly when the triple
  is strict-bound with every law needed on the stage N. Columns: a birth in N; "full" (N holds all nine read
  distinctions); "born" (N is all births); the kind, inputs and fresh count of each needed birth; and the record's knot
  test on N (each law keeps exactly its own relation).
- **Two layers** (crossing reading, A334). Nine disjoint strict blocks in three upper blocks, and a set U of crossing
  triples, each a strict bound triple of the stage, binding the top when the readings are otherwise free (the same
  relation one layer up, A332). Two classes:
  - **covering**: U holds all nine readings (at least five triples; a count over all sets of crossing triples on nine
    free readings finds none of four or fewer and 378 of five);
  - **Pasch**: four triples on six readings, two in each upper block, in the pattern (000) (011) (101) (110) (the 54
    four-law sets that bind); each upper block's third reading is then held by no upper relation.
  Each covering candidate is checked exactly: the top's words, no top reading read at a single knot, the laws needed for
  the top. **The rung is a covering candidate that passes.** A Pasch candidate is reported as such. The advisor's cheap
  sign is logged per stage: blocks lying in two triples whose other four blocks are pairwise disjoint.
- Separate 60-second limits for the one-layer reader and the two-layer screen, so a slow screen does not hide a
  one-layer reading; the screen also stops at 200,000 search nodes ("unfinished").
- **Controls** (`controls.py`, `out/controls.json`): G5 and C6 (2 and 4 strict bound triples, every law needed, carriers
  bound alone); Gap A of `TWO-STACK-20261130-001` (six triples, each carried by its first four laws); the 36-knot
  two-layer stage (screen candidates; the exact check on its own grouping gives a hit, every law needed); the 24-knot
  stage (the exact check on its own grouping gives a hit, every law needed, but the screen does not finish on its 28,606
  triples); the advisor's bare chain (f_{t-1}, f_{t-3}, f_t), which a lone chain of one-parent births settles into under
  the newest choice (`chain_probe.py`, `out/chain_probe.json`). **The bare chain binds strict majorities by itself**
  from seven laws: 1 carrier at 7 laws, 3 at 11, 36 at 17, every one bound by its needed laws alone and holding all
  nine read distinctions; no two-layer candidate through 17 laws; the reader times out from 18 laws. So a first layer
  under the newest choice may be a statement about this one repeating pattern (A333's first rung).
- The pilot (`out/pilot/`, 30 starts per form, the draft reader before the advisor's changes) is kept as it ran.

## Frozen predictions (the advisor's, weakly held)

Shares of funded starts with the event by round 6, on stages read.

| | MO | MN | MC | M1 | N1 |
| --- | --- | --- | --- | --- | --- |
| (a) a strict bound triple with a birth needed | 2–8% | 15–32% | 2–20% (mine) | 0–1.5% | 10–27% |
| (b) a carrier bound by N alone with a birth in N | 1–7% | 10–28% | 1–18% (mine) | at most 1% | 7–24% |
| (b′) a born carrier | at most 1% | 1–7% | at most 5% (mine) | none | 1–6% |
| every law of the stage needed | none | none | none | none | none |
| (c) a covering candidate | none | none (5% credence for one or more) | none | none | none |
| (c′) a Pasch candidate | none | none (15%) | none | none | none |
| (d) a two-layer hit | none | none (3%) | none | none | none |

The advisor's guess on the ration: N1 reproduces MN's hits except those made by zero-fresh joins.

**Stop.** At the first grown two-layer hit (the rung), or at the sample's counts with two layers screened out.

**Scaffolds:** the law and its five forms (A336), the census sample and seed, six rounds, the 60-second limits and the
screen's node budget, the two-layer classes. **Advisor:** consulted before the freeze (`advisor/answer.md`).
**Compute:** a pilot of 30 starts per form took about 7 seconds a start; the run uses four chunks per form under a
memory cap, about 35 minutes; a form that runs past 75 minutes is cut, and the starts not reached are recorded as not
run.

## Referee qualifications (added after the run; the text above is frozen)

- "A choice that does not read the start's numbering": the count indexes the list of eligible distinctions in name
  order, so it still reads the names' order (exchanging two shared names changes its positives from 73 to 61).
- "In one round it binds strict majorities with a birth needed on 6 to 18 of the 7,075 census starts": the earlier
  one-round readings had 7 and 17 birth-needed hits among 6,845 funded starts per setting, with size censoring; 8 and 18
  counted any bound triple.
- The pilot's 30 starts per form and the controls were seen before the freeze; they give sensitivity, not prediction
  credit. [Referee report](referee-R1/report.md)
