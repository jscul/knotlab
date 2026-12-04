# What carries every knot needed up a height? — what stands

`STRICT-UP-20261203-001`. An exploratory study at the coordinator's go-ahead (the advisor's direction 1 after
`PAIR-GROW-20261203-001`); PAIR-GROW's law (`pairgrow.py`, A357) run beneath layers above of different kinds. Outputs in
`out/`. **Refereed** ([referee-R1/report.md](referee-R1/report.md)): confirmed with fixes, no Block to the sampled
height-3 result, **a Block to the claim that strict growth needs a completion at every crossing**; folded in below
(3 December 2026, `docs/CORRECTIONS.md`). The advisor predicted the outcome beneath P6² before the run (PAIR-GROW's close) and, at
this close, broke the thread's first explanation and proposed the criterion used below (`docs/ADVISOR_HIVEMIND.md`).

**Answer: growing height 3 pair by pair ends strict beneath P6² and S6², and not beneath F5², the 27-knot least layer
or PAIR-GROW's grown layers. With the bound: beneath P6² 8 of 8 layers finish, 6 strict after thinning and 2 strict up
to two forced knots each (A339's reading (d)); beneath S6² 4 of 4, all strict; beneath F5² and the 27-knot layer 4 of
4 each, none strict in the samples (9 to 43 knots needed for a crossing but spare at the top); beneath C7² none
finishes. These are sampled rates: strict growth is possible under the same law beneath F5², the 27-knot layer and C7²
too (the referee: the written substitutions there are legal birth orders of 125, 162 and 343 births, every prefix
through the gate, each unit stopping on its last birth, each with positive chance under the even weighting). What
separates the layers above in the samples, read without naming groups: whether every crossing has a **completion** (a state of the
layer above breaking that crossing, keeping every other knot, with the top equal, in which every other knot holding one
of its distinctions has its other two unequal). P6² and S6² have one at all 36 crossings; F5² at 9 of 25, the 27-knot
layer 12 of 27, C7² 5 of 49, PAIR-GROW's grown layers 6 or 7 of 33 to 35. Beneath F5², the 27-knot layer and a P6²
with one knot added, every spare knot lies in the need set of a crossing without a completion; but beneath PAIR-GROW's
grown layers 17 spare knots lie in need sets of crossings with one, all at crossings sharing a pair, which the
advisor's argument excluded. The written substitution is strict in the six supplied rows (not beneath P6² plus one
knot, where its 6 spare knots are the added crossing's cover). The ten strict bound-arm height-3 layers have
completions at only 11 to 23 of their 167 to 182 crossings; whether a fourth layer grown beneath them keeps spare knots
is not measured (the referee found a spare knot in each of ten written substitutions beneath them). The check keeps
every state of the layer above by construction; the no-check control was strict in 3 of 4 beneath P6² and 1 of 2
beneath S6² and lost 672 to 36,000 of the states above in 5 of its 6 layers.**

- **The law** (A357; nothing new written). Units of crossings sharing two distinctions; births on any knot of the
  unit's pool, drawn evenly over the legal ones, under the registered gate on the whole stage and the check at k = 0 (the
  crossing knots) or none; a stuck unit regrown up to 20 attempts; thinned in passes.
- **The layers above** (samples, A347; `strictup.py`). P6², S6², F5², C7² (each pattern's plain layer, the pattern as
  layer 1), the 27-knot least layer (CHECK-ABOVE), P6² with one knot (0,10,24) added, and PAIR-GROW's four grown
  layers (their growth is PAIR-GROW's). HELD-TIE's 48-knot stage is one unit of 48 crossings, grown whole by this law;
  not run.
- **Beneath P6² and S6²: strict** (computed, exact readings). Bound: P6² 8 of 8 finished (328 to 381 knots grown, 170
  to 180 after thinning), 6 strict, 2 with 2 knots each kept only because dropping them fails the gate; S6² 4 of 4, all
  strict (167 to 182). No state of the layer above lost. Control: P6² 4 of 4 finished, 3 strict, one with 2 forced
  knots; S6² 2 of 2, one strict, one with 2 knots needed for a crossing but spare at the top; 5 of the 6 lose states of
  the layer above after thinning (672 to 36,000 of about 500,000), and the one that loses none is strict with 20 knots
  off the crossings.
- **Beneath F5² and the 27-knot layer: binding with spare knots** (computed). Bound: F5² 4 of 4 finished (148 to 152
  knots after thinning, 107 to 126 needed at the top), the 27-knot layer 4 of 4 (150 to 159, 125 to 146 needed); every
  spare knot is needed for a crossing. Controls 0 of 2 each. C7², bound: 0 of 2 (one stopped at a unit of 9, one at a
  unit of 3).
- **The thread's first explanation fails** (computed; `private.py`, `completion.py`). "Every unit owns its group-0 and
  group-1 distinctions" holds of P6² and S6² only, but it names groups: P6² with groups 1 and 2 exchanged has 0 of 9
  such units; with the bound the pools correspond and the referee reproduced all eight seeded histories by carrying the
  offer order across (re-sorting the offers changes the thinnings), while without the bound the first pool grows from
  243 to 972 offers. HELD-TIE's 48-knot stage is a single unit, private with nothing outside it. And beneath P6² with one knot added (two units no
  longer owning their distinctions), all 6 layers finish with 5 or 6 spare knots each, every one in the need set of the
  added knot, which is itself spare at the top of its layer above; the two units that lost the property stay strict.
- **The completion criterion** (the advisor's, computed; `completion.py`). One completion decision per crossing (both
  values queried), naming no group.
  All crossings have one in P6² and S6², all but the added knot in P6² plus one knot, and few elsewhere (above). In the
  thinned layers: beneath P6² and S6² (bound) no knot is spare except forced ones; beneath F5², the 27-knot layer and
  P6² plus one knot every spare knot lies in the need set of a crossing without a completion (259 knots); beneath
  PAIR-GROW's grown layers 17 of 384 spare knots lie in need sets of crossings with one (14 of 343 under pair growth,
  3 of 41 under single crossings), all at crossings sharing a pair with another, which the advisor's argument excluded,
  so the argument in its unrestricted form ("if a crossing has a completion, every knot in its need set is needed at
  the top") fails, and in its stated form is not contradicted; beneath F5² all 217 need-set memberships meeting its
  premises are needed at the top (the referee); and in the S6² control (knots off the crossings, outside the argument)
  2.
- **The covers are not the obstacle** (computed; `subst.py`). P6's or the pattern's cover beneath every knot is strict
  in the six supplied rows (known before for the plain towers and the 27- and 48-knot layers), and is itself a legal,
  finishing, strict order of this law beneath F5², the 27-knot layer and C7² (the referee); beneath P6² plus one knot
  it keeps 6 spare knots (the added crossing's cover). Beneath PAIR-GROW's grown layers the substitution is strict
  beneath one of four.
- **The strict layers are new and lack the property** (computed; `nextup.py`, `completion4.py`). The 14 strict
  height-3 layers (10 from the bound arm) have 14 different Weisfeiler-Lehman hashes (14 classes up to relabelling) and
  none is the plain P6³ or S6³ (216 knots). Read as layers above for a fourth layer, the ten bound-arm ones have
  completions at 11 to 23 of their 167 to 182 crossings (the four strict controls 4 to 21 of 182 to 187), and units of
  up to 12 to 22 crossings; the written substitution beneath each of the ten keeps a spare knot (the referee).

## Counts

| Layer above (crossings with a completion) | Arm | Layers | Finished | Strict | Strict up to forced knots | Spare knots needed for a crossing | States above lost (thinned) |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| P6² (36 of 36) | bound | 8 | 8 | 6 | 8 | 0 | 0 |
| P6² | no check | 4 | 4 | 3 | 4 | 0 | 672–12,704 in 3 |
| S6² (36 of 36) | bound | 4 | 4 | 4 | 4 | 0 | 0 |
| S6² | no check | 2 | 2 | 1 | 1 | 2 in one | 3,708 and 36,000 |
| P6² plus one knot (36 of 37) | bound | 6 | 6 | 0 | 0 | 5–6, all beneath the added knot | 0 |
| F5² (9 of 25) | bound | 4 | 4 | 0 | 0 | 26–43 | 0 |
| F5² | no check | 2 | 0 | — | — | — | — |
| C7² (5 of 49) | bound | 2 | 0 | — | — | — | — |
| The 27-knot layer (12 of 27) | bound | 4 | 4 | 0 | 0 | 9–29 | 0 |
| The 27-knot layer | no check | 2 | 0 | — | — | — | — |
| PAIR-GROW's grown layers (6–7 of 33–35) | bound | 9 | 7 | 0 | 0 | 38–62 spare | 0 |

## Scaffolds (A357; nothing new written)

The law's pieces are PAIR-GROW's (A357); this study varies only the layer above (samples, A347, one of them built here
by adding a knot). The bound against the control: 6 of 8 against 3 of 4 strict beneath P6², 4 of 4 against 1 of 2
beneath S6²; the control loses states of the layer above (no loss under the bound follows by construction), so the
check's part is the exact realisation. Thinning is close to forcing
strictness at height 2 but not here (beneath F5² and the 27-knot layer it keeps knots needed for a crossing but spare
at the top), so strictness beneath P6² and S6² is about the layer above. Not varied: the retry cap, the order, the
unit definition.

## On the coordinator's question, plainly

What carries "every knot needed" up a height? Not the covers: the plain cover beneath every knot is strict beneath
every supplied layer. In the samples it was the layer above: beneath the plain layers of P6 and S6, where every
crossing can be broken alone with the top equal in a way its neighbours accept, every grown layer was strict (up to
forced knots); beneath layers where most crossings cannot (F5², the 27-knot layer, the grown layers), none was. That is
a rate, not a rule: strict layers are legal outcomes of the same law beneath F5², the 27-knot layer and C7² too (the
written substitutions, the referee). The strict layers grown beneath P6² lack the property themselves, and even the
written substitution beneath them keeps a spare knot, so the next height may lose strictness again; that was not
measured. My first
explanation (each group of crossings owning its first two distinctions) was wrong; it depended on which groups are
named.

What this does not show: that strict growth needs the property (it does not: strict orders exist beneath every layer
tried); why the samples separate this way; a fourth height; growth beneath HELD-TIE's 48-knot stage; other unit definitions or retry caps.

## Intuitions (not evidence)

- **Autarky** (the advisor; Monien and Speckenmeyer, Kullmann; recalled, not checked there). A unit of P6² has two
  opposite assignments of its first two groups that hold whatever group 2 holds; the count of states factors over
  units: the sum over group 2's assignments of the product over units of (2 + [the unit's group-2 distinctions all
  equal]), which gives 126 for P6, 507,174 for P6² and 629,978 for S6², the stored counts. Strict is "minimally
  unsatisfiable" read at the top; thinning deletes towards the crossings; the spare knots are the gap between the two.
  Cheapest test: height 2 beneath F5, where spare knots may lie only in the need sets of (1,3,7) and (2,4,6).

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — what carries strictness up | **Status:** Answered (refereed, R1 confirmed with fixes; a Block to necessity) | In the samples strict beneath P6² and S6² (12 of 12 up to forced knots), never beneath F5², the 27-knot layer or grown layers; strict orders exist beneath all of them; the layers above that gave strict growth have a completion at every crossing |
| Local direction — the second height | Narrowed | A strict second height is grown beneath a suitable supplied layer; the grown strict layers are not suitable themselves (completions at 6 to 13% of crossings) |
| Broader exploration — a tower grown by a law, every height | Not reached | The property that carries strictness up is not made by growth, so strictness lasts one height above a plain layer |
| Long-term goal — G18 (something new at each height) | Capability gained, one height | A strict second height grown by a law, new each run, beneath P6² and S6² |

