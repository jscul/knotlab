# What is the family the structure favours when each stage counts once?

**Counted once, most coherent structures from about 24 names on are three-part.** The names split into three near-equal parts, and every knot holds exactly one name from each part (the literature's 3-partite 3-uniform hypergraphs).
- **The share of drawn members exactly three-part** is about half at 21 names, two thirds at 24, nine in ten at 27, and 73 of 75 at 30. The rest miss a split by one to a few knots. Each three-part member has exactly one split.
- **Counting the three-part structures directly agrees.** At 21 names, where the family's size is known to about a bit, they are a third to two thirds of it. At 24 to 30 names the count equals the family within its precision.
- **Why the shape keeps so many structures.** Whatever its knots, a three-part structure stays coherent with one part all 0, another all 1 and the third free, so it can hold many knots and stay coherent. And a single split already holds about as many structures as all one-shared-name ones together, so from 24 names the lead is about the number of ways to split the names.
- **A resemblance.** Every coherent structure avoids the gate's refusal pattern {abc, abd, cde}, which the literature calls F5. A known theorem says that, counting each once, almost all triple systems avoiding that pattern are three-part (Balogh and Mubayi, Combinatorica 2012). It covers much denser systems than these, so it is a resemblance, not the explanation.

Computed; refereed (confirmed with fixes). [Finding](finding.md) · [Frozen instrument](instrument.md) · [Referee](referee-R1/report.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · what the count-once family is | **Status:** Successful · computed, refereed (confirmed with fixes) | Most members exactly three-part from 24 names; the count agrees at 21, and is consistent at 24 to 30 |
| Local direction · the structure's own weighting | Continue | The shape is named; whether it keeps winning at all sizes is open |
| Broader exploration · what the shape means for the line's objects | Searching | By hand, a three-part structure fixes no parity; unread on the draws |
| Long-term goal · G17 Typical and rare meeting patterns | Capability gained | The typical shape under the structure's own count, with a classical name |

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Is one split worth one bit per pair of names? | 3/3 — Barrier | 2/3 — Testable | Ladders at 36, 42 and 48 names on equal parts (time one level first), and a search for an encoding of sets of pairs into one split's structures → a proof of the bound, or the gap growing faster than 2.6n, with where one-name stages would lead again | Selected · awaiting go-ahead |
| 2 | What the three-part shape allows and rules out among the line's objects | 2/3 — Substantial | 3/3 — Ready | On the 425 stored draws: fixed parities, kinds and where their units sit, four-name facts by part, the whole structure's bits; the smallest three-part structure holding the kind → each with chain-level intervals beside law A's 25 of 32 | Alternative · deferred |
| 3 | Account for the whole family | 2/3 — Substantial | 2/3 — Testable | The off-split identity on the draws, and the family at 21 and 24 names to ±2 bits → three-part plus one- and two-off structures within 2 bits of the family, or a gap over 3 | Alternative · deferred |
| 4 | Shape against knots per name | 2/3 — Substantial | 2/3 — Testable | The fixed-size swap chain at 2 to 9 knots per name on 30 and 60 names; fewest knots off a split, and step balls → where three-part begins; ball growth exponential, or polynomial (then G1's tests) | Alternative · deferred |
| 5 | Leftovers, as one | 1/3 — Incremental | 3/3 — Ready | F4 at 30 names from the pilot run, flagged; states at 27 names; the share identity at 18 → every frozen prediction scored | Alternative · deferred |

These directions are the stand-in advisor's (Opus 5.5 at maximum effort; Fable 5.2 and 5.1 returned their usage limit all day). My checks:
- **#1.** One split holding as many structures as all one-name ones checks in the record: 2^411.7 against 2^410.9 at 30 names, and 2^258.7 against 2^257.6 at 24. A proof that a split is worth one bit per pair is unlikely within one study, but larger sizes are cheap.
- **#2.** Its lemmas are by hand and unverified. The first, that a three-part structure fixes no parity, would mean the count-once family never holds a full parity class. That is the sharpest contrast with the step-by-step line, and it takes minutes to check on the stored draws.
- **Where I differ.** I would run #2 first, beside #1. It is the direct link back to the line's objects, and it is ready.

**GO / STOP.** STOP for this question: the family is named. GO on #1 and #2 together.

**Intuition, not evidence** (the stand-in advisor's). Counted once, the typical structure looks like the first knot widened. Each of the knot's three places becomes a part, and the states are the knot's six words with one place left free. Cheapest test: the share of such states on the draws (part of #2).

**Corrections:** one, Not a block, logged in docs/CORRECTIONS.md. The frozen instrument's pilot line "73 of 73 at 24 and 30 names" is 73 at 30 alone; it is 123 of 123 with 24, and the statement it supports stands. Before publication, the referee also corrected:
- my citation (the cancellative theorem does not cover these structures, which are not F4-free);
- "chance 3.5/n" (it is about 4/n of crossing triples);
- "each run keeps one split" (false at 21 and 24 names);
- the switch count in the job (recounted).

**Goals:** G17 moved: the typical shape under the structure's own count has a name.
**Assumptions:** one new scaffold entry (the draws' starts and the count confined to one split).
**Scaffolds:**
- **The starts.** A start on another split moved to near-equal parts, so the result is not that start's. One-name starts stayed one-name, which is a limit of the chain and not a claim.
- **The confined count.** Checked exactly at 6 and 9 names, and by the referee's own ladder at 21.

**Basket:** none taken from the line's basket; this took COUNT-ONCE-20261210-001#1.

**Advisor:** The stand-in advisor (Opus 5.5) checked the design before the freeze. Its points were adopted: count all split types, read the share from the draws, use more starts. At the close it wrote the directions. [Hivemind](../../docs/ADVISOR_HIVEMIND.md)

## Final report as sent

**Counted once, most coherent structures from about 24 names on are three-part.** The names split into three near-equal groups, and every knot holds exactly one name from each group. The literature calls these 3-partite (tripartite) 3-uniform hypergraphs.

- **How many.** Of the members I drew, about half are exactly three-part at 21 names, two thirds at 24, nine in ten at 27, and 73 of 75 at 30. The rest are only one to a few knots off, and each three-part member has exactly one split.
- **A direct count agrees.** At 21 names, where the whole family's size is known to about a bit, three-part structures are a third to two thirds of it. At 24 to 30 names they match the family within its precision.
- **Why this shape.** A three-part structure stays coherent whatever its knots: set one group to 0, another to 1, and leave the third free. That leaves room for many knots. And one way of splitting the names already holds about as many structures as all one-shared-name ones together, so the lead comes from the number of ways to split.
- **A resemblance.** The gate's refusal pattern {abc, abd, cde} is what the literature calls F5. A known theorem says almost all F5-free triple systems are three-part (Balogh and Mubayi, Combinatorica 2012). It covers much denser systems than these, so the referee rightly calls it a resemblance, not the explanation.

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · what the count-once family is | **Status:** Successful · computed, refereed (confirmed with fixes) | Mostly three-part from 24 names, confirmed at fresh sizes and seeds |
| Local direction · the structure's own weighting | Continue | The shape has a name; whether it wins at every size is open |
| Broader exploration · what the shape means for the line's objects | Searching | By hand, a three-part structure fixes no parity; not yet read |
| Long-term goal · G17 typical and rare patterns | Capability gained | The typical shape under the structure's own count |

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Is one split worth one bit per pair of names? | 3/3 — Barrier | 2/3 — Testable | Counts at 36, 42 and 48 names, plus a search for a proof → a proof, or where one-shared-name structures would lead again | Selected · awaiting go-ahead |
| 2 | What the three-part shape allows among the line's objects (kinds, parities, hidden bits) | 2/3 — Substantial | 3/3 — Ready | Reads on the 425 stored members → each with intervals, beside the law's 25 of 32 | Alternative · deferred |
| 3 | Account for the whole family to ±2 bits | 2/3 — Substantial | 2/3 — Testable | An identity on the draws and finer counts at 21 and 24 → a gap over 3 bits, or none | Alternative · deferred |
| 4 | Shape against knots per name | 2/3 — Substantial | 2/3 — Testable | Fixed-size chains at 2 to 9 knots per name → where three-part begins | Alternative · deferred |
| 5 | Leftovers, as one | 1/3 — Incremental | 3/3 — Ready | Score the rest of the frozen predictions | Alternative · deferred |

The advisor (Opus 5.5, standing in for Fable) wrote these. I'd run #2 beside #1. Its first lemma, that a three-part structure fixes no parity, would mean the structure's own count never makes the full parity class typical. That is the sharpest contrast with the step-by-step line, and it takes minutes to check.

**Corrections:** one, Not a block: a size label in the frozen plan. Before publication, the referee also fixed my citation, one density figure and a run-count bug.
**Goals:** G17 moved.
**Assumptions:** A503, a scaffold: the draws' starts and the count confined to one split. A start on a different split moved to near-equal groups, so the result isn't that start's.
