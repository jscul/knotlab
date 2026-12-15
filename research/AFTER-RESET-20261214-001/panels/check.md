# Retirement in a common small present

The primary event is an independent mixed even six at the first payment that exhausts the starting mark. The bounded check includes every legal pair in the current marked part at each of its services and keeps unfinished probability as unresolved. The secondary comparison uses two prescribed paths that both spend both old marks, placing one or the other's final payment last. It matches their complete new unmarked presents. On the next unrestricted draw, record the number of formerly available meetings lost between surviving names both older than the new mark, with service defined by paying one new marked name with an older partner. Also record the number of old survivors that can meet the issue of that draw. These scores use the new mark and its present alone. Keeping or changing a fixed pair with no mark serves as an unmarked control. [Frozen question](../plan/successor.md)

The first treatment uses three disjoint doubles on each old mark. If the two successor scores coincide, use the same four-payment treatment on each instead. Make two doubles, cross one name from each of their issues, and redeem the last pair of the old mark. Only the order of the two redemptions changes. This tests whether using the old mark's products before the redemption can make the two new roles distinguishable without giving either old mark a different treatment. If these scores also coincide, make one extra cross between the two fives created by the first cross on one side. This additional payment is the same in both histories and explicitly gives one body more preparation than the other. Use the same score and keep the final redemption order as the only difference between the two physical tapes.

To compare the two identically treated successor marks even if their draw scores agree, also test the following structural observation. Search all triples in the current part outside the mark. Count triples that can take the three-letter word 000 in a missing word with even marked parity and can never take it in a missing word with odd marked parity. This observation nominates no triple. It is invariant under renaming all currently available distinctions, and complement symmetry gives the same result with 111. Apply the identical test at the initial cut and at the two identically treated successor cuts.

## A three-birth matched start

From the seed, pay (1,2), then use (3,4) and (5,9) in either order. Assign their issues by payment, calling them X (15–20) and Y (21–26). Each route marks only its actual last issue. Primitive replay gives the same full unmarked relation by identity, with one part of 20. Both marks have 14 older partners per slot and probability 42/95 of next service. With two births, the only two disjoint seed payments that can commute are seed doubles, which exchange under a permutation of the seed. The control (1,2), (3,4) checks that exchange on the whole relation, so both marks have the same retirement law in that control.

Write $A=(6,7,8)$ and $B=(10,11,12,13,14)$. Set $x=p(X)$ and $y=p(Y)$, with $p$ denoting parity. The initial missing relation requires mixing on X, Y and B, total parity one, and either A mixed or $x=0$. The initial double inside the original six leaves a mixing demand on its remainder unless the new issue is even. The cross makes either completion of the last removed name possible, reducing that remainder to A. This yields the stated condition by the two-completion rule.

## Same treatment and different successor marks

On X, use (15,16), (17,18), (27,33). On Y, use (21,22), (23,24), (51,57), with the issue aliases listed in the replay. Then redeem (19,20) and (25,26) in opposite orders. In both histories all 12 names of X and Y have been spent. The last redemption is the first renewal of its own starting mark. Each path has the same full unmarked relation on 52 names at birth 11. Both give exactly the same unrestricted next-service distribution of older meeting losses and access to the new issue. [Exact schedules, prices and tables](results.json)

The triple test counts one at 45–50 and zero at 69–74. The certificate is the same triple A counted for X at the initial cut. For either of the two treatments, write $z$ for the new marked parity and $v$ for the total parity of the remaining two fives and one six. The treatment imposes $z=0$ or $v=0$ and substitutes $z+v$ for the parity of the old mark. This follows by requiring both completions of the cross through the two double issues. In the X replacement, odd $z$ implies $v=0$, so A must mix. When $z=0$ set $v=0$ and A may be constant. In the Y replacement, A may be constant at either marked parity because the guard on its X counterpart can be set even. Any proposed triple other than A fixes at most two of A's letters and at most three in any mixed group of five or six. Each of those larger groups still realizes either parity. Give A a mixed completion when required, fit each guarded total, then use B to fit the overall parity. The primitive Boolean checker also enumerates every exterior triple directly.

The observed parity distinction is a property of the new marked relation, with the previous names and wait times forgotten. It occurs even with the same treatment on both old marks. The separately tested three-doubles treatment leaves 44 names and identical next-service scores.

## One additional cross and a free next draw

In the same two-double and cross treatment, insert the cross (28,34) of the two remaining fives on X's side before the redemptions. The same additional payment occurs in both histories. The two redemptions still commute, the two tapes have equal positive weights, and the full new 56-name relation agrees by identity. The fixed unmarked next payment (6,7) has the same price and same complete successor on both routes.

| New mark | Next service chance | Least loss of older meetings | Joint chance of service and losing exactly 510 older meetings |
| --- | ---: | ---: | ---: |
| 51–56 | 15/77 | 570 | 0 |
| 75–80 | 15/77 | 510 | 24/385 |

The score excludes every current marked name. It counts a meeting only if both of its older participants survive that draw. All 300 service draws at either cut were replayed physically. The scores and chance distribution include every competitor through the full pair denominator. The endpoint support difference is under two specified routes. It gives no posterior odds conditional on reaching the same present by all free routes.

## Exact bounds through five services of the marked part

Between services of the current marked part, its size $s$ remains fixed. It has chance $s/N$ of being drawn next when $N$ names are eligible globally. Since $N$ grows by four per birth, a service eventually occurs almost surely. Conditional on service, every internal pair has probability $1/\binom{s}{2}$. When a split occurs, the census follows the part containing the residual mark. The other parts continue to compete for time and cannot change the conditional rule. A residual mark in a separate two-name part has an already determined outcome, since its next service spends both names. Every other unfinished state is kept in the bounds.

| Starting mark | Confirmed even reset | Confirmed other retirement | Unresolved probability |
| --- | ---: | ---: | ---: |
| X | 0.0498237744 | 0.0003800733 | 0.9497961523 |
| Y | 0.0412505461 | 0.0003199576 | 0.9584294963 |

Displayed probabilities are rounded. The exact census groups physically interchangeable live inputs and merges only the same marked state under renaming of its remaining names and parity tables. This matches 0.7533907779 of unfinished probability between the two starts. Their futures from each matched state agree by the growth law and the same weighting, so the paired mass cancels in the difference. The exact difference interval lies within `[-0.196466, 0.204979]`. The small example leaves the unconditioned even-reset difference unresolved. [Exact fractions and layer sizes](results.json)

An independent physical replay without merging states verifies the first three services. For both starts their only resolved mass is 1/220248 for a different retirement, from three doubles on the original marked six. The direct product is $15/190$ times $6/276$ times $1/378$. The independent replay checks the current physical menu before each payment and uses a primitive projection if it needs the parity of an isolated part. [Independent checker](verify_early.py)

The three-service pilot took 0.74 seconds and the four-service census took 1.88 seconds. The complete five-service run took 13.51 seconds and 264,556 KiB. The independent early replay took 0.30 seconds and 17,928 KiB. All used a 1 GiB cap. [Main checker](retirement.py)

```sh
ulimit -v 1048576
.venv/bin/python -B research/AFTER-RESET-20261214-001/panels/retirement.py --depth 5 --output /tmp/after-reset-panels.json
.venv/bin/python -B research/AFTER-RESET-20261214-001/panels/verify_early.py
```
