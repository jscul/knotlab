# Can pairwise disagreements determine future possibilities?

**No.** A count tells how often answers differ. The growth law needs to know whether two possible answers work with **the same answers everywhere else**. Those are distinct facts even for patterns reached from one unprepared start. In this law the latter can influence a payment after every opening name has gone.

## Question and comparison

The owner selected the [deferred test of disagreement counts](../RELATION-GROWTH-20261215-001/decision.md). [Prior work](preregistration.md) · [Lesson 2.4 on information](https://github.com/jscul/knotlab/blob/main/INTUITIONS.md#24-distance-is-the-only-form-of-information) · [Design before calculation](design.md) · [Terminal synthesis](../../proofs/PAIR-FORECAST-20261215-001Z/PAIR-FORECAST-20261215-001Z-P001_conclusions/proof.md)

The frozen prior-work note uses the workspace path to the lesson. The link above goes directly to its published location.

For every living pair i,j count the allowed words in which their letters differ. Keep the entire indexed table C. Only a single consistent renaming of the living distinctions is allowed. We keep the original binary convention. One cannot freely move individual entries, flip selected letters or discard which pairs share a name. We test C alone and then C with the sorted list B of **all** part sizes. A part is a set of names able to meet one another and no others. Two size lists can tell us the abstract grouping up to renaming without identifying which entries of C belong together. When a payment is marked, carry it under the proposed renaming. When asking for a prediction from an unmarked opening, any genuine relation isomorphism will couple the entire anonymous future.

**Normalization comes free.** At the eight-name seed the total is 130 and every pair entry is 64. After any payment, flipping all six new letters together preserves the relation. Each of those six names disagrees with each older survivor on exactly half the allowed words. The half-total is the unique value occurring at least N−6 times off the diagonal in some one row. An older row has at most N−7 places for any competitor and a newest row at most five. No age labels are needed. Thus rates, absolute two-letter assignment counts and missing disagreement fractions can be computed. Numerical bond distances among all living names are instead always N−1 here. Neither measurement is the qualitative minimal contact-distance in the foundation. [Proof of normalization](inverse.md)

**What the old inverse adds.** A missing word is a disallowed joint assignment. Exchange the letters of a specified pair, leaving every other letter fixed. What fraction of missing words now become allowed? Together with the recovered disagreement fraction this is exactly what [the all-rank reconstruction](../OLD-MEETS-NEW-20261212-001/general/proof.md) uses. An answer reported on two names can depend on every other name. Exact losses suffice. On the nine-meeting examples even the unordered list of exact losses added to C suffices for anonymous identification. The single yes/no test of whether a swap loses anything, repeated at every pair, fails. The minimum extra general observation remains open.

## The three questions

| Test | First opening that fails | What rules out a spurious failure |
| --- | ---: | --- |
| Does the marked pair have permission now? | 5 | A table symmetry exchanges one permitted and one forbidden partner at the same sizes 12 and 16. In the later family no simultaneous match can carry all permissions. |
| Does the same marked payment determine the next table? | 3 | Both payments are legal. The largest new counts differ, so even discarding the original renaming cannot repair the update. |
| Does the unmarked table give every anonymous forecast? | 9 | Two histories have different probabilities for one observable two-payment event. The opening is a single part of 44 in each. |

For the smallest example, number the seed from 1 to 8 and each new six consecutively from 9. Pay (1,2), (3,4), (9,10). Interchange the six starting at 15 with the six starting at 21. All counts and all offers are unchanged. Paying (5,15) versus (5,21) gives largest new counts 5,397,728 and 5,576,288. This reveals that the correspondence missed a relationship. Both cases were the same unmarked opening. Even their subsequent two-payment test agrees. At five, pay (1,2), (3,4), (5,6), (7,9), (15,21). The sixes beginning at 27 and 33 look interchangeable in the table, yet 8 may meet 27 and cannot meet 33.

**GO after five.** The [literal enumeration](literal.json) covers 11,629,094,400 distinct named histories of five payments by exact multiplicities, every correspondence, and legal next choices. There are 78 anonymous relations and 78 tables there. The earlier prepared eight-name pair gives 96 on every entry but has different sizes, while the two reached 24-name controls have different tables. Neither disposes of anonymous sufficiency. We used the planned extension through nine. [Census, all three histories and bounds](census/README.md) · [Independent audit of maps](audit/maps.md)

At eight the 5,074 anonymous relations still correspond one to one with the tables. Hence all future laws from equal unmarked tables through eight agree, including the probability of any common replacement cut and the law conditional on success when defined. At nine, 22,945 physical representatives give 21,548 relation classes, 21,531 tables and 21,538 combinations of tables and sizes. C alone can even miss the difference between parts of sizes (22,22) and (20,24). Ten pairs of distinct relations still match on C and B. Three separate on the registered observation. No conclusion about every other event follows from a tie on that test.

## A prediction that survives removal of the names

Draw a uniform first name and a uniform eligible partner from its part. All competitors remain, including fresh names in the hidden gap. An unordered pair in a part of size s among N living names costs 2/[N(s−1)]. The question D asks whether **both** payers at the second observed meeting came from the six issued by the first observed meeting. No earlier identity, exact forecast or second trial is supplied. The two payments are a prefix of the allowed record.

At nine the [explicit histories](census/collisions-nine.jsonl#L26) match all 946 counts, the single part, all offer prices and the same 83 zero-loss exchanges. Yet the first meeting puts the six into parts of different sizes with different probabilities. For instance, 28 first pairs give a part of 20 in one opening. No first pair does in the other. This changes the number of competitors for the new six. Averaging over *all* 946 choices gives 2393/165528 versus 1721791/118624616. The [independent projection](words.json) and [all 30 physical comparisons](reprice.json) check this without assuming the pair counts reconstruct the relation. One retrospective bit separating this example asks if any exchange loses more than 11/40 of the missing words. The maxima are 19/70 and 5/18. This threshold was chosen after inspection.

**GO from the first conditional tie.** Two internal groups of three can be subject to a requirement that both letters occur in each group in the missing words. Put both in one part, or one in each. An unobserved group can still adjust the total parity in each part, masking which groups go together. Reaching these arrangements requires payments from the seed. [Construction and histories](build/proof.md) · [Six and eight](build/six-eight.json) · [Eight and eight](build/eight-eight.json)

For the original six and eight parts, the immediate odds differed and earliest replacement was 173/170 times as probable with the triples together. Yet the *whole* conditional future agreed. The two allocations become the same collection of parts after that replacement. We [recorded a second test](extension.md) with two parts of eight before checking it. Splitting off one six per triple now leaves different sizes together. This accounts for the changed prediction. It also explains why the probabilities reverse order.

In this second example after 74 meetings there are 304 names. Start observing after meeting 226, conditional on all 304 having paid by then. Denote this event by E. We computed both P(E) and P(D and E) with all other parts present before taking their ratio. The independent check reproduces all 16 probabilities, including the four immediate probabilities. [General price proof](prices/proof.md) · [Full prices](spectators.md) · [Independent review](audit/turnover.md)

**General limit.** For every even s at least eight the equal-part construction uses 10s−6 meetings. Under one correspondence the two openings agree on all assignment counts on up to s−5 names. For these two alternatives even a new matching first fails on ordinary assignment counts at order s−4. The conditional difference is strictly negative for every such s, although it tends to zero. At eight the first distinguishing count uses four names. Ten was checked independently as the next even case. Thus **no fixed number of names at a time** suffices for ordinary assignment counts across this law. This conclusion includes complete turnover at the earliest possible cut. It allows other readings which test the rest of a word. [Proof of the general obstruction](limits.md)

## Decision and evidence

**STOP.** The three universal sufficiency claims are false. This resolves the selected question. The joint arrangement matters. A97, the interpretation connecting information with distance, remains open in its broader form. Logical possibility alone has not selected a measurement or a draw. The examples establish no fact about physical space, persistent causal lines or growing residual information. The first possible opening for a conditional separation lies between nine and 74 meetings inclusive. No estimate of its prevalence follows from purposefully chosen histories. The construction proves positive probability under unchanged growth. The histories and examples are evidence for the calculation, never a message supplied to the observer.

The design consultation suggested regrouping hidden by parity. The closing advice checked the half-total and ranked a weaker exchange reading ahead of weighting ambiguous classes. The evidence supports that ranking because the yes/no and exact tests already delimit the first question on a finite list. The second connects to observable information but needs probabilities across histories. The two independent reviews used fresh calculations. These are mathematical proofs and checked finite computations, without formal proof-assistant certification. The literature comparisons in the [prior-work record](preregistration.md) supply context, with no external theorem assumed. The new content is the reachable restriction, first failures and priced conditional law in this growth process. A separate manuscript was outside scope. No paper, website, earlier record or pending survival work was changed.

## Final report as sent

2026-12-15 21:46:12 UTC

**No.** Even when every pair’s disagreement count agrees under one renaming and all part sizes are known, future possibilities can differ. Your relational intuition survives in a precise sense. **What matters is which answers can fit together while the rest stay fixed.** Counting how often two answers differ can lose that fact.

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — three prediction tests | **Successful** | Reachable counterexamples to all three |
| Local direction — ordinary counts on a fixed number of names | Retire as a complete predictor | Every fixed number fails somewhere |
| Broader exploration — recovering the relation | Known alternative | Measure the effect of exchanging two letters |
| G6 Growth of emergent information | Obstruction learned | A hidden difference can outlast complete replacement |

**The first failures come at different stages.**

- **After three meetings**, swapping two groups of six preserves the table and every current offer. It exchanges two legal payments. The next tables have different largest counts, 5,397,728 and 5,576,288. No new renaming can match them.
- **After five**, name 8 may meet 27 but cannot meet 33, although swapping their groups preserves the whole table.
- **After nine**, two genuinely different openings match all 946 pair counts. Every pair may meet at the same price in both. Yet the chance that the second observed meeting uses two names issued by the first is **1.44568% versus 1.45146%**. The observer needs only those two payments.

The exact search covered all 11,629,094,400 named five-meeting histories by symmetry and extended the anonymous comparison through nine. Through eight, matching tables determine the whole anonymous future. The earlier failures concern a particular correspondence.

**After complete replacement**, the grouping of two triples still mattered. In one history both triples belonged to the same part. In the other they belonged to separate parts. At the 304-name opening after 74 meetings, the conditional chances were **0.182863% versus 0.182954%** for the same observation. Under the original draw, uniform first name then uniform eligible partner, spending all 304 names in the minimum 152 meetings had probabilities about \(6.86\times10^{-165}\) and \(6.71\times10^{-165}\). A separate control changed the replacement odds yet left the entire conditional future identical. These are selected histories. The earliest opening for a difference after replacement is between nine and 74 meetings. Its frequency in freely growing samples remains open.

The construction extends to any fixed number of names. Even counting every way of filling that many places can miss a forecast, because an unexamined group can still satisfy the required parity.

**What to add.** The table already gives the allowed total, so percentages add nothing. A swap tests two letters while keeping every other letter fixed. One extra bit separates the nine-meeting example. Does any swap make more than 27.5% of disallowed words allowed? I chose that threshold after seeing the examples. Adding the exact fraction for each pair suffices in general by the [earlier reconstruction proof](https://github.com/jscul/knotlab/blob/main/research/OLD-MEETS-NEW-20261212-001/general/proof.md). The smallest general addition is unknown.

**Next step:** Continue — selected: #1. **STOP** at the requested decisive result. Both tests are deferred.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Would the order and ties of swap losses suffice? | 2/3 — Substantial | 3/3 — Ready | Compare ten matched pairs at nine → different odds or a finite bound | Selected · deferred |
| 2 | How often are forecasts ambiguous? | 2/3 — Substantial | 2/3 — Testable | Weight the histories through nine → exact probability of ambiguity | Alternative · deferred |

The first could simplify the measurement. Knowing which swaps lose nothing failed, while exact losses worked. The second measures practical significance, but a short search cannot settle long gaps.

**Corrections:** None to earlier results.

**Goals:** G1, G5, G6 and G16 advanced. No inference about physical space or indefinite survival follows.

**Assumptions:** [A97’s claim that distance is the only form of information](https://github.com/jscul/knotlab/blob/main/INTUITIONS.md#24-distance-is-the-only-form-of-information) remains under challenge. A645 was retested. A648 and A649 record the readings and replacement test.

**Scaffolds:** The histories, observation and earliest cut were chosen. The start, law, weighting and observer access stayed fixed.

**Basket:** Wider first meetings (WIDENING-ROSTERS-20261125-001#1) and tracing a lost link (LINKED-UNDER-CAP-20261126-001#1) address separate questions. Neither was taken.

[Exact witnesses](https://github.com/jscul/knotlab/blob/main/research/PAIR-FORECAST-20261215-001/inverse.md) · [General proof](https://github.com/jscul/knotlab/blob/main/research/PAIR-FORECAST-20261215-001/limits.md) · [Replacement review](https://github.com/jscul/knotlab/blob/main/research/PAIR-FORECAST-20261215-001/audit/turnover.md) · [Full study](https://github.com/jscul/knotlab/blob/main/research/PAIR-FORECAST-20261215-001/decision.md)

Independent reviews and scoped checks passed. A wider check flagged an unrelated local edit to shared instructions. The committed instructions passed.
