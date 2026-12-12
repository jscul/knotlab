# Physical controls for the sign identity and violation queries

The sign identity checks coefficient by coefficient on a nonparity K2 example and on a legal eight-place history with a locally allowed constant at its articulation. The replay expands the original forbidden-tuple indicators, charges ordinary square-axiom corrections, and verifies the translated Boolean identity. Separate query controls locate a fully exposed failed knot and skip the unused branch of a released split.

## Ordinary coefficients on the physical names

For each incidence with a block, the replay deletes the holder and obtains the parity class attainable in its outward part by direct physical enumeration. These classes give the block labels. Expanding at a holder gives precisely the sum of the original forbidden indicators for the indicated product of parity classes. The centroid construction is then expanded in the physical sign variables. It uses the block selector \(z_i\prod_{j<i}u_j\) and the holder selector \((1-z_i)\prod_{j<i}z_j\), with \(z_i=(1-u_i)/2\). [Block labels and original tuple indicators](../../ODD-EXCEPTIONS-20261211-001/messages/proof.md)

The nonparity example has one doubled connection on names `3,4` and a single connection on name `5`. One unpinned local table forbids words of both total parities. All three tables have K2. The specified exterior word has no completion, and flipping one specified exterior bit gives two. Put \(P=s_3s_4\), \(F=(1+P)/2\), \(A=1-F\), and \(C=(1+s_5)/2\). Before using the square axioms the centroid sum of original tuple multiples is

\[
S=F(1-C)+A^2+FC^2.
\]

The exact ordinary identity verified over the rationals is

\[
1=S-\tfrac14\big((s_3^2-1)s_4^2+(s_4^2-1)+F(s_5^2-1)\big).
\]

The square corrections have four expanded multiplier monomials in total. The script checks the coefficient dictionary against this explicit formula and verifies that the uncorrected sum differs from one as an ordinary polynomial. It substitutes \(s_e=1-2x_e\), builds each Boolean indicator directly from its tuple, and uses \(s_e^2-1=4(x_e^2-x_e)\). The translated identity is again exactly one. The coefficients in these identities have denominators that are powers of two, so the identities also hold over fields of odd characteristic.

In the eight-place record, the seed supplies a pair each to two later knots. The four loose seed letters are zero. Each later knot has six loose letters pinned at weight two, which forces its incoming pair mixed. The all-zero seed tuple is locally permitted, yet it fails both other parts. All 16 assignments to the shared names fail somewhere. Flipping one loose seed letter restores four full completions. Omitting any holder makes the stated word possible in both small records.

| Record | Original indicator multiples | Raw sign tuple-multiplier terms | Sign square-axiom multiplier terms | Translated Boolean tuple-multiplier terms | Boolean axiom multiplier terms | Raw degree | Specialized ordinary degree |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Nonparity K2 | 5 | 10 | 4 | 16 | 8 | 4 | 3 |
| Three-knot E8 | 8 | 16 | 6 | 36 | 16 | 6 | 4 |

The specialized method first substitutes the corner signs into each indicator multiplier and then reduces powers of the exterior names. The multiplier and its indicator then use disjoint names, so the resulting sum is an ordinary multilinear identity without additional square-axiom multiples. This version is also checked exactly on both small records. [Coefficient data](results.json)

## What a long sign monomial expands to

In each growing control, form a chain of doubled births and close it with one physical knot taking one name from each end. The completed record gives one block. Mixed exterior pins remove both constants at every holder and make the all-odd equations inconsistent. The replay checks that all physical prefixes are legal and the final word is missing. It builds the sparse, specialized sign identity for each of two orders in the block selector. Each nonzero multiplier is a single sign monomial. A product on \(t\) distinct signs expands to exactly \(2^t\) Boolean monomials, one per subset. The first two sizes also expand the Boolean multipliers explicitly to verify the count.

| Knots | Sign multiplier occurrences in either order | Boolean occurrences in physical order | Boolean occurrences with even indices first | Largest sign support with even indices first |
| ---: | ---: | ---: | ---: | ---: |
| 4 | 18 | 30 | 70 | 3 |
| 6 | 34 | 62 | 1,126 | 7 |
| 8 | 50 | 94 | 18,022 | 11 |
| 10 | 66 | 126 | 288,358 | 15 |

The growth in the last column depends on the selector order. The chronological choice gives another identity with small Boolean multipliers for these same words. The comparison measures the cost of expanding the specified identities.

## Chronological queries

The replay reads the exact offered pairs from the physical projection at each prefix. A birth attaches to the preceding birth that created its active menu. The unaffected menus retain both their names and their missing relations, and the new menus partition the names inherited by the acting part. After reading a visited row, the search tests the child parts with its already known names and the exterior pins fixed. It tests parity and checks for a single compatible exception in each component with inconsistent parity. It follows one impossible child. Each tested feasibility decision is independently compared with literal assignment enumeration.

The three-knot articulation passes on all 16 hidden assignments, including the one in which the search must continue after accepting the constant seed tuple. In the eight-knot record, the menu separates into sizes two, two and 24 before the two pairs are spent. All 16,384 hidden assignments return a failed full tuple, and each of the two released branches is the selected child for some assignment. The ten-knot extension spends another pair in each branch. It checks all 16,384 assignments of the first 14 hidden names with names `39,40,45,46` set to zero. When the search reaches a deeper failure on either side, it reads the two names in that branch and leaves the two hidden names of the other branch unread. In all three controls the traversal follows increasing birth indices, repeats no query and reads the whole failed tuple. The 6,197 distinct child feasibility contexts match the literal counter. The replay measures these finite routes. The running-time and growth bounds require the separate proof.

## Replay

```bash
prlimit --as=536870912 -- .venv/bin/python -B research/ARITHMETIC-SIZE-20261211-001/controls/check.py --pilot
prlimit --as=536870912 -- .venv/bin/python -B research/ARITHMETIC-SIZE-20261211-001/controls/check.py --output research/ARITHMETIC-SIZE-20261211-001/controls/results.json
```

The [identity code](identities.py) keeps repeated powers until an explicit reduction step. The [query replay](query_control.py) builds the menu ancestry from the earlier exact pair checker. The pilot took 0.05 seconds and used 17,120 KiB of peak resident memory. The full replay took 2.68 seconds and used 33,140 KiB.
