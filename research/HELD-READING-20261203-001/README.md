# Readings held as distinctions: can the surroundings bind the tower one layer up?

`HELD-READING-20261203-001`, on the coordinator's go-ahead of 3 December 2026 for direction 1 of
`TOWER-AMONG-20261203-001` (the advisor's, rated 3 for payoff and 3 for concreteness). An exploratory study, not frozen.
Results in `decision.md`.

## The question

Three outside knots (x, y, o), (x, z, o), (y, z, o) on a block {x, y, z} of the strict tower hold its majority reading
as a new distinction o (o is its opposite), and a knot on three held readings binds the tower's readings one layer up
(TOWER-AMONG's ten-knot stage). Which readings can be held beside the tower, at which layers? Can the surroundings hold a
whole crossing? What can they bind among held readings, and can they build a layer, or a tower, of their own on the
tower's readings? Does the tower's next layer still grow? Does any of it arise from sampled outside knots, how often
under a named weighting, and does it survive another choice of each scaffold? Both kinds are reported: every outside
knot needed for the binding (strict), or binding with spare knots.

## Choices (scaffolds)

| Choice | Used | Tested against | Expected to be replaced by the model? |
| --- | --- | --- | --- |
| The tower | P6^h, built (a sample, A347) | S6^h | No: a sample |
| How a reading is held | the majority gadget | none needed: under the registered gate any held reading forces the gadget (proved) | Not a scaffold |
| Which readings are held, and the knots laid on them | written (one triple, or an outer pattern P6^k on nine or 27 held readings) | every triple of A and B readings at height 2; outer groups as tower blocks or across blocks; outer pattern S6 | Yes |
| Order of births | gadgets first | the knot on readings laid before the third gadget | Yes |
| The gate | the registered one | the signed gate (relations of either shape laid) | Open (direction 2 of TOWER-AMONG) |
| Height | 2, 3, 4 | across those | — |
| Weighting (rates) | W_one(b), W_pair(b), b = 0.3, 0.6 | both | Yes, by the law's own |

## Commands

```sh
cd research/HELD-READING-20261203-001
../../.venv/bin/python -B which.py out/which.json          # which readings can be held, every layer, P6 and S6, h = 1-3
../../.venv/bin/python -B above.py out/above_h2.json       # every knot on three held A/B readings at height 2
../../.venv/bin/python -B outer.py 3 1 blocks out/outer_h3_o1_blocks.json      # and 'across'; S6 as a fifth argument
../../.venv/bin/python -B outer.py 4 2 blocks out/outer_h4_o2_blocks.json      # an outer two-layer tower
../../.venv/bin/python -B swaps.py out/swaps.json          # S6 at height 2; the signed gate on whole crossings
../../.venv/bin/python -B rates.py out/rates.json          # exact chances of the least routes
```
