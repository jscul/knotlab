# How many bits are in the earlier many-role example?

Use the [guarded roles](../../AFTER-RESET-20261214-001/successor/guarded.md) with the same observation, one full new local relation with its new issue indicated, at retirement of the former six. Do not record elapsed services. The different roles give as many different predictions as we wish. But the limit of this particular experiment transmits **less than 0.114 bit**, even with the prior chosen to maximize the information.

Indeed the comparison distribution for role \(i\) draws a binary answer of probability
\(p_i=6/(22+8i)\le1/5\), with \(i\) starting at 1. On yes, report a separate even six. On no, draw from the common retirement law of a separate even six. Thus even observing the binary answer suffices for an upper bound. Write \(H_2\) for binary entropy in bits. With mean \(p\) the information is at most
\[
 H_2(p)-{\mathbb E}H_2(p_i)
 \ \le\ H_2(p)-5pH_2(1/5)
 \ \le\ \log_2(1+(1/5)(4/5)^4)<0.114 .
\]
The first inequality is concavity on the interval from zero to one fifth. The second maximizes the right side by differentiation. This is an upper bound, even if one could distinguish the two outcomes without error. In fact their observable supports overlap.

For fixed \(k\) and finite stock take \(\epsilon=\max_i\epsilon_i\le1/2\) from the cited bound. Couple the actual and comparison observations conditional on each role by using their common mass first. They differ with probability at most \(\epsilon\). Revealing the comparison, the discrepancy flag, and the actual observation gives an upper bound on information in the actual observation alone. Beyond the comparison this adds at most \(H_2(\epsilon)+\epsilon\log_2 k\), since the extra observation adds nothing on agreement and the input has only \(k\) values. The bound tends to the displayed ceiling for fixed \(k\) and arbitrarily large stock. It need not hold uniformly when both vary.

This estimate uses the particular choice of starting roles. The [general estimate](../cost/check.md) charges the complete menu of a first double and applies without that choice. [Short preparations](../sample/check.md) challenge the one-bit threshold without assuming either limiting form.
