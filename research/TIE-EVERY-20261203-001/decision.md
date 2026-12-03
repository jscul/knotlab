# A tie at every height by one written rule — what grows

`TIE-EVERY-20261203-001`. An exploratory study of written growth rules (`README.md`); outputs in `out/`. **Referee
pending.** All results here are computed (exact SAT readings), none proved.

**Answer: laying the tied layer beneath every knot keeps the tower in one piece and passing the gate, and the new
ties reach the Q parts that stood apart two heights up; but the freshly laid copies stand apart, as the newest covers
do under every rule read, and strictness collapses: at height 4 the top is bound with no single knot needed for it.
The advisor's lighter rule (one seven-knot cover per height) leaves spare knots at height 3 for every placement of the
labelling tried.**

- **Rule A, the advisor's** (the first cover beneath every knot, the seven-knot T7-form cover beneath one special
  knot). At height 3, for none of the 48 placements of this labelling of the seven-knot cover is the stage strict: it
  passes the gate and is one shared-pair piece every time, but 2 to 37 of its 289 knots are spare at the top (252 to
  287 needed; 16 values, each three times by the rotation of the pairs). The cover's other labellings (up to 432) were
  not tried, and at height 2 labels decided strictness (HELD-TIE). The single new cover reaches parts near it: in all
  three placements read it constrains the special knot's own cover and 1 to 10 other single-knot covers, and in two of
  them one Q part, never the special knot's own; the other Q parts and most single-knot covers still stand apart.
