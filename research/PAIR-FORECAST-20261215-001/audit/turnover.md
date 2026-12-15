# Independent check of the two-payment prediction

**Verdict.** The six-and-eight construction changes the immediate prediction and the chance of earliest replacement. Conditional on that replacement its two arms give the same entire anonymous future. The eight-and-eight construction changes all three probabilities, including the prediction given replacement. The immediate and later differences have opposite signs. I reproduced the full event, joint and conditional prices with every common part present. [Fixed observation and weighting](../design.md) · [Pricing proof](../prices/proof.md) · [Absolute probabilities](turnover_absolute.json)

Here \(D\) is a single yes/no observation. Both payers in the second observed meeting must have been issued by the first observed meeting. The observer recognizes no name from before these two meetings. \(E\) selects histories that have spent every opening name by the earliest possible cut. The left arm allocates zero mixed triples to the first special part and two to the second. The right allocates one to each. The actual openings, the relabelling matching all pair counts, and the common list of opening part sizes are separate construction obligations. [Opening certificates](../build/proof.md)

| Special parts | Opening population | Immediate \(P(D)\), left minus right | \(P(E)\), left and right | \(P(E)\) ratio | \(P(D\mid E)\), left minus right |
| --- | ---: | ---: | --- | ---: | ---: |
| Six and eight | 264 | \(-113/23834580\) | \(1.9637783\,10^{-142}\), \(1.9297244\,10^{-142}\) | \(173/170\) | \(0\) |
| Eight and eight | 304 | \(15/1577114\) | \(6.8631739\,10^{-165}\), \(6.7133982\,10^{-165}\) | \(701688/686375\) | \(-1/1096452\) |

The selected predictions are \(0.00211472855437\) on both sides in the first comparison, and \(0.00182863225303\) versus \(0.00182954428566\) in the second. All four reduced fractions on each of the four openings agree exactly with the separately computed values, including \(P(D,E)\). [Independent fractions](turnover_absolute.json) · [Producer fractions](../spectators.json)

## Calculation from the missing words

For each small factor I retained every opening bit until it paid. During a successful shortest gap every payment uses two opening names, so each intervening issue is an untouched mixed six. Represent it by its parity. If \(x,y\) pay, the new word is missing exactly when both old fillings of parity \(1+p_{\rm new}\) are missing. I applied this operation directly to the table at every eligible old pair. To determine its actual part size \(c\), including younger rivals, test whether a missing word and its two-bit toggle are both missing. Each untouched six counts six times as a possible payer. Its six members can meet one another at fixed group parity. The filling test treats the factors throughout as products of missing sets. [Literal recurrence](turnover.py)

