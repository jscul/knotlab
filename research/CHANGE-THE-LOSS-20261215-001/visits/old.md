# What the four older names cost under free choices

[Finite tests](../reach/proof.md) · [Calculation](old.py) · [The earlier race](../../AFTER-RESET-20261214-001/fourth/proof.md#price-the-unique-candidate)

Take any actual loss in a whole part of size \(s\). Count **all distinct direct successors** after its six have paid for which the two payers and the two names of a restored meeting were all available before the source. This time the physical timeline matters. Include the entire drawing, all rival comparisons, every wait and selection in hindsight.

If \(r\) of the source's \(s-2\) survivors remain when its last issued name pays, the count is zero at \(r<5\). Each successful change spent at least one other original name that cannot have paid since, nor be one of the four. For \(r\ge5\) the count is at most
\[
                     \lfloor(r-1)/3\rfloor .
\]
In each actual part holding \(a\) such survivors give it \((a-1)_+\) units. Their sum cannot increase. A qualifying payment spends two and sends two further old names to different parts, so costs at least three. Later removal of a whole part gives nothing back. The [one-name chance](../../AFTER-RESET-20261214-001/fourth/proof.md#price-the-unique-candidate) of lasting through all six is at most \(1/4\). Thus the mean is at most \((s-2)/12\) without a size cutoff.

## Price before spending

Track \(r,k\) unspent old and issue slots. Set \(V(r,0)\) to the preceding bound, with \(V(r,k)=0\) for \(r<5\). Multiply draw probabilities by total population. Write \(a,d,c\) for the resulting rates of old–old, issue–issue and old–issue payments. Then
\[
 0\le a\le2\lfloor r/2\rfloor,\quad 0\le d\le2\lfloor k/2\rfloor,\quad
 0\le c\le\min(2r-2a,2k-2d).
\]
Each name has rate two. If the marked count is odd, some even part has an odd number \(i\) of these names and at least one other. Their crossing rate there is \(2i(s'-i)/(s'-1)\ge2\) in part size \(s'\). This proves the rounded bounds.

At \(k>0\) maximize over these rates
\[
 {aV(r-2,k)+dV(r,k-2)+cV(r-1,k-1)+(2r-2a-c)V(r-1,k)+(2k-2d-c)V(r,k-1)
    \over 2r+2k-a-d-c}.
\]
Ignore zero-rate terms. The denominator is the total hit rate. This dominates a single service, including no hit at unchanged price. Iterate to a finite horizon, then increase the horizon. For fixed \(c\) the fraction takes its maximum at endpoints in each of \(a,d\). After substitution it is a ratio of affine functions between the only possible breakpoints, zero, two and the upper endpoint. The code checks these and every even interior value. In particular the maximum may be a physically unavailable combination.

| Acting names | Upper mean \(V(s-2,6)\), rounded up |
| --- | --- |
| 10 | 0.217749 |
| 12 | 0.361292 |
| 14 | 0.511323 |
| 16 | 0.670569 |
| 18 | 0.832637 |
| 20 | 0.995684 |
| 22 | 1.161489 |

Hence from one loss any line using just such links and paying its sources in at most twenty names has probability at most \(0.995684^l\) of reaching length \(l\). Sum over every actual prefix to a counted child and reapply the bound there. Count each child of that source once even if several rivals work. The estimate fails to decide 22. Changing to a different legal continuation on which four old names are unnecessary cannot be used to price the original history.

Run [old.py](old.py) with argument 42. Under a 512 MiB address-space cap the eight-name timing was 0.01 seconds, leaving ample room for the linear number of rows at the fixed six columns. The full exact calculation took 0.02 seconds. [Independent price check](../audits/old.md).
