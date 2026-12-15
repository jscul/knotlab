# Matched separations and spending the original distinctions

All checks start at the eight-name seed. For a named payment in a part of size \(s\) at whole size \(N\), its exact probability is \(2/[N(s-1)]\), from a uniform eligible first distinction and then a uniform legal partner. The named histories prescribe the payments. The two-draw observation at each stated cut uses the full drawing, including competition from other parts. The replay computes the Boolean relation by adjoining the next knot and forgetting its paid distinctions. A separate representation of parts checks the menus and prices. The ordinary missing relations and their independence are checked as Boolean equalities. [All-draw plan](../plan/odds.md) · [Spending plan](../plan/spent.md)

## Equal-price changes and unrestricted next draws

In one ordinary part, X pays a member of a triple with a member of a four. Z pays a member of a different triple with a member of a six. Both release an opposite pair. Under X the four becomes a triple, and under Z the six becomes a five. The surviving main parts have the same size and parity. The group-count difference X minus Z in sizes \((3,4,5,6)\) is \((1,-1,-1,1)\). We checked three such choices on disjoint groups in one part and two choices in separated families. For all settings in each run, the whole menu matches under one bijection at each recorded cut and the full menu sizes, paid inputs after the selections, and exact prices agree during retirement. Their full missing relations can differ. [Choice replay](choices.py) · [Exact results](odds.json)

In the shorter retirement, four unchanged payments use four slots of the issued six W against four distinct untouched sixes. The remaining two slots separate as an opposite pair and pay the fifth service. The size-count difference persists. In the restoring retirement, W pays four disjoint pairs with the same untouched six Q, releasing two opposite pairs. Two of the four new issues admit the same four-payment odd restriction. Each leaves an independent odd part of size 22, with the mixed groups and parity verified directly. Both released pairs then pay and issue independent even sixes. This spends all of W and Q in 14 payments. In each history the two unfiltered replacement sixes can be substituted for W and Q in the complete main relation, fixing every other distinction. The group lists, total parity, and exact relation before and after this substitution agree. The difference remains in the old ordinary groups. The exact seed replays charge every one of these payments, with the same full price for X and Z. [Choice replay](choices.py) · [Exact results](odds.json)

The fixed observation asks for a first payment that separates a pair of old survivors from exactly \(b>2\) other old survivors, with just those \(2b\) meetings lost, followed by a payment using at least one of the \(b\). For each part, the census counts the first-pair classes by permuting the surviving distinctions from each particular issue. The second-payment count uses the two resultant part sizes. On these cuts, for each ordinary main part of size \(s\) with \(t\) triple members, there are \(t(s-t)\) qualifying first pairs, \(b=s-4\) affected survivors, and \(s+2\) distinctions in their resulting part. The resulting term is

\[
\frac{2t(s-t)(s-4)(s+7)}{N(N+4)(s-1)(s+1)}.
\]

