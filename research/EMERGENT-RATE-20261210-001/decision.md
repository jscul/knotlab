# How fast does emergent information grow under a uniform growth rule?

## Final report as sent

**G6's open item is now measured locally, in two senses. The whole stage's own bits are still unmeasured.**

**The count of five-name emergent facts grows faster than the stage.** Under law A it grew ×4.3, ×3.8 and ×2.9 per doubling of names from 150 to 1,200, while knots doubled. The rate is falling and the facts gather among the oldest names: 57% hold one of the first ten names. Their excess over the stage is bounded only conditionally, by forced pinned parities. Those grow nearly in step with the stage, but slowly faster.

**A fixed set of 16 names with no knot among it hides more from its parts at every doubling.** On all 72 histories, names 100 to 115 hide more each time the stage doubles, though by less each time: under law A, 0.6, 2.7, 3.8 and 4.5 bits. Most of it sits in facts no part smaller than five names shows, and as the set ages it moves from the widest facts into five-name facts. A bounded set must level off, and these sizes do not fix where.

**The whole stage hides nothing from its three-name parts.** What it hides from its pairs, n − log₂|states|, is at most n − 1 bits and all seen at three names; it was not measured.

The rules: law A, the walk law, arm D and the tree start, as grown by these growers at 9/10 and not selected for holding the kind. Bits are in support, with equal weight on a set's words; a kind is worth 0.415 bits in support and 0 in statistics.

Computed, refereed (confirmed with fixes; the referee's own readers reproduced every count and all 720 fixed-set reads). [Finding](finding.md) · [Frozen instrument](instrument.md) · [Referee](referee-R1/report.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · G6's rate under a uniform growth rule | **Status:** Successful · computed, refereed (confirmed with fixes) | Four rules, four sizes; counts with intervals; exact bits of fixed sets split by part size |
| Local direction · how a fixed set's hidden information grows | Continue | It grows at every doubling by less each time; whether it levels off low or high is open |
| Broader exploration · emergent information and space | Continue | Whether hidden information has any locality (G1) is unread |
| G6 · growth of emergent information; G18; G17 | Capability gained (G6 locally measured); G18 and G17 checkpoint | Its open item measured in two local senses; the whole stage's bits remain open |

**Next step:** Research directions. The coordinator picks. #1 is my recommendation and the stand-in advisor's.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Does a fixed set level off, and what drives it? | 2/3 | 3/3 | Read sets of 16 names from name 75 and from name 150 at the four sizes and compare gains at matched ratios of age (from 2 to 4) for sets born at 75, 150 and 300; on 8 histories, find by bisection the writes that remove words from names 100 to 115 between 300 and 1,200 names, count them per doubling, and check whether each holds a set name and a name below 10 (time one of each first) → if matched gains fall at least 25% per doubling of birth and the removing writes fall alike, record "converges, limit near X"; if flat within 15%, grow the 32 law-A histories to 2,400 names, cut to what fits in an hour; otherwise "not separated at these sizes" | Alternative · deferred |
| 2 | What a fixed set's five-name facts are | 2/3 | 3/3 | Rerun the fixed-set reader for names 100 to 115 and the first 16 names at 600 and 1,200 names, storing for each five-name part with missing words its missed-word count and form (one pair, the kind's 24, other), and the closures at six to eight names → after one pass; if kinds are under a tenth of the five-name bits, say the two measures read different facts and design a count of the main form | Alternative · deferred |
| 3 | Where emergent facts sit in steps apart (G1 with G6; wording corrected 2026-12-10 from "bond distance", see CORRECTIONS) | 2/3 | 3/3 | At 1,200 names, steps apart among each stored kind set's names against matched sets (same pin, three names from the same birth bands); for names 100 to 115, the least radius r such that deleting every knot farther than r leaves the set's words unchanged → if kinds are no closer than matched sets and r is the whole stage, record that these growers' hidden information has no locality in steps apart | Alternative · deferred |
| 4 | The statistical twin of the split by part size | 1/3 | 3/3 | Under equal weight on the set's words, fit orders 2 to 5 by iterative proportional fitting on the 65,536 cells; time one set, then 8 histories at 600 and 1,200 names → if each order's share matches the support split within a fifth, say so; otherwise report both, weighting named | Alternative · deferred |
| 5 | Hidden information against a ball's outer names, on a law with polynomial step balls (G1, G2) | 2/3 | 1/3 | Find a stored not-all-equal stage in the G1 line whose step balls grow polynomially; for balls of radius 1 to 4, compare the bits a ball hides against its outer names (names sharing a knot with a name outside) → stop at balls over about 25 names or a million words, or if no such stage is stored | Alternative · deferred |
| 6 | Leftovers, as one | 1/3 | 3/3 | Forced parities per held pin by history with intervals; the share of relations on the top 1% of pins; the labels → after the table | Alternative · deferred |

