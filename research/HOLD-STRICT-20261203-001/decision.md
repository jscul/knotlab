# Hold a whole crossing with every tower law still needed — what stands

`HOLD-STRICT-20261203-001`. An exploratory study, not frozen; outputs in `out/`. **Referee pending.** It takes the
question HELD-READING's referee left: the surroundings can hold a whole crossing of the strict tower under the registered
gate (184 births at P6^3), but the tower then needs only 144 of its 216 laws; can every law stay needed, and if not, how
few must be lost?

**Answer.** For one tower's own crossing, not by any holding in the class read here: if the C reading is held in a way
that survives the removal of any one law beneath the two crossings meeting its block, every one of those laws is lost
(72 at P6^3; proved), and the referee's construction loses exactly those, so it is the least loss in that class. The
loss is the anchors': once o_C is held the gate requires the knots (A[p], B[p], o_C) for the 18 pairs whose allowed C
words meet the block, and those knots, not the C part itself, bind both crossings from outside. Holding the A and B
readings costs no law (computed for the referee's parts). The knot on a held crossing never needs a tower law, whatever
holds C: equal A and B outputs give an agreeing pair whose anchor forbids the third. The one holding through the tower
known to pass the gate is the referee's for the C top reading at P6^2 (19 births, all 36 laws needed); the variants tried
here for a layer-2 block of P6^3 are refused, by their written lists and parts, so whether a crossing of one tower can be
held with every law needed stays open (the advisor puts a spliced design near even).

**But across towers it works** (`upper.py`, the advisor's first lead, run as a first step): three separate P6^2, each
C top reading held through its own pairs (19 births each), and one knot on the three held readings. Every birth passes
the gate; the knot binds the three towers' C top readings; **every one of the 108 tower laws is needed for that
binding**, and each tower keeps all 36 laws needed at its own top. Of the 58 outside knots, 31 are needed for it and the
other 27 are the anchors the gate forces (implied by the rest): strict up to forced knots (A339's fourth reading). With
the readings held without the towers (fresh pairs) the same knot needs 0 of 108. So a knot one layer up can arise that
needs every law beneath it, when it joins readings of different towers held through those towers. Built only: under
W_one(b) and W_pair(b) at b = 0.3, 0.6 no held reading appeared in 9,460 sampled stages (HELD-READING); the chance of the
19 births was not counted.

## Where the 72 laws go (`lost.py`, `parts.py`, computed)

The referee's 184-birth stage at P6^3 (crossing (0, 3, 6) of layer 2: A block 0, B block 3, C block 6) split into its
pieces, each read with this study's gate and readings:

| Pieces laid beside P6^3 | Outside knots | Gate | Tower laws needed (of 216) | Spare, by the layer-2 crossing they lie beneath | Crossing (0,3,6) bound by outside knots alone | Crossing (2,5,6) likewise |
| --- | ---: | --- | ---: | --- | --- | --- |
| A part (reads A block 0 only) | 55 | passes | 216 | none | no | no |
| B part | 55 | passes | 216 | none | no | no |
| A and B parts | 110 | passes | 216 | none | no | no |
| C part alone | 55 | refused (an implied knot unheld: the anchors are missing) | 216 | none | no | no |
| C part and the 18 knots (A[p], B[p], o_C) the gate then requires | 73 | passes | **144** | (0,3,6): 36, (2,5,6): 36 | **yes** | **yes** |
| All parts and those knots, no knot on the outputs | 183 | refused (the knot on the outputs is implied) | 144 | the same | yes | yes |
| Everything (the referee's stage) | 184 | passes | 144 | the same | yes | yes |

The crossing is bound with every tower law removed (`lost.py`), and the 508-birth version that keeps every tower state
loses the same 144/216 (the referee).

## Why every holding in the class loses those 72 laws (proof; the class as the advisor corrected it)

Let o_C hold the C reading r_C of a layer-2 C block, so o_C = r_C in every state of the stage, and also in the stage
less any one law beneath the two crossings meeting the block. In the referee's form the tower's laws are NAE(A[p], B[p], C[q]), q an allowed C word of
the pair (A[p], B[p]).
1. **The gate requires the anchors.** For a pair (A[p], B[p]) whose allowed C words meet the block in the four words of
   two sub-blocks and two members of each (the 18 pairs whose first letter is 0 or 2), A[p] = B[p] = w forces those four
   to 1 − w, hence r_C = 1 − w, hence o_C = 1 − w: the triple (A[p], B[p], o_C) misses 000 and 111, an implied knot the
   gate refuses unless it is laid.
2. **Two such majorities always share a word.** If the A and B readings of the crossing's blocks (A block 0 and B block
   3, words with first letter 0) are both v, then a set of at least two sub-blocks, each with at least two members equal
   to v, is chosen in each group; two such sets of the same nine words share a word p, so A[p] = B[p] = v.
3. **So the crossing is bound from outside.** If the crossing's three readings were all v, step 2 gives a pair equal to v,
   its anchor gives o_C = 1 − v, but o_C = r_C = v: no such state. The same holds for the other crossing meeting the C
   block ((2, 5, 6), words with first letter 2).
4. **So the laws beneath both crossings are spare.** Removing a law beneath either crossing leaves the other crossings
   bound by their own laws and this one bound from outside; the top stays bound (the pattern binds its top whenever its
   six crossings are bound).

Consequently a held whole crossing, which needs o_C, loses at least these 72 laws in this class. The knot on the three
outputs needs no tower law whatever holds C: if o_A = o_B = v, step 2 gives an agreeing pair whose anchor forbids
o_C = v. Holding A and B readings by the referee's parts costs nothing (computed: 216 of 216 needed; the reason is not
proved). The argument is for P6^3's layer-2 crossings; for a C block of layer l in P6^h the count is 2^(h − l) · 6^l laws
(2^(h − l) crossings meet it; the advisor, by hand, not run), and at P6^2 a whole top crossing so held leaves no law
needed (the referee's 175 births).

## Holding the C reading through the tower (`through.py`, `out/through_closure.json`)

To keep the 72 laws needed, the C holding must fail whenever any one of them is removed. The referee's height-2
construction does this for the C top reading alone (19 births, all 36 laws needed): its pairs are the tower's own pairs,
so the knots tying a pair to its four inputs are tower laws. Run here at P6^3 for crossing (0, 3, 6), with the chains
over the nine pairs of first letter 0 or over all 18, with and without the A and B parts and the knot:

| Variant | Outside knots | Gate | Why | Tower laws needed (before any laying) |
| --- | ---: | --- | --- | ---: |
| Through the 9 pairs, A and B parts, knot | 139 | refused | 64 bonds of another shape, 15 implied knots | 36 |
| Through the 9 pairs only | 28 | refused | implied knots | 108 |
| Through all 18 pairs, A and B parts, knot | 149 | refused | implied knots | 112 |
| Through all 18 pairs only | 38 | refused | 5 bonds of another shape, 11 implied knots | 184 |

All four are refused for an implied knot left unheld; with those laid, two of them still hold bonds of another shape
(`through_closure.json`). The advisor traces these to the written choices, not to holding through the tower: the
three-step list (0, 17, 9, 0) joins pairs 9 and 17, which share C words, and the compact A and B parts beside the lists
force A_3, A_6 and B_7. So these rows say nothing about holdings through the tower in general; at P6^2 one passes.

## About the model or about a scaffold

| Result | Scaffold | Tested under another choice | About |
| --- | --- | --- | --- |
| A C holding that does not need the tower loses the 72 laws | which crossing (layer 2 of P6^3) | the proof is for any such holding; P6^2's top | the model (proved) |
| The knot on the held crossing needs no tower law | the referee's construction | without the knot; all tower laws removed | the model, for holdings in that class |
| Holdings through the tower refused | the chains' index lists and the compact parts | two lists, with and without A, B and the knot | the construction tried, not every holding |
| A knot across three towers needs all 108 laws | holdings through each tower's pairs; three P6^2 | holdings with fresh pairs: 0 of 108 | the holding's kind (built) |
| Built only | — | HELD-READING's 9,460 samples under W_one(b), W_pair(b), b = 0.3, 0.6 | the weighting |

## Prior work in the program

`HELD-READING-20261203-001` and its referee (the 184- and 508-birth constructions, the 19-birth C top reading at P6^2);
`TOWER-AMONG-20261203-001` (Lemma T, the allowed C words of a pair); `TIED-COPIES-20261203-001` (parts the rest never
restricts).

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — a whole crossing held with every tower law needed | **Status:** Partially successful (referee pending) | Least loss 72 proved for holdings that survive the removal of a law; the knot on a held crossing of one tower needs no law; across three towers a knot one layer up needs all 108 |
| Local direction — holdings through the tower | Continue | Through each tower's own pairs works across towers; inside one tower, open |
| Broader exploration — growth laws for towers (G18) | Known alternatives | The laying rule on the private parts would make the required anchors the law's own |
| Long-term goal — G18 and the recursion rung (A339, A347) | Capability gained | The first knot one layer up that needs every law beneath it, through the gate, built |

**Next step:** Research directions — selected: #1

The directions are the advisor's (at extra-high effort, at the close; `docs/ADVISOR_HIVEMIND.md`), with my checks.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Towers under a pattern, joined by knots on their held tops: nine and 27 towers under P6 and P6^2, the upper top held the same way | 3/3 — a two-layer structure whose upper layer needs every lower law | 3/3 — the three-tower stage ran | Three towers ran (108 of 108); nine P6^2 under P6 with its own C top held → stop at the first refusal or a strict two-layer reading | Selected · awaiting go-ahead |
| 2 | The spliced holding for one tower's own crossing (fresh certificate pairs with the tower's pairs in two lists) | 2/3 — settles the referee's question; gate near even | 2/3 | Build and read → 216 needed through the gate, or a bond surviving three list designs | Alternative · awaiting go-ahead |
| 3 | The registered gate with the laying rule on the private parts | 2/3 | 3/3 | Run → the law lays the anchors and the knot | Alternative · deferred |
| 4 | Which patterns lend a reading upward (S6, T7, C7, F5) | 2/3 | 3/3 | Class each → stop when classed | Alternative · deferred |
| 5 | The exact chance of the 19 births under W_pair | 1/3 | 2/3 | Count the least route | Alternative · deferred |
| 6 | Leftovers (closure of all four `through.py` rows, `lost.py all`, P6^4 layer 2) | 1/3 | 3/3 | Read them | Alternative · deferred |

- **#1**: checked here, its first step came out as the advisor predicted (108 of 108 laws needed, each tower 36 of 36,
  the 27 anchors the only spare outside knots, the fresh-pair control 0 of 108). Uncertainty: whether a ninth or 27th
  tower's held tops can be joined by a P6 pattern of knots that the gate keeps, and whether that pattern's own top can be
  held the same way. Bound: small exact stages, a few hundred births.
- **#2**: the advisor's design is unchecked; my four rows do not bear on it.
- Not recommended by the advisor, and I agree: more lists over tower pairs alone; holdings without the tower on other
  blocks; more sampling for held readings.

**Corrections:** none published (the advisor's corrections to the draft were made before the first commit).
**Goals:** G18 checkpoint row (Capability gained).
**Assumptions:** A358 entered (this study's written choices; scaffold).
**Scaffolds:** the crossing and height, the holding (through the tower's pairs or fresh), the chains' lists, the three
separate towers; none is expected to stay in the model.
