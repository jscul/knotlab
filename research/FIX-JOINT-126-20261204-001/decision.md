# One legal birth fixes 126 on exactly the two inputs that required a joint change

At the saved birth 1476, growth permits the new knot **(126,324,514)**. The existing pair (324,514) can offer it with 126 as the third distinction. The knot fixes 126 to zero on `0x000affd` and to one on the complementary original input `0x7ff5002`. It preserves all **610** feasible inputs. These are the only two inputs on which the set of possible values of 126 changes. Before this offer each required at least thirteen other distinctions to differ between states giving 126 opposite values. [Earlier study](../RELEASE-SHARED-27-20261204-001/decision.md) · [Selected offer and full-state witnesses](../../artifacts/FIX-JOINT-126-20261204-001/FIX-JOINT-126-20261204-001-E001_one_birth/search/selection.json)

| Scope | Verdict | Evidence |
| --- | --- | --- |
| One legal birth fixing the two original inputs | Successful | The 21st candidate passed the whole-stage gate |
| The saved original domain | Preserved | The two holder values lost are on distinct surviving inputs |
| A freely drawn birth and later lower-dependent reading | Open | The offer is a legal counterfactual and 130 inputs still permit a solo change |
| G18 Comparing growth laws | Capability gained | A single knot can resolve exactly the two cases requiring joint change |

## Why the knot fixes the holder

Each row below fixes all 27 original distinctions. The three digits are in the order (126,324,514). The new knot permits the six mixed words, so 000 and 111 are excluded. Unrestricted across the whole stage, all eight words were possible before this birth and all six mixed words remain afterward. Every one- and two-name projection of the knot is open. Independent checks verified the registered law on every one of the 31,850,400 triple tables in the 577-name stage, before and after adding this single knot. [Independent gate and word checks](independent/audit.json)

| Original input | Words available when 126 was 0 | Words available when 126 was 1 | Result |
| --- | --- | --- | --- |
| `0x000affd` | 010, 011 | 111 | The two mixed words survive, fixing 126 to 0 |
| `0x7ff5002` | 000 | 100, 101 | The two mixed words survive, fixing 126 to 1 |

Beforehand, 478 of the 610 original inputs forced one value of 126 and 132 permitted both. Afterward, 480 force one value, 240 at each sign. Every one of the remaining 130 has two complete states that differ only on 126. The 216 older inputs absent at stage 1476 remain absent. This is determination on the two named inputs. A second reading across the original layer, followed by a use eligible for the lower-knot deletion and matched fresh-pair controls, remains open. [Projection of every original word](../../artifacts/FIX-JOINT-126-20261204-001/FIX-JOINT-126-20261204-001-E001_one_birth/projection/word_masks.json.gz) · [Full before/after census](../../artifacts/FIX-JOINT-126-20261204-001/FIX-JOINT-126-20261204-001-E001_one_birth/projection/summary.json) · [One solo pair for each remaining open input](../../artifacts/FIX-JOINT-126-20261204-001/FIX-JOINT-126-20261204-001-E001_one_birth/history_of_offer.json)

## What the preceding growth supplied

In the recorded history, 126, 324 and 514 first coexisted at birth 1295. On original input `0x000affd`, both values of 126 were then possible and 324 was already one. Whenever 126 was one, distinctions 16 and 90 were both zero. Birth 1295 on (16,90,514) therefore forced the new distinction 514 to one in that case. When 126 was zero, 90 could instead be one and 514 could take either value. These four conditional sets of words were already in place when 514 first appeared and persisted through all 182 actual prefixes to birth 1476. The complementary input reverses every bit. [Historical conditional tables and pre-birth values](../../artifacts/FIX-JOINT-126-20261204-001/FIX-JOINT-126-20261204-001-E001_one_birth/history_of_offer.json)

At birth 1350 an actual knot on (90,324,514) first held the pair (324,514) together. This was the sole pair in the proposed triple that could sponsor it at 1476. Thus the earlier growth supplied both the conditional values and the pair needed to make the offer. The single-offer search selected the next knot. Whole-stage legality for it was tested at the saved stage 1476. [Independent chronology](independent/audit.json)

## Search, stop and verification

The menu comprised 1,634,832 distinct unwritten offers using only existing distinctions and 2,936 using a fresh third. A fresh third can be chosen opposite an old partner, extending every old assignment. Among the old-name offers, exactly 65,320 would forbid one holder value on the target input while keeping the other value possible. The screen grouped names that agree in every allowed completion given a holder sign. This includes cases where the names can change together. Of the other old-name offers, 29,016 eliminated both values on the target and 1,540,496 eliminated neither. [Frozen design](preregistration.md) · [Exact menu and gate results](../../artifacts/FIX-JOINT-126-20261204-001/FIX-JOINT-126-20261204-001-E001_one_birth/search/summary.json)

The order alternated among three lists, giving a chance to births that omit the holder. Seven candidates from each list were reached. The first 20 each removed a word required by the whole-stage gate. The 21st passed. We stopped as registered, leaving 65,299 screened candidates without a gate verdict. The search establishes one possible birth and supplies no frequency estimate for the free stream. A separate implementation reproduced the menu and order, directly checked all 20 refusals, and verified the passing offer and all 826 original-input rows. The project advisor reached its account limit on both configured versions before the freeze. The independent review checked the equality screen, survival condition and sponsor rule. [Independent classification](independent/filter.json) · [Independent final audit](independent/audit.json)

From the repository root, the two commands below replay the original-input checks and the earlier conditional values for the sealed offer.

```bash
study=FIX-JOINT-126-20261204-001
family=${study}-E001_one_birth
.venv/bin/python -B experiments/$study/$family/projection.py verify
.venv/bin/python -B experiments/$study/$family/history_of_offer.py
```

**Next step:** Research directions — No next action selected beyond this single-offer test.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can free growth resolve this pair of inputs? | 3/3 — Major | 3/3 — Ready | Resume the unchanged stream from 1476 and read every birth → first resolution, loss of the pair, or 600 births | Alternative · deferred |
| 2 | Can a knot omitting 126 resolve the same pair? | 2/3 — Substantial | 3/3 — Ready | Test the next 192 eligible offers omitting the holder → one witness or the fixed limit | Alternative · deferred |

**STOP** at the first independently verified witness. For a fresh study, the first direction would test selection by the free proposer with the two inputs named in advance. In the second, the exact equality condition asks whether other distinctions can exclude the last competing sign without 126 being present in the new knot. Fourteen such offers failed here.

**Corrections:** None.

**Goals:** G18 Comparing growth laws gains a legal single birth that fixes 126 on the two jointly changing inputs while preserving the full original domain.

**Assumptions:** A370 records the fixed inputs, one-stage comparison, and order and limit of the single-offer search.

**Scaffolds:** The inherited independently grown layer and its conditioned continuation to 1476, two selected inputs, and an ordered counterfactual search.

**Basket:** The further-reaching first meetings (WIDENING-ROSTERS-20261125-001#1) and the one-rule-at-every-layer proposal (TWO-UP-20261130-001#1) address separate questions. This ticket took the previous single-birth direction.
