# Readings held as distinctions — what stands

`HELD-READING-20261203-001`. An exploratory study, not frozen (`README.md`); outputs in `out/`. **Referee pending.**

**Answer.** Outside knots can hold the tower's A and B readings at every layer and lay knots on them that bind the
tower's readings one layer up: every birth passes the registered gate, the tower keeps every law needed and its top,
and its next layer still grows. Built up, they carry a strict outer layer (33 knots at P6^3) and a strict outer
two-layer tower (117 knots at P6^4) on the tower's readings, every outside knot needed for the binding read from those
readings. But the binding is the outside structure's own: it holds with every tower law removed, so the outer tower is
P6 laid on new distinctions, each tied to a block's reading by three knots, and in A347's terms a copy, not something new
going up. It passes the gate only while the readings that would expose it stay unheld: each outer law joins the readings
of a pair (A[p], B[p]) to a third A reading, a knot refused beside the tower one height down, and holding the missing
B reading afterwards is refused (first come, first kept, one layer up). With all A and B readings of a layer held, knots
on them are kept or refused exactly as outside knots on groups A and B one height down (8 of 20 at height 2; 672 of 816 at height 3,
exactly those holding no pair of one word, as the advisor predicted). The C readings stay out of reach: never at the bottom layer by any arrangement, never by gadgets, and their
opposite at no layer (proved), so the surroundings cannot hold a whole crossing; where a gate admitting relations of
either shape lets them, the knot on a whole crossing is spare. And none of it arises from the sampled surroundings: under
W_one(b) and W_pair(b) the least route to one held reading has a chance between 10^−13 and 10^−9 (W_pair needs four births), and none of
9,460 sampled stages holds one. It is possible under the law, as a built sample (A347).

## Which readings can be held (`which.py`, proved and computed)

- **The majority gadget is forced.** Three knots (x, y, o), (x, z, o), (y, z, o) on a block hold o = −maj(x, y, z).
  Conversely, under the registered gate a stage holding a distinction equal to −maj of a block holds the three knots
  (the triple (x, y, o) misses exactly 000 and 111, an implied relation the gate refuses unless it is a knot), and one
  equal to +maj is refused (the triple misses 001 and 110). A reading of a higher layer is held by the gadget on the
  held readings beneath it.
- **A and B readings: yes, at every layer.** At P6^h, h = 1, 2, 3, every A and B reading of every layer up to the top
  can be held alone, and all of them together (6, 24 and 78 births, every prefix through the gate); at h = 1 and 2 the
  tower's next layer grows with all of them held.
