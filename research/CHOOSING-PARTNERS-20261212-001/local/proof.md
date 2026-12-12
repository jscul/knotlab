# Two inspections suffice, and one can fail

**Claim.** On both registered starts, and after every finite number of choices by the rule below, a proposed pair of available distinctions can be accepted or declined using two inspections of the present knots. The accepted pairs are exactly the full class from the [physical proof](../recognition/proof.md). Thus every accepted choice is legal and allows the prescription to repeat. There is no need to find an old end, count completed blocks, replay the order or evaluate the full projected relation to recognize the pair on these histories.

**Information counted.** Mark the one or two knots holding the proposed names. They are the initial view. In one inspection include any knot sharing a name with one already included. Retain the number of shared names of each included knot, counting even those shared outside the view, and how many names each two included knots share. No history, order, identifiers or flag for the original knot are visible. Repeating once gives the second inspection. The count here starts on knots, distinct from the glossary's steps apart on distinctions. It measures the information to test a proposed pair. It does not measure work to find the pair from an arbitrary starting point.

## The whole rule

Write d for the number of shared names on a knot. It has 8 − d available. Say two knots are neighbors when they share names, once for a single shared name and twice for two. Each reference birth uses two available names, so d starts at two for a new knot. Pairs in the following list are unordered. Numbers in parentheses are the two d counts of their holding knots, repeated for two names of one knot.

For a knot p with d = 8, count its neighbors of d = 2 sharing once with p (count a) and twice with p (count b). Only use p in the first row when both counts are positive. Among those neighbors let F denote any one sharing once whose other neighbor has d = 3 or 4 and is also a neighbor of p. Let G denote any one sharing twice with p. These are tests on current holdings.

| Counts | Accept exactly these pairs |
| --- | --- |
| (2,2) | For such a p, if a = 3 take two on one F. If a = 2 and p has no doubled neighbor of d = 4, take two on one G. In the other cases with a = 1 or 2 take one on F and one on G. |
| (3,3) or (3,5) | Two distinct knots having a common neighbor of d = 2. |
| (2,4) | The knot of d = 2 meets the other and has only neighbors of d = 4. The chosen knot of d = 4 must meet some p of d = 8 once, with a or b zero there. |
| (6,6) | The last two names of the same knot. |

Decline everything else. These tests use only the proposed knots, their neighbors and the neighbors of those neighbors. In particular, counting a and b takes place at a neighbor of an input. [Reader](read.py)

## Why those cases are exhaustive

