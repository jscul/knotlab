# What the release record predicts on one continuing part

**Result.** For the two specified endings the limiting record of gaps and types is as simple as independent arrivals at constant rates. Seeing the earlier creation of a restriction gives a different forecast. This is a result about one surviving part under the full law. It excludes other divisions, service of descendants and general young starts.

## An ending and a chance to return

As in the [late count theorem](../../COLLECTIVE-RENEWAL-20261219-001B/COLLECTIVE-RENEWAL-20261219-001B-P001_limits/proof.md), a guard requires an attached six U to mix and a remainder of size r to mix if U is odd. Track r=2,3,4. Count only two kinds of departure at r=2. Paying a remainder name with an outsider in the same part releases the **old** intact U. Paying a U name with an outsider releases the **opposed pair**. At whole size N and part size c, for one such guard their next-draw probabilities are exactly

    4(c−8)/[N(c−1)],    12(c−8)/[N(c−1)].

Both orders count. Its 56 ordered internal touches have total price 56/[N(c−1)]. A double of the pair allows U odd, paying in both groups consumes members of both, and a double in U allows a constant remainder. A payment involving two guards can count for both. The formulas apply to the individual guard. A separate new six issued by a triple and subsequent redemption of a pair are different events.

Measure exposure by Tₙ=Σ_{j<n}1/(8+4j), summing over **every** draw since the seed. For ordinary size s let pₛ be the limiting number of its groups per name of the part, and βₛ=s(s−1)pₛ.

* In the limit ordinary doubles start guards of stage r at rates βᵣ₊₂. A remainder hit has rate 2r and a U hit has rate 12. The former shortens or releases. The latter ends that guard, releasing the pair only at stage two.
* Put qᵣ=∏_{h=2}^r h/(h+6), respectively 1/4, 1/12 and 1/30. Write Fᵣ(t) for the probability that independent exponential waits with rates 12+2h for h from 2 through r sum to at most t. Holding times in each race are independent of the winner. One present item supplies an old six by t with probability qᵣFᵣ(t) and an opposed pair with probability 3qᵣFᵣ(t). It can end earlier without supplying either.

With current counts kᵣ the limiting probability of no qualifying release by t is

    S_b(t) = ∏ᵣ (1−b qᵣ Fᵣ(t))^kᵣ
             × exp(−b Σᵣ βᵣ₊₂ qᵣ ∫₀ᵗ Fᵣ(u) du).

Use b=1 for an old six, 3 for the opposed pair, 4 for either. The first factor accounts for items already present. Independent arrivals give the exponential factor by retaining each according to time remaining. One extra stage two contributes an old departure probability 4t+O(t²) near zero. Empty stocks give 2β₄t²+O(t³).

## Why these rates suffice for actual gaps

Insert independent first-name clocks of rate one. Holding times between births are eⱼ/Nⱼ for independent mean-one exponentials eⱼ independent of the discrete choices in their marginal law. Use c for the current size, Xₛ for ordinary counts, g=ΣsXₛ and m=c−g. The exact arrival and per-guard touch rates with ordinary partners are

    s(s−1)Xₛ/(c−1),    2r g/(c−1),    12g/(c−1).

Two nonordinary payers occur at rate m(m−1)/(c−1). These are rates before any conditioning on survival.

Use the [accuracy estimate](../../../research/CHOOSE-A-PART-20261215-001/information/accuracy.md) for the ordinary counts off the leading proportion, together with the [size estimate](../../../research/MANY-MAKERS-WIDTH-20261211-001/growth/proof.md). On survival, c grows like a positive constant times n^α, α≈0.873822, m=O(log n), and Xₛ/c−pₛ=O(n^(−α/2) log n), with history-dependent constants. Reclassifying the remaining O(log n) names does not change the bound. In particular the following sum of rate errors is integrable along almost every such tail,

    Σₛ |s(s−1)Xₛ/(c−1)−βₛ| + (1+m)²/(c−1).

Indeed eⱼ≤3 log j eventually almost surely, and multiplying by eⱼ/Nⱼ gives a convergent series. Convergence of proportions alone would not suffice.

