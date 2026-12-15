# Results

The eight-name law; engine the referee's KEPT-CHANGES engine (`code/ref_engine.py`), with `code/law3.py` as the second
engine where stated. Two draws: uniform eligible first name then uniform legal partner ("first names"), and uniform
legal pair ("pairs"). Outputs in [results/](results/). Design in [instrument.md](instrument.md).

## 1. Recurrence (read in the record)

THREE-INPUTS' tapes begin with the seed's first birth (1, 2), so the rest starts from the state PRODUCTIVE-CHOICES'
theorem names (two ordinary mixed sixes of odd joint total; `binding/price.md`). By that theorem, under first names every
fixed finite tape from that state recurs almost surely in infinitely many separate local trials. Not re-derived here.

## 2. The price of the built tapes

[price_ref.json](results/price_ref.json) (the same on `law3.py`, [price_law3.json](results/price_law3.json)):

| Tape (all-B history) | Births | log10 chance, first names | log10 chance, pairs | From the state after the first birth (first names, pairs) |
| --- | --- | --- | --- | --- |
| Two contributions inside one six, probe (13, 3) | 17 | −43.31 | −42.64 | −41.87, −41.19 |
| Three-contribution tree, probe (68, 135) | 23 | −60.39 | −60.28 | −58.94, −58.83 |

These are chances of the exact named tapes; renamings and other tapes of the same effect raise the chance of the effect.

## 3. Necessary births

On both tapes the probe's names separate at the last birth. Of the earlier births whose six no later birth uses, 5 of
5 (two contributions) and 7 of 8 (three) are each necessary: withheld, the meeting returns. FREE-CAUSE proves that under
uniform pairs, from some stage on, a lost meeting has at most three individually necessary earlier payments; these
counts are lower bounds and exceed it.

## 4. Narrowings in free histories

200 histories per draw, 1,600 births ([census_first](results/census_first_1_201_1600.json),
[census_pairs](results/census_pairs_1_201_1600.json)), by type after the advisor's check
([census_types.json](results/census_types.json)); per 1,000 births:

| Draw | Window | No inside birth | Spent parent (one inside birth, six outward, four unpaid) | Inside growth, part < 64 | Inside growth, part ≥ 64 |
| --- | --- | --- | --- | --- | --- |
| first names | 0–200 | 174.0 | 5.65 | 0.55 | 4.65 |
| | 200–400 | 183.3 | 3.95 | 1.13 | 2.38 |
| | 400–800 | 186.3 | 2.43 | 1.00 | 1.75 |
| | 800–1,600 | 183.9 | 2.39 | 1.19 | 1.82 |
| pairs | 0–200 | 226.9 | 7.90 | 0.20 | 1.68 |
| | 200–400 | 247.2 | 3.40 | 0 | 0.63 |
| | 400–800 | 249.2 | 1.56 | 0 | 0.14 |
| | 800–1,600 | 250.9 | 0.78 | 0 | 0.04 |

**Corrected by the referee** ([report](referee-R1/report.md)): the census tested closures only at a birth that divides a
part and missed closures that narrow when their last mixed member is paid without a division, 276 under first names and
125 under pairs. Corrected rates of inside-growth narrowings (excluding the spent-parent type), per 1,000 births by
window: first names 6.30, 4.18, 3.76, 3.79; pairs 3.25, 1.03, 0.45, 0.23. The table above is the first census.

All narrowings together are level under both draws. Narrowings from growth inside a closure stay near 3 per 1,000 births
under first names and fade to almost none under pairs; the spent-parent type falls under both. The first census's
"joint departure" test is withdrawn: it could not see joint control (the advisor's check).

## 5. Keepers

[keeper_summary.json](results/keeper_summary.json), seeds 1–100 per draw, 1,600 births, three losses sampled per
dividing birth, candidates the minimal closures with an inside birth that narrowed in the last 40 births.

**Control.** On the built all-B tapes the probe's loss has 4 keepers (two contributions) and 5 (three)
([keeper_control.json](results/keeper_control.json)).

| Draw | Window | Losses tested | With a candidate | One keeper | Two keepers | Two keepers per 1,000 losses |
| --- | --- | --- | --- | --- | --- | --- |
| first names | 0–200 | 8,784 | 6,628 | 227 | 2 | 0.23 |
| | 200–400 | 5,912 | 4,059 | 113 | 1 | 0.17 |
| | 400–800 | 9,295 | 6,220 | 67 | 0 | 0 |
| | 800–1,600 | 17,090 | 10,815 | 106 | 0 | 0 |
| pairs | 0–200 | 9,571 | 3,261 | 343 | 12 | 1.25 |
| | 200–400 | 3,955 | 675 | 118 | 3 | 0.76 |
| | 400–800 | 4,032 | 209 | 32 | 1 | 0.25 |
| | 800–1,600 | 4,026 | 160 | 14 | 0 | 0 |

* **Two-keeper losses as first counted**: 3 in 2 of 100 histories under first names, 16 in 7 under pairs, falling by
  window and never more than two; all 14 distinct events replay on both engines
  ([keeper_events_check.json](results/keeper_events_check.json)).
* **The referee's replay** confirmed all 19 losses literally or by its own incidence engine (the study's two-engine file
  covered one pair per birth, 14 of the 19), and the shared omissions: withholding only the intersection restores 14 of
  19, including all three that keep the dividing birth (seed 60: birth 269 alone; seed 54: births 101 and 106).
* **None survives the advisor's control** ([keeper_reclassified.json](results/keeper_reclassified.json),
  `code/reclassify.py`). Every keeper in these events withholds 15 to 500 further births. In 16 of the 19 losses one
  keeper's withheld set includes the dividing birth itself, so in the replay the loss simply never happens; in 14 the
  intersection of the two withheld sets alone returns the meeting, one cause counted twice; no loss has both keepers
  keeping the dividing birth with an intersection that does not return it. Matched births of the same age, withheld
  with their users, return the meeting in 0 to 26 of 40 draws (by event).
* **Correction after publication:** in 13 of the 17 closures below, the withheld inside growth contained the losing
  birth itself, which removes the loss rather than its cause; with the losing birth kept only four are keepers (seed 77,
  seed 95, seed 80, seed 81; [SINGLE-KEEPER](../SINGLE-KEEPER-20261214-001/results.md)).
* **Keepers like the control's** (no further birth withheld; [keeper_zero_user.json](results/keeper_zero_user.json)):
  24 under first names in 15 histories, spread over all windows (3, 7, 3, 11), with 2, 4, 9 or 26 inside births; never
  two at one loss. None under pairs.

**Headline (the advisor's wording).** With growth withheld as in the control, no loss in 100 histories per draw to
1,600 births has two keepers: a bound of 0 of 100 histories per draw (under about 3 in 100). Single keepers occur under
first names and none under pairs. The two-keeper events first counted are explained by shared descent and by the
dividing birth being withheld.

## What was not run

Seeds 101–200 of the advisor's 200 per draw (cut to fit the hour); histories past 1,600 births; keepers more than 40
births apart; more than three losses per dividing birth; the literal replay (the referee's).
