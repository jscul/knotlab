# Kept or healed: results

All counts are exact on the stated histories under the [frozen definitions](instrument.md). The instrument is
[`code/law3.py`](code/law3.py) and [`code/engine.py`](code/engine.py), with [`code/kept.py`](code/kept.py) for the replays.

## Checks of the instrument

* On the recorded 35-birth tape it reproduces the record's losses (608, 608, 368 and 20 meetings at births 16, 25, 32
  and 35) and the whole single-omission table (84, 36, 20; 36, 20; 20). On the 83-birth tape it reproduces the losses at
  16, 25, 32, 35, 54, 63, 70 and 80 (608, 608, 368, 20, 608, 608, 368, 20).
* Every pair meets in every part: on six random histories of 400 births, on the replays of a 600-birth history
  (136,156 pairs) and on the replays of the 83-birth tape withholding 35, 54, 63 and 70 (178,847 pairs). No failure.
* Every replay asserts that each kept birth is legal and that the replay's division is no finer than the actual one.
  No assertion failed. A brute-force replay with explicit two-flip tests agrees with the fast single-omission links on
  four histories.
* Censoring: 12 of 2,986 random-history losses stopped at the instrument's size limit (22 variables per block); they are
  left out of the follow-up counts. On the 83-birth tape the replays withholding 16, 25 and 32 stopped at births 51, 47
  and 51 (limit 24), directly kept up to there.

## Task 1: the recorded 83-birth tape

Every loss from birth 16 on is directly kept through the end of the tape or of its replay. The loss at birth 35 starts
with 20 direct pairs, has 60 at the redemption of its pair at birth 43 (as the advisor computed by hand beforehand) and
480 at birth 83. Its transfers are the later losses at 54, 63, 70 and 80; single withholding finds 54, 63 and 70 and
misses 80 because the omission stops at the spend of 35's six at birth 71. [Raw](results/task1.json) ·
[Replay check](results/valrep_task1.out)

## Task 2: ordinary releases heal

[Proof](proof/heal.md). A pair released by an ordinary cross stays separate in fact and joins nothing on the replay once
it is redeemed. In the random histories, 401 of the 402 pair releases whose pair had been redeemed by 240 family births
had healed.

## Task 3: random histories

Ten histories of 1,500 births from the seed under uniform name then uniform partner (seeds 101 to 110). Of 2,986 losses,
1,231 had 240 later family births inside the run.

| Family births after the loss | 60 | 120 | 240 |
| --- | ---: | ---: | ---: |
| Whole kept set nonempty | 92.0% | 90.5% | 91.3% |
| Directly kept | 84.5% | 75.4% | 65.8% |

Every one of the 421 direct sets that emptied did so at a kept birth (healed); none was used up. The quartiles of the
emptying time are 25, 69 and 128 family births.

**Almost all keeping is waiting.** Split by whether every separated side has had a birth of its own:

| At 240 family births | A separated side still idle | Every side has acted |
| --- | ---: | ---: |
| Pair releases | 747 of 751 directly kept | 1 of 402 |
| Other losses | 59 of 59 | 3 of 19 |