**Next step:** Research directions — recommended: #1, not started (one study per go-ahead).

The directions are the advisor's (Fable 5.2 at extra-high effort, consulted at the close from the repository, pointed
at the records; its odds as it gave them, the steps shortened), followed by the thread's checks.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Carry strictness without the property: a birth is kept only while every knot keeps a top-equal state breaking it alone; no thinning (G18; 45% that a layer finishes beneath F5², and any finish is strict by construction) | 3/3 | 3/3 | 8 layers beneath F5² → 0 of 8 finish and every stop is at a crossing with no completion; or a finished layer has a spare knot | Recommended · awaiting go-ahead |
| 2 | A rule that makes pairs: each group-0 member takes one group-1 partner and a pair takes at most two members of a group-2 block (70% that heights 2 to 4 finish strict with no retry; 25% that the record already holds it) | 2/3 | 3/3 | Search PAIR-TOWER, LEAN-THIRD, STRICT-FORM, ONE-HELD first; then heights 2 and 3 → already held, or a unit stops under the gate | Alternative · deferred |
| 3 | Repair inside a unit, for units of 12 to 22 crossings (35% that a unit of 14 finishes under the cost of 20 whole attempts) | 2/3 | 3/3 | PAIR-GROW's direction 3 as written → the cost per crossing doubles from units of 4 to 9 | Alternative · deferred |
| 4 | The completion as a criterion in both directions (30%) | 2/3 | 2/3 | Height 2 beneath F5: can a thinned layer keep a spare knot beneath (1,3,7) or (2,4,6) and never beneath the other three → a crossing with no completion where every thinned layer is strict | Alternative · deferred |
| 5 | No layer supplied (15%) | 3/3 | 2/3 | As PAIR-GROW's direction 5 | Alternative · deferred |
| 6 | Leftovers, as one direction | 1/3 | 3/3 | C7²'s unit of 3; the forced knots' triples; the strict control layer with no state lost; why 17 spare knots beneath grown layers sit under crossings with a completion | Alternative · deferred |
| 7 | Stop: more layers above to set a property beside strictness; a fourth height under A357 as it stands; the 48-knot stage whole; more control layers | 0 | — | — | Alternative · deferred |

