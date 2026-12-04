# Following 126 for 600 more births

**Distinction 126 remained undetermined through birth 875.** Of the 326 original inputs that initially allowed it either value, 280 survived. At the endpoint 230 still allowed both values, 25 forced 0 and 25 forced 1. The other 46 original inputs had no remaining completion. The only subsequent birth using 126 was 313, while it could still vary at fixed original input. The first later use of a determined 126 was never reached, leaving both actual and private lower-deletion comparisons untested. [All 326 original inputs by name and value](../../artifacts/FOLLOW-HOLDER-126-20261204-001/FOLLOW-HOLDER-126-20261204-001-E001_next_reading/inputs/original_326.txt) · [Control eligibility](../../artifacts/FOLLOW-HOLDER-126-20261204-001/FOLLOW-HOLDER-126-20261204-001-E001_next_reading/controls/eligibility.json)

| Scope | Verdict | Why |
| --- | --- | --- |
| Follow 126 to the first determination | Absent within 600 further births | Two complete endpoint states agree everywhere except 126 |
| First later use of a determined 126 | Unobserved | The only reuse occurred at birth 313 with 126 still open |
| Two successive lower-dependent readings | Open | The previous holder 27 succeeded and the fresh distinction it helped introduce retained both values |
| G18 Comparing growth laws | Obstruction learned | Every accepted knot on 126 still contained 27 |

## What happened to the original inputs

The unchanged offer stream first produced the already sealed birth 275 on (3,27,126), then continued for exactly 600 more accepted births. It considered 2,277 further raw offers, including 26 repeats and 1,651 refusals by the registered check. The terminal stage has 907 knots on 356 distinctions. Two allowed states on the same original word `0x000bfff` satisfy every one of those knots and differ only on 126. Restricting these states to any earlier prefix certifies ambiguity all the way back to birth 275. [Sealed history and full state pair](../../artifacts/FOLLOW-HOLDER-126-20261204-001/FOLLOW-HOLDER-126-20261204-001-E001_next_reading/growth/history.json) · [Registered design](preregistration.md) · [Earlier holder and introduction of 126](../PROSPECTIVE-HOLDER-20261204-001/decision.md)

| Among the original 326 | Birth 275 | Just before 313 | After 313 | Birth 875 |
| --- | ---: | ---: | ---: | ---: |
| Both values of 126 | 326 | 310 | 252 | 230 |
| Only 0 | 0 | 0 | 29 | 25 |
| Only 1 | 0 | 0 | 29 | 25 |
| Input disappeared | 0 | 16 | 16 | 46 |

**Birth 313 caused every observed resolution on a surviving input.** Its knot on (27,28,126) fixed 126 on 58 words while keeping every original word still feasible at birth 312. Of those 58 newly resolved words, 50 survived to the end. Birth 704 on (10,89,163) eliminated the remaining eight of those 58. Thirty-eight other inputs lost both values in the same birth. The other 500 original words already had a single value at 275. Of those, 364 survived with the same value and 136 disappeared. Altogether 644 of the 826 original words at 275 still had a completion at 875. [Cohort counts and first loss of each sign](../../artifacts/FOLLOW-HOLDER-126-20261204-001/FOLLOW-HOLDER-126-20261204-001-E001_next_reading/inputs/summary.json) · [Exact transitions and four original-domain checks](../../artifacts/FOLLOW-HOLDER-126-20261204-001/FOLLOW-HOLDER-126-20261204-001-E001_next_reading/inputs/shared_name.json)

## Why the last freedom remained

The only two actual knots containing 126 were (3,27,126) and (27,28,126). Give 126 the value opposite 27. Both knots then hold whatever 3 and 28 are. Giving 126 the same value as 27 is also possible exactly when 3 and 28 both differ from 27. Since the starting inputs already determine 27, a surviving original word admits both values of 126 exactly when at least one completion satisfies that condition. On **all 230** such words, 126 can change alone with every other distinction held fixed. Forgetting 126 removes both of its laws without restricting the remaining assignments. Removing those two laws in a separate calculation reproduced the entire 644-word original domain. [Two-knot calculation](../../artifacts/FOLLOW-HOLDER-126-20261204-001/FOLLOW-HOLDER-126-20261204-001-E001_next_reading/inputs/shared_name.json) · [Independent source and projection checks](independent/core.json)

There is a necessary change to the history. As long as **every** knot on 126 also contains 27, the registered check on the founding knot requires some allowed state with 126 equal to 27 and 3 opposite. Flip 126 alone in that state. Every incident knot now contains two opposite values and stays mixed, and every other knot is unchanged. The original input is the same in the resulting pair. Consequently, a knot containing 126 and omitting 27 must be accepted before 126 can become determined. It may still take later births to remove the ambiguity.

Eight such offers occurred in the recorded window. Each would have cut an unwritten triple on three other names from eight allowed words to six. For example, after birth 302, whenever the original distinctions (3,9,14) read 010, the offered names (40,44,126) had to read 111. Accepting the offer would erase 010 and its complement 101 from the original triple. Five offers lost a required word on some original triple. For the other three, every required word on the 2,925 original triples survived, and a triple involving a grown name lost a required word. The possibility of a different legal offer remains open. [The eight offers and their failed projections](../../artifacts/FOLLOW-HOLDER-126-20261204-001/FOLLOW-HOLDER-126-20261204-001-E001_next_reading/growth/offers_without_27.json)

## Verification

The first refusal and accepted birth 275 were replayed from the previous committed stage with the same seed. The accepted prefix through 875, the raw proposals, and the paired states at each of 601 stages from 275 to 875 are archived. An independent implementation checked the accepted prefixes, raw offer sequence, the identities of the 826 original words, both holder values, and the loss times. It also tested the two-knot expression and every terminal solo change. [Full accepted prefix](../../artifacts/FOLLOW-HOLDER-126-20261204-001/FOLLOW-HOLDER-126-20261204-001-E001_next_reading/growth/history.json) · [Independent input and prefix replay](independent/core.json) · [Independent raw offers](independent/offers.json)

**Next step:** Research directions — No next action selected beyond the 600-birth window.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can a legal offer on 126 omit 27 at the saved endpoint? | 2/3 — Substantial | 3/3 — Ready | Test the allowed offers from the sealed stage → one legal counterfactual birth or an exact exclusion there | Alternative · deferred |
| 2 | Find a second reading after growth has broken the shared-name condition | 3/3 — Major | 2/3 — Testable | Mark an independently selected such birth → first determination and controlled reuse, or a fixed new observation limit | Alternative · deferred |

**STOP** at birth 875. The first direction isolates the necessary change that all eight observed offers failed to make. The second bears directly on successive formation of readings and first needs a history in which that necessary change is actually admitted. Neither direction contributed new offers to the reported history.

**Corrections:** None. The earlier result on holder 27 is preserved.

**Goals:** G18 gains an exact finite obstruction and a necessary change to the incident knots before 126 can become a second reading.

**Assumptions:** A368 records the original word cohort, unchanged stream, one shared observation limit and conditional tests.

**Scaffolds:** One independently grown 32-knot start and the held-pair weighting with old-third probability 0.9. The all-original-word and solo-flip tests are measurements. Fable 5.2 and its fallback returned the account usage limit. The independent referee checked the design and replayed the execution.
