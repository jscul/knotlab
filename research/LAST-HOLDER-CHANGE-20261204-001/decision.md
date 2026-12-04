# How a freely grown knot fixed a holder on the original inputs

**Two independently grown layers produced the same restriction on a holder in different ways.** In the 32-knot layer, birth 364 left a unique holder value on two of the eight ambiguous original inputs. The other six inputs lost every allowed completion. In the 33-knot layer, birth 193 resolved all 26 ambiguous inputs and preserved every one of the 884 original inputs then possible. In both cases the determining birth used three earlier-grown distinctions and the holder was a fourth, separate distinction. [First independent replay](independent/replay.json) · [Second independent replay](independent/compare.json)

| Scope | Verdict | Why |
| --- | --- | --- |
| How holder 27 became determined at birth 364 | Explained | The old knots force an all-equal triple whenever the holder disagrees with the common sign on an ambiguous input |
| Transfer to holder 37 in a separately grown layer | Same four pairs of triple words | Only one place can differ between the two holder values |
| Preservation of original inputs | Differs between cases | 1,084 became 1,046 in the first, while all 884 survived in the second |
| G1 Space from a law and G18 Comparing growth laws | Finite mechanism identified | A birth can fix a reading while every previously possible original input still has a completion |

## What counts as changing a holder

Freeze the 27 original values. On that same word, find two complete states satisfying all earlier knots with opposite holder values. Each state's other grown values are free to adjust. Record its three values on the distinctions about to be joined. The actual new knot admits precisely the six mixed words and excludes 000 and 111. For any one original word and one holder value, that value survives exactly when at least one of its old completions has a mixed word. An original input disappears when neither holder value has such a completion. This test counts distinct original words once each. [First experiment](preregistration.md) · [Second case selection](../../experiments/LAST-HOLDER-CHANGE-20261204-001/LAST-HOLDER-CHANGE-20261204-001-E002_other_grown_history/contract.json)

The two-copy question is the literature's functional-dependency test. Requiring every formerly possible original word to have a completion after the birth adds a separate check on the input set. Those conditions can be measured before a later binding is used or subjected to deletion. [Functional dependencies on a relation, University of Edinburgh](https://homepages.inf.ed.ac.uk/opb/ad/lect2a-4up.pdf#page=2)

## Birth 364 on the 32-knot grown start

The actual recorded history introduced holder 27 at birth 9. Before birth 364 the stage contained 395 knots on 161 distinctions. It admitted 1,084 of the 78,230 original words allowed by the starting layer. Eight of those 1,084 gave two values of holder 27. The check paired independently completed states at common original values and tested all 64 possible ordered pairs of new-knot words. Here the three places are 55, 60 and 74, in that order.

| Word with holder 0 | Word with holder 1 | Which of these two completions passes birth 364? | Fewest grown distinctions changed, including 27 |
| --- | --- | --- | --- |
| 000 | 000 | Neither | 3 |
| 001 | 000 | Only the holder-0 completion | 8 |
| 111 | 110 | Only the holder-1 completion | 8 |
| 111 | 111 | Neither | 3 |

All other 60 ordered pairs were excluded by the laws already present. On each of the eight ambiguous original inputs, distinctions 55 and 60 share a value *s* in every completion. This value also equals that input's original distinction 1. On the side with the opposite holder value, the older knots force 74 to equal *s*. Birth 364 on (55,60,74) rejects that all-equal word. It can keep the side with holder *s* only where a completion makes 74 differ from *s*. Elsewhere in the history, on inputs already giving a unique holder value, the holder can differ from original distinction 1. [Complete 64-cell replay](../../artifacts/LAST-HOLDER-CHANGE-20261204-001/LAST-HOLDER-CHANGE-20261204-001-E001_determining_birth/changes/words.json) · [Conditional earlier-law explanation](../../artifacts/LAST-HOLDER-CHANGE-20261204-001/LAST-HOLDER-CHANGE-20261204-001-E001_determining_birth/mechanism/mechanism.json)

Every opposing pair differed on 27, 93 and 142. Relative to the holder, 93 changed in the opposite direction and 142 in the same direction. Those three changes alone sufficed on every ambiguous input. Every such minimum pair gave all-equal words on both sides. For a pair in which one specific completion survived, all eight distinctions **27, 40, 63, 74, 93, 123, 135 and 142** had to change, and no others were necessary. At original word `0x81ffe0`, allowed states `0x40000909a42c32122eea7032d6de22de081ffe0` and `0x40040109242c32102eea303ad6de32de881ffe0` differed on exactly these eight. They gave 001 with holder 0 and 000 with holder 1. Raw masks use one bit per name, with name 0 least significant. [Full states and verified lower bounds](../../artifacts/LAST-HOLDER-CHANGE-20261204-001/LAST-HOLDER-CHANGE-20261204-001-E001_determining_birth/changes/minimum.json)