Use the role letters and the [five births](../../MEETINGS-AND-RETURNS-20261212-001/use.md#five-births) only for verification. Each round exhausts its F at the last birth. Just before a round begins take p to be the most recently exhausted knot, initially the exhausted knot of the seven-knot start. The possible counts when a and b are both positive are as follows.

| Position | a | b | Doubled neighbor of d = 4 | Choice |
| --- | ---: | ---: | --- | --- |
| First no start | 3 | 1 | No | Within F |
| Later no start | 3 | 1 | No | Within F |
| After spending two on F at either no start | 2 | 1 | No | Within G |
| First yes start | 1 | 2 | No | Across |
| Later yes start | 2 | 1 | Yes | Across |

Initially the two spent names connecting the first knots lead from p to a knot of d = 5. The common remaining neighbor of d = 3 leads to F. In the first no case two further neighbors of d = 2 meet that same knot of d = 5, so neither qualifies as F. In the first yes case a spare double can exchange with G. Once that cross takes place the spare double persists but p never has another neighbor of d = 2 meeting it once.

For subsequent starts, the two last crosses of the previous round produced two interchangeable F candidates on p and the same other knot of d = 4. A previous opening by two crosses also left a third single neighbor of d = 2. Its other neighbor is the old G, which does not meet p. This gives the later no case. A previous opening by two doubles instead gives a doubled neighbor of d = 4, the first of those two outputs, giving the later yes case. In either no case the first double removes exactly one from a. As soon as G has been used, no double on p remains fresh except the initial spare just discussed. No new neighbor can be attached to an exhausted knot. Hence no earlier exhausted knot can pass the first row. This proves the table and excludes old imitations.

For the other rows, list the possible attachments of a knot still at d = 2.

- A single to each of two knots with counts (3,3) occurs after the first opening cross, and (3,5) after the first later cross. These are precisely the common neighbors needed in the second row. On the next birth those endpoints reach (4,4) or (4,6), respectively. No other two-parent output can have the first two count pairs. The earlier unused ones touch an exhausted knot, and an unused doubly attached output has only one neighbor.
- Immediately after the two opening crosses, either output meets two knots of d = 4. Only F of those two meets the preceding exhausted knot once. G meets it twice. After two opening doubles, each output meets one knot of d = 4 twice, and the same test singles out F and its output. Between the opening doubles the first output already has a neighbor of d = 4, but a and b there at the preceding exhausted knot are both positive, preventing premature selection. An unused double on an older G never qualifies because that G has no single attachment to an exhausted knot. All other retired single attachments have an exhausted neighbor. The initial unused doubles on a knot of d = 5 or 8 also fail.
- Only the current F reaches d = 6, immediately before the last birth. Then both its remaining names must be used under the prescription.

These cases reproduce the [full choice classes](../recognition/proof.md), including the exchange of the two opening cross outputs. Every exchange of interchangeable inputs acts by a symmetry. Extending the symmetry to the six new names transports the next state. By induction the same tests suffice however equivalent pairs are chosen. This proves an indefinite run under a fixed **additional selection rule**. The original legal menu is larger.

## Why less information fails

Consider the original no start. The pair proposed inside G sees just G with d = 2 and its doubled neighbor p with d = 8 after one inspection. Its first prescribed birth is inside F, so this G pair has to be declined. Make that birth. The same pair inside the same G must now be accepted. Its one-inspection view is literally unchanged. It is legal at both stages because G has the separate mixed-even missing factor. Even giving the rule the candidate's own legality therefore does not resolve the clash. In the second inspection a falls from three to two. The lower bound is for exact membership in the required class. It says nothing about comparing many first views globally, changing the prescription or accepting several inequivalent choices.

## Control against counting the collection

Start on the first no history. Having spent the two names on G in the second birth, use the resulting output V for an extra double, then its output for another and so on for any finite number of births. This is a separate factor. Its legal mixed groups of size six can provide an internal pair at each use by the [group update](../../EIGHT-MAKERS-20261211-001/proof/identities.md#groups-that-can-still-meet-one-another).

The added knots have only doubled connections. Old G remains at d = 4 with two doubled neighbors. It cannot satisfy the single-attachment condition of the third row. An intermediate added knot also has d = 4 and no single neighbor. The last has d = 2 and a single neighbor of d = 4, met twice. No new shared count of 3, 5, 6 or 8 appears. No a or b changes. All the choices in the continuing part are unchanged. These extra births are externally supplied disturbances. The rule would not select them. This control varies the total size through every remainder modulo five.

## Checks

The [local comparison](check.py) reads the saved unlabelled knots after a consistent renaming and a shuffle, passes only the two-inspection data to the test and checks equality with the separately computed complete pair classes. The 32 snapshots include both terminal comparisons. A second run from the incidence formulas tests all candidate holder pairs through ten rounds on each start, including insertions of one through five outside births on the first no history. There are 350 states in this second check. The small comparison took 0.02 seconds and the complete one 0.12 seconds at 14,260 KiB peak under a 256 MiB cap. The longer comparison tests the combinatorial formula. The [physical replay](../replay/check.md) checks actual projected legality.

~~~bash
timeout 30s prlimit --as=268435456 -- python3 -B research/CHOOSING-PARTNERS-20261212-001/local/check.py
~~~

## What a single interfering birth can change

In the initial yes case take the first two crosses in one order and then in the reverse order, keeping the fresh names of each birth attached to its actual inputs. Before the planned third birth insert a double on two unused names of the same physical output U in both histories. The unordered collections are now identical down to individual names. The prescription “continue with the output made first” now asks for different classes. One asks for F with U, giving four times four choices. The other asks for F with the intact V, giving four times six. Both classes are legal. The different numbers of available names prevent any physical symmetry from exchanging them. [Proof of legality](../review/main.md#a-disturbance-that-makes-the-former-order-matter)

This tests the boundary of the reference histories. The unperturbed choice between fresh twins was immaterial. With the interruption, even reading the entire current pattern cannot recover the first-born preference. The local rule makes one definite choice in both histories. At that moment it accepts the 24 pairs on the intact output. In the [physical check](disturb.py) completing that round still gives the expected refusal. At the next comparison, however, the rule selects a pair on the doubled last output where the reference continuation calls for a pair on the previous output with two distinct providers. The extra birth reduced a from three to two there. The two choices are legal but inequivalent. This is a demonstrated failure to track the prescribed choice after a disturbance. It does not exclude a rule that restores the rhythm by different choices.

The small check took 0.28 seconds. All 40 trials and the continuation took 1.23 seconds and 89,228 KiB peak under a 512 MiB limit.

~~~bash
timeout 60s prlimit --as=536870912 -- env OPENBLAS_NUM_THREADS=1 .venv/bin/python -B research/CHOOSING-PARTNERS-20261212-001/local/disturb.py
~~~
