# An ordinary release heals when its pair is redeemed

**Claim.** Let a part hold an ordinary mixed triple *T* = {*t*₁, *t*₂, *t*₃}: a mixed group whose only condition is that it
is mixed, seen by the rest of its part only through its parity at one total. Let *h* pay *t*₁ with a name *y* outside *T*,
so that in fact *T* is shortened to the opposite pair *O* = {*t*₂, *t*₃}, which separates. Withhold *h* together with every
later birth that uses a name issued by a withheld birth (the [instrument](../instrument.md)). Then from the birth that
redeems *O* on, no pair of the direct kept set has a name of *O*'s label.

**Correction after the referee (R1).** As first written, the claim went on: "If *h* releases no other pair, the direct
kept set is then empty for ever. If *h* crosses two ordinary triples and releases two pairs, it empties at the redemption
of the second. Before the redemption it is generally not empty, and it never empties if *O* is never redeemed." Only the
per-label statement above is proved. The referee found reachable counterexamples to the rest: when *y* is an arbitrary
outside name, *h* can also set an old six apart, and redeeming the only released pair then leaves direct pairs between
the other labels (seed 110, birth 478: 144 remain after the redemption at birth 611); a two-pair release can empty at the
first redemption; and an unredeemed pair can lose its last common partner to the withheld births. What does hold: if *h*
is a cross between two ordinary mixed groups, the direct kept set is empty by the last redemption of a released pair
([referee report](../referee-R1/report.md#where-the-healing-proof-holds)).

**Proof.** Label the side of *O* by 1 and the other resulting part of *h* by 2. In fact *O* is a part of its own whose
missing words are 01 and 10, so its only possible birth is the double (*t*₂, *t*₃). That birth uses no name issued by a
withheld birth, so it is kept on the replay. Until it happens the label-1 common names are exactly *t*₂ and *t*₃.

On the replay, *h* is absent, so *t*₁ is alive and *T* is still a mixed triple. No kept birth uses *t*₁ (spent in fact) or
*t*₂, *t*₃ (only the redemption uses them), and a birth updates only the condition of the group or predicate holding
its inputs. So until the redemption the condition of *T* on the replay is still "mixed", seen through its parity.

The redemption pays *t*₂, *t*₃. In fact the two opposite orientations of an opposite pair are both missing, and the
equal ones are not, so by the two-completion rule the new six *V* must have even parity: *V* is a mixed even six, a
part of its own, with label 1. On the replay the redemption is a double inside the triple *T*. Its remainder is the
single name *t*₁, which is never mixed, so the two equal orientations cannot both be missing, and again *V* must be
even: its condition is a fixed parity, so *V* separates on the replay as well, and *t*₁ is left as a free name in
the rest of the part (`double_in_group` in [law3.py](../code/law3.py) computes the same thing).

After the redemption the only label-1 common names are those of *V* and their later descendants (if *h* released
two pairs, the same argument applies to each at its own redemption). *V* is a part of its
own both in fact and on the replay. Every later name of label 1 lies in a part descended from *V* on both tapes, since
kept births act inside one part and parts never rejoin. So no label-1 common name ever shares a replay part with a
label-2 name. So label 1 contributes no pair to the direct kept set from then on: a kept birth has divided that label
from the others on the replay. ∎

The advisor (Fable 5.2) pointed out the two-pair case and the never-redeemed case in its check of the design; both are taken into
the claim above.

**Scope.** This is the ordinary exit of `FREE-CAUSE-20261212-001/turnover/pairs.md`: a triple shortened to a pair by a
cross. It says nothing about the material part of the whole kept set (divisions made by births built from *h*'s six)
or about later kept losses whose divisions the replay does not make.

**What differs at the loss at birth 35.** There the separated pair (151, 152) is not two names of a mixed triple on the
replay. With 35 withheld its redeemed six "supports the full odd slice at a fixed exterior"
(`CARRY-CAUSES-20261213-001/replay/check.md`), so on the replay the new six is not forced even and stays in a part with
names of the other label. The direct kept set then passes from the pair to the six. Task 1 measures whether it lasts.