At a measurement cut, define \(U=\sum_{\{x,y\}}[(c-1)(c'-1)]^{-1}\) in each factor, where \(c'\) is the size of the part containing its newly issued six following that pair. My literal checker retains the count of ones in each surviving group, including those from which the first observed payment took a member. It computes both permitted fresh parities. A remaining member joins the fresh six exactly when increasing its group's count by one is compatible with opposite fresh parities at the two counts. This counts possible partners in the reached successor. For cut population \(T\), the probability of \(D\) is \(60\sum U/[T(T+4)]\). The 60 charges both possible orientations of the first pair and the 30 ordered second pairs within the new six.

For a factor with \(s=2h\) opening names, let \(W\) sum \(\prod(c-1)^{-1}\) over all successful ordered old-pair paths. Let \(V\) be the terminal \(U\) averaged under these weights divided by \(W\). Immediate \(U\), \(W\), and \(V\) from the literal recurrence are as follows.

| Opening size | Mixed triples | Opening parity | \(U\) | \(W\) | \(V\) |
| ---: | ---: | --- | ---: | ---: | ---: |
| 6 | 0 | Odd | \(1/3\) | \(2/13\) | \(3/7\) |
| 6 | 1 | Even | \(233/525\) | \(32/35\) | \(11/15\) |
| 8 | 0 | Odd | \(4/11\) | \(24/209\) | \(4/9\) |
| 8 | 1 | Even | \(524/1155\) | \(680/1001\) | \(16/21\) |
| 8 | 2 | Odd | \(4516/8085\) | \(11072/2695\) | \(16/15\) |

All local paths of successes can be interleaved. With \(Q=N/2=\sum h_i\) payments before the cut, every interleaving has the same first-name denominator. Different opening factors cannot meet across their fixed parities and a payment leaves the other factors unchanged. Hence

\[
P(E)=\frac{Q!}{\prod_i h_i!}\prod_{t=0}^{Q-1}\frac{2}{N+4t}\prod_i W_i,\qquad
P(D\mid E)=\frac{60\sum_i V_i}{3N(3N+4)}.
\]

This gives \(P(D,E)\) by multiplication. The factorization also makes the different factors' local paths independent after selection. Charging only surviving old names on each successful step would overprice \(E\).

## Competing offers and the terminal relation

I counted the 20-name spectator with its three mixed sixes, the 26-name spectator with its five groups of sizes \(3,5,5,6,6\), and the standalone even mixed six. Their multiplicities are respectively \(1,7,8\) in the unequal trade and \(1,8,10\) in the equal trade. For a mixed group with \(r\) unspent names, universal satisfaction over every old orientation holds exactly if the survivors mix or an internally paid pair had opposite letters. An external pair can always orient its endpoint to continue a proposed constant in this group. With no internally spent pair, two survivors form a separate opposite pair. With fewer than two survivors and exactly one internal pair, that pair's issue is pinned even. I checked the proof that the other names comprise the main part in these spectators. Each remaining local condition allows each of its coordinates to change, and different such conditions let two coordinates change together while fitting total parity. The 20 and 26 have at least two flexible sets, using their original sixes when at most one cross payment has occurred and the corresponding untouched issues otherwise. The even six is covered by its literal table.

For the final spectator price my second implementation retained the full joint parity table on the \(h\) issued sixes. Both completions are checked again after a proposed first payment, for every source group and every possible partner group for a fresh member. This covers groups with several internally spent pairs, where the missing predicate can require that *at least one* of several issues is even. Four small controls with mixed groups of sizes four, five, or three and four agreed exactly with direct old-bit enumeration in all three prices. [Spectator calculation and controls](turnover_spectators.py) · [Producer's competing-offer proof](../spectators.md)

In a mixed triple exactly one internal pair must pay in a completed matching. Its issued six is pinned even. Every other six is mixed, with only a common total parity on those unpinned groups. The parity is the opening parity plus \(h\bmod 2\). The literal checker also computed the support of *all* terminal tables for the five factors and tested exact equality to these parity products up to group permutations. In the six-and-eight trade, the pooled product on both sides has two separate even sixes, two mixed sixes of joint odd parity and three mixed sixes of joint even parity. The common spectators have identical conditional distributions. A relabelling at the cut therefore couples every subsequent draw, including the full later tape. A comparison of \(P(E)\) alone would have given the wrong verdict for that tape.

## Even sizes and interpretation

With both special parts of even size \(s\ge8\), put \(g=0,1,2\) for the number of mixed triples. If a first pair belongs to one triple, its fresh host has size six. Pairs between two triples, between a triple and a free name, and between two free names instead have fresh host sizes \(s,s+2,s+4\). A third name can join the fresh host precisely when it and the two payers hit each triple in at most one place. Four required toggles otherwise include a constant in a hit triple. Each triple hit once lets its two untouched names witness mixing. Counting the four kinds of pairs gives the immediate second difference

\[
U(s,0)+U(s,2)-2U(s,1)=\frac{72}{(s-1)^2(s+1)(s+3)}.
\]

A part made of \(k\) mixed sixes with one total parity contributes \(k/(2k+1)\). Any three queried names leave enough other members of each affected six to satisfy mixing and parity. Thus the terminal value is \(V(s,g)=g/3+(s/2-g)/(s-2g+1)\). Its second difference is \(-4/[(s-3)(s-1)(s+1)]\). A complete matching can first use one pair inside each triple, so \(E\) is positive for these factors. Both formulae assume identically distributed independent spectators giving \(E\) positive chance. The opening construction supplies those specific spectators. Direct old-bit enumeration at the next even size, ten, gave second differences \(8/1287\) and \(-4/693\).

All probabilities above refer to a fixed opening. For comparing information, form the actual ensemble of histories. With the common indexed table matched by renaming and the opening size list disclosed, each of the two reached openings has positive weight. Selection multiplies those weights by their respective \(P(E)\). Different conditional probabilities for the same yes/no reading therefore prove positive information about that opening inside this stratum. They give no weight for the stratum among all histories and no growing information bound. A fixed opening alone has zero opening entropy. No observer receives exact probabilities, a chosen balanced prior, old identifiers, or the replacement history. The side disclosure here is the opening list of part sizes. A disclosure of the entire preceding size history would define another comparison.

**Provenance.** Independent review for ticket PAIR-FORECAST-20261215-001C, thread `01a27b49-1b25-70d0-acdb-1aa7c2aa81ac`. I derived the local prices and coupling before reading the producer's prices. I implemented the two-completion and count-of-ones recurrences separately and compared against the completed proof, eight small parity cases, three distinct common factors and all 16 reported probability entries. The prior-work gate passed. The finite calculations complement the any-even-size argument. The six-name pilot took under 0.01 seconds per factor under a 384 MiB cap. The five literal factors used 64 recursive states and 20 two-payment evaluations. The 20-name spectator took about 0.02 seconds across 686 grouped states and the 26 took about 0.25 seconds across 5,566.

~~~sh
prlimit --as=402653184 python3 -B research/PAIR-FORECAST-20261215-001/audit/turnover.py --next-size
prlimit --as=402653184 python3 -B research/PAIR-FORECAST-20261215-001/audit/turnover_spectators.py --check
~~~
