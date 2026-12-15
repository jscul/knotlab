# Design

The advisor's plan of 2026-12-14 (hivemind), followed in order; no predictions were frozen beyond the advisor's stops.

1. **Recurrence.** Check that the recorded tapes start from the state after the seed's first birth, where PRODUCTIVE-
   CHOICES' theorem (binding/price.md) says every fixed finite prescription recurs almost surely in separate local trials
   under uniform first name then partner.
2. **Price** (`code/price.py`). The exact chance of THREE-INPUTS' two- and three-contribution all-B tapes under both draws,
   from the menus: a pair in a part of *m* names among *N* eligible names has chance 2 / (*N* (*m* − 1)) under first names
   and 1 / (number of legal pairs) under uniform pairs.
3. **Necessary births.** On each all-B tape, the birth at which the probe's names separate, and which earlier births
   whose six no later birth uses are each necessary (withheld, the meeting returns).
4. **Census** (`code/census.py`): 200 free histories per draw, 1,600 births, narrowings by window. After the advisor's
   check, tabulated by type (`results/census_types.json`); the "joint departure" withholding test was withdrawn as unable
   to see joint control.
5. **Keepers** (`code/keeper.py`, the advisor's step 2 and 3). A closure is a six with every name born from births whose
   two inputs both lie in it; narrow when all its unpaid names lie in parts holding nothing else (status tracked at every
   dividing birth for every closure with a name there). At a dividing birth, up to three losses (pairs of surviving names
   of the old part that no longer meet, not both in one closure narrowing then) are sampled; candidate keepers are the
   minimal closures with an inside birth that narrowed in the last 40 births; a keeper is a candidate whose whole inside
   growth (with every later birth using a name it issued) withheld makes the pair meet again. Positive control: the
   all-B tapes' probe loss must have at least two keepers. Census: seeds 1–100 of the advisor's 200 per draw (cut to fit
   the hour, a deviation), 1,600 births.

6. **Control on the two-keeper events** (`code/reclassify.py`, added after the census at the advisor's request): per keeper,
   whether its withheld set includes the dividing birth; whether the intersection of the two withheld sets alone returns
   the meeting; and matched births of the same age, withheld with their users, 20 draws per keeper. An event counts as
   joint control only if both keepers keep the dividing birth and the intersection alone does not return the meeting.

Stops (the advisor's): a loss with two or more keepers, replayed on both engines and literally, then its rate and the
largest number of keepers by window (continue only if that rises); or at most one keeper at every loss, with the control
passed: STOP with the bound 3 / (losses tested).

Scaffolds: the two draws, the closure definition, the loss sample (three per dividing birth), the 40-birth window for
candidates, minimal candidates only, and the seeds.
