# A mixed group can prevent every effect of one sum

Use the [independent piece](decision.md) with actual entrance sum one and sum zero possible on a comparison. Its **raw** table consists of good terminal words before requiring the entrance sum. The sum of current names differs from the input sum by one per payment. A direct effect requires two disjoint proposals g and h that work together at zero but cannot both be used at one.

## A sufficient condition

Suppose the raw table factors as \(M(G)B(z)\), where G has at least three members, M requires both letters to occur and B is arbitrary. No condition on the parity of G occurs in B. No pair of disjoint terminal proposals with a good joint word can then distinguish the two sums.

* If neither uses G, pick either parity there.
* If one joins G to the exterior and neither doubles inside G, toggle that group's payer and the parity of the corresponding issue, keeping the exterior unchanged. At a good joint word the one or two participating places in G have ranged independently over both letters in the old orientations. Thus all combinations still mix. For each new orientation the exterior values already worked at an old orientation.
* If a double lies inside G, take its two old letters opposite. Both orientations then guarantee mixing. Vary another group member if unused, or the parity of the other proposal that uses it, keeping the exterior orientations unchanged. This works even for two doubles using a whole four.

Fresh issues at either required parity can always be mixed. A good joint word at the actual sum contradicts a loss of h at g.

## A bound at large counts

Track disjoint such groups of sizes three through six, with \(w=\sum_G(|G|-2)\). A payment outside them leaves them available. A single touch of a group makes its remainder mix and gives an independent mixed six. If the other payer is outside the groups its two old values must be possible at the same other exterior, imposing no condition on the new parity. A cross of groups shortens both and gives just one six. Remove a group shortened to a pair. For a double within a group remove the group and track none of its replacements. Thus a touch gains at least two unless it is an internal double, which costs at most four.

All tracked members share one actual part. Two members of different groups can flip together by keeping their remainders mixed and fitting their letters to the required sum with the exterior fixed. In a single group interchange an opposite pair with the remainder fitting the parity. Conditional on a touch, if g names are tracked and their part has size s, the chance of an internal double is at most \(5/(s-1)\), since there are at most \(5g/2\) such pairs and at least \(g(s-1)/2\) incident pairs.

Start at \(w=w_0\ge64\). Put \(v=\lfloor w_0/2\rfloor\), \(q=5/(3v/2-1)\), and \(b=(2q)^{-1/4}\). Until w falls below v, \(s\ge g\ge3w/2\). Under the uniform first name then uniform legal partner drawing the conditional multiplier of \(b^{-w}\) at any touch is at most
\[
              b^{-2}+qb^4=\sqrt{2q}+1/2<1 .
\]
The expectation cannot increase with all other payments retained, stopping at first exit. At every finite horizon the exit probability is at most \(b^{v-w_0}\). Increasing horizons bounds the chance of **any** later effect of this sum by \((2q)^{(w_0-v)/4}\), even if the exterior never expires.

## Why counting time without such a group fails

Start the piece with a free mixed six conditioned to be even actually. It is the issue from a two-input piece whose input sum is one. Use [three doubles and the four-payment odd test](../../RESTARTING-SIXES-20261214-001/positive/six.md). Actually there are two independent even sixes U and V, plus a private family of fixed effective parity. Allowing both original sums gives precisely \(00,01,10\) on U and V, with complete mixed sections and the same private tests.

Every finite actual list from a mixed even six can run from a mixed odd six. Partition its six inputs by physical pieces. A viable even terminal word needs some nonzero admissible input sum to exclude the all-zero filling. Choose one piece that admits one and put zero elsewhere. All these choices have good words. Every filling has odd sum and hence automatically mixes. [Earlier extension](../../DIFFERENCE-AFTER-20261212-001/limits/proof.md).

No member of the filtered family can belong to an independent mixed group of size at least three. Its fixed effective parity forbids a change of one letter. Thus such a group must have at least two members in one daughter, say U. At every later cut there is a good V word with odd input, compatible with actual even U. Keep that V word fixed. Vary one of the group's U members, setting the other opposite a third member. Both resulting words would be good by independence of the mixed factor. But V odd forces U even. This excludes all such groups at every future cut in the original piece.

With one independent rate-two exterior deadline the expected number of services until expiry is infinite by summing the [waiting factors](decision.md#paying-for-a-later-comparison). Thus counting time without a mixed group fails. In contrast, the genuine saved losses in this example are precisely the union of the two daughters' own even-versus-odd tests before that same deadline. A watch in U requires the odd U option and can keep the entire actual tape in V at even. Interchange U and V for the other case. The private family has the same tests on both sides. Each newly independent daughter starts with a mixed group **when tested on its own**. This conditional decomposition leaves the price of making the split to be charged.
