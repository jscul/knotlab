# Hold a whole crossing with every tower law still needed — what stands

`HOLD-STRICT-20261203-001`. An exploratory study, not frozen; outputs in `out/`. **Refereed**
([referee-R1/report.md](referee-R1/report.md)): **refuted, with a Block**, folded in below (3 December 2026,
`docs/CORRECTIONS.md`). The first version (commit 15a4687ca) said a whole crossing of one tower could not be held with
every law needed in the class it read, left the general question open, and said the knot on a held crossing never needs
a tower law; the referee settled the question the other way and broke the knot claim. It takes the question
HELD-READING's referee left: the surroundings can hold a whole crossing of the strict tower under the registered gate (184
births at P6^3), but the tower then needs only 144 of its 216 laws; can every law stay needed?

**Answer (after the referee).** **Yes.** The referee's 502-birth construction holds the whole crossing (0, 3, 6) of P6^3
(all three layer-2 readings, with the knot on the three outputs), every birth through the registered gate and sharing a
distinction with the stage, and **every one of the 216 tower laws stays needed at the tower's top**: the C reading is
held through the tower's own pairs, interleaved with fresh certificate pairs in two odd lists, so removing any one of the
72 laws beneath the C block breaks the C holding (72 of 72), and the A and B readings are held by parts that extend every
word. What this study proved still holds in its class, now stated as the referee sharpened it: when the C output is new
and its holding survives each single removal of a law beneath the two crossings meeting its block, all 72 of those laws
are lost, and 72 is sharp (the referee's 184 and 508 births); with an existing C distinction as output the sharp loss is
64 (68 for a whole crossing). The knot on the held outputs is not always free of the tower: with an existing output,
four tower laws are each needed to imply it; in the 502-birth stage the three outputs stay bound by the outside knots
alone, so what needs the tower there is the outputs' equality with the readings, not their knot. Built only: no held
reading in 9,460 sampled stages, whose 16 outside births could not reach even the 19-birth route.

**But across towers it works** (`upper.py`, the advisor's first lead, run as a first step): three separate P6^2, each
C top reading held through its own pairs (19 births each), and one knot on the three held readings. Every birth passes
the gate; the knot binds the three towers' C top readings; **every one of the 108 tower laws is needed for that
binding**, and each tower keeps all 36 laws needed at its own top. Of the 58 outside knots, 31 are needed for it and the
other 27 are the anchors the gate forces (implied by the rest): strict up to forced knots (A339's fourth reading). With
the readings held without the towers (fresh pairs) the same knot needs 0 of 108. So a knot one layer up can arise that
needs every law beneath it, when it joins readings of different towers held through those towers. Built only: the 9,460 sampled
stages of HELD-READING kept at most 16 outside knots and could not contain the 19 births, so their zero is no evidence
here (corrected); the chance of the 19 births is counted in `TOWERS-JOINED-20261203-001`.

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

## Why every holding in the class loses those 72 laws (proof; the class as the advisor and the referee sharpened it: a new C output, its holding surviving each single removal)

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

Consequently a held whole crossing, which needs o_C, loses at least these 72 laws in this class, and 72 is sharp. The
knot on the three outputs is then implied without tower laws (if o_A = o_B = v, step 2 gives an agreeing pair whose
anchor forbids o_C = v), but only while that anchor survives: **withdrawn as stated for any holding** ("whatever holds C",
the referee: with an existing C distinction as output, eight anchors are tower laws, the loss is 64, and four tower laws
are each needed to imply the knot). "Bound from outside" in steps 3 and 4 is per single removal: in a 47-birth stage the
C holding survives every single removal, yet removing the 72 together frees both crossings (the referee). Holding A and B readings by the referee's parts costs nothing (computed: 216 of 216 needed; the reason is not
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

All four are refused for an implied knot left unheld; with those laid (15, 9, 17 and 11 knots), 64, 0, 67 and 5
relations of another shape remain (the referee; `through_closure.json` covered two): the nine-pair C-only stage passes
after laying (37 births, every prefix) and keeps 72 tower laws needed. The advisor traces these to the written choices, not to holding through the tower: the
three-step list (0, 17, 9, 0) joins pairs 9 and 17, which share C words, and the compact A and B parts beside the lists
force A_3, A_6 and B_7. So these rows say nothing about holdings through the tower in general; at P6^2 one passes.

## About the model or about a scaffold

| Result | Scaffold | Tested under another choice | About |
| --- | --- | --- | --- |
| A C holding that does not need the tower loses the 72 laws | which crossing (layer 2 of P6^3) | the proof is for any such holding; P6^2's top | the model (proved) |
| The knot on the held crossing needs no tower law | the referee's construction | without the knot; all tower laws removed | the model, for holdings in that class |
| Holdings through the tower refused | the chains' index lists and the compact parts | two lists, with and without A, B and the knot | the construction tried, not every holding |
| A knot across three towers needs all 108 laws | holdings through each tower's pairs; three P6^2 | holdings with fresh pairs: 0 of 108 | the holding's kind (built) |
| Built only | — | HELD-READING's 9,460 samples cannot contain the 19 births (at most 16 outside knots); the chance is counted in TOWERS-JOINED | the weighting |

## Prior work in the program

`HELD-READING-20261203-001` and its referee (the 184- and 508-birth constructions, the 19-birth C top reading at P6^2);
`TOWER-AMONG-20261203-001` (Lemma T, the allowed C words of a pair); `TIED-COPIES-20261203-001` (parts the rest never
restricts).

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — a whole crossing held with every tower law needed | **Status:** Successful (by the referee's construction; this study's bound narrowed) | 502 births at P6^3 keep all 216 laws needed; the 72-law bound holds for new outputs whose holding survives single removals; across three towers a knot on held tops needs all 108 laws |
| Local direction — holdings through the tower | Continue | Through-tower holdings keep every law; nothing yet arises without being written |
| Broader exploration — growth laws for towers (G18) | Known alternatives | 424 of the 502 births share a held pair, 78 only one distinction; a held-pair-only order is open |
| Long-term goal — G18 and the recursion rung (A339, A347) | Capability gained | A crossing read and bound from outside with the tower intact, and a knot one layer up across towers that needs every law beneath it; both built |

**Next step:** Research directions — selected: #1

The directions are the advisor's from the close, with the referee's one added as #3.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Towers under a pattern, joined by knots on their held tops (nine and 27 towers under P6, P6^2) | 3/3 | 3/3 | Nine P6^2 under P6 with the upper top held the same way → first refusal or a strict two-layer reading | Selected · awaiting go-ahead |
| 2 | The laying rule on the private parts (the anchors the law's own) | 2/3 | 3/3 | Run → stop when classed | Alternative · awaiting go-ahead |
| 3 | A whole crossing by held-pair births alone (the referee's) | 2/3 | 2/3 | An eligible order or an unavoidable ineligible birth | Alternative · deferred |
| 4 | Which patterns lend a reading upward (S6, T7, C7, F5) | 2/3 | 3/3 | Class each | Alternative · deferred |
| 5 | Leftovers (chance of the 19 births, P6^4 layer 2, least birth counts) | 1/3 | 3/3 | Read them | Alternative · deferred |

**Corrections:** a Block (the unrestricted 72-law bound and the knot claim "whatever holds C"; the open question settled
the other way) and narrowings, logged in `docs/CORRECTIONS.md`.
**Goals:** G18 checkpoint row (Capability gained), reworded.
**Assumptions:** A358's history records that the output's identity and single against simultaneous removal change the
result.
**Scaffolds:** the crossing and height, the holding's lists and pair order (the referee's role ordering decides 152 or
216 laws needed), new or existing outputs, three separate towers; none is expected to stay in the model.
