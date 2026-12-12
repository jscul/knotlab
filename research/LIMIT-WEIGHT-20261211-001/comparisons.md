# The same order with free or prescribed last letters

At six places take all three pairs of the seed and give each pair its own successor, with two new pairs per successor. Always take two names from one earlier knot. Expand in successive generations. On any finite initial part the unspent pairs are the ends. The order is legal. Indeed, make every end mixed except one equal pair. Root the finite arrangement at the knot with that exceptional end, and work towards it. Two mixed pairs force the third mixed since a constant is impossible. The exceptional end now prevents a completion, even if several ends meet the root. Every one-place omission extends by solving from the other ends towards the omitted place. The all-zero assignment gives a full solution.

## Three different probabilities

Count physical assignments in a finite part below an entering pair. Let $E,M$ count completions for one fixed equal input and one fixed mixed input respectively. Complementing letters or swapping the two inputs makes each count independent of its orientation. For a free end $(E,M)=(1,1)$. Combine the two parts $(E,M),(F,N)$ below the current knot by the rule
$$
 (E,M)*(F,N)=(EF+4(EN+MF),4(EF+MN)).
$$
For an equal input the children have opposite pair parities unless both are the same constant as the entering pair. A mixed input requires the children to have the same parity, with two orientations for each.

The ratio $u=E/M$ at an end starts at one. Combining ratios $u,v$ gives $(uv+4(u+v))/(4(1+uv))$. For the two roots $z,z'$ of $4x^2-x-4=0$ with $z>0$, the linear form $E-xM$ on the product equals $(1-4x)(E-xM)(F-xN)$. Thus $|u-z|/|u-z'|$ tends to zero with the number of free ends of a growing part. Indeed the ratio is the corresponding end ratio to the power of the number of ends times $|(1-4z)/(1-4z')|$ to one less than that power. Both bases are less than one. In particular $u$ tends to $z=(1+\sqrt{65})/8$.

In a seed word either all three pairs are mixed, just one is mixed, or all six letters agree. There are respectively 8, 24 and 2 such words. Consequently the probability that **all three seed pairs are mixed** is

| Weighting | Probability |
| --- | ---: |
| Uniform word at the seed, then uniform local completions | $8/34$ |
| Uniform complete assignments at a growing free cutoff | $8/(8+24z^2+2z^3)$ |
| Uniform complete assignments with all end pairs required mixed | $1$ |

The middle expression uses the fact that each of the three parts grows without bound. The last follows by the same propagation as in the legality test. In fact each pair orientation is independently fair in the last comparison. The limiting assignment is a solution with every pair mixed. A finite change cannot make even one pair equal. If it did, take a deepest changed pair parity. Its two child pairs are still mixed, forcing the changed pair mixed. Yet either bit of any pair changes by swapping the pair. This is precisely the [distinction between a flippable name and a free pair](../SOURCE-CHOICE-20261211-001/decision.md). In contrast, under either free protocol almost surely every finite possibility is reachable by finite changes on this fixed order.

## Why a number of births is no uniform accuracy guarantee

Let two seed pairs wait, and keep spending pairs within the third part alone for as many births as requested. Up to this cutoff the two waiting pairs are interchangeable. Use the first waiting pair once just after the cutoff, leaving its four new letters unused forever. Keep spending in the third part. The probabilities of the two specific seed words whose pair states are $(00,01,00)$ and $(01,00,00)$ had ratio one. They now have ratio $9/8$ forever because the new part contributes nine versus eight completions. The third part contributes the same count to both. All are legal orders by the same end test. The two absolute probabilities do not approach zero as the delay grows. Every free count ratio from the recurrence stays between one and $5/4$ (direct substitution, or combine one terminal at a time using the two linear forms). Thus each seed word here has probability at least $1/(34(5/4)^3)$ at every cutoff. A fixed positive discrepancy survives an arbitrarily large proposed chronological bound. This does not conflict with convergence for each fixed order.
