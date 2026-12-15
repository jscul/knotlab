# First doubles that earn credit after the free services

Three first doubles can all become useful on the fourth service of a loss's whole family. A separate repeated example has seven exceptional arrivals against an opening reserve of six. Its three-service-only double count is zero. The missing charge in that proposed rank comparison is real on a legal tape. Both panels retain the same physical inputs, issue slots and order on every changed history. [Frozen checks](limits.md) · [Named tapes and exact probabilities](results.json)

## Three early doubles and one late target

Use the [reached clean loss](../../COUNT-DOUBLES-20261215-001/replay/check.md#legal-controls-near-the-boundary) \((54,59)\), with rival \((69,70)\). Its source watch is \((55,64)\). The actual source leaves 30 names together beside the opposed pair \((55,56)\). On the next three services take the consecutive doubles \((81,82),(87,88),(93,94)\). Each is a first double on a fresh issue of six. No old meeting is lost and the main part remains whole. On service four, the actual target \((60,75)\) loses \((61,64)\). This pair is offered just before the target on both routes and remains offered on the fixed rival. The rival likewise saves the source watch.

The four family populations are \(32,36,40,44\). Their paying sizes are \(30,34,38,42\). The exact probability of those four named choices is \(1/183968167680\). The two names in the sister part compete on every draw. The target can instead be \((60,99)\), requiring a newly issued name from the third double. The same source change and the same watch give the same result and exact price. Thus the three early issues feed one another and the last one's output pays the target. In the version using \((60,75)\), the target uses only old inputs and all three earlier payments still belong to the physical ancestry retained with the target.

## A real sister can take arbitrarily many intervening draws

After the same three main doubles, redeem the actual opposed pair \((55,56)\) for a fresh six. It is a complete independent mixed even six on both routes. On the changed one, the two names were still part of the mixed old triple with the restored source payer. Both equal fillings of the pair cannot mix that triple with its last bit fixed, so redemption forces even fresh parity. Both opposite fillings always mix. The redemption's full even factor agrees literally on both histories. This permits every later payment in that sister family without changing the matched target test.

In the named control take the redemption and then two first doubles inside its issues before the target \((60,75)\). The target is now at whole-family service seven with the same restored watch. The whole-family price for the seven specific draws is \(1/144643132156723200\). The reciprocal charge after the first three services is \(2464/1845\) for the whole family and \(1/41\) on the target's descent.

More generally, after the three main doubles, let exactly \(r\) sister services precede the target as the first following main service. Allow any actual pair at each of those sister services. The exact mass of this allocation and the named target, conditional on the three opening doubles, is

\[
 \left(\prod_{j=0}^{r-1}\frac{2+4j}{44+4j}\right)\frac{2}{(44+4r)41}.
\]

The sibling family gains four each time, independent of any further divisions. The main part stays unchanged until selected. Each finite count has positive weight under the unsteered draw. The late full-family reciprocal sum is at least \(\sum_{j<r}1/(1+4j)+1/41\), because the acting sister part cannot exceed the whole sister family at that draw. It grows without bound, while the target's late descent charge stays \(1/41\). This obstructs any deterministic comparison bounding one clock by a constant multiple of the other, even at one fixed loss with one fixed working rival.

## The short-only rank count fails across one repeating tape

Use the [reached fourteen-name return](../../PAY-THE-FAMILY-20261215-001/costs/cycle.md) \(J\to h\to f\to J'\). After the original double on \(B\)'s four remaining names, redeem \(h\)'s opposed sister pair and double two names in its six before \(f\). After \(f\) and before the first double in the released independent six, double two names in \(f\)'s matched fresh issue in the other daughter. The three succeeding causal gaps are exactly 3, 4 and 4 on each source's entire family. All three earlier-watch and later-watch comparisons retain those additional payments and pass with the original rivals. Each added payment loses zero old meetings on the actual tape.

For example, after the first \(h\), the actual preparatory double is \((53,54)\) and the eventual target is \((55,63)\). Changing only this preparation to the double \((75,76)\) keeps the same target and its two sister rows legal. The same target watch \((81,64)\) then stays offered. This checks that the physical double matters to the watched loss even with its fresh issue matched. The same preparation control works in every repeated block. The preparation itself is a nonloss, so that control is distinct from the genuine single-loss links.

| Link | Family populations before its services | Paying sizes | Price |
| --- | --- | --- | ---: |
| \(J\to h\) | 18, 22, 26 | 16, 20, 24 | \(1/8436285\) |
| \(h\to f\) | 28, 32, 36, 40 | 26, 2, 6, 30 | \(1/292320000\) |
| \(f\to J'\) | 34, 38, 42, 46 | 28, 6, 10, 14 | \(1/2464162155\) |

The per-block product for these successive family windows is \(1/6076857553684153236000000\). A single block pays at most in 30 names. No older unrelated work is disallowed by those separate link-window prices. The checked consecutive tape also gives its complete global and original-family prices. At every \(J'\) the whole fourteen, paid role and old watch return, allowing the same preparation from there. On the prescribed blocks the first-three-free descent charge per block is \(1/29+1/13\).

After three blocks there are seven exceptional arrivals from the opening \(J\) of size 14. The first \(h\) qualifies because its paid group was born before the opening and does not charge a newly issued clean pair. The six other exceptional arrivals are the three \(f\)'s and the three returns \(J'\). Later \(h\)'s are clean fourths on newly issued groups. Five first doubles on new issues occur on the retained ancestry. The corresponding oldest \(B\) issue was born before the opening and contributes no credit for its first double. For each of the five counted doubles the next reached descendant arrives at service four of its actual sponsor and beyond the first three of every older candidate's family. None of the sister doubles has a later reached loss in its descendants. Therefore omitting every delayed credit would force \(7\le14/2-1=6\) in the reused rank inequality even on this finite tape. The actual rank inequality counts the five delayed doubles and remains valid. This is an obstruction to that accounting rule. The prescribed finite prices and the repeated physical shape give no positive probability of indefinite survival.

The factorized replay enumerated the old surviving losses and every part size used for draw prices. A separate literal missing-word update confirmed every paying pair, both watches on each single-source change, the preparation controls, and the even factor after the sister redemption. The pilot took 0.98 seconds and 82,124 KiB. The three-block check took 1.35 seconds and 120,732 KiB, both under 2 GiB. [Checker](delayed.py) · [Early-bank price and whole-family bound](charge.md)

    ulimit -v 2097152
    PYTHONHASHSEED=0 /usr/bin/time -f '%e s, %M KiB' timeout 45s python3 -B research/AFTER-THREE-20261215-001/replay/delayed.py --pilot --output research/AFTER-THREE-20261215-001/replay/pilot.json
    PYTHONHASHSEED=0 /usr/bin/time -f '%e s, %M KiB' timeout 85s python3 -B research/AFTER-THREE-20261215-001/replay/delayed.py --output research/AFTER-THREE-20261215-001/replay/results.json
