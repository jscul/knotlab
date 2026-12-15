# Two successive supported uses in three unrestricted draws

Each starting history grows legally from the seed to one part of 56 distinctions. The draws are uniform over eligible first distinctions followed by uniform over legal partners. The reserve six $F$ remains untouched on a qualifying actual path. All actual draws that spend it are priced and fail the test. $B_2$ is the earlier study's criterion for a separation by using the six issued at draw one, compared with no separation when the same older partner uses $F$. [Frozen test](../instrument.md#the-first-line-b457) · [Two-draw comparison](../../CHANGING-ODDS-20261214-001/series/reserve.json)

| Preparation | $P(B_2)$ | $P(\text{two uses})$ | $P(\text{linked uses})$ | $P(\text{linked uses}\mid B_2)$ |
| --- | ---: | ---: | ---: | ---: |
| `00` | 36/4543 | 27/2519300 | 27/2519300 | 33/24400 |
| `01` | 123/20650 | 513/110849200 | 513/110849200 | 171/220088 |
| `10` | 123/20650 | 513/110849200 | 513/110849200 | 171/220088 |
| `11` | 969/227150 | 0 | 0 | 0 |

In every two-use path, the same third payment succeeds after substituting the earlier reserve payment, but no old meeting disappears in that replay. There is a fixed surviving meeting which both routes offered immediately before the third payment and which only the actual route loses. The contrast concerns the actual earlier payment versus that matched rival. Deleting the earlier payment outright removes the third payer in $Y$. Whether the earlier separation itself is indispensable requires changing the preparation of the payment separately. The third-draw mixed difference $P_{11}-P_{10}-P_{01}+P_{00}$ is $81/55424600$ for both the successive-use and linked-use events. These probabilities start at the four chosen preparations. They give a finite consequence under unrestricted draws and leave indefinite continuation open.

## Which payments passed

Every success begins with a double in one of the two ordinary groups of four in a `0` contribution. Draw two pays one member of its new six $W$ against one of the three original distinctions in the guard of that contribution. It releases the opposite pair left by the double. Draw three pays one member of the new six $Y$ against a distinction of the other contribution. Each of that contribution's distinctions works except those in its ordinary group of three at setting `1`. This time the surviving pair of the first contribution's guard is released. The enumeration includes proposals using remaining $W$ members at draw three. None passes.

The first double requires its two survivors to be opposite or $W$ to be even. The second draw needs both values of its $W$ input on the same surviving letters. This forces those two survivors to be opposite. The remaining guard can be constant only at one parity of the retained part of its contribution. The third cross changes just one letter in that contribution across the two required completions, because its other input is outside. The two guard survivors must then be opposite as well. [Two-completion law](../../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything)

The class counts give the same totals directly. For each possible first contribution there are 12 first doubles, 18 second pairs, and $6\cdot22$ or $6\cdot19$ third pairs according to the other contribution's setting. There are two possible first contributions at `00`, one at `01` and `10`, and zero at `11`. Thus the numbers of concrete successes are 57,024, 24,624, 24,624 and zero. Each successful path has probability $1/1540\cdot1/1770\cdot2/(64\cdot61)=1/5320761600$. The third draw comes from a part of 62 in a whole pattern of 64. The competing pair released on draw two contributes its full weight. [Named representatives, multiplicities and all failure weights](results.json)

## A literal replay with fixed meetings

Use preparation `00`. Pay `(35,36)`, then `(81,18)`, then `(87,59)`. The second draw removes 112 old meetings, including `(6,37)`. The comparison `(27,18)` removes none and keeps that meeting. The third draw removes 116 old meetings, including `(6,19)`. At the same actual prefix the rival `(27,59)` removes none. Replace only the second payment by `(27,18)`, issue the same names `87` through `92`, and pay `(87,59)` again. The third payment is legal and removes no old meeting. The fixed `(6,19)` was offered just before both third payments and stays offered in the replacement replay. A total of 114 of the actual losses are restored with both distinctions still present. The other two include `27`, spent by the replacement. The three draw classes have multiplicities 6, 18 and 24, so this class contributes $27/55424600$ to the unconditional probability at its prepared start. [Physical replay and full lost-meeting lists](literal.json)

In a sensitivity pilot, using `(87,28)` for the third payment gave the same loss counts and restored the same watch in the factored check, with `(27,28)` as the third rival. This spends the reserve in the actual history. It has zero score in the primary census and was outside the literal check.

## Coverage and reproduction

Groups of distinctions interchangeable in the complete starting relation can be permuted within each named group by the [guard formula](../../CHANGING-ODDS-20261214-001/series/proof.md). At each draw we fix the previously paid distinctions and permit permutations of the remaining members. Fix the observed reserve payer on comparisons and freely permute its other members. We also permit each new six to permute internally, using the same permutation in the actual and rival replays when it is shared. This preserves the observations on surviving names and gives the exact class sizes. For a part of size $s$ among $N$ eligible distinctions, multiply $2/[N(s-1)]$ by the class size. The weights sum to one at every visited state. Once an event fails, its prefix probability already includes the total probability of all further draws from that prefix.

There are 364 first classes, 18,997 second classes after admitting the first draw, and 23,048 third classes after $B_2$. All 36 positive class representatives were checked separately by conjoining the literal knots and projecting away the two paid distinctions. The independently computed complete relations agree with the factored relations on every actual and comparison transition in those classes. The independent check tests the same surviving watch across both routes in every class and explicitly counts every lost meeting in the named example. Completeness of the negative classes is from the exact class census.

```bash
ulimit -v 524288
export LAW_LIMIT=22
timeout 60s .venv/bin/python -B research/RENEWED-USE-20261214-001/census/count.py --output research/RENEWED-USE-20261214-001/census/results.json
timeout 60s .venv/bin/python -B research/RENEWED-USE-20261214-001/census/literal_check.py --output research/RENEWED-USE-20261214-001/census/literal.json
```

The census pilots tested one and four first classes in 0.08 and 0.09 seconds. The full census took 1.72 seconds and 19,512 KiB peak resident memory. The literal pilot checked the named witness in 2.59 seconds. The full literal check took 4.38 seconds and 305,488 KiB peak resident memory. Both ran under the 512 MiB cap. [Census code](count.py) · [Literal projection code](literal_check.py)