Use independent reference arrivals at each constant rate and independent reference stage races. Match actual arrivals and transitions by running each matched type together at the minimum rate, making up the difference on the faster side. Choose actual names with their original conditional prices. An unmatched change breaks that match. Start from an observed presentation, clear current matches if the presentation fails or there is a payment of two nonordinary names, and restart matching at the next valid cut. Retain the reference process. The sum above times a fixed constant bounds the rate of new discrepancies on valid stretches, including the clearing payments. Stopping at integer bounds on accumulated rate shows that finite accumulated rate permits only finitely many discrepancies almost surely. On the covered event there is a final valid stretch. All unmatched reference guards vanish after finitely many stages. Old actual ones also disappear since each name eventually pays. Thus in auxiliary time the actual guard inventories and specified departures agree eventually with the reference, including times and types. The last disagreement is not an observed stopping rule.

For conditional prediction bound the error at late cuts by the conditional probability of any mismatch at or after an **earlier** fixed cut. For each earlier bound these probabilities converge to the conditional expectation of that event given the entire actual history. Let the bound increase. The limiting mismatch event has probability zero on survival, which belongs to that history. Use only current reference clocks with no future information exposed. The [independent proof](../../../research/RETURN-BIAS-20261219-001/reviewB/report.md) details this comparison and the separate finite-window estimate for a specified rival birth.

The auxiliary clock minus Tₙ converges almost surely by summability of variances. All late gap errors therefore vanish. For a fixed forecast window from rank n, the chance of a centered increment error above n^(−1/4) is O(n^(−1/2)) by the maximal variance bound. The reference probability of a terminal within that tolerance of a window boundary is O((1+Σkᵣ)n^(−1/4)). This gives vanishing conditional error along covered tails. It gives no exact continuous law for discrete event times.

## What an observer of endings alone gets

Run the reference arrivals over the entire real line. A finite initial inventory has no effect on eventual agreement. For each arrival independently choose a departure type or none and displace its time by the stage waits. For disjoint tests by time and type one arrival can contribute to at most one. Its generating function minus one is the sum of the single-test terms. The Poisson generating function exponent is their integral over arrival times multiplied by the arrival rate, first on finite arrival intervals by conditioning on their counts, then by increasing the intervals. Each shift preserves interval length. The exponent separates exactly, giving independent homogeneous Poisson streams with rates

    ρ = β₄/4 + β₅/12 + β₆/30 = 4μ₂,       3ρ,

where μ₂ is the stationary mean number of stage-two guards. Hence on one surviving part the empirical distribution of every fixed length of successive combined gaps on T and their types tends almost surely to independent exponential gaps of rate 4ρ and independent marks with probabilities 1/4 and 3/4. Group overlapping samples by their starting index modulo the block length and apply the strong law. At late ranks the exposure gap is one quarter of the natural logarithm of the roster ratio up to a vanishing error. These are neither constant rates per raw draw nor a claim of independence between successive actual draws.

In the stationary record seeing an end alone gives no excess rate of further ends. Sampling at a departure weights stage-two counts by their size. Removing the used item gives the original Poisson distribution. Conversely holding a first payer fixed in an ordinary group of size r+2, a double there versus a cross to a different ordinary group of size at least four has the same named price and resulting part size. The double adds a guard. Its limiting survival multiplier is 1−b qᵣFᵣ(t). A terminal payment versus a crossing preserving the guard removes such an opportunity. The extra free letter after one type has no leading effect here. The finite-window bounds in the review cover either successor starting with limiting ordinary proportions and logarithmically bounded exceptional stock. Recording each pair's own redemption with its release also keeps a dependent pair of events, separated in auxiliary time by a rate-two exponential wait.

Finally the [information bound](../../COLLECTIVE-RENEWAL-20261219-001C/COLLECTIVE-RENEWAL-20261219-001C-P001_reuse/proof.md) grows at least as a constant times n^θ bits, θ=α/(2+α)≈0.30406275. It concerns dependence of specified later reports on the present unlabelled state averaged after disclosing division sizes, exact whole word count and pooled group lists. It uses many parts and increasing resolution. It neither supplies that many reusable answers to one product nor estimates its chance of returning. Knowledge of the exact word count **locally** in this late form together with size and total parity fixes its whole table up to renaming. There is no conflict between a growing collective lower bound and the simple limiting law of these two local records.
