# Can births on held pairs make the tie? — what stands

`HELD-TIE-20261203-001`. An exploratory study, one design (`README.md`); outputs in `out/`. **Refereed**
([referee-R1/report.md](referee-R1/report.md)): confirmed with fixes, no Block to height-2 existence; the narrowings are
folded in below (3 December 2026, `docs/CORRECTIONS.md`). The advisor was consulted before the runs were read and at the close (`docs/ADVISOR_HIVEMIND.md`, 3 December 2026); it
built by hand the stage replayed below and found the part that still stands apart in it.

**Answer: yes at height 2, as a possibility: held-pair births, with the gate read after every birth, can grow from
the founder a strict layer that passes the gate and holds the tie, in which no copy stands apart. With two births per
reading the growth only passes through it inside a pair of births. Larger parts still stand apart in it under A348's
reading, no sampled growth passes through a strict stage, and one height up the written substitution splits it
again.**

- **Without the tie, held-pair births cannot reach the layer** (the control; proved by TIED-COPIES' Corollary 4,
  computed here). With no joining knot in the pool, every one of 30 runs (both cadences) stalls at 25 to 35 knots
  inside the founder's pair of copies, with at most its two crossings bound. The plain stage falls into nine
  shared-pair components of four knots (by hand; LEAN-TOWER's "the founder's A and B part").
- **A strict layer grown by held-pair births exists, and it holds the tie** (computed, exact). The advisor's 48-knot
  stage (`replay.py`: in each crossing (i,i,i) the plain cover less one knot plus four joining knots; in each crossing
  (i,i,i+1) a relabelled seven-knot cover of T7's form) is strict (every knot needed at the top, every crossing bound,
  exactly the first cover's six triples of readings bound), passes the registered gate, holds 12 joining knots and is
  one shared-pair component. Relabelled so that it holds the founder (0, 9, 18) (members 0 and 2 exchanged in a_0 and
  b_0, `parts.py`), it is the same in every reading, and five held-pair orders from the founder reach all 48 knots with
  the gate passing after every birth; nine orders from three other starts pass under both schedules. Every prefix had
  to pass: a part of a strict, gate-passing stage fails the gate only by forcing a knot of the stage it lacks, and no
  knot of a strict stage is forced by the others (TAKE-UP's Lemma 3, ONE-HELD's Lemma 1). Each birth shares a held
  pair, so at most one distinction is new, as the recorded rule allows. So under A347's test, a legal held-pair growth
  exists. **The cadence matters for where growth can stop** (the referee): with two births per reading, growth from the
  founder reads the stage at 1, 3, 5, … knots, so the 48-knot stage lies inside an accepted pair and the next reading is
  at 49. The law has no stop in either case: at 48 knots the gate admits 411 of the 447 eligible next births, all spare
  at the top, so "grown" means the growth passes through this stage.
- **In it no copy stands apart, but larger parts do** (A348's one-way reading, exact). Every copy, and every union of
  copies with the twelve joining knots all in the part or all in the rest (62 splits, each read both ways), is
  restricted by the rest. But Q_i, the 16 knots whose group-1 member lies in block b_i (the copies under (i,i,i) and
  (i,i,i+1) with the four joining knots of crossing (i,i,i)), is never restricted by the rest, for each i (`parts.py`;
  the advisor's assignment: the other 32 knots can each be given a 0 and a 1 whatever Q_i's distinctions are). Over
  every placement of the joining knots beside every nonempty proper union of whole copies, the referee finds 12
  unrestricted parts in 253,952 (three of 16 knots, the Q_i; six of 18; three of 20), each restricting its complement,
  and all 12 stay unrestricted under every finite written substitution (an assignment argument), so they are closed
  under laying; inside single copies 141 of 468 subsets are unrestricted. Read as closed under the law's own held-pair
  births, the stage is one component and has no proper part. The work reading finds six groups ([7, 7, 7, 9, 9, 9]); each Q_i
  is two of them. Each single knot is never restricted by the rest, as in every stage the gate accepts (TIED-COPIES'
  Proposition 1).
- **Controls of the stage.** The joining knots alone (a single exchange: 35 plain knots and four joining knots, 39
  knots) are strict and pass the gate but leave seven shared-pair components and five unrestricted copies. With T7's
  recorded labels in place of the advisor's relabelling, the stage passes the gate but is not strict (42 of 48 knots
  needed). The labels matter.
- **No sampled growth passes through a strict stage** (computed). Forward held-pair growth from the founder (W_hp(q)) makes ties:
  joining knots arise and are kept by the gate in every run, and with them every crossing gets bound in 20 of 60 runs at
  q = 0.1 (both cadences), which no run does without them. All 210 sampled orders kept joining knots, and none has a
  strict prefix (the referee read every prefix). Stopped when every crossing is
  bound (90 runs; 70 ended on 100 refusals): the 20 that bound every crossing hold 66 to 100 knots with at most 8
  needed at the top, the excess mostly knots on crossings' blocks. Stopped at the first accepted batch that binds the
  top (120 runs, q = 0.1 and 0.5, both cadences; 112 bound it, 8 hit the refusal cap; in 27 of the 52 paired runs that
  bound it, the batch's first birth did and the second was spare): the top is first bound with 50 to 139
  knots, 1 to 22 of them needed, often with few crossings bound (0 to 6): the growing layer binds the top through
  relations among the readings other than the first cover's crossings (with no crossing bound only such relations can
  bind it). The chance that W_hp(0.1) proposes the relabelled stage along one order from the founder is about 10^−102
  (a lower bound on growing it). The samplers that keep the stage connected while shrinking (W_conn, W_conn_near) gave
  no strict or gate-passing stage in 400; knots kept to stay connected are spare, and in 315 of the 400 a further
  deletion would even keep every crossing bound and the stage connected.
- **One height up, the written substitution splits it** (computed). The substitution of the 48-knot stage is strict and
  passes the gate, with six work groups, but falls into three shared-pair components, so held-pair births cannot grow it
  from one knot. By hand (the advisor), the substitution lays knots whose group-0 and group-1 members share one index, so
  beneath any stage it leaves at least three components at every height. The copying law keeps the stage one component
  but not strict (117 of 270 knots needed). So for held-pair births with the written substitution a new tie is needed
  at each height; that is not a statement about every rule.

## Counts

| Stage or run | Samples | Strict | Through the gate | Shared-pair components | Parts the rest never restricts |
| --- | ---: | ---: | ---: | --- | --- |
| Plain P6² | 1 | yes | yes | 9 | all 6 copies (TIED-COPIES' Proposition 7) |
| The advisor's 48-knot stage (and relabelled to hold the founder) | 1 | yes | yes | 1 | no copy; no union of copies with the joining knots on one side (62 splits); 12 of 253,952 with the joining knots placed every way, the three Q_i among them |
| — the joining knots alone (one exchange, 39 knots) | 1 | yes | yes | 7 | 5 copies |
| — T7's recorded labels (48) | 1 | no (42 of 48 needed) | yes | 1 | — |
| Held-pair orders of the 48-knot stage | 5 from the founder; 9 from three other starts | — | every prefix after every birth; the 9 also at sizes 1, 3, 5, … (two births per reading), where 48 is never a reading | reach all 48 | — |
| W_conn (connected while shrinking) | 200 | 0 | 0 | 1 | — |
| W_conn_near (from the plain stage) | 200 | 0 | 0 | 1 | — |
| Forward growth, no joining knots (control), cadence 1 and 2 | 30 | 0 | 30 (by construction) | 1, stalled at 25–35 knots | — |
| Forward growth, q = 0.1, stop when every crossing is bound, cadence 1 / 2 | 30 / 30 | 0 / 0 | all | 1; every crossing bound in 10 / 10 | — |
| Forward growth, q uniform over the eligible candidates, same stop, cadence 1 / 2 | 15 / 15 | 0 / 0 | all | 1; every crossing bound in 0 / 0 | — |
| Forward growth, stop at the first accepted batch binding the top, q = 0.1, cadence 1 / 2 | 30 / 30 | 0 / 0 | all | 1; top bound in 30 / 25 | — |
| Forward growth, the same stop, q = 0.5, cadence 1 / 2 | 30 / 30 | 0 / 0 | all | 1; top bound in 30 / 27 | — |
| Height 3, written substitution of the 48-knot stage | 1 | yes | yes | 3 | — |
| Height 3, copying law | 1 | no (117 of 270) | yes | 1 | — |

## On the coordinator's question, plainly

Can growth produce the tie instead of us writing it in? Held-pair births can carry a layer across the first cover's
pairs only by making a tie, and there is a strict layer, passing the gate, that they can grow from the founder when
the gate is read after every birth, in which no copy is closed off. So the tie is possible under the law at height 2.
With two births per reading the growth only passes through that layer between readings, and in neither case does the
law stop there. A part made of two copies and four of the tie's knots, and a few larger ones, are still never
constrained by the rest, so even this layer keeps parts standing apart. No sampled growth passed through a strict
layer: it makes ties, keeps spare knots and binds the top through many routes at once. And one height up the written substitution splits the layer again into parts
held-pair births cannot cross.

What this does not show: that growth finds such a layer at any useful rate; that the law would stop there; anything
past height 3; that one rule makes the tie at every height; anything about the paper that prompted TIED-COPIES.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — held-pair births and the tie | **Status:** Answered (refereed, confirmed with fixes, no Block) | A strict, gate-passing layer holding the tie has a legal held-pair growth from the founder with the gate read after every birth (computed); no sampled growth order has a strict prefix (210); parts such as Q_i still stand apart |
| Local direction — forward held-pair growth at height 2 | Practically exhausted | The law keeps spare births and binds the top through other relations first; nothing in it refuses a spare birth |
| Broader exploration — a tower with no part apart | Narrowed | No copy stands apart in the 48-knot stage, but Q_i does; a tie ending Q_i, and a tie at every height, are open |
| Long-term goal — G18 (something new at each height) | Capability gained, narrow | The tie is possible under a recorded law (held-pair births) at height 2, as a passed-through stage; it is not found by the law's own proposals and must be made again one height up |

**Next step:** Research directions — recommended: #1, not started (the coordinator asked to stop after this design).

The directions are the advisor's (Fable 5.2 at extra-high effort, consulted at the close from the repository, pointed
at the records; its table and odds as it gave them, the steps shortened), followed by the thread's checks.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | A tie at every height by one rule (G18; the owner's tower) | 2/3 (3/3 if every height) | 3/3 | Arm S: in the written substitution of the 48-knot stage, replace the cover beneath one knot by the T7-form cover, trying all 48 knots (never beneath a knot of the previous such cover); read strict, gate, components. Arm P (the paper's form): copy the 48-knot stage under each first-cover law, read with height-3 crossings, add four joining knots per (i,i,i) copy where its deletion states allow → no candidate strict and through the gate in either arm; on success, height 4 and a lemma | Recommended · awaiting go-ahead |
| 2 | Name the parts, then end the three that stand apart (the owner's question) | 2/3 | 3/3 | Read every placement of the joining knots for the 62 unions (253,952 splits, exact) and the unions of the six need sets; then search for ties in both directions with STRICT-FORM's encoding → a strict, gate-passing stage with no such part unrestricted; or the search exhausted | Alternative · deferred |
| 3 | What a law must allow, as lemmas (the Lean thread) | 1/3 | 3/3 | The substitution lemma (at least three components beneath any stage) and the faithful-prefix lemma on general stages → the first statement that does not match | Alternative · deferred |
| 4 | A refusal of spare births that the law has (G18) | 1/3 | 2/3 | Count the pool knots sharing a pair with the 48-knot stage whose addition passes the gate; if any, look in the forward runs for a statistic at birth, readable without the blocks, that separates spare births → none separates: strictness stays the reader's, recorded as such | Alternative · deferred |
| 5 | Leftovers, as one direction | 1/3 | 3/3 | More orders, including a start in a T7-form copy; the 81 triples outside the pool; which six knots are spare under T7's labels; the copying law's crossing counts; S6 | Alternative · deferred |
| 6 | Stop: forward sampling at height 2 for a strict end; W_conn and W_conn_near; unions of copies with the joining knots all on one side | 0/3 | — | — | Alternative · deferred |

The advisor's odds: for #1, strict, gate and one component at height 3 by either arm 55%, the same rule at height 4
30%, every height proved 15%; for #2, Q_i confirmed 95% (now confirmed), a height-2 stage ending them 40%; for #3, 85%;
for #4, the stage closed under the gate 10%, a separating statistic 15%.

- **#1.** It is the earlier question "a tie at every height by one rule" with a concrete start; the thread agrees it
  ranks first, since a tie laid one height up may itself restrict the parts beneath Q_i. A positive at height 3 would
  still use a written placement of the T7-form cover (a scaffold of A350's kind).
- **#2.** Its first step (Q_i) is done and confirmed. The 253,952 splits are exact and cheap with the solver test.
- **#4.** Checked in the record: no row of this study asks whether the gate refuses births on the finished stage; the
  thread did not count them.
- **Where the thread differs.** Nowhere on the ratings; the advisor's 55% for #1 is untested.

**STOP** on this question. Settled: held-pair births reach a whole layer only through ties; a strict, gate-passing
layer holding the tie, with no copy standing apart, has a legal held-pair growth from the founder with the gate read
after every birth (with two births per reading it lies between readings); no sampled growth order has a strict prefix;
larger parts (Q_i and nine others) still stand apart in it; the written substitution splits it one height up. Open: a tie at every height by one rule (#1), and a stage ending the Q_i parts (#2).

**Corrections:** after the referee, four narrowings and one clarification of this study (the cadence, the parts, the
stops and sampled orders, the samplers' endpoints; the control's wording), and one narrowing of TIED-COPIES' table (the
39-knot stage keeps three unrestricted copies), no Block (`docs/CORRECTIONS.md`, 3 December 2026).
**Goals:** G18 checkpoint row added.
**Assumptions:** A350 added (the pool, proposal weighting, cadence and stops; a scaffold); A342 (held-pair births as the
rival proposal) and A347 (a supplied stage is a sample, tested by a legal growth) used; A348's reading applied, and the
advisor notes it needs a choice for layers grown by held-pair births (closed under laying gives Q_i; closed under the
law's births gives one component, so no proper part).
**Scaffolds:** the pool and its names for new distinctions, W_hp(q), the cadence, the stops, the connectivity
constraint of the samplers and the supplied 48-knot stage (a sample) are written in (A350). Swapped: the cadence (after
every birth, after every two: no strict growth under either; it changes where growth can stop), q (0.1, 0.5, uniform: no strict run under any), the stop (crossings, top: no
strict run under either), the stage's labels (T7's recorded labels: not strict) and its start (relabelled to hold the
founder: unchanged). The model is not expected to keep any of them.