- **C readings: out of reach.** Proved (the advisor's arguments, checked): at the bottom layer no arrangement holds a C
  block's reading, of either sign, because two members of a C block are allowed C words of one pair (A[p], B[p])
  (TOWER-AMONG's Lemma T, as narrowed by its referee) and the forced gadget knot then makes (A[p], B[p], o) a bond of
  another shape; the opposite of a C reading is held at no layer (A[p] = B[p] = w forces the reading to 1 − w for a pair
  whose words fit the block); computed, every C reading at every layer is refused at its first gadget knot (P6 and S6,
  h = 1 to 3). Open: the reading itself (not its opposite) above the bottom layer by an arrangement other than gadgets.
  A C reading could be held only before the tower's laws that reveal the relation are born, and then those laws are
  refused (first come, first kept).
- **S6** holds each A and each B reading alone, but not all together: holding both top readings at h = 1 makes the
  triple (C0, o_A, o_B) a bond of another shape (C0 lies in every one of S6's cubes); at h = 2, 8 of the 20 triples of
  A and B readings can be held with a knot on them.

## What the surroundings can bind one layer up

| Stage | Outside knots | Through the gate (every prefix) | Binds the tower's readings | Every outside knot needed for it | Tower: laws needed, top | Next layer of the tower |
| --- | ---: | --- | --- | --- | --- | --- |
| P6^2, a knot on three held A/B readings, each of the 20 triples, three readings held | 10 | 20 of 20, in both orders | yes: the triple takes 6 of 8 words | 20 of 20 | 36 of 36, 6 words | grows, 20 of 20 |
| P6^2, the same with all six A/B readings held | 19 | 8 of 20 (the 12 refused are exactly those refused beside P6 at h = 1) | yes | — | — | — |
| P6^3, an outer P6 on nine held A/B readings (groups as tower blocks, or across blocks) | 33 | yes, both | outer top 6 of 8 words, read from the tower's readings | 33 of 33 | 216 of 216, 6 words | grows |
| P6^3, the outer pattern S6 instead | 33 | yes, both | 6 of 8 | 33 of 33 | 216 of 216 | grows |
| P6^4, an outer P6^2 on 27 held A/B readings (both choices of groups) | 117 | yes | outer top 6 of 8 | 117 of 117 | 1,296 of 1,296, 6 words | not read (P6^5) |
| P6^2, a gate refusing only a lost state, a frozen distinction or a tie (relations of either shape admitted, none laid), a whole crossing held with a knot | 10 | yes (refused by the registered gate at the first C knot) | no: the crossing is already bound (6 words without the knot) | the knot is spare | — | — |

- **Both kinds.** Each outer layer and the outer two-layer tower is strict when its top is read from the tower's
  readings: bound, and freed by removing any one outside knot (outer laws or gadgets). Read from the held distinctions
  themselves the gadgets are needed for nothing (0 of 27, 0 of 81): the outer pattern binds its own top. And no tower law
  is needed for the outer binding (0 of 216, `outer_checks.py`): the stage holds two strict structures that share
  distinctions and nothing else. Binding a whole crossing (possible only under the other gate) adds nothing the tower
  lacks.
- **First come, first kept, one layer up** (`outer_checks.py`). Every outer law is a knot (a[p], b[p], a[p']) on the
  readings; holding the reading b[p'] after the outer layer is refused at its third gadget knot (6 of 6, a bond of another
  shape), and an outer P6 laid inside group A with every A and B reading held is kept.
- **The readings themselves.** In 12 of the 20 triples at height 2 the nine readings keep 110 of their 126 words rather
  than 90: there the knot puts a relation of another shape on the tower's readings (readings are not distinctions, so the
  gate does not see it).
- **The gate sees only held readings.** With just the three readings of a triple held, every one of the 20 knots passes;
  with all six A/B readings held, exactly the 8 knots that the h = 1 census keeps beside P6 pass and the other 12 are
  refused with a bond of another shape among held readings; at height 3 with all 18 held, exactly the 672 of 816 knots holding no pair (a[p], b[p]) of one word pass and
  the other 144 are refused (`allheld3.py`, the advisor's prediction). On the held
  distinctions the tower with knots K takes the words the tower one height down with K takes on groups A and B (the
  constant lift), so a fully held layer is, to the gate, a copy of the tower's groups A and B one height down (single
  knots read; a refusal whose only witness is a C distinction stays invisible).

## How often (`rates.py`, exact; TOWER-AMONG's samples)

Beside P6^2 (27 distinctions), the chance that the first births hold one reading, summed over the orders of the
births (`out/rates.json`; a proposal repeating a distinction or a knot is drawn again; one the gate refuses is not
made):

| Weighting | The first three births hold one given A or B reading | ... some A or B reading (six blocks) | Least route under W_pair: (x, t, o) with t x's B partner and o new, then the gadget (four births, one block) |
| --- | ---: | ---: | ---: |
| W_one(0.3) | 5.5 × 10⁻¹² | 3.3 × 10⁻¹¹ | — |
| W_one(0.6) | 1.5 × 10⁻¹⁰ | 8.9 × 10⁻¹⁰ | — |
| W_pair(0.3) | 0 (two block members share no knot) | 0 | 2.4 × 10⁻¹³ |
| W_pair(0.6) | 0 | 0 | 2.0 × 10⁻¹² |

These are the least routes only (later births can complete a gadget among others); a proposal the gate would refuse is
never a birth (the first computation omitted this; corrected before publication). With x's C partner in place of B the
W_pair route is refused at its third birth. The ten-knot stage and the outer layers need several gadgets and are far
rarer still.

- **Sampled** (`scan.py`, `out/scan.json`): of the 9,460 sampled stages of TOWER-AMONG (W_one(b), W_pair(b), b = 0.3, 0.6, up to 16 outside knots, h =
  1 to 3, before and during the layer) none holds a reading; 32 hold two of the three knots of a gadget.
- So the knot one layer up arises here only from a built arrangement. It is possible under the law (every birth is a
  legal one-distinction birth through the gate), a sample under A347; its rarity under these weightings is a note, not a
  grade.

## About the model or about a scaffold

| Result | Scaffold | Tested under another choice | About |
| --- | --- | --- | --- |
| A and B readings held; C at the bottom layer never, its opposite at no layer | the registered gate | a gate refusing only a lost state, frozen distinction or tie: C readings held too | the registered gate (proved) |
| A held reading forces the gadget | — | — | the registered gate (proved) |
| Surroundings bind A/B readings one layer up, every knot needed | the written readings and outer pattern | 20 triples; groups as blocks or across; outer P6 or S6; heights 2 to 4 | the surroundings' own pattern: no tower law is needed |
| An outer layer passes the gate | which readings are held | the missing B readings held afterwards: refused | the order of arrival (first come, first kept) |
| A fully held layer behaves as groups A and B one height down | which readings are held | three held vs all six (height 2), all 18 (height 3) | the model (the constant lift) |
| Holding all A and B readings | the tower P6 | S6: not all together | the pattern |
| Rarity | W_one(b), W_pair(b) | both, two b | the weighting |

## Prior work in the program

- `TOWER-AMONG-20261203-001` (refereed): the ten-knot stage, Lemma T, the constant lift; this study takes its
  direction 1. The majority gadget is the literature's expression of a majority by not-all-equal clauses, here as three
  outside knots.
- `TAKE-UP-20261202-001` (the constant lift for laid covers; the laying rule), `TIED-COPIES-20261203-001` and
  `THIN-TIE-20261203-001` (written covers and ties), `ONE-HELD-20261202-001` and `LEAN-TOWER-20261203-001` (the tower).

## Intuitions (links, not evidence)

- **The majority gadget.** NAE(x, y, o), NAE(x, z, o), NAE(y, z, o) hold exactly when o = ¬maj(x, y, z): the
  literature's expression of a majority by not-all-equal clauses. Holding a reading is computing it with three knots.
- **Reading through a coupling, not growing.** An outer tower tied to the readings by gadgets binds them the way any
  constraint system binds the variables it is coupled to: the binding comes from the coupled system (here a copy of P6),
  as a code's checks bind the symbols they read without the symbols' source taking part.
- **Partial visibility.** The gate reads only held distinctions, so a stage can hold relations among readings that the
  gate would refuse among distinctions; holding more readings makes them visible and refused. This is the first come,
  first kept of TOWER-AMONG one layer up.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — readings held as distinctions | **Status:** Partially successful (referee pending) | Surroundings can hold A and B readings and carry strict outer layers on them, through the gate; but the binding is their own pattern's, C readings stay out of reach, and none of it arises from the sampled surroundings |
| Local direction — the next layer from the surroundings | Practically exhausted for written outer copies | An outer copy shows repetition, not something new; what remains is whether any cover lets a whole crossing be held |
| Broader exploration — growth laws for towers (G18) | Known alternatives | A gate admitting relations of either shape lets C readings be held; a law whose births hold readings is untested |
| Long-term goal — G18 and the recursion rung (A339, A347) | Obstruction learned | The tower's crossings cannot be read and bound from outside under the registered gate; what outside knots can bind there is a copy they bring themselves |

**Next step:** Research directions — selected: #1

The directions are the advisor's (at extra-high effort, at the close; `docs/ADVISOR_HIVEMIND.md`), with my checks after
the table.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | A crossing wholly held, cover by cover | 3/3 — either outcome moves the rung | 3/3 — `which.py` generalizes | Hold every set of groups for P6, S6, F5, T7, C7, then every binding cover on three blocks of three → stop when each cover is classed (the advisor expects none holds all three) | Selected · awaiting go-ahead |
| 2 | The gate one layer up under partial holding | 2/3 | 3/3 | Sets of knots on held readings, the tower-laws column, mixed layers → stop when the readings layer's admissions are classed by which witnesses are unheld | Alternative · awaiting go-ahead |
| 3 | A law whose births hold readings (three knots through one new distinction), from one knot | 2/3 | 2/3 | Exact chance of the ten-knot stage; grow under that law → stop at the first strict structure of held readings, or a refusal | Alternative · deferred |
| 4 | The gate that admits relations of either shape, written as a law that lays | 1/3 | 2/3 | Define the laying → stop when its keeps are classed | Alternative · deferred |
| 5 | Leftovers: the open C case above the bottom layer, a knot across layers, rates for longer routes | 1/3 | 3/3 | Read them | Alternative · deferred |

- **#1**: why either outcome moves the rung (the advisor): if no cover lets all three groups be held, a crossing bound by
  a cover is held by no part of any larger stage; if one does, the gate itself demands the knot above. Checked here: P6
  and S6 refuse every C reading (`which.json`); by hand F5 fails differently (the advisor), not run. Bound: small exact
  cases, all five patterns at heights 1 and 2.
- **#2**: checked here: the tower-laws column (0 of 216) and the two predictions (the missing readings refused; the outer
  P6 inside group A kept) came out as the advisor said, and so did 672 of 816 at height 3.
- **#3**: the least routes' chances (above) are the first step's lower end; the advisor expects repetition under A347.
- Not recommended by the advisor, and I agree: an outer tower on the outer tower's readings (the same construction and
  the same C obstacle); more outer patterns with matched groups; more values of b.

**Corrections:** none (nothing of this study was published before the advisor's review; its corrections to the draft —
the C claim's scope, the outer layers' dependence on unheld readings, the gate in the swap, a rate that ignored refusal
of the birth itself — were made before the first commit).
**Goals:** G18 checkpoint row (Obstruction learned).
**Assumptions:** A356 entered (this study's written choices; scaffold).
**Scaffolds:** the readings held and the outer pattern (tested: 20 triples, two group choices, P6 and S6 outer, heights 2
to 4; the binding is the pattern's own), the order of births (the outer layer passes only before the exposing readings
are held), the registered gate (tested: the gate admitting relations of either shape), the tower (S6), the weightings
(both, two b); none is expected to stay in the model.
