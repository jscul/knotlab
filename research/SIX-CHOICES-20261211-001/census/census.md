# Exact compressed six-name updates

The [frozen comparison](../instrument.md) starts from the six-name relation that excludes weights two and four. A proposed birth uses two available names and adds four fresh names. This census compares its compressed description with exact projected words and menus on the [published physical records](../../LIVE-READING-20261211-001/census/census.md).

## All records through the successor of the first refusal

| Current knots | Physical records | Literal trials by makers | Physical pairs | Offered | Refused | Trial omissions |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 1 | 15 | 15 | 0 | 2 |
| 2 | 1 | 3 | 28 | 28 | 0 | 9 |
| 3 | 2 | 12 | 90 | 90 | 0 | 48 |
| 4 | 7 | 65 | 462 | 354 | 108 | 325 |
| 5 | 25 | 342 | 2,275 | 1,287 | 988 | 2,052 |
| **Total** | **36** | **423** | **2,870** | **1,774** | **1,096** | **2,436** |

Every compressed word set agreed with its literal projection, including each refused trial's full table. Every trial omission freed its fixed measured list. An additional 162 omissions of a knot from a current physical record freed that record's fixed list. The reference comparisons use the published literal projector on every trial representative and verify its table against the published digest. For each physical pair, an explicit interchange of available names at the same maker maps those literal words to the actual candidate list. Each compressed update is compared bit for bit on that list. Reversing the physical record and renaming all its names preserves its projected words and every tested update.

The census carries each reached description forward through every offered literal pair and transports it to the corresponding published representative by a physical isomorphism. All transported forms agree with the literal words. No two transported raw forms differed at the same representative through five knots. Those finite histories give independent controls on agreement under different orders. The [machine-readable results](results.json) retain the first literal history and candidate of each update case.

## Paired odd sets and unaffected sets

The census covers every update family at the first five sizes. Twenty-four cases distinguish a set's role, its sizes and the selected odd half where that changes the update. The four remaining cases of these sizes had exact targeted trials as follows.

| Case | Current knots | Literal consumed pair | Missing words after the birth |
| --- | ---: | --- | ---: |
| Meet across the halves of an ordinary `1+3` set | 6 | `(5,7)` | 6,048 |
| Meet within the three-name half of an ordinary `1+3` set | 6 | `(7,8)` | 6,048 |
| Meet between an active even pair and an active `1+1` set | 6 | `(5,16)` | 6,048 |
| Meet across the halves of an ordinary `1+1` set | 7 | `(5,9)` | 18,144 |

All four controls agreed with the compressed word sets and freed their fixed lists under all 29 individual physical omissions. No update uses names from two different ordinary sets or one ordinary set and the active family. All 1,774 offered short trials preserve the ordinary role of every surviving ordinary name and the complete description of each untouched ordinary set.

The exact word sets also agree on all 106 reached six-knot records. Using the two-letter flip test on those literal missing words confirms all 12,720 further pair decisions. The four targeted trials additionally check the literal physical successor tables. Equal conditional weighting and asymptotic recurrence are outside this finite census.

Six separate controls try hypothetical six-name knots using three through six old inputs across active and ordinary factors, or across distinct ordinary factors. Every mixed trial frees its proposed list. On the same record a three-input trial wholly inside the active factor excludes 144 words. The actual growth rule still consumes exactly two names.

## What the words and the menu determine

A paired `1+1` set gives the same ordinary and exceptional words as an even pair. An ordinary `1+3` set gives the same words as an ordinary quartet because exactly two ones already force its triple to be mixed. An active `1+3` set retains a different exceptional condition from an even quartet. The tests replace each equivalent description and compare the next normalized description for every affected choice. There are 91 such comparisons through five and 720 at six knots.

The menu's fully connected choice sets give the outer factors. The active factor is the unique one whose letters in a missing word total one above or below half. Each ordinary factor has exactly half. The census then recovers the active subgroups from literal word counts. Restrict to the missing words with total one above half on the active names. For each pair, subtract the number of disagreeing letters from the number of agreeing letters among those words. A negative result identifies pairs in the same active group. Once a group is recovered, condition on that group's own exceptional count. In a paired `1+3` group this identifies the singleton, and in a paired `3+3` group the within-half and cross-half counts distinguish the halves. On an ordinary `3+3` group the two pair counts differ within and across the halves as well. The recovered description matches the normalized supplied description on all 142 records through six knots.

A menu can fail to determine its successor as early as three knots. Both tested records start with `(0,1,2,3,4,5)` and `(0,1,6,7,8,9)`. One adds `(6,7,10,11,12,13)` and the other adds `(2,6,10,11,12,13)`. Use the increasing order of available names as coordinates in each record. The ten-name menu offers all 45 pairs in both cases. Proposing the same pair of coordinates, zero and three, yields successor menus of 66 and 30 pairs. The two records have 264 and 252 missing words before the move. The underlying physical knots and full readings distinguish these cases.

## Verification and reproduction

The canonical `knotlab check` and independent literal SAT agree on the exact allowed words of the seed and first successor. Literal SAT also verifies the named earliest refusal `(4,8)`, which frees all 16,384 words of its proposed list. The three-knot pilot took 0.08 seconds. The full comparison took 7.66 seconds and peaked at 67,336 KiB with a 384 MiB address-space cap.

```sh
prlimit --as=402653184 .venv/bin/python -B \
  research/SIX-CHOICES-20261211-001/census/compressed_census.py --max-stage 3
prlimit --as=402653184 .venv/bin/python -B \
  research/SIX-CHOICES-20261211-001/census/compressed_census.py --max-stage 5 --canonical \
  --output research/SIX-CHOICES-20261211-001/census/results.json
```