The literal class counts agree with this sum across all main parts. All qualifying first draws on the checked cuts occur in those parts. The exterior draws keep their full weight in \(N\) and \(N+4\). In the restoring retirement the numerator and all local terms stay fixed, so the probability changes by the common ratio \(N(N+4)/[N'(N'+4)]\), for \(N'\) the post-retirement whole size. [Choice replay](choices.py) · [Exact results](odds.json)

| Continuation | Main sizes at observation | Whole size | Two-draw chance by settings |
| --- | ---: | ---: | --- |
| One selection, shorter retirement | 72 | 116 | X `44319/751535`, Z `92667/3006140` |
| Three selections, shorter retirement | 204 | 284 | XXX `98115/1181866`, two X `47475/675352`, one X `33760/590933`, ZZZ `205725/4727464` |
| One selection, restoring retirement | 58 | 152 | X `585/21299`, Z `2475/170392` |
| Two selections, same main part restored | 104 | 264 | XX `17020/531377`, XZ and ZX `52725/2125508`, ZZ `1295/75911` |
| Two distinct equal-sized main parts restored | 58 and 58 | 300 | XX `1521/106495`, XZ and ZX `18603/1703920`, ZZ `1287/170392` |
| Two unequal main parts restored | 58 and 70 | 316 | XX `82832271/5784673880`, XZ `488902047/46277391040`, ZX `522228333/46277391040`, ZZ `87118053/11569347760` |

In the equal-size separated control, XZ and ZX have the same complete relation up to swapping the matching main factors. The ordinary group lists and total parity determine those factors, and the exterior factors agree up to their matching. In the unequal control all four probabilities differ. In particular ZX exceeds XZ by `16663143/23138695520` even though both contain one X. Earlier work's ordinary weight changes in the opposite order, with \(H_Z-H_X\) between 0.04 and 0.05 per selection. The computed values concern the immediate two draws. The eventual probability ordering for these particular histories remains open. [Exact results](odds.json) · [Earlier weight and later-rank result](../../ONE-COMMON-LOSS-20261214-001/renewal/odds.md)

In the one-selection restoring control, the common payment `(84,129)` costs `1/4332` either way. It removes 108 old meetings on X, including `(85,130)`, and zero on Z. The remaining two B distinctions separate only on X. The same witness checks hold on each template in all suites. The named next payment `(130,131)` stays legal in both one-selection histories. Its price changes with the intervening separation. [Exact results](odds.json)

## Literal earlier changes and two later losses

At birth 10 the main part has exactly 22 distinctions. The original groups are A `(42,43,44)`, C `(48,49,50)`, B `(53,54,55,56)`, D `(57,58,59,60,61,62)`, and Q `(63,64,65,66,67,68)`. The common earlier payments from the seed's independent even six are `(39,40)`, `(41,45)`, `(46,51)`, and `(47,52)`. Birth 11 on the actual history Z pays `(48,62)` and loses `(49,54)`. The legal rival X pays `(42,53)` and retains `(49,54)`. The issued six W has the same names in both replays, and both use the restoring retirement with Q. [Spent replay](spent.py) · [Named and renamed ledgers](spent.jsonl)

After the common doubles `(43,44)`, `(49,50)` and `(54,55)`, the original suggestion was to pay `(56,171)` using the latest issue. This is legal on Z. On X both inputs exist, with 56 in the main part of 20 and 171 in a detached even six. The tested common repair pays `(56,87)` against one of the two replacement sixes. Then `(57,58)` issues P, `(59,183)` issues T, and `(60,61)` issues V. All 18 original distinctions common to both post-choice histories and all six of W have now paid. Each history still has two original distinctions spent by its rival. Generally, any input paid in exactly one version of a birth stays live on the other side of a legal same-name continuation. Paying it in that continuation would require an absent input on the side that already spent it. [Spent replay](spent.py) · [Named and renamed ledgers](spent.jsonl)

V is independent even on Z and admits both parities on X. To see the difference, paying the first double within D leaves its residual distinctions required to be mixed whenever P is odd in the missing words. During the next cross, fix the exterior and both completions of the paid pair. On Z, for d4 and d5 equal to \(u\), a completion using d3 equal to \(u\) is possible only if \(u=1+p(P_{\rm tail})+p(T)\) modulo two. Here \(P_{\rm tail}\) denotes the five remaining P distinctions and \(p\) denotes parity. Odd V requires the paid d4 and d5 to admit both equal assignments on the same exterior. Z permits at most one. On X, the corresponding restriction applies only to their assignment equal to the surviving d6, distinction 62. The replay proves that an odd V word requires \(62+p(P_{\rm tail})+p(T)=1\), with both values of 62 possible over its odd words. Thus a surviving noncommon original distinction still participates in the literal comparison. [Spent replay](spent.py) · [Named and renamed ledgers](spent.jsonl)

| Actual loss on Z | Fixed watch | Early rival X | Rival at J on Z |
| --- | --- | --- | --- |
| Birth 11 `(48,62)` | `(49,54)` | Retained | Lost |
| Birth 35 J `(201,207)` | `(199,203)` | Retained | Retained |
| Birth 42 `(243,249)` | `(241,245)` | Retained | Retained |

The J rival pays `(201,202)` at birth 35. All other inputs are identical, including the three payments using all six of J before birth 42. The comparison prices for births 35 and 42 are `1/936` and `1/1118` on Z, `1/3096` and `1/6106` on X, and `1/936` and `1/3526` on the J rival. All payments and exact prices are in the ledgers. Conditional on the initial 22 already being present, the probability of drawing the entire named Z suffix consecutively is about `5.206e-93`. The X and J-rival suffixes are about `1.123e-100` and `1.541e-96`. The early rival also saves the latest watch directly, so intervening J is a verified cause by the legal-rival test without uniquely accounting for the effect of birth 11. Omitting birth 11 leaves distinction 69 absent at the first W use. Omitting J leaves 213 and 214 absent at its first use. These are unavailable-input comparisons. [Named and renamed ledgers](spent.jsonl) · [Legal-change test A608](../../../docs/ASSUMPTIONS.md#a608--changing-a-cause-after-its-outputs-are-spent)

## One fixed post-choice matching and complete spending

In a separate control, at the end of birth 11 match the released pair, the untouched triple, and physical 62 in X to physical 53 in Z as the common role x. Fix the other surviving distinctions. This gives one complete matching of permissions, used thereafter with outputs matched by birth and slot. The tape pays the old released pair and W, then uses every remaining original distinction in each history. The paid pair `(x,61)` is a double within D on X and a cross from B to D on Z, and issues T. After the common payments from the remaining two triples, two doubles on the last four D distinctions issue U and V. [Spent replay](spent.py) · [Named and renamed ledgers](spent.jsonl)

The remaining D group of four after issuing T must be mixed on X whenever T is odd, and on Z in both T parities. Taking the two doubles on the remaining four permits all parity assignments to `(U,V,T)` except `111` on X and except `110` and `111` on Z. When at least one of U and V is even, the corresponding paid pair necessarily contributes a mixed assignment to the former D group. When both are odd, the possible completions of the two doubles include a constant on that group. The exact Boolean parity projection gives the same result. [Spent replay](spent.py) · [Named and renamed ledgers](spent.jsonl)

The final common payment `(189,183)` has price `1/2380` and separates V as an independent even six on Z, losing the fresh watch `(196,184)`. X keeps both V parities and the meeting. Applying the same four-payment restriction to T first forces T odd, detaches its associated part, and lets both histories spend T's last remaining distinction using `(170,203)`. The whole literal live relations then agree by identity before the final payment. Both lose the watch, at the same final payment price `1/2262`. Within each test all matching payment prices agree, including the preparation. The prescribed consecutive suffix probabilities from the 22 are about `2.719e-68` without the T restriction and `2.562e-85` including it. This control explicitly supplies the post-choice matching and the order. The earlier literal replays keep the original payer identities under the legal-change test. [Named and renamed ledgers](spent.jsonl)

## Reproduction and limits

From the repository root, use `python3 -B research/WHICH-SEPARATION-20261214-001/physical/choices.py` followed by the arguments below. The spending command is `python3 -B research/WHICH-SEPARATION-20261214-001/physical/spent.py`. The odds output includes the seed payment prefix, the exact charged suffix, and the pair-class counts at both cuts. The spending output gives the exact watches, part sizes, probabilities, and the first failure for each control.

| Arguments or spending check | Wall time | Peak KiB |
| --- | ---: | ---: |
| `--blocks 1` | 0.40 s | 37492 |
| `--blocks 1 --return-main` | 0.77 s | 53880 |
| `--blocks 3` | 19.38 s | 165060 |
| `--blocks 2 --return-main` | 11.24 s | 149032 |
| `--families 6 6 --return-main` | 18.13 s | 196912 |
| `--families 6 8 --return-main` | 20.67 s | 210524 |
| `spent.py --pilot` | 1.38 s | 144816 |
| `spent.py` | 3.04 s | 130812 |

The reported runs were capped at 2,000,000 KiB of virtual memory and a deadline of at most 90 seconds. A trial of three unequal families `6 8 12` with restoring retirement reached its 65-second deadline at 644524 KiB. Its full census remains unverified. The preparation, comparison choices and service order are prescribed throughout these physical checks. The all-draw calculation applies after the indicated cut. These checks establish finite changes of permission and probability. Free occurrence, prediction entropy in free histories, and survival from one fixed loss require separate arguments. [Choice replay](choices.py) · [Spent replay](spent.py)
