# Direct controls for the block messages and degree bounds

The block messages agree with independent enumeration on arbitrary small K2 tables and with physical E8 projection on seven legal prefixes and all 1,554 proposed writes from them. The algebra controls verify exact characteristic-two static degrees 9, 10, and 11 on the selected E8 histories of 9, 21, and 45 knots.

## Arbitrary tables and physical interfaces

One implementation finds the blocks by depth-first search on the holder graph and restores every individual shared name to its block. It builds each holder's table of forbidden parity products and passes two integer totals per incidence. The independent route enumerates every complete assignment to the physical names. At each visible word the script also enumerates all incidence labels, which checks uniqueness separately from aggregated counts. The local signature tables built from allowed rows agree with those built by counting explicitly forbidden rows in each signature.

The script checks 60 generated connected fixtures on five fixed shapes, including a singleton, bridges, a closed parallel block, and two blocks sharing a holder. It compares 1,452 visible words, including 89 missing words, and 300 partial pin settings with and without product weights. Thirty local tables forbid words of both parities. On missing words, 336 literal projections of the outward components give exactly the parity class marked by the unique certificate.

The named example with two parallel shared names and a bridge gives exactly `001,111` as missing words on `(a,b,c)`. After the specified even-parity write using `(a,b)`, the missing words on `(c,t,u)` are `100,111`. Both projected relations pass K1–K3 in `knotlab`. The test also covers 17 choices of pins on shared names, including pins that disconnect the remaining physical names. [Formulas and example](../messages/proof.md)

All 256 pairs of two-letter truth tables on a bridge contribute 1,024 visible cases. For the 49 pairs where both local tables satisfy K2 the certificates agree with literal feasibility, uniquely for every missing word. Across the full collection, 128 visible cases are missing with no certificate and 64 have two certificates. For example, let the first holder demand `a=1` on `(a,x)` and let the other holder allow all words on `(b,x)`. The word `ab=00` is missing and has no certificate. If the second holder instead demands `b=1`, the same missing word has two certificates. No accepted certificate on these tables corresponds to a possible word.

The separate single-exception test agrees with direct feasibility on 726 pinned words. It examines 1,520 proposed exceptional rows in the odd-charge cases. On missing words, direct physical enumeration verifies that 28 failing component assignments still have no solution when their own exceptions are allowed. One explicit proposed exception fails in both branches of a three-holder chain. Another control pins all names of a three-knot E8 chain to zero, leaving three disconnected singletons, each requiring its own exception.

## E8 menus and what is counted

At every prefix, the literal route projects the physical conjunction by eliminating names used twice. For each unordered pair of available names, it appends the specified new E8 relation and eliminates those two input names. The result directly gives the number of missing words after the proposed write. Each test also checks that the projection is nonempty and contains the whole parity class with the parity of the new knot count. The latter gives the erasure condition. The test agrees with the block messages on the exact count for each write and therefore on whether the pair is offered.

| Written knots | Available names | Current missing words | Proposed pairs tested | Offered pairs |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 8 | 126 | 28 | 28 |
| 2 | 12 | 1,920 | 66 | 66 |
| 3 | 16 | 27,900 | 120 | 120 |
| 4 | 20 | 376,704 | 190 | 190 |
| 5 | 24 | 4,289,904 | 276 | 276 |
| 6 | 28 | 29,552,640 | 378 | 278 |
| 7 | 32 | 443,289,600 | 496 | 292 |

This gives 1,645 exact E8 projection and count comparisons, comprising seven base rosters, 1,554 pair trials, and 84 partially pinned readings. Of the pair trials, 324 use one maker and 1,230 use different makers. There are 304 refusals. The written path first releases `(6,7)` and `(12,13)` as separately offered pairs, refuses a cross such as `(6,12)`, and then spends `(6,7)`.

Each missing count concerns distinct visible assignments. To see what is measured by a completion count, take the two-knot roster joined on `(0,1)`. With all available names zero there are three physical completions. With just names `2` and `8` set to one there are two, and with just name `2` set to one there is one. All three words are possible. Each is counted once in the number of possible visible words.

## Polynomial identities on the physical names

On the pinned parallel/bridge example and a pinned seven-knot E8 example, the balanced construction gives identities of degrees three and eight. The stated bound in those examples is five and twelve. The checks expand the actual forbidden-tuple indicators. Exterior multipliers are specialized to the corresponding local tuple and made multilinear before multiplying by that indicator. The resulting ordinary multilinear polynomials sum exactly to one over the two-element field. Literal enumeration verifies that every single-holder omission with the same exterior pins is completable in these two examples.

For the sharp E8 examples, the checked upper identities use the separate recursive construction on the binary core with auxiliary leaves. The independent lower test evaluates original products on the indicated test assignments, omitting the all-ones choice of the auxiliary test bits. The sum of evaluations of one is one in the two-element field. This functional annihilates every original forbidden indicator multiple through the degree immediately below the upper identity. Products whose corner vanishes at all test assignments are excluded from the explicit product count. [Algebraic construction](../algebra/proof.md)

| Core height | Knots | Internals permitting both constant tuples locally | Identity degree | Products explicitly checked by the lower test |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 9 | 2 | 9 | 2 |
| 3 | 21 | 6 | 10 | 132 |
| 4 | 45 | 14 | 11 | 25,928 |

These controls use fixed finite cases. They measure no probabilities of histories or asymptotic rates.

## Replay

```bash
prlimit --as=402653184 python3 -B research/ODD-EXCEPTIONS-20261211-001/controls/check.py --pilot
prlimit --as=402653184 python3 -B research/ODD-EXCEPTIONS-20261211-001/controls/check.py --output research/ODD-EXCEPTIONS-20261211-001/controls/results.json
```

The capped pilot took 0.64 seconds and 18,564 KiB of peak resident memory. The full replay took 2.53 seconds and 23,288 KiB. [Exact results](results.json) · [Block messages](messages.py) · [Algebra checks](algebra_check.py)
