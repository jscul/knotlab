# The fixed loss after one unrestricted intervening draw

An intervening draw can preserve the later link. Every verified linked path still has a legal first alternative that avoids the second separation. The alternative keeps the intervening payment, final payment and watched meeting fixed and passes both the final older-payer comparison and the changed-second replay. The census starts at four chosen 56-distinction entrances and allows every actual draw from each. [Frozen test](../instrument.md#the-intervening-payment) · [Exact counts and replays](results.json)

| Entrance | Fixed late loss with its older comparison | Also linked by the changed-second replay | Linked marked classes | Linked classes with a first alternative |
| --- | ---: | ---: | ---: | ---: |
| `00` | 16931727/6323461894750 | 533277/243210072875 | 504 | 504 |
| `01` | 742059441/617169880927600 | 612819351/617169880927600 | 216 | 216 |
| `10` | 742059441/617169880927600 | 612819351/617169880927600 | 216 | 216 |
| `11` | 0 | 0 | 0 | 0 |

These are full masses of four successive draws, including competing payments and the chance of choosing the specified last pair. The mixed difference for the linked event is $P_{11}-P_{10}-P_{01}+P_{00}=45573219/220417814617000$. The `11` entrance has no successful reference in the earlier bank. Its other continuations were outside this test. [Earlier successful classes](../../RENEWED-USE-20261214-001/census/results.json)

## The same loss can have a different chance

From `00` use `(35,36)`, `(18,81)`, `(37,38)`, `(59,87)`. The third payment redeems the pair that separated on draw two. The fourth takes away the meeting of `(6,19)`. Changing the fourth payment to `(27,59)` makes no old separation. Changing the second to `(18,27)` keeps all the other paid inputs available, and `(6,19)` is offered both before and after the fourth payment.

Change only draw one to `(35,41)`, crossing to the other ordinary four `(41,42,43,44)`. Draw two separates nothing and the same controlled fourth loss occurs. The changed-second replay also keeps `(6,19)` before and after draw four on this alternative. The original route draws `(37,38)` in a part of two. The alternative draws it in the whole part of 64. Its named path probability is $1/11397071347200$, compared with $1/180905894400$ on the original. Only the chance of the intervening payment differs on these two named paths, by a factor of 63. The saved group field preserves the earlier preparation's role name and shows its actual members and size separately. [Reference 2, detached pair](results.json)

The passing paths also include work on the six issued at draw two. With the same earlier and later named payments, `(88,89)` preserves both comparisons. It doubles two unused distinctions of that six and leaves the marked `87` untouched. All counted linked paths that touch that six during the intervening draw are such doubles. A cross has a different possible outcome. For example, `(41,88)` leaves the actual late test passing but makes the changed-second route lose `(6,19)` during the intervening draw. The entire difference between the first two probability columns comes from this earlier loss on the changed route. These early losses have mass $27/55676530$ at `00` and $513/2449767320$ at each of `01` and `10`. None was credited as restoration. [Reference 2, changed replay failure](results.json)

## What the count includes

The earlier 36 classes have eight distinct marked stems through draw two. After fixing each recorded final pair, watch and reserve representative, we partition every intervening draw by the remaining interchangeable names within each issued group. The marked names are fixed before this partition, including the particular reserve payer `27` that the changed second payment spends. The intervening update is carried by the same name correspondence in both routes. Each class is weighted by its number of concrete pairs and the exact per-pair weight $2/[N(s-1)]$ for its current serving part.

We multiply the probability of an actual two-draw stem by the number of possible final marked pairs in the old role of that history. For each intervening class the two remaining factors are its full draw weight and the weight of the recorded pair at the new fourth-draw state. The probability of that pair at the old third-draw state is unused. For a given stem the recorded last roles are disjoint. In each, the watch and marks move under the same renaming as the last pair. Thus a concrete four-draw path receives its weight once. The saved first alternative is a comparison with its own named path weight and is never another counted chance to win.

After each stem all intervening draw weights sum to one. The reported event mass plus the failing terminal classes, unrecorded final draws and first two draws outside the distinct stem bank sums to one per entrance. Recorded last pairs whose inputs are spent or refused after the intervening draw have zero fourth-draw probability. Their intervening weight is tracked separately within each marked reference. The output also separates spent reserves, a spent or already refused watch, a separating final reserve rival, a missing input on the changed-second replay, and the watch lost too early on that replay. Failed paths remain in the full mass. [Per-reference failures and disjoint terminal probabilities](results.json)

## Which longer comparisons follow

The earlier double is in one ordinary group of four. Use a cross to another ordinary group $H$ of the same contribution for the first alternative. If the later tape avoids the surviving names from those two groups, the [earlier exterior comparison](../../RENEWED-USE-20261214-001/review/audit.md#why-the-shortcut-works-for-every-success) extends to any finite length. The double leaves two hidden names and the unchanged $H$. The cross leaves three and the shortened $H$. At either combined parity both routes have a fixed hidden filling for every common exterior word. On the double route choose the pair opposite and fit the parity in $H$. On the cross route choose both groups mixed and fit the same parity. Each legal payment on the exterior retains the entire common predicate at the same filling, by the two-completion law. Any member of an ordinary hidden group can meet an exterior name precisely when the common predicate permits that exterior change together with a flip of the hidden parity. Thus a surviving $H$ member on the actual route and each hidden cross survivor supply the same comparisons with exterior payers. For one intervening payment that does not redeem the detached pair, at least one of the three available choices of $H$ is untouched.

If the intervening payment redeems the detached pair, the actual route issues a mixed even six. The alternative pays the same two names inside a mixed triple. A new odd six would require both equal completions of that pair, one of which makes the old triple constant. The alternative issues a mixed even six as well. In the changed-second replays the old double can additionally allow an odd new six while $W$ is even. Fixing an even word in the new six supplies a common exterior filling. This extends the projected comparison along continuations that also leave that newly issued six unused on the changed route. The full changed relations can differ. [Two-completion identity](../../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything)

The count finds a same-contribution cross to the other four on every admitted path, changing the member used when a marked intermediate input must remain available. It has no need to exhaust other possible first alternatives. The proof explains continuations respecting the stated untouched groups. The test gives no mass or necessity claim for newly successful paths outside the 36 marked references, for different final watches, or for longer tapes touching every available hidden group.

## Reproduction

```bash
ulimit -v 524288
export LAW_LIMIT=22
timeout 60s .venv/bin/python -B research/TOUCH-THE-CHANGE-20261214-001/census/insertions.py --output research/TOUCH-THE-CHANGE-20261214-001/census/results.json
timeout 180s .venv/bin/python -B research/TOUCH-THE-CHANGE-20261214-001/census/insertions.py --concrete --output research/TOUCH-THE-CHANGE-20261214-001/census/concrete.json
```

The marked pilots took 0.27 seconds for one reference and 0.71 seconds for three. A check of every concrete intervening pair on one reference took 3.44 seconds and agreed with its marked result. The full marked run checked 6,660 intervening classes in about eight seconds using about 24 MiB resident memory. The same calculation checked all 68,112 named intervening pairs without grouping, taking 116.27 seconds and 20,328 KiB under the 512 MiB cap. Every reference agrees on its exact probabilities and failure classes. This checks the class lifting using the same update law. [Census and concrete replay code](insertions.py) · [Concrete traversal](concrete.json)
