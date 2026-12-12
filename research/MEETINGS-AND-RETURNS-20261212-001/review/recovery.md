# Independent review of the waiting times

The minimum worst waits below count births **after** the challenge. A single ready physical assignment must serve all three draws. The incoming pair stays opposite, and the six letters introduced at the challenge are free only in its first response. Every row in the table uses the same original missing factor as its target. [Instrument](../instrument.md) · [Recovery proof](../recovery/proof.md)

| Required intermediate physical rows | Allowance 0 | 1 | 2 | 3 | 4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original eight-place law | ∞ | ∞ | 1 | 1 | 0 |
| Middle knot always odd | ∞ | ∞ | 3 | 2 | 0 |
| All six old knots always odd | ∞ | ∞ | ∞ | ∞ | 0 |

The first and third rows uphold the submitted result. The middle row sharpens the role of the constant exception. Both optimal one-birth repairs require a constant at the middle on some draw. With additional births the middle can stay odd if other old knots may use their constants.

## Original law and the old-odd control

At a ready endpoint, pulling the missing word back through each birth forces its actual fresh six to be mixed and its physical row odd. At the root the actual opposite inputs force its remaining six to have even parity. The old bridge parities are therefore one of `11,01,00`, indexed by switch positions 0, 1, 2. The two old input completions of a successful draw must both be missing. Flipping its two markers reverses the intervening bridge parities, so the old endpoint's switch must be one of the drawn indices. A draw excluding the initial switch forces at least four changed old names. This counts the just-spent markers and the hidden shared names once each. The canonical middle switch handles two draws immediately. On the remaining draw it uses two old changes at the challenge and two at the next response. Taking all four at the challenge answers it immediately. If the draw is announced before preparation, its own switch costs zero. [Endpoint proof](../../RETURN-AND-REVISION-20261212-001/revision/proof.md) · [Physical assignments](../repairs/check.md)

With one change the opposite root inputs freeze its six other letters. At the tip a one-letter path stays within weights 0 and 1, within weights 7 and 8, or at one fixed weight-3 or weight-5 word. Its six old exterior letters are mixed at both ready endpoints. In the first two cases the unique minority must be exterior, so the two bridge letters agree. Both bridge parities survive any number of responses. With all six old knots odd, a bridge parity change needs one further change at each of its endpoints. The middle has no old exterior. Its further change reaches a third old knot, which would receive just one change in a budget of three. Here the old incidence alone suffices, even when the new knot may use a constant. An outside birth can always be supplied on a separated part and its fresh parity can always be filled. The guarantee concerns supplied births elsewhere. [Outside supply](../../EIGHT-MAKERS-20261211-001/proof/identities.md#separated-choices)

## Keeping only the middle knot odd

Every side knot has mixed old exterior at either ready endpoint. Deleting any of the three leaves the old system connected. If its exterior were constant, fix all its letters to that constant. The even row there corrects the unique total parity obstruction in the effective system, so the remaining odd equations can be filled along a tree. This contradicts missingness. This argument applies to the old restriction at the final response, even when an old marker has since been spent.

At allowance two the first bridge parity cannot change while both root and middle are odd. A starting switch 0 thus fails its excluding draw forever. For either other start the excluding draw requires a change between switches 1 and 2. At the response that flips the second bridge parity, the middle needs another toggle. It must spend this on a name shared with a side knot $S$, since changing the first bridge would leave the root oddness unsatisfied. The tip and $S$ then each change only at the one shared name. Adjacent allowed words differing at one place include a constant. Thus **both** old exteriors are monochrome immediately before and after this response. They are mixed at both ready endpoints, so the flip can occur neither first nor last. In three responses it must occur second. At the switch-1 endpoint the tip has opposite inputs and mixed even exterior, hence weight 3 or 5. The adjacent preparation or restoration needs at least two tip changes to leave or enter that isolated word, and a distinct change in the exterior of $S$. This excludes three responses in either direction, and proves the lower bound of three outside births.

For attainment, use the physical names in the [finite check](../repairs/check.md). Put ones initially at `2,5,6,10,13,14,17,22,23,27,28,33,34`. Each draw gets fresh `110000`. The two draws including marker 21 need no old changes. The draw on 5 and 33 has the following four responses. All other old rows retain their weights.

| Response | Toggled names | Old rows whose weights change |
| --- | --- | --- |
| Challenge | 33, 34 | Tip 3 to 1 |
| First outside birth | 22, 23 | Side knot B 3 to 1 |
| Second outside birth | 10, 13 | Middle 3 to 1, B and tip each 1 to 0 |
| Third outside birth | 22, 34 | B and tip each 0 to 1 |

The seventh row has weight 3 throughout. Literal projection confirmed the common start and all three final missing words. The first three responses of the hard draw are unready.

At allowance three, no transition incident to a ready old endpoint can change a bridge parity with the middle held odd. A single toggle at the other bridge endpoint cannot work. The root is always odd. At the tip a lone shared toggle leaves its mixed exterior fixed and cannot reach or leave a constant. Thus one further change is needed at each endpoint. The extra change at the middle goes to a third old knot, and the extra change at the root or tip is exterior. The third knot is the always-odd root or has mixed old exterior at the ready endpoint, ruling out its lone shared toggle. In two responses both transitions touch a ready old endpoint. For the matching three-response witness, use the [submitted canonical start](../repairs/check.md#one-explicit-common-start). On the hard draw use fresh `110000` and toggle `{22,33,34}`, then `{10,13,34}`, then `{21,22}`. First B goes from 1 to 0 and the tip from 3 to 1. Next B returns to 1 while the middle and tip each exchange their sole one. Finally B reaches 3. Literal projection confirmed recovery at the third response.

## Longer chains and validation

For $N \ge 1$ middle knots, the mixed-exterior deletion argument applies to each attached side knot. At allowance one each of its shared bits is then fixed between ready endpoints, by the same weight-component argument as at the tip. The odd middle equations recover all bridge parities consecutively from the fixed first parity and the fixed side parities. Thus allowances zero and one still have infinite worst wait.

For each fixed $r \ge 2$, the worst wait is of order $N$. The earlier immediate minimax cost $C_N = \lceil (N-1)/2\rceil + 4$ gives the lower bound $\lceil C_N/r\rceil - 1$ by total old-name changes. In the submitted two-change construction write $L=N+1$ and $a<b$ for the draw. For $b<L$ the first switch movement takes two responses, the remaining $L-1-b$ movements four apiece, and the final fresh edit one. This gives at most $4N-2$ outside births. Draws with $b=L$ are immediate. No exact positive wait for general $N$ follows from these two bounds. [Longer-chain construction](../recovery/proof.md#longer-chains-with-the-same-marker-draws)

The supplied SAT replay reproduced its stored output byte for byte in 3.21 seconds after a 0.45-second pilot under a 512 MiB cap. A separate enumeration found 112 singleton one-change components and two of size nine. Among old odd-preserving toggle sets there were 0 of size one, 60 of size two and 52 of size three, and none changed a bridge parity. An independent replay of the longer-chain changes checked all 1,139 draws through $N=17$, including 18,411 response endpoints on non-immediate draws and 170 immediate draws. All physical rows, named changes and final canonical states passed. Literal missingness was also checked on all 34 draws through $N=4$. The longer replay took 0.36 seconds after its 0.06-second pilot under a 192 MiB cap. These checks concern the supplied marker challenges and legal service by outside births.
