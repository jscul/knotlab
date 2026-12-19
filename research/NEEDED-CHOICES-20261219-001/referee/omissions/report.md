# How many omissions can restore one missing word?

**Verdict.** Four is the sharp maximum for one specified opening word, with a legal full batch of disjoint payments on names present together. The fifth proposed payment distinguishes the registered rival matchings. The uniform bound on the excluded fraction in proof A holds. A separate argument strengthens its exponent from `ceil(t/23)` to `ceil(t/4)` for every history of t births. Optimal decay is open.

I reconstructed the opening, witness and controls from the frozen question and the primitive before reading proof A. The checks use separately written finite tables and no producer functions. This is V2 independent reimplementation inside the same research task. The uniform conclusions rest on the arguments. [Frozen question](../../preregistration.md) · [Producer proof](../../../../proofs/NEEDED-CHOICES-20261219-001A/NEEDED-CHOICES-20261219-001A-P001_word_loss/proof.md) · [Primitive and forgetting](../../../WHY-EIGHT-20261215-001/composition.md)

## Why the rank bound holds

For each paid pair the primitive admits both old fillings of one parity at each mixed fresh six. Each parity can occur. A constant six also admits an adjacent filling. Full one-name erasures prevent all those fillings from being missing. Thus restoring the old names demands both fillings at once, with every untouched name fixed. With k disjoint pairs, the restored missing words contain the entire family obtained by flipping any subset of the pairs, or contain none of that family.

Suppose w survives every single omission and fails for all k payments together. All its choices of flips except the full one must be missing at the opening. A different complete family of flips is present because all k payments can occur. Take any constituent condition on linear parities which fails at the exceptional word. If a nonempty sum of the k changes reads as zero for that condition, a second word has the same rejected reading. Thus the changes it reads are independent. If it reads only k independent parities after accounting for the fixed equations, the complete family visits every reading, including the rejected one. The required rank of that condition is at least k+1. Any purported arbitrary encoding as just one binary verdict falls outside the stated linear-parity reading.

At the first birth, write A for the six old survivors and B for the fresh issue. Direct joining gives precisely the mixed A and mixed B of odd combined parity. Mixedness requires only the five parities comparing each letter to the first. For the next birth, substitute a fixed bit into one payer and that bit plus one plus fresh parity into the other. Use both values for the fixed bit. The number of independent parities in any one old condition cannot increase. The new mixedness test again uses five. The seed itself has only four disjoint pairs. This proves the upper bound under every legal history. The rank concerns one condition. The example needs only the two interchangeable sixes A and B.

The requirement of a legal full batch matters. For a supplied four-name opening, take the even words, removing those with first and third letters both one. The two pairs are positions (1,2) and (3,4). Each alone retains the all-zero word. Together they retain no word at all. The failing condition reads just two parities. There are six opening missing words and four survive either single payment.

## The same twelve names under rival payments

Use first the four pairs `(A1,B1)` through `(A4,B4)`. One witness in name order is

    A 111100     B 111101

Any proper subfamily leaves A mixed. The last two letters of B keep it mixed for all choices. Flipping all four pairs produces `000000 000001` and A is constant. The full payment batch remains legal elsewhere. Exactly 512 of the 1,920 old missing words survive it, and 1,152 survive each maximal omission. Both parity lists 01 and 10 still occur. With the fifth pair `(A5,B5)` added, the retained old words number 1,800, 1,568, 1,152, 512 and 0 for respectively zero, one, two, three and all four preliminary crossings, across every subset of the stated size.

Make one binary choice on positions 1 and 2 and a second on 3 and 4. Each choice either pays both corresponding pairs across A and B or pays the two positions within A and within B. Every choice spends the same eight named inputs in four legal draws. Conditional on the twelve-name opening, each specified four-draw schedule has chance 1/415,324,800 under uniform eligible name then uniform legal partner, including every competitor. Both binary choices change the fifth permission at the common setting with both choices across.

| Choices on the two quartets | Retained old words after four | Fraction of all 28-name words missing | Retained old words including the fifth | Chance of the named fifth at that point |
| --- | ---: | ---: | ---: | ---: |
| Across, across | 512 | 7,215/65,536 | 0 | 0 |
| Across, within | 1,152 | 508,305/2,097,152 | 512 | 1/378 |
| Within, across | 1,152 | 508,305/2,097,152 | 512 | 1/378 |
| Within, within | 1,536 | 677,505/2,097,152 | 1,152 | 1/378 |

The across-across menu has 278 offered pairs among 28 eligible names. Each of the fifth payers has one partner there. The other menus offer all 378 pairs. Thus the law distinguishes two matched earlier choices. Four counts the omission test on the individual word.