The complement of that input kept holder 1. On the other six ambiguous inputs, *every* old completion had an all-equal word. Thirty-two previously unique inputs disappeared as well. This accounts for all 38 lost inputs. Forbidding 000 alone or 111 alone would leave four of the eight inputs ambiguous. Two particular states can both be rejected even when another state at that same original input survives. [Complete original-input census](../../artifacts/LAST-HOLDER-CHANGE-20261204-001/LAST-HOLDER-CHANGE-20261204-001-E001_determining_birth/inputs/summary.json)

### How earlier knots prepared the change

Births 87, 161 and 170 were (8,29,55), (15,56,60) and (40,54,74). If the first two names in one of those knots agree, the third must take the opposite value. On the side where the holder disagrees with *s*, older laws force all six names 8,29,15,56,40,54 to take the opposite value. The three earlier knots then force (55,60,74) to be the same value at all three places. The new knot forbids that triple. Viewed using only these four laws and forgetting the three joined names, the six earlier names admit all but 000000 and 111111. The full history imposes additional restrictions on those six names. [Concrete derivation including the earlier forces](../../artifacts/LAST-HOLDER-CHANGE-20261204-001/LAST-HOLDER-CHANGE-20261204-001-E001_determining_birth/mechanism/concrete_trace.json) · [Independent checks](independent/mechanism.json)

Birth **336 on (40,52,123)** finished preparing this effect. At the actual prefix through birth 335, two original inputs would remain ambiguous if birth 364 were imposed. Adding 336 alone still left all eight ambiguous. The two knots together kept one holder value on each of those two inputs and eliminated the other six. All four stages passed the registered growth check. Keeping everything else through birth 363 but removing birth 336 also restored those two ambiguities when birth 364 was applied. The recorded history accepted the determining knot at birth 364. The same knot would already have been legal and sufficient at birth 337. [Four-way single-law comparison](../../artifacts/LAST-HOLDER-CHANGE-20261204-001/LAST-HOLDER-CHANGE-20261204-001-E001_determining_birth/timing/two_knots.json) · [Earliest sufficient prefix](../../artifacts/LAST-HOLDER-CHANGE-20261204-001/LAST-HOLDER-CHANGE-20261204-001-E001_determining_birth/timing/summary.json)

The last eight ambiguous original words were already the full set after birth 267, down from 16 immediately before it. All opposing states had to change 93 starting at birth 230 and 142 starting at birth 346. Birth 346 made 142 indispensable to a holder change. The capacity of (55,60,74) to eliminate every opposing pair was already present. [Independent timing checks](independent/timing.json)

An observation on the original names (4,7,15,17) and holder 27 gives another way to see the new constraint. Their five-place relation had 30 allowed words out of 32 before 364 and 28 after. The lost words were 01101 and 10010 in that name order. Forgetting any one of the five distinctions leaves all 16 words at both stages. The canonical check confirms that an existing bond became more restrictive. [Exact projections](../../artifacts/LAST-HOLDER-CHANGE-20261204-001/LAST-HOLDER-CHANGE-20261204-001-E001_determining_birth/mechanism/signature.json) · [Canonical checks](../../artifacts/LAST-HOLDER-CHANGE-20261204-001/LAST-HOLDER-CHANGE-20261204-001-E001_determining_birth/mechanism/canonical.json)

## The same test in a second grown history

After the owner's request to compare histories, a separate envelope fixed the earlier named controlled witness on the independently grown 33-knot lower layer. Its 27 original distinctions are local to this history. The free proposer used the same 0.9 existing-third weighting and the registered check after every two births. Holder 37 appeared at birth 41 and first became determined at birth 193 on (43,51,64). The end of the preceding pair at 192 still allowed both holder values on a common input. The odd prefix 193 passed the same whole-stage check, and 194 was the first registered pair endpoint with a determined holder. [Selected archive and contract](../../experiments/LAST-HOLDER-CHANGE-20261204-001/LAST-HOLDER-CHANGE-20261204-001-E002_other_grown_history/contract.json) · [Independent prefix and input checks](independent/compare.json)

In actual order (43,51,64), the four old pairs of words were 000/000, 100/000, 111/011 and 111/111, again in holder-0/holder-1 order. Reading the joined names as (51,64,43) gives exactly the four rows of the first table. At an ambiguous input, 51 and 64 already shared one value *s*. If 37 disagreed with that value, all three joined names had value *s*. When 37 agreed with it, 43 could give a mixed word. Here a mixed completion was available for one holder value on *every* ambiguous input. Changing holder 37 alone could give two rejected states. For a pair with one surviving state, exactly 37 and 43 suffice, and both must differ. The original word `0xe405fb` has such a pair with words 100 and 000. [All word pairs, full states and minimum-change certificates](../../artifacts/LAST-HOLDER-CHANGE-20261204-001/LAST-HOLDER-CHANGE-20261204-001-E002_other_grown_history/changes/comparison.json)

