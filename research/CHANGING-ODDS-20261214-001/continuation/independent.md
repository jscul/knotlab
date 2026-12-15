# When several contributors can only add their effects

**Statement.** Consider an unrestricted draw at a specified positive number $h$ of births from the observation start. Suppose the private choices vary only within disjoint **whole parts** of fixed sizes, with all other parts fixed. The chance of $E_h$ is a sum of contributions from the starting parts. This rules out any mixed difference involving choices in different such parts. The conclusion holds at every fixed $h$, even if a single starting part keeps dividing.

[Complete menus](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md) give every available name at least one partner. A part's missing words have fixed parity and cannot mix with other parts, so every payment occurs entirely in one starting family. Give a starting part $i$ of size $s_i$ that label and pass it to all names issued there. After $j$ total payments, if $n_i$ of those were in family $i$, its probability of service is exactly

$$
 \frac{s_i+4n_i}{N+4j}.
$$

This does not depend on the actual divisions or the private choice. Conditional on this service the eligible-first-name, then legal-partner rule gives exactly the original law in that family. One can therefore draw all the family labels first and then each family's successive local draws. This generates the same law even when histories are compared by choosing different initial private settings.

Let $q_i(a)$ be the chance of separating two old survivors at the $a$-th local draw in $i$. At the specified global draw,

$$
 \Pr(E_h) = \sum_i\sum_{a=1}^h
 \Pr(n_i(h-1)=a-1,\ \text{draw }h\text{ serves }i)\ q_i(a).
$$

The first probabilities are independent of all private choices. That proves the assertion. The same reasoning handles a separation at $h$ that spends a member of the preceding six, by including the requirement that the previous label was also $i$. A comparison with an older payer from the same part is local as well if the observation of that payer is made within the family.

In contrast, the probability of **some** loss by a deadline can have mixed differences even for independent histories. Requiring two separate successes can have that effect too. That is why the main event is one separation on one specified draw. The [ordinary preparations](proof.md) share a total parity and one common menu. The assertion above would be false if that shared condition were silently dropped.
