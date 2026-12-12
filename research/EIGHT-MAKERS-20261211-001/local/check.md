# Local projection and draw checks

The [frozen law](../instrument.md) writes eight-name knots, consuming two available names and introducing six. A physical word is allowed at odd weight and at weights zero and eight. The local comparisons use the [proposed identities](../proof/identities.md). The computed relations are the exact sets of missing words on the new available list.

## Exact projections

The literal checker forms the old missing set under each of the four input assignments. Independently, for every one of the 64 fresh words it lists the input assignments allowed by the written primitive. A new word is missing exactly when each listed input assignment is missing on the old list. A plain loop over individual assignments checked this implementation on all 512 proposed words of a small control.

The main run exhausts all 278 predicates on zero through three untracked names, including empty and constant predicates, and tests both old total parities. A choice of tracked names within a mixed group is symmetric. The crossed groups are taken up to exchanging their sizes. In each generic check the participating groups range over sizes three through six, with and without a third untouched group of size three. When one or both consumed names are untracked, every relevant choice of their names is tested separately because the predicate may distinguish them.

| Generic local choice | Exact new missing sets | Trials with a free new list |
| --- | ---: | ---: |
| Cross two tracked groups | 11,120 | 160 |
| Use a tracked name and an untracked name | 12,864 | 4,224 |
| Use two names within a tracked group | 4,448 | 64 |
| Use two untracked names | 6,272 | 2,400 |
| **Total** | **34,704** | **6,848** |

Every word set agrees with the proposed identities. On 5,448 actual comparisons one mixed pair separates. On 1,096 two pairs separate. For each output and each such pair, the two letters always differ, and exchanging them preserves the missing set while fixing everything else. This verifies the exact product with the pair's two alternatives on the tested words. Another 552 exact checks start from arbitrary parity-fixed missing sets on two through four names and verify the restart identity with a new mixed six and a condition on the survivors.

### Special six and four

The special state has a mixed six `U`, a four-name group `R`, an arbitrary predicate `B` on `z`, and old total parity `h`. Its extra condition is that `R` is mixed or `U` has even parity. The independent literal comparison tested 6,452 new word sets, including all six kinds of local action below.

| Local choice | Exact checks | Remaining condition beyond `B` and the new total parity |
| --- | ---: | --- |
| `U` with `R` | 556 | Mixed five from `U`. The triple left from `R` is mixed or the parity of `z` is `h`. |
| `U` with one name of `z` | 1,608 | Mixed five from `U`. All four of `R` are mixed. Both values of the consumed `z` name satisfy `B`. |
| `R` with one name of `z` | 1,608 | Mixed `U`. The triple left from `R` is mixed or `U` is even. Both values of the consumed `z` name satisfy `B`. |
| Two within `U` | 556 | The remainder of `U` is mixed unless the fresh parity is even. `R` is mixed or the old parity of `U` is even. |
| Two within `R` | 556 | Mixed `U`. If `U` is odd and the fresh parity is odd, the remaining pair in `R` is mixed. |
| Two in `z` | 1,568 | The `U,R` condition survives with `B` updated by the two-completion test. |

The fresh six is mixed in every row. For the `U`–`R` choice, if the remaining triple is constant, precisely one of the old completions makes all four letters of `R` constant. In that completion `R` is even, so the old total gives `p(U)=h+p(z)`. The extra test needs `p(U)=0`, yielding `p(z)=h`. For a mixed triple both completions leave `R` mixed. This holds for a triple of zeros and for a triple of ones.

## Exact conditional weights at the next draw

Let $T=U\cup R$. Count a touch when at least one chosen name belongs to $T$. Designate a touch favorable when it uses one name from `U` and one from either `R` or `z`. Compare the two full-support weightings in the frozen instrument.

All 45 pairs within $T$ are offered. For a name of `z`, having both values in `B` **at the same setting of its other names** is necessary for a touch. It is also sufficient with every name of $T$. For a hit on `R`, choose its remaining triple mixed and take `U` mixed. For a hit on `U`, choose its remaining five and `R` mixed. Either choice allows the two old completions at the required parity. The pairs within `z` come from the two-letter changes in `B`. These statements match all **548** full literal menus for nonempty `B` and both old signs.

