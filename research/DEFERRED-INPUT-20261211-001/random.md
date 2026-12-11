# A draw from the present suffices

Under the [chosen weighting](order_test.md), the order is **fair with probability one**. Consequently growth identifies all the roles and supports all the necessary returns with probability one. This is one assertion about a single endless history, not separate draws of histories for different depths. It requires no record of how long an offer has waited.

At n knots there are n+2 names. Consider one of at most 1,440 surviving assignments after knot six. Let s be the number of claims ever started after the six initial knots, and f the number finished. There are C=5+f completed signals and s−f pending finishes. There are at most C advances. To count meetings, assign each offered meeting to the specified input.

| Input kinds | Count against |
| --- | --- |
| V with A or B | The A or B input |
| G with V | G |
| B with P₀ or A with P₁ | P₀ or P₁ |
| Q with G | Q |
| R with H | R |

Here the matching subscript is required in the G,Q,R families. No signal can be counted twice. In each listed case its kind and two counts determine the partner's kind and counts. Each address has at most one completed signal. Neither H nor V is counted, and both have seeds. Thus meetings number at most C−2. The menu size per assignment is bounded by

$$
C+(C-2)+(s-f)=8+s+f=n+2.
$$

Taking the union over all assignments gives the safe upper bound 1,440(n+2). It holds before identification and only one assignment is needed afterward.

Fix an actual pair by the indices of its two names in the sequence of introductions, breaking initial ties just for this proof. Fix a stage N after their introduction and after the six initial knots. If the pair is on offer at n, its conditional chance of being drawn next is at least $1/(1440(n+2))$. If it disappears the event of waiting continuously has already failed. Thus by successive conditioning on the past, the probability of being continuously offered and missed from N through M is at most

$$
\prod_{n=N}^M\left(1-\frac{1}{1440(n+2)}\right)
\ \le\ \exp\left(-\sum_{n=N}^M\frac{1}{1440(n+2)}\right).
$$

The sum diverges, so the probability of missing that continuously offered pair forever is zero. There are countably many pairs of introduction indices and starting stages N. Their union of failure events still has probability zero. No independence of future menus was used. Apply the [fair-order proof](fair/proof.md).

The lower bound was chosen for proof, not for estimating speed. This conclusion is about the specified rule and weighting. In the [fresh-helper comparison](private.md) the relevant pair can disappear repeatedly, so this fairness argument alone cannot guarantee the same outcome there.
