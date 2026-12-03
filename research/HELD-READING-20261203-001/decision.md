# Readings held as distinctions — what stands

`HELD-READING-20261203-001`. An exploratory study, not frozen (`README.md`); outputs in `out/`. **Refereed**
([referee-R1/report.md](referee-R1/report.md)): **refuted, with two Blocks**, folded in below (3 December 2026,
`docs/CORRECTIONS.md`). The first version said the surroundings cannot hold a whole crossing and that a fully held layer
is, to the gate, a copy of groups A and B one height down; both were wrong. The first version is commit f239a6842.

**Answer (after the referee).** Under the registered gate the surroundings **can** hold a whole crossing of the strict
tower and lay the knot on its three readings, every birth through the gate (the referee's construction: at P6^3 the
layer-2 crossing (0, 3, 6) in 184 births, or in 508 births with every state of the tower still extending), but then the
tower is no longer strict: 144 of its 216 laws are needed at its top. And a C reading above the bottom layer can be held
with the tower kept strict (19 births at P6^2 hold the C top reading, all 36 laws still needed). What stands from the
first version: A and B readings can be held at every layer read; at the bottom layer no C reading can be held by any
arrangement, and the opposite of a C reading at no layer (proved); outer strict layers on held A and B readings pass the
gate, their binding surviving the removal of every tower law, though each outer law's triple of tower readings is bound
only by the tower and the outside knots together; they pass only while the readings that would expose them stay
unheld; single knots on a fully held layer behave as on groups A and B one height down (8 of 20, 672 of 816, and
23,400 of 24,804 at height 4, the referee), but sets of knots do not (five knots pass at height 3 whose counterpart
below is refused). In the sampled surroundings: none of 9,460 sampled stages holds a reading, but those samples kept at most 16 outside
knots, so they could contain only the small arrangements (one held reading, three knots; the ten-knot stage), not the
whole crossing, the outer layers or the 19-birth C holding (corrected; Codex's reading, `docs/CORRECTIONS.md`); the
least routes have chances of 10^−13 to 10^−9 with a new output, and up to 4.1 × 10^−8 under W_pair(0.6) when an existing
C distinction serves as the output (three births, the referee). The open question is now sharper: can a whole crossing
be held with every tower law still needed?

## Which readings can be held (`which.py`, proved and computed)

- **The majority gadget is forced** for three held distinctions and a distinct output (narrowed by the referee). Three
  knots (x, y, o), (x, z, o), (y, z, o) on a block hold o = −maj(x, y, z). Conversely, under the registered gate a stage
  holding a distinction equal to −maj of three held distinctions holds the three knots
  (the triple (x, y, o) misses exactly 000 and 111, an implied relation the gate refuses unless it is a knot), and one
  equal to +maj is refused (the triple misses 001 and 110). A reading of a higher layer can be held by the gadget on the
  held readings beneath it, or without holding them (the referee's construction below).
- **A and B readings: yes, at every layer.** At P6^h, h = 1, 2, 3, every A and B reading of every layer up to the top
  can be held alone, and all of them together (6, 24 and 78 births, every prefix through the gate); at h = 1 and 2 the
  tower's next layer grows with all of them held.
- **C readings: not at the bottom layer, yes above it.** Proved (the advisor's arguments, checked): at the bottom layer
  no arrangement holds a C block's reading, of either sign, because two members of a C block are allowed C words of one pair (A[p], B[p])
  (TOWER-AMONG's Lemma T, as narrowed by its referee) and the forced gadget knot then makes (A[p], B[p], o) a bond of
  another shape; the opposite of a C reading is held at no layer (A[p] = B[p] = w forces the reading to 1 − w for a pair
  whose words fit the block); computed, every C reading at every layer is refused at its first gadget knot (P6 and S6,
  h = 1 to 3). **Refuted where the first version said "never": the reading itself (not its opposite) can be held at
  every layer from 2 up** (the referee, `referee-R1/proofs.md`): fresh pairs (u_i, v_i), each tied by knots to an output
  o and to four inputs spread over two blocks and two members of each, with two chains of knots on the pairs that force
  some pair to agree; then that pair's four inputs equal o and the iterated majority equals o. At P6^2, 19 births hold
  the C top reading, every prefix through the gate, all 36 tower laws still needed.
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
| P6^3, the registered gate, the whole layer-2 crossing (0, 3, 6) held by the referee's construction, with the knot on its three readings (the knot is implied by the rest) | 184 (508 with every tower state extending) | yes | the crossing is already bound; the three held readings take its six words | — | **144 of 216**, 6 words | — |
| P6^2, the same for the top crossing | 175 | yes | — | — | 0 of 36 | — |
| P6^2, a gate refusing only a lost state, a frozen distinction or a tie (relations of either shape admitted, none laid), a whole crossing held with a knot | 10 | yes (refused by the registered gate at the first C knot) | no: the crossing is already bound (6 words without the knot) | the knot is spare | — | — |

- **Both kinds.** Each outer layer and the outer two-layer tower is strict when its top is read from the tower's
  readings: bound, and freed by removing any one outside knot (outer laws or gadgets). Read from the held distinctions
  themselves the gadgets are needed for nothing (0 of 27, 0 of 81): the outer pattern binds its own top. And no tower law
  is needed for the outer binding (0 of 216, `outer_checks.py`; it survives removing all of them together, the
  referee). But the two structures do not share distinctions and nothing else: for each of the 96 outer laws read by the
  referee, the triple of tower readings it binds takes all eight words under the tower alone and under the outside knots
  alone, and six jointly. Holding a whole crossing (possible under the registered gate, above) costs the tower its
  strictness.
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
  constant lift), so single knots on a fully held layer are kept or refused as on groups A and B one height down (also
  23,400 of 24,804 at height 4, the referee). **Refuted for sets of knots** (the referee): five knots on held readings
  pass at height 3 with all 18 held, while below their only defect is an unlaid knot on A[4], B[7], C[8]; and holding
  readings of another layer can change a single knot's verdict. The gate does not see the readings layer as a copy.

## How often (`rates.py`, exact; TOWER-AMONG's samples)

Beside P6^2 (27 distinctions), the chance that the first births hold one reading, summed over the orders of the
births (`out/rates.json`; a proposal repeating a distinction or a knot is drawn again; one the gate refuses is not
made):

| Weighting | The first three births hold one given A or B reading | ... some A or B reading (six blocks) | Least route under W_pair: (x, t, o) with t x's B partner and o new, then the gadget (four births, one block) |
| --- | ---: | ---: | ---: |
| W_one(0.3) | 5.5 × 10⁻¹² | 3.3 × 10⁻¹¹ | — |
| W_one(0.6) | 1.5 × 10⁻¹⁰ | 8.9 × 10⁻¹⁰ | — |
| W_pair(0.3) | 0 with a new output (two block members share no knot) | 0 | 2.4 × 10⁻¹³ |
| W_pair(0.6) | 0 | 0 | 2.0 × 10⁻¹² |

These are the least routes only (later births can complete a gadget among others); a proposal the gate would refuse is
never a birth (the first computation omitted this; corrected before publication). With x's C partner in place of B the
W_pair route is refused at its third birth. These assume a new output: with an existing distinction as the output (C
distinction 18 for the block (0, 1, 2)) all six three-birth orders pass under W_pair, and the chance that the first three
births hold some bottom reading is 3.2 × 10⁻⁹ at b = 0.3 and 4.1 × 10⁻⁸ at 0.6 (the referee, `referee-R1/rates_note.md`;
the exact four-birth value at 0.3 is 14149/59661460130828608). No chance was counted for the larger arrangements.

- **Sampled** (`scan.py`, `out/scan.json`): of the 9,460 sampled stages of TOWER-AMONG (W_one(b), W_pair(b), b = 0.3, 0.6, up to 16 outside knots, h =
  1 to 3, before and during the layer) none holds a reading; 32 hold two of the three knots of a gadget.
- The samples kept at most 16 outside knots, so the zero speaks only to arrangements of at most 16 knots (one held
  reading; the ten-knot stage), not to the outer layers or the whole crossing; a sampled run with 40 outside births is
  in `TOWERS-JOINED-20261203-001`.
- So the knot one layer up arises here only from a built arrangement. It is possible under the law (every birth is a
  legal one-distinction birth through the gate), a sample under A347; its rarity under these weightings is a note, not a
  grade.

## About the model or about a scaffold

| Result | Scaffold | Tested under another choice | About |
| --- | --- | --- | --- |
| A and B readings held; C at the bottom layer never, its opposite at no layer; C above it yes; a whole crossing yes, at the cost of strictness | the registered gate; how a reading is held | gadgets against the referee's chains of pairs (the result changed); a gate refusing only a lost state, frozen distinction or tie | the registered gate and the arrangement |
| A held reading forces the gadget | — | — | the registered gate (proved) |
| Surroundings bind A/B readings one layer up, every knot needed | the written readings and outer pattern | 20 triples; groups as blocks or across; outer P6 or S6; heights 2 to 4 | the surroundings' own pattern: no tower law is needed |
| An outer layer passes the gate | which readings are held | the missing B readings held afterwards: refused | the order of arrival (first come, first kept) |
| Single knots on a fully held layer behave as on groups A and B one height down; sets of knots do not | which readings are held | three held vs all six (height 2), all 18 (height 3), height 4 | the model, for single knots |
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
| This attempt — readings held as distinctions | **Status:** Partially successful (refereed: refuted, two Blocks) | Held A/B readings and outer layers stand; the claimed exclusion of a whole crossing and the layer-as-copy equivalence fell |
| Local direction — the next layer from the surroundings | Continue | A whole crossing can be held under the registered gate; whether with the tower kept strict is open |
| Broader exploration — growth laws for towers (G18) | Known alternatives | Chains of pairs hold readings without gadgets; a law whose births do so is untested |
| Long-term goal — G18 and the recursion rung (A339, A347) | Capability gained | A wholly held crossing with its knot, under the registered gate, built; the tower then needs 144 of 216 laws |

**Next step:** Research directions — selected: #1

The directions were the advisor's (at the close); the referee's result reorders them, and its one direction becomes #1.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Hold a whole crossing with every tower law still needed (the referee's) | 3/3 — a crossing read and bound from outside with the tower intact | 2/3 — construction and checker exist | Test the 216 law deletions on the 184- and 508-birth stages and vary the chains → stop at a witness or an obstruction | Selected · awaiting go-ahead |
| 2 | A crossing wholly held, cover by cover (the advisor's #1, now partly answered for P6) | 2/3 | 3/3 | The referee's construction on S6, F5, T7, C7 → stop when each is classed | Alternative · awaiting go-ahead |
| 3 | The gate one layer up for sets of knots (the advisor's #2, sharpened by the five-knot set) | 2/3 | 3/3 | Classify sets of knots on fully held layers → stop when the admissions are classed | Alternative · deferred |
| 4 | A law whose births hold readings, from one knot | 2/3 | 2/3 | Exact chance of the least crossing-holding arrangement → stop at the first strict structure of held readings | Alternative · deferred |
| 5 | Leftovers (laying relations of either shape as a law; rates for longer routes) | 1/3 | 3/3 | Read them | Alternative · deferred |

**Corrections:** two Blocks (the surroundings can hold a whole crossing; a fully held layer is not a copy for sets of
knots) and narrowings (the forced gadget's scope, the outer layers' joint binding, the rates with an existing output),
logged in `docs/CORRECTIONS.md`.
**Goals:** G18 checkpoint row changed from Obstruction learned to Capability gained.
**Assumptions:** A356 records that the written way of holding a reading changed the result.
**Scaffolds:** how a reading is held (gadgets against chains of pairs: the result is about this), the readings and outer
pattern written, the order of births, the registered gate (the other gate tested), the tower (S6), the weightings.
