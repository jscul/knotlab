# Only one family can keep growing its choice of partners

The [six-name rule](../LIVE-READING-20261211-001/decision.md) really does let a binding choose and make its successor. Its width grows at every birth. But only **one** set of mutually eligible names can give rise to sets of unbounded size. The others never have more than six names each. When two parts of the missing words become independent, a meeting under this rule cannot bring them back together. They are independent parts of the missing words, not separate bindings on allowed states. [Classification](proof/proof.md) · [No reunion](memory.md)

**What the binding remembers.** Make a succession using two names at a time from the newest knot. At first every pair may meet. One common meeting between the ends can then reveal the entire earlier pairing among the intermediate names. For eight such names there are 105 possible pairings. All 105 have the same complete offer table before that meeting. The named pair table and any fixed number of recent writes still need information of order $n\log n$ bits in the worst case to update exactly on $n$ available names. The physical record itself retains this information. [Matching test](matching/check.md) · [Other ambiguities](replay/replay.md)

**Uniform draws.** Give each permitted pair equal weight. Almost surely every name is eventually used. For each fixed range, actual meetings that cannot be distinguished from refusals in that range recur infinitely often. Their number through birth $n$ is of order $\log n$, even though the binding already measures $6+2n$ names. The share therefore tends to zero. This is a proof of eventual bounds, with no practical waiting-time estimate. [Counting](probability/proof.md) · [Equal-separation comparisons](probability/trial.md) · [Running maximum](maximum.md) · [Independent review](audit/review.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| Exact choices of the six-name law | **Status:** Successful · proved | One family can keep growing its menu. A meeting between two of its distinct sets leaves at most ten names in it |
| Random growth on available names | Successful | Uniform draws repeat distant choices almost surely. Different-maker meetings also number only about as many as the logarithm of births |
| Can this produce two independent families with the same capacity? | Blocked for this law | Every separated part and its successors have menus on at most six names at once |
| G5 Dynamics, G9 Witnesses and G17 Weighting | Capability gained | A wide binding can hold much more than a table of present choices while new interactions take a vanishing share of births |

**Intuition.** Adding more names to an essential binding can be much easier than extending the part that keeps choosing together. The source of the limit here is exact. Two independent pieces of the forbidden words cannot jointly exclude enough assignments to their proposed inputs. [Design](instrument.md) · [Early checks](census/census.md) · [Prior comparison](prior_work.md)

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can one family produce two that keep producing? | 3/3 — Barrier | 3/3 — Ready | Change to eight names and follow a split → repeated production from one start under a stated weighting or an obstruction | Selected |
| 2 | Compare the new width with every older reading | 3/3 — Barrier | 3/3 — Ready | Measure a connected selection of earlier knots → exact width criterion and first failure or proof | Parallel |
| 3 | Sharpen the constant in the logarithmic count | 1/3 — Incremental | 2/3 — Testable | Count time between changes of the family → limiting rate or a specific obstacle | Alternative · deferred |

**GO on #1.** With six names the other families cannot acquire the same continuing capacity. Two extra places in the primitive could let a separated pair create a group as large as the six-name starting group. Direction 2 challenges what the increase in width proves under A347. Direction 3 refines a rate without changing the limit on branching.

**Corrections:** None.

**Goals:** G5, G9 and G17 advanced. B412 and B413 closed. B414 selected.

**Assumptions:** A524.

**Scaffolds:** The six-name law of A523. Uniform draws on unordered legal pairs for the probability claims. The comparison on memory fixes the available identities. The partition is derived, with no input from a stored partition to the physical law.

**Basket:** B412 and B413 are answered together. The proposed change to eight names is a new model comparison, separate from the choices under the earlier law.
