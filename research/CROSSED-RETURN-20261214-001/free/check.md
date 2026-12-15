# Which losses really need the intervening payment?

**Prices from a newly independent mixed even six \(Q\).** Count its whole family, including every part set aside, under uniform eligible name followed by uniform legal partner. Service \(j\) has \(h=6+4(j-1)\) eligible names. A specific unordered pair in a part of size \(s\) costs \(2/[h(s-1)]\). Work outside this family is unrestricted in the actual draw. The incoming comparison below uses a particular prepared exterior. We price separately the event that this exterior stays available.

The first payment for \(U\) is arbitrary. The second for \(C\) must cross an old name and a new name, with probability \(24/45\). Relabel them so the payers were \(Q_1,Q_2\) and \(Q_3,U_1\). Now there are an old triple, five surviving \(U\) names and the six \(C\). The third separates old survivors exactly on paying from the triple with \(U\) or \(C\), respectively 15 and 18 of the 91 possibilities. The full weight through three is \(88/455\). All 20 lost watches on either route are restored by the [incoming legal change](../relay/proof.md). A fixed odd entrance admits them, and the changed history keeps the full actual even section too.

## Through six

Count an actual history once if it passes the indicated test anywhere. Allow every earlier affected payment at services three through five, with the new loss by service six. The two physical interventions are separate. The entrance change must save the earlier meeting. Changing the intervening payment to a same-part rival must save both that earlier meeting and the later one with both offered before the later test. Keep every subsequent named input in order. Compare against **all** other admissible rivals. Each weight already includes \(24/45\). These are nested questions, not separate outcomes to add.

| Question | Weight |
|---|---:|
| At least one pair of rescues | \(35269984/780825045\) |
| Also no rival saving that earlier watch while still making the later loss | \(1536/5686681\) |
| Also a rescue with no intervening loss anywhere, and no loss-free rival that still causes the later loss, even if it spent a member of the earlier watch | \(1280/5686681\) |
| Also changing just the entrance does **not** save that later watch | \(1280/5686681\) |

A rival keeping the earlier loss might still save the later one. Even a necessary separation need not be sufficient. These tests of necessity are local to replacements **at that intervening birth**. The entrance control shows that the very first change can leave the final loss intact. This is a succession of adjacent interventions, not transitivity.

Every success at the stronger threshold occurs from service three to six. The [initial comparison](early.json) and [whole census](horizon-6.json) used different scopes. The latter visits 6, 50, 596 and 9,517 representative prefixes from service three onward. Permute only unspent slots of the same issuance, include every pair's multiplicity and replay every physical rival. Slot permutations preserving the prefix act also on the set of rivals and watches. Thus they preserve the existential tests. We use no merging of already different histories.

For the strongest row, all three representatives pay \(Q_4,C_1\) for \(W\). Cross one \(U\) with one remaining \(C\) twice. Call these issues \(B,F\). The final pair crosses a remaining \(C\) with either a remaining \(U\), a member of \(B\) or one of \(F\). The multiplicities in the active part at the last three turns are \(25,16,3(3+6+6)\). Thus the sum is
\[
 \frac{24}{45}\frac{18}{91}
 \frac{50}{18\cdot15}\frac{32}{22\cdot19}\frac{90}{26\cdot23}.
\]
The last cross between the two triples accounts for one fifth. [It cannot give a further link](../relay/twotriples.md). The other four fifths shorten a six and have no such certificate of failure. A new issue that can transmit the loss still needs a successful next comparison.

## Spending every member of W

Spending six names after the third service and before the next test needs at least three more payments. The following rows price every tape with the mixed opening, separating third and complete spending before the named test. They charge failed and unrelated opportunities as well. A final loss counts only if a meeting of survivors is newly lost.

| Test | Spent before it | Final loss | Matched rescue | Strongest test |
|---|---:|---:|---:|---:|
| [Seven](horizon-7.json) | \(16/7754565\) | 0 | 0 | 0 |
| [Eight](horizon-8.json) | \(399968/16121740635\) | \(7436776192/879959150445375\) | \(7790336/10114472993625\) | 0 |

In the representative above ending in a cross between the two triples, insert three disjoint doubles on \(W\) immediately after service three. Use \(Q_5,U_2\) for the earlier watch and the first surviving \(C\) with the first \(B\) for the later watch. The same third alternative \(Q_4,Q_6\) pays, loses no old meeting, and saves both. Varying the entrance saves only the first. Every viable rival which could still make the final loss after avoiding the early watch or avoiding all old losses would also work on the shorter tape. Indeed the three doubles substitute for \(p(W)\) and can realize either parity, with no payment or watch intersecting those descendants. The [independent check](../review/nine.json) also tests the two earlier loss-free escapes at \(Q_4,U_2\), which survive these inserted doubles.

The fully spent success at nine therefore has weight **at least**
\[
 \frac{24}{45}\frac{18}{91}
 \frac{30}{18\cdot15}\frac{12}{22\cdot19}\frac{2}{26\cdot23}
 \frac{50}{30\cdot27}\frac{32}{34\cdot31}\frac{18}{38\cdot35}
 =\frac{512}{17936332108695}.
\]
This is the earliest such test after that third loss. We have not counted all service-nine histories. Retirement preserves the exterior but the retirement products need not do the causal work. The [different return](../physical/check.md) tests a replacement as a payer and also shows why the fixed watched meeting matters.

## Entry and independent checks

For the [physical entrance](../physical/check.md) the opening cause and all spending through \(Q\) cost their own price. After it there are 60 names globally, 34 in the family of the original prepared six. To require just these \(d\) services of \(Q\) before any of the other 28 family names pays, multiply the family price by \(\prod_{i<d}(6+4i)/(34+4i)\). For globally consecutive payments replace 34 by 60. This protects the entire altered exterior. For six services these two prices for the strongest test are \(256/886287129\) and \(1/58718816\), conditional on the named entrance. For the nine-service subset they are \(512/85585278233419965\) and \(1/8123778727384320\). We make no claim that all outside work after the changed payment preserves the odd slice.

Run [census.py](census.py), then [extension.py](extension.py) with arguments 6, 7 --spent, 8 --spent, and [prices.py](prices.py) with Python 3 and bytecode disabled. The pilots took 0.69 s for three fourth types per side, 0.19 s for a first third type through six, 10.12 s for one type through eight and 0.02 s for the price recurrence. Projections were under 10, 45, 60 and 5 seconds. Full runs took 1.69, 16.90, 0.13, 19.84 and 0.24 seconds, below 60 MiB peak under 768 MiB for the censuses and 512 MiB for the arithmetic. Only physical impossibility of spending enough slots prunes the spending test. [Reproduction using physical incidences](../review/horizons.py) agrees on all prices. [Price calculations](prices.json) · [Registration](../plan/extension.md)
