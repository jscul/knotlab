# Delayed effects after spending the earlier issue

This is a literal replay from the seed for the [one-group construction](../relay/onepiece.md) and the two six-partner cases following B461. The first 13 births are the existing [entrance replay](check.md). They give the independent mixed even six `Q = (81,…,86)`. Each control retains the later physical inputs and issued names. The named path prices charge all competing pairs at each consecutive global birth.

## The common preparation for the two-family example

After `Q1,Q2` issue `U` and `Q3,U1` issue `C`, the actual third payment `e=(84,88)` issues `W = (99,…,104)` and loses the old watch `(85,91)`. Redeem `Q5,Q6` for `E`, double `C1,C2` and `C3,C4` for `S,T`, and cross `S1,T1` for `H`. Spend `W` in three disjoint doubles. Finally pay `X=(92,123)` and redeem `(89,90)` for `D = (153,…,158)`. Every name of `W` has been spent by `X`. In the actual history `D` contains the 30 mixed even words, independently of the rest.

The same-part rival at `e` pays `(97,98)` for the same `W`. With all later payments fixed, it makes no old separation and keeps `(85,91)` offered. `D` contains all 62 mixed words and depends on the rest. A supplementary early watch `(85,97)` is missing after this rival, which spent `97`. The incoming comparison changes only the earlier pair that governs odd words on `Q`. It also keeps `(85,91)` offered at the original `e`, and in this comparison `D` remains independent and even. The two ways to avoid the earlier refusal therefore have different effects.

The actual `X` removes 72 old meetings, each using `C5` or `C6`. Both names are absent under the `e` rival `(97,98)`. The common `X` payment prepares the effect at `D`. Omitting `X` alone keeps every remaining payment legal in the serial suffix and restores both later watched meetings. The tested zero-old-separation replacement `(135,136)` at `X` also restores both meetings. Omitting `e` stops at missing `(99,100)`, the first `W` double.

## Serial and separate later meetings

Take `D` through two successive switches. In each switch make two disjoint old doubles, cross one fresh name from each issue, spend all six issued names from the cross and redeem the two remaining old names. The serial watches are `(157,161)` and `(199,203)`. The actual and incoming-odd paths lose them. Both complete no-separation rivals at `e` keep them offered through both crosses. Replacing just the first switch's cross by `(159,160)` saves both watches, with every later input and payment available on that path. Omitting that cross removes its six fresh names and stops the first retirement payment.

In the separate continuation, split `D` into three issues `A,B,L` by disjoint doubles. Perform the four payments that select odd `L` while leaving `A,B` unused. In the actual tape `A,B` are independent mixed even sixes. For the `C5,C6` rival the script checks the joint parities `00`, `01` and `10` over all exterior words. Here `1` means odd. The `01` and `10` sections come from odd `D`. The `00` section comes from even `D` at a different exterior reading. The switch in `A` loses `(163,203)` and the switch in `B` loses `(169,221)` in the actual. Both remain offered on the same rival history after both switches. The script then actually pays `(163,203)` on one copy of that state and checks that `(169,221)` is refused. On the unchanged copy it pays `(169,221)` first and checks that `(163,203)` is refused. The preparation can locate one odd reading in either daughter.

## Full early comparison set

The initial part has 14 names. Among the 90 alternatives to `e`, 58 make no old separation. Of those, 56 stop the common serial preparation. The first failure is missing inputs at `E` in 3 cases, at `S` in 19, at `T` in 15, at `X` in 6 and at `D` in 5. In eight more cases `X` is refused on surviving inputs. The two remaining alternatives `(97,98)` and `(88,91)` keep both later watches. The latter spends the `91` in the principal early watch. The only complete alternative that makes an old separation is `(84,91)`. It spends the same watched name and still loses both later watches. No fully matched alternative at `e` both prevents every old separation and reproduces the later losses.

The first switch's initial part also has 14 names. Among its 90 alternatives, 31 make no old separation. One misses the redemption, and the other 30 pay everything and keep the second switch watch. Of these 30, 25 keep the first switch's watch too, and five spend one of its names. The other 35 complete alternatives make a separation and reproduce the second loss. The check at `X` was limited to the named replacement and the literal omission.

The actual named serial path from `e` through the second redemption has conditional probability about \(2.6040\times10^{-68}\). The two-family path through the second watched cross has conditional probability about \(5.9117\times10^{-67}\). These are consecutive global tapes under the eligible-name then legal-partner draw. They supply their order and exclude waits from the priced event. Indefinite survival remains open.

## The two sixth-service crosses with a six

From the same `Q`, pay `Q1,Q2` for `U`, `Q3,U1` for `C`, `Q4,C1` for `W`, `U2,C2` for `B`, and `U3,C3` for `F`. The next payment is `Y=(C4,G1)` with `G=B` or `F`. Write `K` for the other issue. Spend every name of `Y` in three disjoint doubles. Then pay `G2,K1` for `X`, `G3,G4` for `Z`, and `Z1,K2` for `R`. Spend every name of `R` and redeem `G5,G6` for `D`. Test the next switch on `D`.

| Case | Watch at `Y` | Watch at `R` | Later switch watch |
| --- | --- | --- | --- |
| `G=B` | `(97,109)` | `(109,148)` | `(181,185)` |
| `G=F` | `(97,115)` | `(115,148)` | `(181,185)` |

Both actual paths lose all three watches, with 40, 84 and 20 old permissions lost at the three payments respectively. The shared `Y` rival `(99,100)` makes no old separation at `Y`, retains the first two watches through their respective tests, and leaves `D` independent and even. The third watch still disappears. The separate `R` rival `K2,K3` makes no old separation at `R`, keeps the latter two watches, and gives `D` both parities. This rival is `(112,113)` for `G=B` and `(106,107)` for `G=F`. All watches are offered immediately before their tested payments in these replays. Omitting `Y` or `R` removes the names needed for its first retirement payment. The two named actual paths have the same conditional price from `Y`, about \(2.951376\times10^{-43}\). This verifies the two links on the displayed preparation. The `Y` comparison expires at `D` on this preparation.

## Reproduction

```bash
ulimit -v 524288
PYTHONHASHSEED=0 /usr/bin/time -f '%e s, %M KiB' timeout 45s python3 -B research/CROSSED-RETURN-20261214-001/physical/onepiece.py
PYTHONHASHSEED=0 /usr/bin/time -f '%e s, %M KiB' timeout 30s python3 -B research/CROSSED-RETURN-20261214-001/physical/onepiece.py --sixth-only
```

The script emits exact prices, parity checks, first failures and the alternative-pair counts. The `branches_after_L` output gives the conditional sectors and both attempted joint-watch orders. The final serial and two-family run took 15.63 seconds and 272,260 KiB. The sixth-service run took 2.17 seconds and 38,964 KiB. A first attempt at the full `X` alternatives hit the 512 MiB cap. The final scope uses the named `X` control and the two complete 90-rival comparisons. The [two-triple census](triples.md) uses different starts.
