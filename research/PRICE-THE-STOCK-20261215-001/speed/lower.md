# Matching rates over the whole history and shorter intervals

Use the definitions in [the upper bound](upper.md). The whole history admits order \(\log n\) links almost surely by the earlier [bounded-part construction](../../WHICH-SEPARATION-20261214-001/continued/consecutive.md). In that construction every source spends its six issued names before the next loss. No earlier payment can bypass the preceding source to save its watch. The new upper estimate removes the restriction on sizes even when earlier bypasses and incomplete spending are allowed. It follows that the maximum through rank \(n\) has order \(\log n\) with either convention. We can also compare shorter intervals without making a new guess about the allowed sizes.

**Claim.** Simultaneously for all sufficiently large \(n\) and \(0\le m\le n/2\), the bound (1) there is attained to absolute constant factors, even with those stronger spending and shortcut controls. The corresponding order holds if the last half is replaced by any fixed positive remaining fraction, with constants allowed to depend on the fraction. We do not assert a common leading coefficient with those stronger controls. The sharp coefficient [one for a fixed ratio of ranks](sharp.md) uses faster examples with names still to be paid.

## Compressing a checked turnover

Begin with an actual independent even mixed six. Use the [earlier repeat](../../WHICH-SEPARATION-20261214-001/continued/consecutive.md#one-return), including its initialization to exclude older changes. It takes one opening and \(d+1\) further rounds for \(d\) links. In each round at most 13 services are required, and at most 110 names are under timing requirements from this family, even while clearing a previous spare. All others continue freely. Allow a duration \(h\le1\) per round in the independent family clock representation of the given law. The chance of the designated service alone in one thirteenth of that duration is at least \(2he^{-110/13}/(13\cdot109)\), since each required unordered pair has rate at least \(2/109\). The same lower bound covers an empty requirement of idleness. Thus the conditional price from the six is at least
\[
                       (c h)^{13(d+2)}                                \tag{1}
\]
for a fixed \(c>0\), even after pricing every required preparation and expenditure. Logical tests use the common later inputs however fast the clock. This is a lower bound on a word of the unaltered drawing. There is no externally accelerated birth.

## A single estimate for all large intervals

Use ranks \(r_i=\lfloor q^i\rfloor\) with \(1<q<\sqrt 2\), and all pairs \(r_i<r_j\) with \(j/3\le i<j\). Put \(T'=\log(r_j/r_i)\), \(z=\log r_j\), \(b=\log(1+z/(1+T'))\) and set
\[
                  d=\lfloor c_0 z/b\rfloor,\qquad
                  h=\min(1,T'/[8(d+2)]) .
\]
Here \(T'\) is bounded below by a positive constant for large ranks and above by \(z\), hence \(b\) is bounded below. We have \(1+\log(1/h)\le C_q b\) uniformly for \(c_0\le1\). Indeed \((d+2)/T'\le C_q(1+z/(1+T'))\). Choosing \(c_0>0\) small enough, (1) is at least \(r_j^{-1/5}\) eventually, including \(d+2\) in the exponent. The paid duration is at most \(T'/8\).

The [independent six supply](../../WHICH-SEPARATION-20261214-001/free/supply.md) gives linearly many independent whole starts at \(r_i\), almost surely eventually. Separate trials in these real families have independent clocks conditional on that cut. Given the supply, failure of all has probability at most \(\exp(-c' r_i r_j^{-1/5})\). The total elapsed time from \(r_i\) to \(r_j\) has mean \(T'/4+O(1/r_i)\) and variance \(O(1/r_i)\), by independence of its exponential holding times of rates \(8+4l\) at ranks \(l\). Failure to have \(T'/8\) time costs \(O_q(1/r_i)\) without conditioning on any outcome of the family tests. Both errors are summable over all the indicated pairs, since at most \(j\) starting ranks are tested per \(j\). No claim that trials remain independent after fixing global service counts is needed.

For \((m,n]\) in the claim use the first mesh point at or above \(\max(m,\sqrt n)\) and the last at or below \(n\). They are distinct eventually, and \(i\ge j/3\). Their log ratio is comparable to \(\log((n+2)/(m+2))\) uniformly, since two factors of \(q\) at worst are lost and \(q^2<2\). The logarithmic rates in the claim thus differ by at most a constant factor. For a smaller remaining fraction, make \(q\) closer to one. This supplies one history with the stated long finite examples **somewhere in each interval**. It does not turn the different beginnings into one infinite line. The [other fast family](stock.md) pays at most any fixed reciprocal allowance and establishes a sharper coefficient for its separate test.
