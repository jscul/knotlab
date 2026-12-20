# Which product stays can carry an answer

**Standard statement.** Independent binary switches can be encoded by membership in one continuing factor of a growing relation. After specifying that factorization and each total, no further log density loss is required. At one common total the same construction costs exactly m log₂(31/15) bits on actual words. The two histories at one switch agree up to a permutation. After one externally prescribed asymmetric continuation, even identical lists of group sizes in each factor allow a different invariant transition probability.

**Nearest results.** [The separation rule](../../../research/EIGHT-MAKERS-20261211-001/proof/identities.md#separated-choices) and [complete menus](../../../research/MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus) identify independent factors. [The matched cost bound](../../PRODUCT-REUSE-20261219-001B/PRODUCT-REUSE-20261219-001B-P001_capacity/proof.md) counts what can be retained at a common reference before complete replacement. Here charging for a partition is the difference between interesting storage and a zero cost. No claim of external priority.

## How to price a separated part

Work with missing words. Use disjoint groups required to mix and free singletons, each within a single part. First count independently before imposing any totals. Let p_i be the chance of the required total within part i and p the chance of their combined total. Let D_i be the deficit in that part given its total. Then exactly

    D_whole = sum D_i + log₂(p / product p_i).

Indeed the independent count is common to numerator and denominator. H is a product of the actual parts. This identity does not charge for writing a name. It counts how many words the prescribed extra totals exclude. A mixed opposed pair already has the indicated parity and costs nothing extra. An issued mixed six required even contributes a factor 30/62. Where the reserve keeps both totals fair this costs log₂(31/15) bits. Giving each part its own total and membership removes precisely the displayed second term from the cost. It may also tell the past. Ignoring the separate part preserves the specified continuing part's conditional local draws. The whole draw still weights each part by its number of living names.

## First comparison, all children of the same six

Stop the [six-slot construction](../../PRODUCT-REUSE-20261219-001A/PRODUCT-REUSE-20261219-001A-P001_products/proof.md#exact-alternatives) after the matching X,Y,Z at even entrance. On Copy, before the A double the two B with C crosses force A even. Otherwise a reversal could restore 111. The B and C remainders have to mix, leaving their two mixed fours and Y,Z of odd combined total. In the even A, its double gives a mixed four and a mixed six of odd total. The same calculation separates C on Clear, interchanging the roles. Thus the parts have sizes ten and twenty in both histories. For example a remaining A can meet a remaining B exactly on Clear. Each part is pure mixed groups at its stated total. Swapping the affected groups and issues identifies the two unmarked tables. At a single even total the fraction retained is p₁ p₂ / p with

    p₁ = (1−1/217)/2,  p₂ = (1−1/217²)/2,  p = (1+1/217³)/2.

These follow because the difference between even and odd proportions of a mixed four is −1/7 and of a mixed six −1/31. The earlier entrance already supplied a fixed parity.

## Many answers in the membership of one continuing part

Use one seed. After a single birth there are two mixed sixes of odd combined total. Pay three disjoint pairs between the two groups. Two mixed triples remain, and three new mixed sixes join them, all coupled only through the total. Repeating this operation on two fresh sixes raises the stock of triples by two and the stock of sixes by one. All are in one complete part. After m repetitions use m disjoint triples A and m separate sixes C. Keep another triple as a reserve. At each choice pay one of these alternatives on the same four names.

| Matching | First issue F | Second issue G |
|---|---|---|
| First leaves | A1 A2 | A3 C1 |
| Second leaves | A1 C1 | A3 A2 |

Within a triple the paid pair cannot be equal because one orientation would match the third letter. Thus F in the first row is a separate mixed even six. A3 stays free subject to the total. Its cross requires C's five survivors mixed. G joins the continuing part as an unrestricted mixed six. On the other row the first cross leaves an opposed pair in A and requires the C remainder mixed. The opposed pair pays for G, a separate mixed even six. F remains. All suffixes operate on disjoint names and preserve the untouched groups. Every history pays. Omitting the final payment on the second row leaves the already opposed pair and avoids the extra cost of its fresh fixed-even six. It changes the available names. These omissions do not enter the matched count.

The m questions “can the first issue in this choice meet this specified reserve name?” retrieve all m bits by legal permissions. The reserve and all first issues have identical identities throughout the comparison. At a positive answer the price of the particular pair is 2/[N(s−1)], with N=12+20m living names and s=N−6m in the continuing part. On the other history that price is zero. Prescribing individual trials is different from making them all in succession. With additional separate reserve groups the positive trials can also be executed on disjoint names. Every arm has the same sizes and the same group types.

The reserve triple leaves its parity fair. The fraction retained on one overall total is exactly (15/31)^m. All other costs given each separate total are zero. Exchanging F with G at each reversed choice matches the whole unmarked tables. On the common surviving names of the large part after both outputs of each choice are omitted, there is no further distinguishing restriction. The names of the other outputs alive in that part **are** the stored answers. This does not evade the cost bound on a fixed set of counted names.

## From a supplied question to a free draw

Take m=1. On F pay a double, then cross one remaining original with one new name. On G pay two original doubles. This is one common suffix on named roles. It treats the two issues differently. Before this suffix every permutation-invariant free statistic agrees. At its end the whole roster has the same holder sizes in the two histories. The released part has size 14 either way. The other part has size 34. The local sizes *inside* the smaller part can differ. We remove that advantage below.

For either issue of entrance sign h, the double then cross leaves a triple R, a five X and a six U of combined sign h. X,U must mix. R must mix at h=0 and is free at h=1. Indeed a constant R can conflict with the original only in the orientation matching its three letters, and then the earlier new issue has parity 1+h. Two doubles leave a pair R and two mixed sixes X,U of combined sign h. The pair must be opposed or at least one of X,U even. The respective counts at h=0,1 are 5580,7440 and 5640,7688. Both entrance signs of a continuing issue are equally represented on the outside reserve, so its full part's word count also differs after dropping the other part.

For the smaller part h=0. In the cross case 33 of 91 local pairs split it into 2 and 16 by crossing the triple with another group. After two doubles the corresponding 36 pairs cross the two sixes. This forces the old pair opposed. The whole prices are **11/104 and 3/26**, since that part is chosen with probability 14/48. The [finite verification](../../../research/PRODUCT-REUSE-20261219-001/prices.py) checks every possible payer pair in all local words and both orientations. [All resulting sizes](../../../research/PRODUCT-REUSE-20261219-001/prices.json). One case took 0.204 seconds, projecting below one second for both. Both took 0.525 seconds under 256 MiB.

## Stronger control with the same sizes inside each part

This challenge was devised after the preceding comparison. Give **both** F and G the double then cross. In each resulting X of five and U of six use their first two names each. On F pay X1 U1 and X2 U2, on G pay X1 X2 and U1 U2. Call the latest two issues Y,Z in each. The continuing and released parts now each receive the same sizes 3,3,4,6,6, in addition to the untouched outside groups of the continuing part. Names and payers are identical across histories. All these prescribed births pay. At each h the local total remains h and the R condition above still holds. Both Y,Z mix.

* On F the X triple and U four must mix by both orientations at the two crosses.
* On G the X triple must mix when Y is odd and the U four when Z is odd. These are the full conditions since an opposite paid pair already guarantees mixedness.

On the released part h=0. On the continuing part both entrance signs occur. Its remaining groups are the reserve triple, a mixed five and two mixed sixes coupled to this local description by total alone. Thus the parts have sizes 22 and 42 on both histories, for 64 eligible names. They really are complete. On F use mixed remainders and the total. On G choose Y,Z even where necessary, leaving all untoggled letters in the two old groups mixed. For a cross to the outside, a change of a single local letter is supported at both total signs by keeping each old group mixed. The reserve can fit either sign. Opposite letters cover all same-group trials. Distinct local groups are also distinct under single-letter exchanges, as checked at both the fixed and the open entrance.

The next unrestricted draw in the smaller part can release **two** opposed pairs at once. On F it does this for every one of the nine meetings between the two triples. On G there is no such pair of payers. Here are all 231 unordered local draws counted by the sizes of the independent parts immediately after the draw.

| Smaller part | 2, 2, 22 | 2, 24 | 6, 20 | 26 |
|---|---:|---:|---:|---:|
| F | 9 | 96 | 6 | 120 |
| G | 0 | 57 | 3 | 171 |

[Exhaustive word calculation](../../../research/PRODUCT-REUSE-20261219-001/same_sizes.py) · [counts](../../../research/PRODUCT-REUSE-20261219-001/same_sizes.json). For payers i,j retain exactly H intersected with its reversal on i,j. For two old survivors a,b test intersection of this retained table with its reversal on a,b. For a fresh and an old survivor a use i,a instead, since changing the fresh sign toggles the old payer sum and both orientations are already present. Either sign can be realized with the five unused fresh letters mixed. This counts every transition without discarding any old words. Within each group all individual choices agree by permutation. The 22-name pilot took 0.357 seconds. The two-case estimate was under one second and the measured time 0.516 seconds under 256 MiB.

Therefore the chance the next free draw selects the smaller part and releases two opposed pairs there is **3/224 versus zero**, including the factor 22/64 for all competitors. One can recognize the smaller part and its split without its original name. The preparation picked out first and second products by role. Applying the same suffix under the unmarked exchange of the two products would also exchange the treatments and remove this effect. The example is a way for a later prescribed use to yield a further difference that the free law can act on.

[Literal replay from one eight](../../../research/PRODUCT-REUSE-20261219-001/separate_checks/report.md) · [Independent calculations including the stronger control](../../../research/PRODUCT-REUSE-20261219-001/reviewD/report.md). The whole survival ratios at one and two switches are 15/31 and (15/31)². The aligned exchange control restores equality. The additional 22-name comparison keeps both the holder counts and the sizes of the groups of interchangeable names matched in each part.

**Only the sizes observed afterwards.** The independent reviewer further checked [all candidate payments](../../../research/PRODUCT-REUSE-20261219-001/reviewD/equal_holders.py) from the literal seed and [their prices](../../../research/PRODUCT-REUSE-20261219-001/reviewD/equal_results.json). The chance of the unordered resulting sizes 2,2,22,42 alone is 3/224 versus 9/1312. No identification of the acting part is then needed. To see why this is exhaustive, an untouched group of at least three interchangeable names cannot contribute to a separate opposed pair. All within-group reversals remain possible by the complete menu and the permutation symmetry forbids assigning different external partners to different names in the same group. A whole such group cannot be partitioned into smaller complete parts of two either. To release two pairs both payers must therefore come from different triples. There is precisely one qualifying pair of triples on each history, giving nine choices, respectively in the 22-name and 42-name part. Each pair costs 2/(64·21) or 2/(64·41). Unlike the event following the smaller part, this event has positive price on both arms.
