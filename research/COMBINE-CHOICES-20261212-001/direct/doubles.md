# A finite ceiling on successive physical doubles under uniform pairs

Choose a uniform legal unordered pair at each birth from the eight-name seed. A double spends two names introduced by a common earlier maker. Count an ordered pair of births \((t,s)\), with \(s>t\), if \(t\) is a double and birth \(s\) spends two of the six names introduced by \(t\). **Almost surely only finitely many such pairs occur in the entire history.** The two births may have arbitrarily many intervening births, anywhere in the history. Consequently the lengths of all strings of successive derivation by doubles have one finite, history-dependent upper bound, even when the strings are selected retrospectively. [Registered test](survival_question.md)

## Counting all later uses of each fresh six

Index a draw by the number \(t\) of makers present just before it, including the seed. Let \(M_t\) be the number of legal unordered pairs then. The [quadratic menu theorem](../../RANDOM-WIDTH-20261211-001/rate/proof.md) gives, with probability one, some rational \(c>0\) and integer \(N\) for which \(M_t\ge ct^2\) at every \(t\ge N\). First fix **deterministic** \(c,N\) and stop testing just before the first draw violating this inequality at or after \(N\). The test for continuing is available before each draw.

There are at most \(28t\) candidate pairs with a common maker, since the seed introduced eight names and each subsequent birth introduced six. At an unstopped draw \(t\) the conditional probability that this draw is a double is at most \(28/(ct)\). After the draw, the six names it introduced are known. For any \(s>t\), at most \(\binom62=15\) pairs can spend two of those names. Conditional on the whole history before \(s\), the probability of observing such a pair at that unstopped draw is at most \(15/(cs^2)\). A spent or physically refused pair contributes zero. This count applies across every part and every surviving choice of two slots.

Given a tested double at \(t\), the conditional expected number of its later tested uses of this kind is at most
\[
 \frac{15}{c}\sum_{s>t}\frac{1}{s^2}\ \le\ \frac{15}{ct}.
\]
This follows by conditional summation over the later draws, including a zero contribution after stopping. Therefore the expected number of tested ordered pairs starting at or after \(N\) is at most
\[
                  \frac{420}{c^2}\sum_{t\ge N}\frac{1}{t^2}<\infty.
\]
It is finite almost surely for each \(c,N\). Intersect these probability-one conclusions over their countably many choices and then apply the quadratic menu theorem. On the realized history at least one such test runs forever. The \(N-1\) earlier births contribute finitely many pairs as well, since each of their six outputs permits at most three disjoint later doubles. The argument never conditions the transition probabilities on a menu estimate holding in the future.

One can also quantify the localized bound. At fixed ordered draw numbers \(t_1<\cdots<t_l\), the probability of a tested \(l\)-birth string is at most
\[
             \frac{28}{ct_1}\prod_{i=2}^{l}\frac{15}{ct_i^2}.
\]
For \(l\ge2\) and \(n\ge\max(N,2)\), sum first over the strictly increasing later times. Their sum of products is bounded by \(1/(l-1)!\) times the \((l-1)\)-st power of the single sum. Using \(\sum_{t\ge n}t^{-l}\le(n-1)^{1-l}/(l-1)\), the expected number of tested strings starting at or after \(n\) is at most
\[
 \frac{28}{c}\,
 \frac{(15/[c(n-1)])^{l-1}}{(l-1)!(l-1)} .
\]
The constants here belong to the fixed stopped test.

## Consequence for the delayed calculation

If \(B\) is the total number of counted ordered pairs in the realized history, a physical string of \(l\) doubles contains \(l-1\) distinct counted pairs. Hence \(l\le B+1\). Each [specified public preparation](question.md) requires a string of \(d_{j,v}=2j+2+v\) doubles on successively issued sixes on each of its two sides, even if one disregards the first double that issued its initial \(D^v\). Thus public indices on any single continuing calculation are bounded. This bound holds simultaneously over all physical starts, placements, unrelated interleavings and choices of slots within the actual output sixes. It even applies if earlier names within a six have already been spent on other births. The waiting requirements on the final two senders can only further restrict these histories.

Every fixed finite legal named prefix has positive probability, by multiplying its positive conditional probabilities. In particular any specified finite number of these reports can occur from the seed. The random ceiling can therefore be arbitrarily large on events of positive probability. The probability-one assertion also holds conditional on any particular legal finite prefix, each of which has positive probability.

A different interpretation could reassign the terminal role to an isomorphic group whose names came from other births. A transposition within the actual fresh six leaves the count above valid. An isomorphism of whole present relations alone gives no common maker for the two names it designates. Thus this argument tests actual successive derivation as requested. It leaves the possibility of preserving the same information by changing physical carriers to a separate question. A related stopped count previously served the [characteristic-two degree calculation](../../ODD-EXCEPTIONS-20261211-001/random.md#a-new-part-seldom-gets-a-second-knot-to-itself-under-uniform-pair-draws).