The checker obtains the opening by existentially trying the four shared fillings in the two allowed primitives. It checks each registered maximal omission, the full family and the fifth against literal old completions for a mixed fresh word of each required parity. For the menu it retains each old exterior and the parities of all new issues. If an offered pair uses one or two letters of a fresh issue, two untouched letters can be set to 01 so both compared words stay mixed at the required parities. The checker counts every living name separately. The pullback agrees for pure parity incoming at this supplied opening. Pure parity from its own seed retains the whole parity class. Replacing each six by four fresh names throughout gives the sharp two-payment omission and third-pair refusal. The relabelled opening and reversed payment order agree.

For the product on four duplicated bits in proof A, the two single pullbacks each have six words, their common pullback has four, and the opening has nine. Their intersection is exactly the joint set. Reading one copy of a and b together, and the remaining names together, keeps lists 00 and 11 after each single payment. The joint reading keeps only 00. Different old words can support the same projected list in different omissions. [Finite word checks](check.py) · [Exact values](check.json)

## The fraction of all living words missing

Write h for the missing fraction. There is also a local monotonicity check. Among the E possible untouched exteriors before one payment, let C₀ and C₁ count complete old sections of even and odd payer parity, and let S count singletons. The other sections are empty. They are disjoint possibilities by full erasures. The old missing fraction is `(2C₀ + 2C₁ + S)/(4E)`. The new fraction is `(32C₀ + 30C₁)/(64E)`. Hence `h_old − h_new = (2C₁ + 16S)/(64E) ≥ 0`. This comparison alone allows a constant positive limit.

To obtain uniform decay, consider all historical letter assignments satisfying even parity on the seed and odd parity on each payment's eight places. Given the required total parity on a living word, each backward step leaves exactly one free choice between the two payer fillings. Consequently the historical reference is uniform over those living words. For a missing word every backward orientation must have every earlier issue mixed.

Here is a stronger estimate for a fixed history of t births. Assign one of four colors to each birth in its given order. The seed is uncolored.

1. A birth must have an input from a holder of a different color or from the seed. This excludes at most one color, since either input suffices.
2. When spending the last living name or names of a holder, require its children to have at least two colors. At this point it already had at least one child, since it began with six or eight names and this payment spends at most two. If all earlier children had the same color, exclude that color. At most two holders finish at one birth.

The two requirements exclude at most three colors. Take any one color C and prescribe all six letters of every birth with that color. These letters are jointly uniform in the reference. To prove this it suffices to show that no nonzero sum modulo two of the historical parity equations uses only the prescribed letters. Suppose such a sum includes an equation from the seed or another color. Take the latest such holder in the sum. It has a living output, or it has a child outside C because a fully spent holder has children of two colors. Choose the living output or the output that child received. That letter occurs once in the sum, contradicting the prescribed support. A sum using only equations of color C also fails. Each of those equations has a spent letter from outside C, and that letter occurs in exactly its parent's equation and its own.

Thus the parity equations have full row rank after the prescribed columns are removed. Every prescription has the same number of completions. Choose a largest color class, of size at least `ceil(t/4)`. Only 62 of 64 words on each six mix. The exact restoration argument gives

    h ≤ ½ (31/32)^ceil(t/4).

The colors enter only the counting proof. Every draw weighting with this support and every fixed schedule obey the word bound, which refers to uniform counting on living letters. The loss in bits `−log₂(1−h)` tends uniformly to zero. A projected list loss or a new refusal can still occur.

The producer's separated payments also work. Its conflict count bounds the number of choices precluded by any one selection, and an unselected holder has at most two outputs going to any selected children altogether. The same last-equation argument verifies its uniformity claim. A stronger independence guess fails on four doubles of the seed. The four output parities must sum to zero, since the payments together spend the even seed and four toggles cancel. One cannot count every issue as independently uniform.

A separate rank calculation checked every separated subset of four short payment lists, 69 subsets in all, and all four color classes at each of six lists through 48 births. After prescribing a color, the reference equations kept full rank each time. On the four seed doubles, prescribing every issue dropped rank from five to four as predicted. These are checks on the reference equations. The long fixed lists supply incidence tests only. [Rank check](density.py) · [Exact ranks](density.json)

## Cost and scope

Both checks use a 1 GiB address-space cap. The four-fresh pilot took 0.0022 s. The six-fresh opening has 20 times as many missing words and checks up to five pair fillings, giving an estimate below one second. The complete six- and eight-name checks took 0.123 s at 14,668 KiB peak RSS. The four-payment rank pilot took 0.0001 s and the six-list check took 0.0008 s at 12,172 KiB peak RSS. [Word pilot](pilot.json) · [Rank pilot](density_pilot.json)

The omission maximum applies to a common literal opening word, disjoint names present together and a legal full family. An existential permission can change when different old words witness the different omissions. The audit settles this local obstruction and its matched small example. Increasing dependence of an arbitrary later permission, or reuse after replacement, requires its own evidence.