- **Rule B** (every knot lays the whole tied layer beneath it, two heights a step). At height 4 the stage has 2,304
  knots on 243 distinctions. Every crossing is bound (6 at layer 1, 48 at layer 2, 288 at layer 3), it passes the
  gate, and it is one shared-pair piece (whether held-pair births can grow it was not read: with no knot needed, the
  record's argument for legal orders does not apply). The three Q parts that stood apart at height 2 no longer do: the
  rest now constrains the knots beneath each of them (the nine larger parts that stood apart were not carried down).
  But each fresh copy of the tied layer, the 48 knots beneath one height-2 knot, is never constrained by the rest (48
  of 48), and neither are its own Q parts (9 of 9 read); every part read that stands apart lies inside one fresh copy.
  That the newest covers stand apart is not new to this rule: it holds in every stage read (the substitution 48 of 48,
  the paper's form 6 of 6, rule A 37 to 46 of 48). The other labelling of the laid layer is a renaming of the same
  stage, so its identical counts test nothing.
- **Under rule B no knot is needed at the top.** The top is bound, and so is every crossing, but removing any single
  knot leaves the top bound (0 of 2,304 needed); some knots are still needed for their own crossing (21 and 6 of the 48
  beneath two height-2 knots read). The copy beneath a height-2 knot, on its own, needs all 48 of its knots to bind
  that knot's crossing; inside the whole stage, its neighbours' copies rebind it: with one knot removed the crossing
  stays bound in 27, 42 and 48 of 48 cases for the three knots read, and the top stays bound in all. Removing a whole
  copy does free the top (six read), and the readings at layer 2 bind exactly the 48 triples of the tied layer, nothing
  more. So the copies tie each other so thoroughly that the binding is held by the whole and by no single knot, which
  is the opposite failure from plain copies.
- **Controls.** The plain substitution (the first cover beneath every knot) is strict at height 3 and passes the gate
  but falls into three pieces; the Q parts and every single-knot cover still stand apart, the first-level copies do not.
  The paper's form read top-down (a copy of the tied layer under each law of the first cover, side by side, no new
  tie) is not strict (198 of 288 needed; the 90 spare knots were not listed, and that copies under two laws sharing
  two slots overlap and share their binding is a guess), is in three pieces, and every copy and every Q part of every
  copy stands apart.

## Counts

| Stage | Height | Knots | Strict (knots needed) | Gate | Shared-pair pieces | Parts the rest constrains | Parts that stand apart |
| --- | ---: | ---: | --- | --- | ---: | --- | --- |
| S2, the tied layer (HELD-TIE) | 2 | 48 | yes (48) | yes | 1 | every copy | the three Q parts and nine larger parts |
| Substitution S2 (x) P6 (control) | 3 | 288 | yes (288) | yes | 3 | the six first-level copies | the three Q parts; all 48 single-knot covers |
| Rule A, 48 choices of the special knot | 3 | 289 | no (252–287) | 48 of 48 | 1 | (three choices read) all first-level copies, no or one Q part, 2 to 11 single-knot covers | two or three Q parts, 37 to 46 single-knot covers |
| The paper's form P6 (x) S2 | 3 | 288 | no (198) | yes | 3 | none read | every copy of S2 and every Q part of every copy (24 of 24) |
| Rule B, S2 (x) S2 | 4 | 2,304 | no (0 needed at the top) | yes | 1 | the parts beneath the first-level copies and the three Q parts | all 48 fresh copies of S2 and their Q parts (9 read) |
| Rule B, other labelling S2 (x) S2' (a renaming) | 4 | 2,304 | no (0) | yes | 1 | the same | the same |

## On the owner's question, plainly

What grows when we write a tie in at every height? The tower stays in one piece and passes the gate, and each new tie
does reach parts that were closed off above it: the three Q parts that stood apart at height 2 are constrained at
height 4. But the copies just laid are closed off, as the newest covers are under every rule we read, so at every
height read some part stands apart, and the ones found lie in the newest copies. And the tower stops being strict:
once ties are laid on ties, the copies bind each other so thoroughly that no single knot is needed for the top, though
a whole copy still is. The lighter rule, one seven-knot cover per
height, keeps the tower in one piece but leaves spare knots from the first try.

That resembles the finite picture the paper is reported to describe (not checked here): every finite stage has a
closed-off part, and the question is whether any survives in the limit. Here, under rule B, the Q parts closed off at
height 2 were reached two heights later; whether that keeps happening, so that no part of fixed depth stands apart in
the limit, was not read (height 6 has about 110,000 knots).

What this does not show: anything past height 4; that no other rule keeps strictness with the tie; the paper itself.

## Intuitions (links, not evidence)

- **Closed-off parts pushed down.** In the paper's construction as reported (not checked), every finite stage, being
  finite-dimensional, has invariant subspaces; the change at each stage destroys old ones and the limit has none. Rule
  B shows a similar shape: the tie reaches the Q parts above and leaves the newest copies closed off. Cheapest test: at height 6, is
  the part beneath one height-2 knot (closed off at height 4) constrained?
- **Too much tie is redundancy.** Strictness asks that the top's binding be held by the whole and by no part; under rule
  B it is held by the whole and by many large parts at once, a binding with spare capacity, like an error-correcting
  code that still decodes after any one check is removed (an analogy only). Cheapest test: the least sets of knots that
  still bind the top under rule B, and their size.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — a tie at every height by one written rule | **Status:** Answered (referee pending) | Rule B keeps the tower one piece, gate-passing, every crossing bound, and reaches the Q parts two heights up, but no knot is needed at the top and the fresh copies stand apart; rule A leaves spare knots for every placement of its labelling |
| Local direction — rule B as it stands, single placements of rule A's labelling | Practically exhausted | Strictness is gone under B at height 4 and under every A placement read |
| Broader exploration — a tower with no part apart | Narrowed | The newest covers stood apart under every rule read; parts at fixed depth can be reached by later ties (the Q parts) |
| Long-term goal — G18 (something new at each height) | Obstruction learned | Ties laid on ties make something new at each height read and keep the tower in one piece, at the cost of strictness |

**Next step:** Research directions — recommended: #1, not started (the coordinator asked to keep to this one study).

The directions are the advisor's (Fable 5.2 at extra-high effort, consulted at the close from the repository, pointed
at the records; its table and odds as it gave them, the steps shortened), followed by the thread's checks.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Rule A where it costs least, then thinned (G18; the owner's tower) | 2/3 (3/3 if it holds at height 4) | 3/3 | List the spare knots for the 16 placement classes; at (1,10,21) (2 spare) drop spare knots one at a time while every crossing stays bound and the rest does not force the dropped knot; read strict, gate, pieces and the single-knot covers; then the whole rotation class; then one height up, placing by fewest holders of the third distinction → no class thins to a strict, gate-passing stage | Recommended · awaiting go-ahead |
| 2 | What the laid layer must allow, read at its own height (G18) | 2/3 | 3/3 | At height 2, each knot's witness states and whether the laid layer accepts their block contents on one and on two groups; then the same over the record's tied stages laid beneath P6 and S2 → the test fails to explain 0 of 2,304 and 198 of 288, or no stage on record passes | Alternative · deferred |
| 3 | The first cover laid out of step ((s, s+1, ·) in place of (s, s, ·)) | 1/3 (3/3 if strict with no cover apart) | 3/3 | Height 2 on P6 with the three (i,i,i+1) covers out of step: gate, strict, copies; then height 3 over S2 → the gate refuses the 36-knot stage, or no assignment is strict | Alternative · deferred |
| 4 | Rule B measured: binding with no needed knot, and its reach at height 6 | 2/3 | 3/3 (2/3 for height 6) | Is any of the 2,304 knots forced by the others; the least number of knots a top-equal state must break; thin in 20 orders; at height 6, `rules.reach` on the part beneath one height-2 knot with a cap → every knot forced by the others, and no refused state within the cap | Alternative · deferred |
| 5 | Leftovers, as one direction | 1/3 | 3/3 | The nine larger parts at height 4; Q parts of the other 45 copies; rule A's parts for the other 13 classes; the seven-knot cover's 432 labellings; the paper's form's 90 spare knots; a mixed S2/S2' lay as a real swap; `R.reaches` as a cross-check | Alternative · deferred |
| 6 | Stop: single placements of this labelling; rule B and the paper's form as they stand, for strictness; the S2/S2' swap; a full strict read or gate at height 6 | 0/3 | — | — | Alternative · deferred |