One short earlier link distinguishes the histories. Before birth 364, no written knot contained both holder 27 and any member of (55,60,74). In the second history, birth 74 had already joined (31,37,43). Whenever the original input permitted both holder values, 31 had the opposite value to *s*. If 37 also had that value, their earlier knot forced 43 to equal *s*. Along with 51 and 64 this gave exactly the all-equal word that birth 193 forbade. [Earlier-law comparison](../../artifacts/LAST-HOLDER-CHANGE-20261204-001/LAST-HOLDER-CHANGE-20261204-001-E002_other_grown_history/mechanism/comparison.json)

| Earlier original inputs | Birth 364, 32-knot start | Birth 193, 33-knot start |
| --- | ---: | ---: |
| Possible before | 1,084 | 884 |
| Ambiguous before | 8 | 26 |
| Ambiguous inputs keeping one value | 2 | 26 |
| Ambiguous inputs losing both values | 6 | 0 |
| Previously unique inputs lost | 32 | 0 |
| Possible after, all with a unique value | 1,046 | 884 |

Thirteen of the 26 inputs kept each holder value. The known later reading used original names (4,8,13,14,16). On these five names there were 30 realized words both before and after 193. Two had both holder outputs before the birth, and all 30 were single-valued after it. The later free birth 228 used this same holder with names 48 and 53. In the earlier deletion study that binding needed five of 33 lower knots, with zero releases in the fresh-pair control. The 27-name input set narrowed to 850 words before that later use and 842 immediately after it. Original-input preservation here is a property of the determining birth. [Full second input census](../../artifacts/LAST-HOLDER-CHANGE-20261204-001/LAST-HOLDER-CHANGE-20261204-001-E002_other_grown_history/inputs/summary.json) · [Reading through its later use](../../artifacts/LAST-HOLDER-CHANGE-20261204-001/LAST-HOLDER-CHANGE-20261204-001-E002_other_grown_history/inputs/later_use.json) · [Earlier intervention replay](../../artifacts/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births/independent/off_catalogue_final_summary.json)

## Checks and reproduction

Each original-input census started with every allowed starting-layer word, using global complementation to recover its other orientation. For every reachable holder sign it queried all eight words on the new knot. Adding the two forbidden words individually and together agreed with direct logical queries. A separate implementation enumerated original words by blocking previous assignments, independently checked both rosters, and replayed positive witnesses and minimum-change exclusions. Source selection was based on existing successful later bindings, so these two cases give no frequency estimate for the weighting. The two advisor versions returned the account usage limit before the first freeze. [First case design](preregistration.md) · [First replay](independent/replay.json) · [Second replay](independent/compare.json)

From the repository root, these commands repeat the decisive tests against the archived inputs.

```sh
study=research/LAST-HOLDER-CHANGE-20261204-001
first=experiments/LAST-HOLDER-CHANGE-20261204-001/LAST-HOLDER-CHANGE-20261204-001-E001_determining_birth
second=experiments/LAST-HOLDER-CHANGE-20261204-001/LAST-HOLDER-CHANGE-20261204-001-E002_other_grown_history
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
.venv/bin/python -B "$first/original_inputs.py"
.venv/bin/python -B "$first/changes_minimum.py" --verify
.venv/bin/python -B "$first/changes_words.py" replay
.venv/bin/python -B "$first/when_ready.py"
.venv/bin/python -B "$first/two_knots.py"
.venv/bin/python -B "$first/check_projections.py"
.venv/bin/python -B "$second/compare_inputs.py"
.venv/bin/python -B "$second/compare_changes.py" --verify
.venv/bin/python -B "$second/later_use.py"
.venv/bin/python -B "$study/independent/replay.py"
.venv/bin/python -B "$study/independent/compare.py"
```

**Next step:** Research directions — No next action selected beyond the two named histories.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Test the four paired words and original-input preservation prospectively | 2/3 — Substantial | 3/3 — Ready | Select a new determining event without seeing its three-place words or input counts → one replay including the later lower-deletion control or the registered limit | Alternative · deferred |
| 2 | Look for a different way to exclude both holder values together | 2/3 — Substantial | 2/3 — Testable | On a different determining event test whether two joined places can change across an opposing pair → a counterexample or an exact exclusion in that case | Alternative · deferred |

**STOP** after the two requested replays. The transferable test asks which holder values have a mixed completion on each original word, then counts the original words retained. It distinguishes creation of a reading over the whole previous input set from determination accompanied by loss of inputs. A prospective test would assess a question the two retrospectively chosen examples leave open. The second direction would challenge the specific four-pattern explanation shared by these cases.

**Corrections:** None. Birth 193 and its scheduled observation at 194 are reported separately.

**Goals:** G1 and G18 gain two exact explanations of how a free birth can fix a holder, including an example preserving every previously allowed original input.

**Assumptions:** A366 fixes the original input roster, unit cost per changed grown distinction and choice of the second archived history.

**Scaffolds:** The paired-state comparison and the original-input count are measurements applied to freely generated histories. The hypothetical earlier application of birth 364 is a retrospective timing control.
