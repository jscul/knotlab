# Free growth fixed 126 through two opposing requirements on 777

**Birth 2035 fixed 126 to zero on `0x000affd` and to one on `0x7ff5002`.** These were the two complementary original inputs selected before continuing the free stream. They remained feasible and open through birth 2034. The held pair (39,79) then drew the existing distinction 777. The accepted knot (39,79,777) contains none of the 27 original distinctions, and none of its three names had previously shared a written knot with 126. This was the 559th additional accepted birth, ending the registered search. [Full free history](../../artifacts/FREE-FIX-JOINT-126-20261204-001/FREE-FIX-JOINT-126-20261204-001-E001_first_resolution/stream/history.json) · [Design and stopping rule](preregistration.md)

| Scope | Verdict | Evidence |
| --- | --- | --- |
| Free resolution of the two preselected inputs | Successful | First at 2035, with both complete inputs surviving |
| Selection by the free growth law | Verified on this history | Unchanged stream, 2,326 raw draws and every refusal checked |
| A later use needing the original lower layer | Open | 122 original inputs still allow 126 to change alone |
| G18 Comparing growth laws | Capability gained | Two freely born knots omitting 126 are each necessary for this resolution within the terminal roster |

## Why this birth worked

At birth 147, before 126 existed, (7,39,79) held the pair that eventually made the resolving offer. Distinction 777 arrived at birth 1979 on (195,427,777). On the first target input with 126 set to one, the values on (39,79,777) could then be 000 or 001. At birth 1993, the actual knot (362,473,777) eliminated 001. Through birth 2034, every completion with 126 equal to one therefore gave 000 on the three names of the eventual offer. Birth 2035 required a mixed word and eliminated the remaining 000. With 126 set to zero, 001, 010 and 011 survived. On the complementary original input, every bit in this calculation reverses. [Signed words and historical prefixes](../../artifacts/FREE-FIX-JOINT-126-20261204-001/FREE-FIX-JOINT-126-20261204-001-E001_first_resolution/binding_history.json) · [Independent chronology](independent/historical_ports.json)

Hold every other terminal knot fixed and remove these two grown knots. On the first target input with 126 equal to one, the older pair (362,473) is forced to 11, the older pair (39,79) is forced to 00, and 777 can take either value. Restoring the knot at 1993 makes 777 zero. Restoring the knot at 2035 makes 777 one. Together they exclude this value of 126. This removal test is on the recorded system of constraints. [Independent opposing requirements](independent/paired_demands.json) · [Complete restored states](../../artifacts/FREE-FIX-JOINT-126-20261204-001/FREE-FIX-JOINT-126-20261204-001-E001_first_resolution/binding_history.json)

| Grown knots kept with the rest of the terminal roster | Possible values of 777 on `0x000affd` with 126 = 1 | Possible values on its complement with 126 = 0 |
| --- | --- | --- |
| Neither | 0 or 1 | 0 or 1 |
| Birth 1993 only | 0 | 1 |
| Birth 2035 only | 1 | 0 |
| Both | No completion | No completion |

Just before the actual resolution, the least number of other distinctions that had to differ between two complete states with 126 opposite was **nineteen** on each target input, up from thirteen at birth 1476. Thirteen particular other names differed in every such opposing pair. The nineteen is an exact lower bound attained by a stored pair of states. [Independent bounds](independent/pre_event_minimum.json)

## Original inputs and earlier refusals

| Actual stage | Feasible original inputs | 126 fixed at 0 | 126 fixed at 1 | 126 open |
| --- | ---: | ---: | ---: | ---: |
| 1476, start | 610 | 239 | 239 | 132 |
| 2034, just before the resolving birth | 560 | 218 | 218 | 124 |
| 2035, after it | 560 | 219 | 219 | 122 |

The first 558 births eliminated 50 entire original inputs and fixed 126 on two other surviving inputs. The last birth preserved all 560 then feasible and fixed 126 on exactly the two selected inputs. On every one of the remaining 122, two valid complete states differ only on 126. The two target values agree with the previous legal counterfactual (126,324,514). That offer never appeared in this free run. The two histories have different full domains. [All 826 original identities](../../artifacts/FREE-FIX-JOINT-126-20261204-001/FREE-FIX-JOINT-126-20261204-001-E001_first_resolution/reading/word_masks.json.gz) · [Census and comparison](../../artifacts/FREE-FIX-JOINT-126-20261204-001/FREE-FIX-JOINT-126-20261204-001-E001_first_resolution/reading/summary.json) · [Solo changes](../../artifacts/FREE-FIX-JOINT-126-20261204-001/FREE-FIX-JOINT-126-20261204-001-E001_first_resolution/reading/solo.json) · [Earlier single-offer study](../FIX-JOINT-126-20261204-001/decision.md)