The advisor's odds: #1, some class thins to strict, gate and one piece at height 3 40% (at (1,10,21) 25%), the same
rule at height 4 15%; #2, the test explains both counts 80%, a tied stage on record passes 20%; #3, the gate passes at
height 2 60%, strict at height 3 in one piece 25%, no single-knot cover apart 10%; #4, no knot forced by the others
45%, a thinned strict end 25%, a refused state at height 6 40%.

- **#1.** Thinning drops written knots after laying; it is still a written rule (A351's kind), which the owner said is
  fine to explore. The thread agrees it ranks first: it is the shortest way back to strictness with a tie.
- **#4.** Feasibility checked in the logs: height 4 takes about 3 minutes; at height 6 (110,592 knots) a full strict read
  does not fit in an hour or two, a sampled one and capped reach tests do.
- **The reach test** (`rules.reach`): the advisor found no case where its generalising step reports "never
  restricted" wrongly (by hand); the cases it names (an empty part, a part with no state, a part holding knots not in
  the stage) do not occur in the outputs (checked by the advisor in `out/`).
- **Where the thread differs.** Nowhere on the ratings.

**Corrections:** none.
**Goals:** G18 checkpoint row added.
**Assumptions:** A351 added (the written rules A and B, the choice of the special knot and the labelling; a scaffold);
A348's reading applied (parts closed under laying); A347 (S2 a sample, possible under held-pair births).
**Scaffolds:** the rules are written in (A351); swapped: the special knot (48 placements of one labelling: never
strict), rule A against rule B (A: spare knots at height 3; B: none needed at the top at height 4), and the top-down
paper form (not strict); the laid layer's other labelling is a renaming and tests nothing; the seven-knot cover's
other labellings were not tried. The model is not expected to keep a written tie rule; the owner asked for written
rules to be explored for the patterns they grow.