These directions and ratings are from a stand-in advisor, Opus 5.5 at maximum effort. The Fable 5.2 and 5.1 calls returned their usage limit, and John has used Opus 5.5 at maximum as the advisor before. My checks:
- **#2's premise holds.** No kind found under a held pin lies wholly within names 100 to 119 at any size on any of the 72 histories, so the two measures read different facts.
- **#1's premise holds in the record.** The referee reproduced the shrinking gains under every rule (law A medians 2.15, 1.08, 0.62). A bounded set must converge, so the question is the level, not whether.
- **#3's likely answer leans "no locality".** The referee found the counted facts sit on the oldest names (57% hold one of the first ten under law A), and every cause in the late-kinds study holds a first name. #3 is the cheap way to settle it for G1.
- **Where I differ.** The advisor proposes nothing for the whole stage's bits from its pairs (n − log₂|states|), which both the referee and I see as G6's most direct quantity. I would add it as a leftover at least. It needs a model counter, none is installed, and its payoff is limited because all of it sits at three names.

**An intuition, not evidence** (the stand-in advisor's; the literature's terms, from memory). The split by part size is exactly the support form of the connected-information hierarchy (Amari 2001; Schneidman, Still, Berry and Bialek 2003). log₂|C_k| is the largest support any weight can have while showing the set's k-name supports, which is the support counterpart of the order-k maximum-entropy model, and the terms add the same way. The not-all-equal knot (0.415 bits in support, 0 in statistics) shows how far the two forms can differ. Cheapest test: the 120 pair correlations of names 100 to 115 under equal weight on their 2,520 words on A_0 at 1,200 names. Any nonzero one means statistics places information at pairs where support places none.

**Corrections:** One, logged in docs/CORRECTIONS.md (Not a block). The frozen instrument called the tree start's first read "150 names"; it is the bare 203-name start tree. Before publication, the referee's and the advisor's fixes replaced:
- "emergent information grows faster than the stage" (it is a count of facts);
- the bound's "within a few more doublings";
- "more and more in facts wider than four names" (the share falls; the amount grows);
- "the count carries the rate and the fixed sets carry the bits" (they read different facts);
- "all forced pinned parities" (three-class ones only);
- "all written by 150 names";
- "the not-all-equal triangle".

**Goals:** G6 moved (its open item locally measured in two senses; the whole stage's bits still open); G18 and G17 checkpoint.
**Assumptions:** One new scaffold entry, A490 (fixed sets of 16 names, bits in support with equal weight on words, and counts on held pins at the five-name size).

**Scaffolds:**
- **The five-name size for the count.** The fixed sets read the other sizes.
- **Held pins only.** Pins at two steps with old names, and pins three or more steps apart, were not read.
- **The growers and the four sizes.**
- **The fixed sets** (16 names; three starting names).
- **Support bits with equal weight on words.** #4 tests the statistical form.

**Advisor:** The stand-in advisor (Opus 5.5) gave the design before the freeze: the count as the primary measure, the exact fixed-set split and the conditional bound. At the close it found the falling share in the widest facts and wrote the directions. [Hivemind](../../docs/ADVISOR_HIVEMIND.md)
