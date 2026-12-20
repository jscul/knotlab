# One freely continuing part eventually has an exact description by counts

Start from one eight with the original two-stage free drawing. Follow [the ordinary launch](../../../research/EIGHT-MAKERS-20261211-001/names/proof.md), from tracked weight at least 41 until exit below 32. On every surviving launch almost surely, after some finite rank **the part size and the number of missing words in this part determine the entire local table up to renaming** among such late states. The sizes of its interchangeable groups need not even be given. This describes the conditional future when its part is served, including later splits. The whole roster and exterior still determine opportunities for service. The random rank need not be a detectable certificate of having entered the regime.

## Why no old complicated condition is needed

Write N=8+4n. In the continuing part of size c the [size theorem](../../../research/MANY-MAKERS-WIDTH-20261211-001/growth/proof.md) gives c asymptotic to a positive multiple of n^α, α≈0.873822, and m=O_ω(log(n+2)) names outside ordinary groups. At least a positive limiting proportion are in each ordinary group size. Two outside names pay in this part at conditional price m(m−1)/[N(c−1)], summable on survival. Indeed localize with c≥n^(1/2) and m≤K log(n+2) after rank J until first violation, then take all integers J,K. There are only finitely many such hits. All statements on survival use these unrestricted draws, without conditioning the next transition on nonexit.

Use M for mixing and π for the sign modulo two. A late table has just one total, plus these conditions on disjoint names.

* Each ordinary group of size 3,4,5 or 6 must mix.
* Some individual letters are free subject only to the total.
* For each of the remaining restrictions, called guards here, there is a six U and a remainder R of size k=2,3 or 4. Require M(U) and either M(R) or π(U)=0.

Here are the exact transitions by [requiring both restorations at the same exterior](../../../research/EIGHT-MAKERS-20261211-001/proof/identities.md). A crossing of ordinary groups shortens them, removes opposed pairs and adds an ordinary six. A double inside a group of size k+2 creates the displayed guard. On a triple double the remainder has size one and cannot mix. The issue therefore separates at even sign, leaving a free single. A crossing of an ordinary group to a free single consumes it. A crossing to R shortens R by one under the same condition. For a remainder now of size one the six leaves at even sign and the remaining letter is free. A crossing to U requires the surviving five mixed and both old signs, hence R mixed. It releases an opposed pair for k=2, otherwise R becomes ordinary in the description. All crossings with an ordinary group give a mixed fresh six at just the single total.

The bookkeeping can keep all these reclassified names among the original tracker's m until spent. This can only enlarge the exceptional-hit bound. For example a former R made ordinary cannot itself be the source of a further internal double after the last two-outside payment. To apply the argument, start at any rank after that last event where there are always spare ordinary groups. The old predicate on untracked letters is initially arbitrary. Each crossing to it requires both values of its paid letter at the same remaining old letters, regardless of the new six. Thus it shrinks and never entangles a new guard. Any part that leaves it can be factored away. A newly displayed block with a flippable letter cannot leave unnoticed. That letter can pay a spare ordinary letter by choosing mixed remainders and fitting the total in another ordinary group. In a guard any R letter can vary at U even, and any U letter with R mixed. The explicitly separate factors have fixed sign. The old names all eventually pay or leave the continuing part by uniform first-name service. A constant residual predicate must be true by nonempty support. This proves the eventual form and shows why a continuing part can shed its old restrictions while generating new ones.

## Exact recovery

Let f count free singles, Aₛ ordinary groups in this description and Gₖ guards of each kind. There is an odd-sized ordinary group to balance parity. If H counts actual local missing words, then

    2H = 2^f 6^A₃ 14^A₄ 30^A₅ 62^A₆ 184^G₂ 432^G₃ 928^G₄,
    c = f + Σ s Aₛ + Σ (k+6)Gₖ.

A guard permits 30·2^k+32(2^k−2) words. First take the multiplicities of primes 23,29,7,5,31 to recover G₂,G₄,A₄,A₅,A₆ respectively. Divide out these factors in full and subtract the corresponding sizes. In the residual product the power of three gives A₃+3G₃. Residual size minus the power of two gives 2A₃+5G₃. These determine G₃,A₃ and hence f. Sorting the blocks and using the given total sign reconstructs the whole relation. Any two such states of the same size and count have at most two possible unlabelled tables even when the sign is withheld. This proof uses exact integers. It is not a reconstruction from rounded entropy or a forecast from a single sample of names.

Compared with retaining the one total and all ordinary and U mixing conditions but freeing R, the additional excluded fraction in logarithmic bits is

    G₂ log₂(31/23) + G₃ log₂(31/27) + G₄ log₂(31/29).

This reference charges only the guards. Against all words the cost is c−log₂ H and also counts mixing and the total. The same local recovery need not apply to young parts. The [equal-count family preparation](../../OPEN-PRODUCTS-20261219-001C/OPEN-PRODUCTS-20261219-001C-P001_renewal/proof.md) has equal sizes, counts and sign but different probabilities of a split. It is outside the description. It would be circular to use the conclusion to decide at any given early rank whether the form already applies.

## How the exceptional restrictions recur

Let pₛ be the limiting count of ordinary tracked groups of size s per name of this part. It is vₛ/Σ jvⱼ for the proved growth proportions. The extra reclassified groups change this by o(1) since there are only m outside names. Put βₛ=s(s−1)pₛ. Use observation weight 1/N at each global rank, so the accumulated weight T diverges like (log n)/4. This weighting measures a persistent opportunity per name. The birth rule is unchanged.