A released pair is served at rate two against a family serving at its size, so it can wait hundreds of family births
for its redemption. Once every side has acted, 4 of 421 losses are still directly kept. Of the 421, 402 are pair
releases, where healing at redemption is the proof of task 2 when the release is ordinary; the one kept pair release
need not be ordinary, since its count 132 = 2 × 66 also fits a pair set apart as at birth 35. Of the 19 other losses with every side acted, 3 are kept; 59 more
still had an idle side. "Acted" means one birth in a part of that label, which for a six leaves four of its old names
untouched. The kept pair counts of the four grow: their
direct sets at 60, 120 and 240 family births are 4,806, 17,658, 29,150 (birth 213 of seed 103, a six separated from a
part of 614), 3,408, 10,704, 30,800 (birth 33 of seed 105, a six from 122), 2,226, 4,378, 7,164 (birth 135 of seed 106,
a six from 82) and 432, 660, 2,496 (birth 89 of seed 110, a pair from 70). Three of the four separate a whole six of
old names, the shape of the spectators of `PAYING-TWENTY-TWO-20261214-001/price/size.md`. The counts are products of
the two sides' common names, so they grow with the family even where the share of the other side still joined falls
(for birth 213 of seed 103, about 95% at 60 and 90% at 240, by the advisor's factoring), and birth 33 of seed 105
reaches 30,800 pairs with a single transfer.

Under uniform legal pairs (seeds 201, 202) 99.1% are directly kept at 240, nearly all with a side idle: small parts
almost never act under that weighting.

## Task 4: the same histories under three tests, and a control

| Births withheld | Literal: later losses needing it | Switched pair | Transfers within 240 family births |
| --- | ---: | ---: | ---: |
| Losses (uniform name) | 0.098 (2,234) | 0.150 (1,696) | 1.81 (1,231) |
| Losses (uniform pairs) | 0.119 (540) | 0.214 (448) | 0.91 (582) |
| Births that divide nothing (control, every fourth) | 0.170 (2,197) | not run | 2.34 (1,013) |

Of the 1.81 transfers per loss, 0.115 fall before the loss's six is first used, where withholding with users coincides
with single withholding, and 1.69 after it. Deepest chains per history (uniform name): literal 2 to 4, switched 3 to 4,
transfers 7 to 12.

The control decides the reading. Withholding a birth that divides nothing, with its users, changes later divisions
no less often than withholding a loss: paired by history, the control's mean is higher in all ten histories. Matched
on the size of the acting part, transfers per withheld birth are 5.63 for losses against 5.16 for the control below
100 names, 5.20 against 6.35 from 100 to 399, and 0.81 against 1.08 from 400 up; transfers fall with that size, since
in a small family the withheld builders soon hold most names. So transfers measure how far the removal of a birth and
its builders spreads through later divisions, not the inheritance of a division. Under single withholding too, births
that divide nothing are needed for later losses more often (0.170 over 2,197 closed comparisons) than losses are
(0.098 over 2,234), and about twice as often in parts of 100 names or more. A transfer is read just after the later
loss; whether it lasts after that loss's own sides act was not followed.

## Referee (R1): confirmed with fixes

An independent referee ([report](referee-R1/report.md), its own implementation) reproduced the recorded losses, the
single-omission table, the 35 trajectory (20, 60 at birth 43, 480 at birth 83) and every count above on the completed
comparisons. Its fixes, taken in here:

* **Censored comparisons included.** Without the size limit, 1,238 losses have 240 later family births: directly kept
  84.3%, 75.3% and 65.8% at 60, 120 and 240; 807 of 811 with a side idle and **7 of 427** with every side acted (the
  three added cases are seed 106 births 14, 31 and 33). All seven stay directly kept to the end of their tapes, after 261
  to 1,370 later family births. All 424 emptyings happen at kept births, also with labels kept on names the withheld
  births consumed.
* **The healing proof holds per label only.** Redeeming an ordinary released pair ends that pair's contribution (all 210
  observed ordinary redemptions did), but the whole direct set can survive it when the birth also set something else
  apart, can empty before the last redemption, and can empty with an idle pair. [The proof](proof/heal.md) now says so.
* **The control survives a one-to-one match.** Pairing each loss with a birth that divides nothing in the same history
  and part, of nearly the same size and at most 25 births apart: 819 pairs, 2.05 later restored losses per control birth
  against 1.62 per loss, higher in all ten histories; under single withholding 258 against 115 over 1,086 pairs.
* **Keeping the birth and withholding only its users** splits the later restored losses: of the 2,241 counted for
  losses, 1,844 still occur with the loss itself kept and 397 disappear; for the controls 1,683 of 2,403 still occur and
  720 disappear. So most of the spread comes from the withheld builders, and the part due to the withheld birth itself is
  not larger for losses than for births that divide nothing. All four later losses of the 35 loss on the 83-birth tape
  disappear when 35 is kept, so those are 35's own.
* **Words.** "Transfer" in this study's instrument and tables means a later loss whose division the replay does not make
  (a later loss the replay undoes). The glossary already uses "transfer" for a later birth passing on a word ruled out by
  an earlier one; read this study's word in the narrower sense.

## The predictions

| Prediction | Outcome |
| --- | --- |
| P1 literal 0.08–0.13, switched 0.13–0.22 | Held: 0.098 and 0.150 |
| P2 whole kept above 80% at 60, directly kept under half | First half held (92.0%); second failed (84.5%), because of idle sides (the advisor predicted this failure at the design check) |
| P3a ordinary releases heal at redemption | Proved per label only; the whole-set statement failed (referee counterexamples); 401 of 402 |
| P3b 35 directly kept through birth 83 | Held |
| P4 deepest kept chain deeper than literal | Held (7–12 against 2–4), but weakly true by construction |
| P5 directly kept lower at 240 than at 60 | Held (65.8% against 84.5%), but monotone by construction |
