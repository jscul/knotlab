# Which names can meet later?

**One connected part of later growth can take a given set of earlier names exactly when holding all other earlier names fixed can rule out one whole parity class on that set.** For the eight-place law any binary order of those meetings then works. Growth realizes a possibility already present in the earlier binding. Its choice of which meeting to realize remains a separate question.

| Scope | Verdict | Why |
| --- | --- | --- |
| One connected later part | **Status:** Successful · proved and independently challenged | Only knots born later may connect it. All the pairs can be offered while the whole set cannot meet. After the first birth the smallest failures take five names from one maker and one from the other. |
| What the two draws actually make | Sharp orders, almost surely | Starting at every sufficiently late size n, by size Kn one later part takes on the order of $n^{0.873822…}$ earlier names with uniform first name then uniform partner, or n with uniform pairs. The finite K can depend on the history. |
| Proof complexity | Same rates under these draws | An explicitly chosen order takes $n+1$ names by size $2n$ at every start, yet permits logarithmic proof width and polynomial length. |
| G3, G5, G6, G9, G17 and G18 | Capability gained | Possibility, actual meeting and proof difficulty can now be compared separately. |

**What had to be checked.** At one earlier setting each possible input offered by the later part must fail in the earlier record. Its one-letter completions force the full parity class. This gives a test by the participating knots and a way to find the largest possible meeting. At the seed, after one birth and after either kind of second birth the respective maxima are 6, 8, 10 and 10. Products of missing lists on separate sets can never rejoin under the exposure conditions, even with other finite alphabets. [Proof and limits](criterion.md) · [Local calculation](local/proof.md) · [Physical replays](controls/check.md)

**Why actual growth reaches that order.** Follow fresh groups made entirely on earlier names. Divide them in any two substantial parts and follow their new names until the two parts meet. Controlling the chance of avoidance for all divisions at once shows that one connected later part takes most of this chosen list. The proof gives no useful numerical K and promises no particular meeting. A chosen chain takes only two earlier names however long it continues. [Starting list and clock](seeds.md) · [All divisions](propagation/proof.md) · [Counterexamples and review](audit/review.md) · [Question](instrument.md) · [Prior results](prior_work.md)

**Intuition.** The same large collection of available names can make an earlier impossibility costly to prove and supply material for a large later meeting. The indexed example separates those two uses.

**Next step:** Research directions — No next action selected

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | How soon does a positive fraction meet? | 2/3 — Substantial | 2/3 — Testable | Compare meetings by size $(1+u)n$ for fixed u → a threshold or distinct growth regimes | Alternative · deferred |
| 2 | What part of a large meeting is necessary to a later binding? | 2/3 — Substantial | 2/3 — Testable | Split one physical input at a time → matching orders or a separating construction | Alternative · deferred |
| 3 | Can shorter proofs foretell small realized meetings with a different draw? | 1/3 — Incremental | 2/3 — Testable | Vary the weights on complete menus → a new exponent or a counterexample | Alternative · deferred |

**STOP on the common rate.** Both draws and the deterministic comparison are settled.

**Corrections:** None to earlier records.

**Goals:** G3, G5, G6, G9, G17 and G18 advanced.

**Assumptions:** A551.

**Scaffolds:** The eight-place rule, the two draws, and counting only connections made by later births. The alphabet tests vary the allowed tables.

**Basket:** The fixing tests (FIX-PATTERNS-20261210-001#1) and recovering order (ORDER-FREE-20261210-001#2) ask what survives other observations. Here all older knots are excluded from the test of later connectivity.