For almost every surviving history the empirical distribution of (G₄,G₃,G₂,f), weighted by 1/N up to rank n and divided by T, tends to the product of independent Poisson distributions with means

    μ₄ = β₆/20,
    μ₃ = (β₅+8μ₄)/18,
    μ₂ = (β₄+6μ₃)/16,
    μ_f = (β₃+4μ₂)/2.

In particular every finite collection of these counts recurs at unbounded ranks on the **same** continuing part. That is a long-run occupation law. It gives neither independence across successive draws nor convergence of the counts to constants.

To prove it, use the following rates as coefficients of the next-step probabilities multiplied by N on each bounded set of counts.

* An internal double in an ordinary group of size s adds a guard of size s−2, or a free letter when s=3. Its exact rescaled price is s(s−1)Aₛ/(c−1), tending to βₛ.
* Each guard of size k goes down to k−1 at rate 2k by hitting R, passing to a free letter when k=2. A hit on U removes it at rate 12. A free letter disappears at rate two. Indeed each of its eligible positions has the two payer roles and all but a vanishing proportion of their partners are ordinary.
* Other hits wholly among the exceptional names have summable ordinary price. No choice of partner or time is supplied to the process by the rate calculation.

Here are details for passing from step prices to one-history statements. Restart the description at a deterministic rank with an observed valid presentation, stopping if the ordinary supply fails, the tracked bounds fail or two exceptional names pay. One can include all presentations at that rank, with the actual presentation chosen before any next step. Use increasing integer bounds as in the localization above. Almost surely on survival one of these countably many trials covers the whole late tail. In the drift comparisons one may assign zero increment to a stopping draw. Its exceptional price is summable, and the calculations on unending trials are unaffected.

For bounded increments supported on counted events with conditional probabilities qⱼ, compensated sums are o(1+Σqⱼ) when the denominator diverges, and converge otherwise. Indeed the centered increments divided by 1+Σq through the current step have summable expected squared sum by comparison with the integral of (1+x)⁻². The martingale converges by the squared maximal bound on tails, and summation by parts gives the assertion. Apply this first to new arrivals by doubles, whose compensator is O(T). Their counts per T tend to βₛ. Every item has at most four more transitions, including the possible free letter. Hence total actual jumps are O(T) and by the same argument their compensator is O(T) too. At late ranks it dominates a positive multiple of the sum of all four counts weighted by 1/N, by counting partners only among ordinary names. This gives tightness of the weighted occupations and finite first moment for each limiting probability.

For every finitely supported test function, telescope its changes and subtract their conditional means. The compensated error is o(T). Outside the test support and its finitely many one-change predecessors there is no contribution except stopping. Thus each subsequential occupation limit satisfies the stated rate balance on finite tests.

Write F(z) for the probability generating function of such a limit, 0<zᵢ<1. Apply balance to products of powers, first cut off on finite sets and then by domination by a constant times one plus the count. Let

    z'ₖ = 12(1−zₖ) + 2k(z_lower−zₖ)     (lower than 2 means f),
    z'_f = 2(1−z_f).

These equations in succession take every argument to one exponentially while staying inside the interval. Write b=(β₆,β₅,β₄,β₃). Along this flow the balance equation gives

    d log F(z(u))/du = Σ bᵢ(1−zᵢ(u)).

Its terminal value is zero. The displayed μ give exactly this same derivative and terminal value for Σ μᵢ(zᵢ−1). Hence the generating function is that of the asserted product, uniquely. The argument also works with the free letters left out.

The rates of **actual** hits on R and U per T are 2kμₖ and 12μₖ. For a lower bound count just hits made from any fixed finite set of count states, apply the compensated estimate, and exhaust the set. For the matching upper bound add the two kinds of departures from stage four. Their sum cannot exceed arrivals plus initial inventory. The two lower bounds already add to β₆. Proceed through stages three, two and f in order. This also proves first-moment convergence of the occupations, since each loss price divided by its count times 1/N tends uniformly to its coefficient along the tail.

In particular an intact earlier six separates even on an R hit at size two, at rate 4μ₂. A hit on U at that stage instead releases an opposed pair at rate 12μ₂. The next draw in the first case can use a member of this old six only with one of its own five remaining partners. This is a change in permitted growth under the exact discrete law. Each individual guard vanishes by eventual service. No direct meeting of two guards occurs sufficiently late on this part. Yet the number present reaches arbitrarily high finite levels and returns to zero. At fixed guard cost in the stated reference it cannot exceed the cost divided by log₂(31/29). No corresponding limit on named tests of the ordinary groups follows.

## One last omitted measurement

The [independent review](../../../research/COLLECTIVE-RENEWAL-20261219-001/reviewB/report.md) observed that even the total sign is redundant for a reached late part. Here is the argument using the [minimum witness property](../../../research/KEEP-THE-BLOCK-20261215-001/scale/recover.md#what-it-gives-growth), also derived in that review. Each permitted pair has opposite fillings at the same other letters among whole missing words with the minimum number of ones. Independent parts must then each minimize their own number. Without the total, each ordinary group needs one, each guard two and free letters none, with this minimum b attainable. If the total agreed with b modulo two, all minimizing words would have one in every ordinary group. A payment between different ordinary groups could have no such opposite witnesses. This contradicts their permission. Thus the sign must be b+1 modulo two. An odd-sized ordinary group also lets the minimum increase by one. Two abstract sign choices give the same count, but only one can arise here.

[Checks of the updates, exceptions and recovery](../../../research/COLLECTIVE-RENEWAL-20261219-001/checkAB/report.md). The extra fourth count in the occupation law keeps the free names too. It is an extension of the three preregistered means, with no extrapolation to all descendants.
