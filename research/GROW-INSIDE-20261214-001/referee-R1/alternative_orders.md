# Two other ways to pay inside the condition

Paying one name from each of the two largest groups carries a single prime condition to 130 names by birth 30. Paying the oldest and newest names of the whole condition dissolves it on the fourth birth. Both orders use the study's ten-name start beside one mixed six.

| Order | Choice | Result |
| --- | --- | --- |
| Two largest groups | Rank the condition's variables by group size, treating a single name as a group of size one. Break ties by the greatest least name. Pay the least name from each of the first two groups. | The sole joint condition keeps all unpaid names and all six new names at each of 30 births. Its width is $10+4t$. |
| Oldest and newest together | Pay the least and greatest names of the condition. | Widths 14, 18 and 22. Birth four leaves only mixed groups and total parities. |

The largest-group order first pays $(8,15)$, then $(16,21)$ and $(22,27)$. At birth one its condition has 28 compressed missing words and 13,020 missing words on the names. The first oldest payment gives 14 compressed and 13,328 named words. The first newest payment gives 448 compressed and 13,856 named words. All have width 14, so the largest-group result already differs under any renaming of the names. By birth 30 it has 34 compressed variables and 15,032,385,536 compressed missing words.

The extreme-name order pays $(5,20),(6,26),(7,32),(8,38)$. The first three births leave one prime condition, with 28, 24 and 16 compressed missing words. At birth three the condition's sole part has odd total parity. The bystander six has become an independent even mixed six. At birth four the former condition is a part of four mixed fives and one mixed six with even total parity. The fourth birth succeeds, and there is no joint condition left to receive a fifth payment.

## Why the largest-group order continues

Write all parity arithmetic modulo two. At birth $t\geq1$ the condition consists of the three unchanged seed letters on names 5, 6 and 7, $t-1$ mixed fours, a mixed five and a mixed six. Let $P_t$ be the sum of the parities of those mixed groups. A word belongs to the condition's missing set if the seed triple is mixed, or if all three seed letters equal a value $s$ and $P_t\ne s+t-1$. All the named mixed-group requirements are in force. The untouched mixed six beside the condition realizes either parity and can supply the part's total.

At the start, the four seed letters must be mixed when the condition's original six is odd. For birth one, write $x$ for the paid seed letter, $y$ for the paid name of that six, $q$ for the surviving five's parity, and $u$ for the fresh six's parity. Both paid assignments satisfying $x+y=1+u$ must work. Both values of $y$ occur, forcing the five to be mixed. If the three remaining seed letters are all $s$, the completion with $x=s$ violates the old condition exactly when $q+y=1$, or equivalently $q+u=s$. If the three are mixed, both completions work for either parity. This gives the claimed relation at $t=1$.

In each later birth, the largest groups are the unique six and five. Paying one name from each requires their remainders to be mixed. They become the new five and an additional four. The fresh six is mixed. If the two paid letters are $x,y$ and the new six has parity $u$, then $P_t=P_{t+1}+x+y+u=P_{t+1}+1$ under both completions. The stated relation follows at $t+1$. This calculation works for any of the tied seed singletons at the first birth and for any choice of a paid name within a mixed group thereafter. The two-largest-groups choice itself is supplied.

Every projection forgetting a compressed variable is full. A missing group parity can be chosen to fit, and a missing seed letter can be chosen to make the triple mixed. The compressed relation has absent words, so it is prime. A split on the names that keeps every group whole would give a split of the compressed relation, since each mixed group realizes both parities. A split that divides a mixed group also fails. Choose two permitted words with a fixed mixed seed triple. In one set the chosen group's names on the first side of the split to zero, and in the other set its names on the second side to zero. Each word can keep that group mixed using the remaining names. Splicing the two zero selections makes the group constant, which is forbidden. This proves primeness on the names.

Each tuple of group parities admits six mixed seed triples and one constant triple. The compressed count is $7\cdot2^{t+1}$, and the named count is $7\cdot14^{t-1}\cdot30\cdot62$. This yields arbitrary finite width under the specified order. The succession has one rule with a growing number of variables. It supplies neither a weighting of orders nor a claim about how often this growth occurs.

## Exact checks and scope

The direct comparison checked that the transition derived from both paid completions on the literal named predicate equals the product of the normalized successor parts at every birth. The same decision-diagram implementation then factored each expanded condition on individual names. The prefix scan explored several candidate rules before selecting these two contrasts. The induction uses the [two-completion identity](../../EIGHT-MAKERS-20261211-001/proof/identities.md) for missing words. The 30-birth checks use the prior referee's decision diagrams. [Source](alternative_orders.py) · [Exact traces](alternative_orders.json)

```bash
timeout 20m taskset -c 4 prlimit --as=8589934592 .venv/bin/python -B \
    research/GROW-INSIDE-20261214-001/referee-R1/alternative_orders.py
```