The seed and both the proposer and gate were replayed through all 2,321 raw draws on the previously selected branch. The continuation then made 559 accepted births, 1,754 refused offers and 13 repeats. Of the refused offers, 90 would have fixed 126 on the two surviving targets and 35 would have erased both complete inputs. For example, before birth 1477 the held pair (245,414) offered 354. This would have fixed the targets. But the already required word 000 on (0,9,56) forced the offered three to be 111, so accepting it would have removed a required word elsewhere. The first accepted resolution was raw draw 4,647. [Actual draws](../../artifacts/FREE-FIX-JOINT-126-20261204-001/FREE-FIX-JOINT-126-20261204-001-E001_first_resolution/stream/offers.json.gz) · [Target effects and the gate failures](../../artifacts/FREE-FIX-JOINT-126-20261204-001/FREE-FIX-JOINT-126-20261204-001-E001_first_resolution/offer_effects.json)

Independent replay checked the proposal order, pair sponsors and the 1,754 refusals at their own stages. Each certified word was available beforehand and unavailable under the refused offer. Four separate signed queries on the two original inputs were checked at each of 560 observed stages including the starting stage. The whole-stage gate passed on all 82,173,035 terminal triples. The triple (39,79,777) itself went from all eight words to all six mixed words, which pass the canonical knot check. The project advisor returned its account limit on both configured versions at design freeze. The independent referee checked branch restoration, survival, the stopping rule and the decisive observations. [Independent replay](independent/clock.json) · [Refusal checks](independent/offers.json) · [Unrestricted and conditional words](../../artifacts/FREE-FIX-JOINT-126-20261204-001/FREE-FIX-JOINT-126-20261204-001-E001_first_resolution/reading/summary.json)

From the repository root, these commands check the proposed changes against the raw draws and reproduce the explanation of the observed birth.

```bash
study=FREE-FIX-JOINT-126-20261204-001
family=${study}-E001_first_resolution
.venv/bin/python -B experiments/$study/$family/offers_on_pair.py sealed --revision 5729c8be9c59a04b05dce5b01c655d8208f34942
.venv/bin/python -B experiments/$study/$family/binding_history.py
```

**Next step:** Research directions — No next action selected beyond the registered first-event stop.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Which original lower knots does this conditional resolution need? | 3/3 — Major | 3/3 — Ready | Release original pins in two fixed orders, then apply all 32 single deletions with a matched fresh-pair control → one controlled release or both orders exhausted | Alternative · deferred |
| 2 | Can opposite requirements on a shared distinction explain a resolution on another grown layer? | 3/3 — Major | 2/3 — Testable | Choose a holder and jointly changing inputs before looking at later births → first comparable resolution or 600 accepted births | Alternative · deferred |

**STOP** at birth 2035. I would take direction 1 next. With all 27 original distinctions fixed to a feasible input, each of the 32 original knots is already satisfied. Removing it cannot change a completion on that input. Freeing some original distinctions while preserving the observed change in 126 makes the proposed deletion and fresh-pair comparison informative.

Direction 2 tests an intuition on another layer. For mixed-word knots sharing one distinction, an old pair at 00 requires the shared value 1, a pair at 11 requires 0, and a mixed pair permits both. These knots alone conflict exactly when the old pairs include both 00 and 11. Direct enumeration checked all 16 words on two pairs and all 64 on three. On the two observed inputs, the rest of the grown system supplied the opposing pairs when 126 took its losing value. Which other histories can supply them remains open. [Rule check](../../artifacts/FREE-FIX-JOINT-126-20261204-001/FREE-FIX-JOINT-126-20261204-001-E001_first_resolution/result.json) · [The guide on forcing a distinction](../../publication/knotlab/INTUITIONS.md)

**Corrections:** None.

**Goals:** G18 Comparing growth laws gains a prospective free resolution and an intervention showing why the two grown knots are individually necessary for it. Global determination of 126 remains open.

**Assumptions:** A371 records the fixed target pair, unchanged stream, inherited weighting and 600-birth horizon.

**Scaffolds:** One independently grown lower layer, one branch conditioned at its older birth 876, and two original inputs chosen before this continuation. All 27 original distinctions were fixed when reading either target.

**Basket:** The further-reaching first meetings (WIDENING-ROSTERS-20261125-001#1) and one reading law at each layer (TWO-UP-20261130-001#1) remain separate approaches. This ticket took the prior free-continuation direction.
