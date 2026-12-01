# One-take departures on the eight omitted starts

The exact reader completed round 12 on **83 of 96 selected departures** across all eight omitted starts. It found **72 sign-positive stages**, including **11 with two disjoint sign-bearing blocks**, **zero compatible four-triple sets**, and **zero bindings on otherwise free readings**. The largest compatible family through a sign had three triples on 67 stages and two on five. The other 11 stages had no sign. Among the 11 stages with disjoint sign-bearing blocks, two contain a compatible family that realizes signs at distinct blocks. There are 54 such families, all of size three. [Counts](omitted_summary.json)

| Five-knot census entry | Exact round-12 reads | Stages with a sign | Stages with disjoint sign-bearing blocks |
| --- | ---: | ---: | ---: |
| 1565 | 7 | 5 | 0 |
| 1751 | 10 | 9 | 2 |
| 1754 | 12 | 9 | 0 |
| 1804 | 12 | 10 | 2 |
| 1866 | 10 | 9 | 1 |
| 1868 | 11 | 11 | 2 |
| 1991 | 10 | 10 | 4 |
| 3244 | 11 | 9 | 0 |

The widest exact example uses five-knot census entry 1565 and chooses alternative 7 at take 70 under zero-based counting. Its 89 knots hold 96 distinctions. The stage has 1,713 strict triples, 360 signs, a compatible family of size three through a sign, and zero free-reading bindings. A separate raw-state check of seven previously exhibited rosters on each of the 12 selected departures of this same start witnesses a sign on seven stages and a family of three on five stages. Three of those sign-positive stages are among the five with incomplete full readings. These explicit rosters supply lower bounds for those stages. [Wide exact result](omitted_1565_wide_retry.jsonl) · [Raw-state witnesses](omitted_1565_witnesses.jsonl)

The plan contains 12 departures per start, three from each of four departure-round bands, ranked by a fixed hash of the departure identifiers. The 88 planned round-12 departure stages have pairwise distinct meeting patterns under exact renaming checks. None matches the 1,572 round-12 stages that the study read in its departure arm. All eight newest-choice controls agree with the archived counts and stage hashes. [Selection plan](omitted_plan.json) · [Distinctness check](omitted_distinctness.json) · [Counts](omitted_summary.json)

Of 2,321 eligible departures on the eight starts, 2,225 were outside the sample. Eight selected histories ended before round 12. Four exact readings on census entry 1565 timed out and one did not start under the overall limit. Arbitrary upper groupings on actual states were outside this extension's reading. [Protocol and replay commands](omitted_protocol.md) · [Seven-start results](omitted_departures.jsonl) · [Remaining wide attempts](omitted_1565_remaining.jsonl)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — omitted census starts | **Status:** Successful | Exact sign-positive departures on all eight starts |
| Local direction — fourth compatible triple after one departure | STOP | Zero on the completed bounded sample |
| Broader exploration — arbitrary upper groupings | Unresolved | The exact search used otherwise free readings |
| G18, Comparing growth laws | Coverage extended | The same finite ceiling holds on additional meeting patterns |

**Next step:** Research directions — No next action selected.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Test actual upper states of the two stages with jointly placed signs | 2/3 | 2/3 | Use the two explicit stages → a bound top, a full cover by equal-top witnesses, or the search bound | Alternative · deferred |

Intuition from the literature's clique test. Link any pair of strict triples that use each shared distinction in the same block. Realizing two specified signs in one family requires all their triples to be pairwise linked and to admit a single placement. On this sample, 11 stages have two disjoint sign-bearing blocks and two stages realize both signs in one family. Whether either of those two binds on actual upper states remains open. The assigned omission check ends here.

**Corrections:** None from this extension.

**Goals:** G18 gains exact readings on the eight omitted starts.

**Assumptions:** The registered meeting rule and free-reading crossing test delimit the result.

**Scaffolds:** One replacement followed by newest takes, round 12, fixed hash priorities within departure-round bands, and the reading limits.
