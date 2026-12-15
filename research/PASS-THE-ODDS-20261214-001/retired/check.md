# After the guard is spent, the loss can use Y with an older payer

Take the specified first payments `(25,75)` on the left and `(19,51)` on the right. The original correspondence maps one pair to the other. Each costs 1/1952 and leaves parts of sizes 2, 24 and 42, with X, names 93–98, in the part of 24. The earlier guard is gone. The 24-name parts share only 11 names under the fixed correspondence. These are X and the five survivors of the shortened participating six. The older groups in X's part have sizes 3, 5, 5 and 5 on the left, and 4, 4, 5 and 5 on the right. [Frozen comparison](../rounds/one.md) · [Opening calculation](../mechanism/proof.md)

## Two free draws from each opening

The second draw issues Y, names 99–104. Service means the third draw spends one surviving X with one Y. Separation means a previously meeting pair of unspent distinctions loses its offer. A third draw is counted once regardless of how many meetings it takes away. The weighting draws an eligible name uniformly and then a legal partner uniformly at each step.

| Event | Left given opening | Right given opening | Left including specified opening | Right including specified opening |
| --- | ---: | ---: | ---: | ---: |
| Third draw pays X with Y | 637/52785 | 11/918 | 637/103036320 | 11/1791936 |
| Third draw pays X with Y and separates | 0 | 2/3519 | 0 | 1/3434544 |
| Third draw pays X with Y and separates a meeting requiring both | 0 | 0 | 0 | 0 |

On the right, 12/253 of X–Y service separates old survivors. The left has slightly greater service and zero separation on service. Each side has 1,138 legal second pairs in 70 issuing-group classes. Of these, 276 pay in the 24-name part. The remaining draws leave Y in a different part from X and use their full weight. Under the original map, 618 second pairs are legal on both sides and 520 only on each side. The right successes are second doubles in 35–38 or in 41–44. The same payers in the left history are legal in its 42-name part. Y then cannot meet X. [Full census and matched payments](results.json)

### Counting through the parts

Every second pair in the 24-name part has weight 1/782. On the right, each such draw leaves any available X–Y service in a part of 28, with individual weight 1/972. There are 153 second pairs spending no X, 108 spending one, and 15 spending two. They leave six, five and four X names respectively, and always six Y names. This accounts for 9,108 actual third-pair paths and probability 11/918.

The left has one older triple. A second double in that triple issues Y in a part of its own. The 63 second crosses touching it release an old pair and give X–Y service in the part of 26, where a pair costs 1/900. Of those crosses, 45 spend no X and 18 spend one. They account for 2,160 named X–Y paths. The other seconds wholly outside the triple in the 24-name part account for 6,840 named service paths in a part of 28. Their total weight is 2160/(782 × 900) + 6840/(782 × 972), giving the left service figure.

The only separating classes on X–Y service are the two right-hand doubles in an older four. Each double creates the condition that either its remainder T is mixed or Y has even parity. The next payment of one Y with an X uses both old completions of the paid Y. With the old T fixed this forces it to be mixed. Its two names then form their own opposite pair. A double in an older group of five or more leaves a remainder of at least three that stays together when mixed. Crosses in the second draw issue Y with only its mixing condition and the total parity of its part. The census also checks the doubles inside X directly. The two winning fours each give six named second pairs followed by all 36 X–Y pairs. The success count is 432/(782 × 972), or 2/3519 conditional on the opening. [Exact successor partitions](results.json) · [Two-completion law](../../EIGHT-MAKERS-20261211-001/proof/identities.md)

## Which watched losses need Y and which need X

In each of the two winning payment classes the actual third payment loses 48 old meetings. Each joins a member of T to another surviving name. The rival check keeps both watched names present, changes one payer at a time, and also changes both where legal. All substitutes are from before the opening. The table gives the result in each winning class. A saving rival keeps the named meeting, and a reproducing rival loses that same meeting even when a different set separates.

| Watched meeting | Count | Replace X | Replace Y | Replace both within the part |
| --- | ---: | --- | --- | --- |
| T with a name older than Y | 38 | Every eligible rival reproduces | Every eligible rival saves | Every eligible rival saves |
| T with a surviving Y name | 10 | Saving and reproducing rivals | Saving and reproducing rivals | Saving and reproducing rivals |

For example, on the right pay `(35,36)`, then `(93,99)`. The meeting `(37,52)` is lost. Replacing X and paying `(41,99)` reproduces the loss. Replacing Y and paying `(38,93)` saves that meeting. The same `(38,93)` loses the different watched meeting `(37,100)` because it spends the other member of T and makes Y independently even. Replacing both and paying `(38,41)` likewise loses `(37,100)`, and a payment `(41,42)` saves it. Every comparison holds the same two watched names fixed. There are also 862 older pairs in outside parts at each winning prefix, whose payments preserve all these watches. These outside comparisons are recorded separately. No watch lacks an eligible rival in any of the three tested replacement modes. [Every watch and rival outcome](results.json)

The distinction follows from the same condition on T and Y. Keeping Y and replacing X by an older name from a different mixed group still forces T opposite, so no watched loss requires X. Replacing Y by an older name keeps the condition when it pays outside T. Spending the other member of T instead forces Y even and allows Y to separate. A watch involving Y can therefore disappear through release of Y, whereas a watch between T and a name older than Y survives that replacement. If the third payment spends the other T letter together with Y, the retained T letter joins the five Y survivors and the new six at fixed total parity. This saves the T–Y watch but still separates it from the other old part. These are specific ways the checked alternatives reproduce or prevent the same losses. [Named replay and factor checks](check.py)

## What the third birth leaves

In each successful third birth, the actual release of T consumes the condition that made Y consequential. The new six Z, 105–110, is a separate mixed factor at the common total parity of the 30-name part. This follows from the full word condition after the payment and the two allowed parity readings of the Z factor. The same result appears in both named classes. The exact calculation resolves the proposed need for both fresh groups at this cut. Some watched losses require Y relative to the older substitutes, and an older name can take X's role in each. [Exact recorded factors](results.json)

The checker compares named partitions from the physical-incidence calculation and both incremental calculations. Available names issued by the same knot are interchangeable while fixing the payers, so the exact second and third multiplicities include every named path. Watch rivals are calculated on their actual named inputs. Reversing the representatives reproduced the path weights, watch counts and receipt factors. A two-class pilot per side took 0.16 seconds. The complete calculation took 0.19 seconds and 25,012 KiB under a 1 GiB cap. Run with a fresh output name. [Checker](check.py)

```sh
ulimit -v 1048576
python3 -B research/PASS-THE-ODDS-20261214-001/retired/check.py --output /tmp/retired-guard.json
```