The thread's checks of the advisor's directions:
- **#1** builds on the completion census: beneath F5² only 9 of 25 crossings have a completion, so the 45% is a bet
  that growth can avoid the other 16's need sets; untested.
- **#2**: not searched yet; the advisor's 25% that the record already holds it is the reason to search first.
- **#4**: its height-3 form was run here (`completion.py`): it holds beneath F5², the 27-knot layer and P6² plus one
  knot, and fails beneath PAIR-GROW's grown layers (17 counterexamples), so the height-2 test would show whether it
  holds where the layer above is plain.
- Where the advisor was right against the thread: the group-naming test and the reading of the one-knot-added runs
  (all spare knots beneath the added knot) overturned the thread's "private units"; its completion criterion holds
  as a census and fails as a per-crossing mechanism (17 counterexamples it did not foresee).

**Corrections:** after the referee (R1), a Block and five narrowings, logged as one entry (the Block first): strict
growth does not need a completion at every crossing (strict orders exist beneath F5², the 27-knot layer and C7²), so
"for growth it is the layer above" holds of the samples only; the substitution rows, the control counts, the renaming,
the 17 counterexamples (all at crossings sharing a pair) and the fourth-height prediction narrowed. Before it, one,
logged in `docs/CORRECTIONS.md`: the thread reported in the thread that "each group of crossings
owns its first two distinctions outright" is what separates the layers; it depends on which groups are named (P6²
renamed has none such) and fails the one-knot test; the separating reading is the completion at every crossing. Not a
block.
**Goals:** G18 checkpoint row added (a strict second height grown beneath P6² and S6²; the property not reproduced).
**Assumptions:** none added (the law is A357's; the layers above are samples, A347).
**Scaffolds:** the law's pieces (A357); thinning (here it does not force strictness); the layers above (supplied, one
built). Results claimed about the model: in the samples, growth beneath a layer with completions at every crossing ends
strict and beneath the others keeps spare knots, while strict outcomes are possible beneath all of them; about the
scaffolds: the rates and the retry.
