# Two unrestricted births from four prepared histories

Start with the four [saved histories](../../SELF-ORGANIZE-20261214-001/referee-R1/joined_short.json). Each of two separately grown sixes has a choice. A pays two pairs internal to the original six. B pays the first internal pair, then one remaining name with a name issued by the first payment. AA, AB, BA and BB give the two choices in order. The remaining preparation and the correspondence come from the saved histories. The census starts after birth 18.

At draw *h*, Eₕ occurs when at least one pair of unpaid old distinctions met just before that draw and no longer meets afterward. A draw counts once even if it separates many pairs. F₂ also requires one survivor of the first draw's fresh six and one older distinction, in the same part before draw two. Every eligible name is equally likely and then its legal partner is equally likely. An unordered pair in a part of size *s*, with *N* eligible names in the whole pattern, has exact weight 2/[N(s−1)]. All parts and competing draws contribute to the denominator.

| Preparation | Part sizes at 18 | First pairs | First pairs causing separation | P(E₁) | P(E₂) | P(E₁ and E₂) | P(F₂) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| AA | 42, 22, 16 | 1,212 | 720 | 18/41 | 3551976/10528595 | 3157514/31585785 | 1851/15785 |
| AB | 30, 22, 16, 12 | 852 | 324 | 81/290 | 2169/11165 | 0 | 1251/44660 |
| BA | 30, 22, 16, 12 | 852 | 324 | 81/290 | 2169/11165 | 0 | 1251/44660 |
| BB | 22, 16, 12, 12, 12, 6 | 564 | 0 | 0 | 0 | 0 | 0 |

The first-draw counts and chances agree with all four preliminary numbers. The exact joint table for E₁ and E₂ is saved, as is P(E₁ and F₂), which is 3716/47355 in AA and zero in the other three. With sign convention AA − AB − BA + BB, the mixed differences for E₁, E₂ and F₂ are −711/5945, −48978/957145 and 5097/83230, respectively. The four starts have three different part-size lists. [Complete counts and draw weights](results.json)

## Same permitted pairs after two legal rivals

In AA, choose between first payments `(21,33)` and `(21,50)`. Both are legal with weight 1/1640 each and both separate old survivors on their own draw. Each leaves parts of sizes 34, 22, 16, 6 and 6. To match the entire menu from the first outcome to the second, send 50 to 33, exchange 39–44 with 105–110 in increasing order and fix every other available distinction. In particular the first draw's six 117–122 is fixed.

| First payment | Second pairs in the 34-name part | Second pairs causing separation | Conditional chance of each event |
| --- | ---: | ---: | ---: |
| (21,33) | 561 | 360 | 20/77 |
| (21,50) | 561 | 300 | 50/231 |

Every qualifying draw is in the 34-name part, with individual weight 2/(84 × 33). The remaining 381 draws have zero separation and keep their full weight. The conditional difference is 10/231 even though the entire current offer menu matches.

Take the identical next payment `(22,34)` in both outcomes. The meeting `(117,105)` in the first outcome and its match `(117,39)` in the second were both allowed before that payment. After it the first remains allowed and the second is lost. Another comparison fixes the meeting `(117,34)` in both outcomes and applies matched payments `(22,105)` and `(22,39)`, again preserving the meeting only in the first outcome. These are specific legal draws confirming the direction of the effect on particular names. The probability calculation includes every draw. [Primitive Boolean replay and exact conditional counts](equal_menu.json)

## Same two rival choices in all four preparations

First payments `(22,23)` and `(22,27)` share 22, are legal in every preparation and keep the same physical names. The probabilities below count all legal second draws. The first probability in each row is the weight of each of the two named first draws, under the unrestricted weighting.

| Preparation | Each first pair's weight | F₂ given (22,23) | F₂ given (22,27) | First payment `(22,23)` and F₂ |
| --- | ---: | ---: | ---: | ---: |
| AA | 1/1640 | 16/35 | 0 | 2/7175 |
| AB | 1/1160 | 10/33 | 0 | 1/3828 |
| BA | 1/440 | 0 | 0 | 0 |
| BB | 1/440 | 0 | 0 | 0 |

The first contribution changes the gap with the second fixed at either A or B. The second changes it with the first fixed at A. The mixed difference of the conditional gap is 178/1155. When both draws are unrestricted, the mixed difference of the weight of these two named paths with F₂ is 481/27465900. The two rivals leave matching post-first sizes in BA and BB, where the fresh–old gap is zero. This four-preparation contrast includes changes of part sizes in AA and AB. [Independent primitive check](named_panel.json)

The saved history's product payment `(50,105)` is legal in AA, AB and BA. Its legal rival `(50,100)` is also legal in BB. In AA the two choices give conditional overall separation chances 36/161 and 4/9 and conditional fresh–old separation chances zero and 4/9. In AB and BA the two sets of chances are zero and 2/7. In BB the product has zero draw mass, so it has no conditional second chance. The rival gives zero. [Named controls with unconditional weights](results.json)

The four tapes have 564 first pairs legal in every preparation under the saved correspondence. The census also checked each first pair that is shared by any two preparations. For those pairs, equal post-first sizes always gave equal second-draw chances for both E₂ and F₂ in this panel. The 7,620 shared-payer rivals with matching post-first sizes in every preparation have zero mixed gap in F₂. The two legal rivals in AA give a same-menu effect independently of that four-preparation restriction. [Matched comparisons](results.json)

## Exact counting and independent verification

Every available distinction appears in its issuing knot alone. Swapping two still available names issued by the same knot is a permutation of that knot’s places and fixes all previous payments. It preserves the whole relation and the next payment law. In one part, payers from two issuing knots with *u* and *v* surviving names give *uv* unordered pairs. Two payers from the same issuing knot give *u(u−1)/2* pairs. This remains true after the first draw, when the fresh six becomes its own issuing group and the chosen payers are excluded from use. The event markers follow the same permutation, including which survivors were issued at the first draw. The census thus covers every named draw with its exact weight using one representative per pair class. The weights sum to one at every full first and second draw.

The 165 first classes and 7,142 second classes represent 3,480 legal first pairs and 3,082,320 ordered paths of two legal unordered draws across the four preparations. At every replayed cutoff and on every representative the incremental exact relation calculation and the physical incidence calculation gave identical named parts. A second run that used the opposite representative in each class reproduced every count vector and every named-control probability. For the equal-menu witness and common named rivals a separate check started with the primitive eight-name constraint, conjoined each actual knot and quantified its spent names using a Boolean decision diagram. Two-flip queries recovered the parts and the future separation counts directly. [Full census](census.py), [Primitive check](equal_menu.py)

The pilot checked 6 first and 276 second classes in 0.09 seconds. The complete census and primitive checks each used a 1 GiB virtual-memory cap and completed in seconds. Reproduce from the repository root with output paths that do not already hold a census.

```sh
ulimit -v 1048576
python3 -B research/CHANGING-ODDS-20261214-001/survey/census.py --output /tmp/changing-odds-survey.json
python3 -B research/CHANGING-ODDS-20261214-001/survey/equal_menu.py
python3 -B research/CHANGING-ODDS-20261214-001/survey/equal_menu.py --named-panel
```

All causal comparisons here start from selected finite histories and use a named legal intervention at one draw. The unrestricted figures average every outcome after the selected prefixes or the stated first payments. The measured event is invariant under renaming. The result establishes an effect through one actual further birth and leaves indefinite renewal open.