Write $m$ for the number of names in `z` with a one-letter change in `B`. For one of those names $i$, let $d_i$ be its whole legal degree, and let $S=\sum_i 1/d_i$. Under uniform unordered pairs the exact favorable share of touches is

\[
\frac{24+6m}{45+10m}.
\]

Under a uniform first name and then a uniform partner, a pair has unnormalized weight $1/d_x+1/d_y$. Every one of the ten inside names contributes its full first-choice mass to a touch. From the six `U` names, $4+m$ of $9+m$ partners are favorable. From the four `R` names, six of $9+m$ partners are favorable. From outside name $i$, ten of $d_i$ partners give a touch, with six favorable. The exact conditional share is

\[
\frac{(48+6m)/(9+m)+6S}{10+10S}
=\frac35-\frac{3}{5(9+m)(1+S)}.
\]

Both shares have sharp lower bound **8/15**. For pair-first the expression increases in $m$. For name-first, $(9+m)(1+S)\ge9$. Equality in both occurs at $m=0$, including the ten-name state obtained by taking an internal hit of the six produced by spending a separated mixed pair. The exact formulas concern the current conditional draw. A conclusion about an eventual hit needs the separate argument about the intervening draws.

For the generic tracked description let $g$ be the number of tracked names and $I=\sum_j\binom{|G_j|}{2}$. A touch is unfavorable when both names lie within one tracked group. Its exact conditional share is

\[
\frac{I}{\binom g2+gm}\quad\text{and}\quad
\frac{2I}{g(g-1+m)(1+S)}
\]

in the two weightings. Because $2I\le5g$, the respective bounds are $5/(g-1+2m)$ and $5/(g-1+m)$. The checked two-group example with two sixes and $m=0$ attains $5/11$ in both. Exact rational sums over the symmetry-derived menus agree in all 9,316 group-size and predicate controls.

## Simplifications that fail

- **Require every triple left by a `U`–`R` move to be mixed.** With no `z` names, old parity zero, and the first name spent in each of `U,R`, the survivor word `11000 000` followed by fresh `100000` is literally missing. Requiring the triple mixed would incorrectly release it.
- **Allow every constant triple.** With no `z` names and old parity one, the survivor word `10000 000` followed by fresh `100000` is literally allowed. Ignoring the parity caveat would wrongly exclude it.
- **Require a mixed remainder after a within-group choice.** In a mixed three-name group of total parity zero, consume the first two names. The remaining letter `1` with fresh `110000` is missing. The single remaining name cannot be mixed, and the fresh parity is even.
- **Use separate marginals of `B`.** For `B={00,11}`, both names individually take both letters. Neither can change singly, while the two-letter change remains available. The menu on the tracked names gains no outside partner.
- **Use the same conditional weighting whenever the legal choices agree.** On three untracked names, `B={000,100,110,001}` gives $m=3$. Its pair-first favorable share is 14/25, and its name-first share is 468/835. With `B={000,100,010,001}`, $m$ is still three and pair-first stays 14/25, while all degrees now agree and name-first also gives 14/25. The name-first share depends on the outside partner counts.

## Reproduce

The [typed exact results](results.json) contain the counterexample words and degree lists. The one-name pilot took 0.05 seconds. The two-name pilot took 0.16 seconds. The full check took 2.87 seconds and peaked at 21,072 KiB under a 384 MiB address-space cap.

```sh
prlimit --as=402653184 python3 -B research/EIGHT-MAKERS-20261211-001/local/check.py --max-bad 1
prlimit --as=402653184 python3 -B research/EIGHT-MAKERS-20261211-001/local/check.py --max-bad 3 \
  --output research/EIGHT-MAKERS-20261211-001/local/results.json
```

The finite checks cover the local formulas and the stated weights on tested menus. The product-split controls concern missing words. Whole physical histories and the recurrence arguments are assessed in their respective records.
