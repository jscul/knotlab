# Two old choices remain separately usable while both are needed again

**Claim.** From a sufficiently large ready cut, select any two distinct records i,j before further draws. There is a uniform positive lower bound on the probability of the following joint event under the [registered comparison](../../../research/CHANGING-PARTNERS-20261219-001/answers.md).

* In the same continuing actual part, **infinitely many actual payments** are forbidden on all three changed settings.
* At every sufficiently late cut, including immediately after those payments, two separate pairs of names are available whose permissions read the two earlier choices individually, on all four settings.
* The payers in these tests still correspond by birth, with no displacement of the tested names. The conclusions hold beyond every finite replacement. Every history makes a successful free birth at every draw.

Take the first two ready records by their crossing times at every registered opening. On one actual history from the seed almost surely infinitely many such launches have this property, within one continuing part. No given launch is certain to succeed. In particular the [neighboring-setting control](../../../research/CHANGING-PARTNERS-20261219-001/limitsD/report.md) gives positive probability of failure under common ordering. The proof below uses small positive margins. It provides no practical time forecast.

## Four histories

The actual matching is kept on both records. Call the other histories I,J,D when changing i, j or both. Their earlier matched payments all succeeded. From the cut use the [common first name, common ordering and survivor convention](../../CHANGING-PARTNERS-20261219-001D/CHANGING-PARTNERS-20261219-001D-P001_parts/proof.md). Use the same fresh slots. All partners retain their conditional uniform prices given the uniform first. The lower bounds also work with other couplings preserving both conditional requirements.

Read three marks on the current actual names, including even the displaced slots for this count. U is one for descent in I from its isolated Xᵢ and zero otherwise. V similarly follows Xⱼ in J. In D let L be i,j or 0 for descent from its two separate sixes or neither. These are the registration's three marks, with L used to avoid confusion with history J. Any two actual names differing on a mark **cannot** meet in the corresponding history, since separated parts never rejoin. All fresh names inherit each mark from that history's first payer, including on a redraw.

## Growth of each required set of names

Take one or two of U,V,L and fixed values for them. Start a held set in an actual ordinary group with those marks. A member is lost if it is first, actual second, or one of the seconds in the d designated other histories, d=1,2. The last losses discard positions whose correspondence in a relevant history might change. Discard the members of any actual group leaving ordinary tracking, including on an internal double. On a held first that crosses outside its actual group, take **all six** fresh names. These are ordinary even on a crossing with an untracked name. The marks are correct by separation. An individual survivor counts even if it has no other held companion, provided its actual physical group still has size at least three.

For each such held name give weight hₛ in an actual group of size s, where

    h₂=0,     (λ+2s)hₛ=1+2(s−1)hₛ₋₁,     h₆=1/6.

Here λ=4α from the [size theorem](../../../research/MANY-MAKERS-WIDTH-20261211-001/growth/proof.md). Substitution gives the quartic there. These weights increase strictly, since 1/(λ+2) is a fixed point of each successive affine update and h₂ is lower. In units of 1/N of conditional drift, a marked first gains 6h₆=1. The two actual roles cost 2hₛ on that name. The two roles on the s−1 other members shorten its group and cost at most 2(s−1)(hₛ−hₛ₋₁). The other d partners cost at most d hₛ. Charges can overlap, in which case this overestimates losses. The result is (λ−d)hₛ per name. An internal double anywhere in this group, even if neither payer was held, has probability at most 30/[N(c−1)], with c the actual part size. Charging bounded losses for such cases suffices.

For total weight H the conditional drift is at least

    (λ−d−O(1/c))H/N.

Jumps are bounded. A change needs a role in one of a bounded number of positions per held name and so has probability O(H/N). By the [stopped drift argument](../../CHANGING-PARTNERS-20261219-001D/CHANGING-PARTNERS-20261219-001D-P001_parts/proof.md), once high, each set has exponentially small risk of dropping below a fixed floor. On survival its size at global rank t is eventually at least a positive random constant times t^a or t^b respectively, where

    a = α−1/4,      b = α−1/2,      a+b−α = α−3/4 > 0.

Use the two starting signatures (1,0,i), (0,1,j) and a common reserve (0,0,0). Thus every single value of each mark has a lower bound of order t^a, and **every two-mark projection of these three signatures** has one of order t^b. The estimates for different projections need not count disjoint names. Joint initialization is proved below.

## A payment disallowed on all three alternatives

First ensure the counts can be read on undisturbed recent names in all four histories. For each required projection separately count actual ordinary sixes born from a first in its held set by a crossing outside that group. At such births all six fresh slots have that projection. Admit births from global rank n to 3n/2, n a power of two. Drop a six on the first touch of **any** of its slots in any of the four histories. For this test use every crossing, with no condition on which outside partner came first. Surviving groups remain in the continuing part. Each whole six has retirement price at most 30/N, counting one common first and four seconds. On the event of the power bound for exponent q=a or b the input price is eventually at least ε n^q/n throughout the admission period for some ε>0.

Here is a lower estimate valid even for b<1/2. Analyze, for each fixed positive integer l, the subcount taking only the first floor(n^q/l) held names in birth order at each step, or all if fewer. No draw changes. Along survival some l suffices for the full quota throughout all sufficiently late windows. The sum of conditional admissions has expectation O(n^q). So does the total number retired through 2n, because each retires only once. Jumps are bounded by six, hence the sum of expected squared centered increments is O(n^q). Stopping the centered sum at deviations η n^q gives summable probabilities on powers of two. Uniform errors are therefore o(n^q) almost surely, simultaneously for all fixed l. The conditional count update is bounded below by the previous count times (1−30/N), plus the admission price. Each contribution survives in this recursion with a multiplier bounded below by a fixed positive constant through 2n, since Σ1/N is bounded on the window. The weighted centered error remains o(n^q) by summing differences of these monotone multipliers, whose total variation is at most one. Thus **throughout** the last half window every required projection has its lower count among the union of these intact recent groups.

Divide the intact names into the twelve classes (U,V,L). Count each just once. Call a class large if it has at least κ t^a names and medium if it has at least κ t^b, including large classes as medium. On survival a sufficiently small positive κ works eventually for all the following conclusions by dividing each lower count by twelve. The argument tests all classes, with no advance choice of which will be large.

* The large classes include both U and both V values, and all three L values. Two large classes therefore have opposite UV values, differing in both entries. Indeed if 00 is present and 11 absent, 01 and 10 are both needed, and the same argument works starting at any entry.
* Suppose no large and medium classes differ in all three entries. The two opposite large entries and **all** medium classes there must then have just one common L. The two remaining L values must occur in large classes in the other two entries.
* If both remaining entries have large classes they too must share one L, impossible. So both other L values occur at the same large entry and its opposite has no medium class. But 00,10,01 all have medium classes from the initial UV projections. Thus 11 alone could lack one, and the first two opposite entries were 10 and 01. The projections U=1 with L=i and V=1 with L=j must each have a medium class. They now require different values of that same common L. This is the desired contradiction.

Consequently the conditional price of an actual pair disallowed on all three other histories is at least 2κ² t^(a+b)/[N(c−1)] throughout these final half windows. This has divergent sum since c is asymptotic to a positive multiple of t^α. The exponential no-hit argument in the [previous proof](../../CHANGING-PARTNERS-20261219-001D/CHANGING-PARTNERS-20261219-001D-P001_parts/proof.md) gives infinitely many actual payments. Both payers still correspond by birth across **all four** histories. No inference is based on identifying an old unmatched survivor as a tested new name. The other three histories must actually pay with alternative partners. The fourth setting thus gives the full conjunction.

## Two separate answers throughout the same history

For i keep a set descended by successive common first payers from Xᵢ and a second from the reserve. Require each held name to remain matched by birth in all four histories. In both histories which kept i, actual and J, require membership of an ordinary tracked group in the designated continuing part. In both that changed i, I and D, the two sets remain in different ancestral families by construction. Repeat with i and j exchanged. It is enough for **one** name of each set to remain. Then the pair from these two sets can pay on both enabling histories and on neither other history. The governing distinction has a separate test whatever the value of the other one.

Track individual marked names, retiring on any of the five roles, on either ordinary group falling to two, or on an internal double of either such group. A held first gives six fresh members if it crosses outside its group in both enabling arms. No conditions on its two partners in the disabling arms are needed. For group sizes s,r assign weight zero when either is two. Otherwise use

    [5+2(s−1)+2(r−1)] wₛᵣ = 5 + 2(s−1) wₛ₋₁,ᵣ + 2(r−1) wₛ,ᵣ₋₁.

The weights increase in each argument and their mixed differences are nonnegative. One verification is to set Pₛ(u) to the probability that among s−1 independent trials of chance exp(−2u) at least two succeed. Then

    wₛᵣ = ∫₀^∞ 5 exp(−5u) Pₛ(u) Pᵣ(u) du.

Indeed P₂=0 and differentiation gives P′ₛ=−2(s−1)(Pₛ−Pₛ₋₁). Integration by parts yields the recursion, and a mixed difference integrates the product of two nonnegative differences. This integral is only a calculation of coefficients. The draw clock stays discrete.

In units of 1/N a first earns 6w₆₆. Charge all five roles at wₛᵣ for losing a held name. Shortening its first group costs at most 2(s−1)(wₛᵣ−wₛ₋₁,ᵣ), and analogously for the second. If both shorten on one draw their joint cost is at most the sum because the mixed difference is nonnegative. Charging even when the member disappears only increases the bound. As before any internal double in either group is covered by a bounded correction times 30/(c−1) per enabling part in these units, with that part's own size c. The recursion makes the total charge before this correction exactly five. Direct rational calculation gives

    w₆₆ = 1221071/1448655,     6w₆₆−5 = 27717/482885 > 0.

These are weights per held name. Each relevant part has at least as many names as the held count. A fixed positive proportion of the margin therefore remains above a large enough floor. Jumps are bounded since the five roles can affect only bounded groups. A change requires a hit on O(1) positions per held name. The same stopped exponential estimate applies. In particular the two answers need no untouched copy of an old name. If desired, take the earliest surviving birth slot in each set. This online reading has positive next-draw probability in each enabling history, also jointly under the common order. The lower bound on the separate sets does **not** imply divergence of the sum of those particular prices.

## Starting all tests at once

At an actual ready opening take Xᵢ,Xⱼ and a fixed sufficiently large number of other common ordinary groups as reserve Z. Choose them in birth order. Their sizes may be three through six. Every sufficiently large tracked weight supplies these groups. In each changed arm the ordinary groups other than the switched X's are still tracked with the one total and arbitrary remaining predicate. The part including those groups has large weight in all four histories. Start these analytical descriptions at the opening, keeping the original one on actual. A large entry stays above any prescribed fixed sufficiently high buffer except for a probability tending to zero with entry weight. Indeed the earlier [exponential estimate](../../../research/EIGHT-MAKERS-20261211-001/names/proof.md) for 2^(−W/2) applies until crossing that higher buffer as well.

Here is a finite event of uniformly positive conditional probability. It certifies a probability bound, with **no** instruction to modify the actual draws. Protect both sixes and all the reserve groups by birth. Use a fixed finite cycle through i and j. At each turn target the latest protected six of that type. Wait until any protected ordinary group in an arm where its type is active is hit or any retained protected slot is used in any arm. Keep entire active groups protected, even slots no longer retained. While waiting no relevant group changes. A buffer failure ends the attempt.

Require the common first to come from the targeted intact six, with all active arms for that type paying partners outside all their protected groups and remaining retained slots. In the arms where this type is separated the partner is necessarily in its own family. It cannot cost a retained name of either other type. Retire every displaced or spent protected slot on all arms. Protect the fresh six as the next group of this type. Each targeted six leaves a five in each of its active histories. Apart from the first, at most two disabled partners can cost retained names of this type, even if they use earlier protected groups. Thus the total retained count of that type gains at least three, with each retained slot in a group of size five or six in every required active history. For Z all arms are active and all the reserve groups stay untouched during this finite event. The three projections remain correct on the retained names.

For a fixed number of turns there is a fixed bound L on all protected positions counting all arms. Each first and second role hits a specified position with price 1/N, so the next relevant price is at most 8L/N by a union bound. The desired first has price 6/N and conditional probability of all required avoidances at least 1−4L/(c_min−1), with c_min the smallest designated part size. Choose the buffer so the latter is at least half. At each turn the desired event or a buffer exit thus has probability at least 3/(8L), by summing over waiting histories. Waiting forever has probability zero. Iteration gives a positive lower bound for finishing the finite sequence or encountering a buffer exit. From sufficiently high initial tracking weight subtract the probability of any such exit using the four marginal estimates.

Choose enough reserve groups and enough turns to put **every** required weight above a fixed target. The per-name weights are bounded away from zero on the indicated group sizes. The same names can start different analytical tests. The finite union of the stopped exponential failure bounds can be made less than one half. Include the ordinary tracking exits as well, or observe that a sufficiently high retained count forces large tracked weight in every required part. This gives a positive constant independent of sufficiently large openings. The thresholds could be extremely large. The comparison never suppresses a failed attempt. A finite prescribed prefix alone would not establish the infinite-horizon assertion.

## Accumulation on one actual history

Each registered cut can start a comparison without affecting any actual draws. Use the actual uniform first and order already drawn at every future step. By the conditional convergence argument in the preceding proof, infinitely many of the prospectively nominated pairs succeed on one surviving launch almost surely. The same proof applies to disjoint ordered pairs of records at each opening. Given m records, form floor(m/2) pairs by order, using the above rule for reserves, possibly reused across comparisons. Each has the same positive lower bound. Consequently with a conditional probability bounded below, a fixed positive fraction have the **joint infinite** property. This occurs at arbitrarily late openings almost surely. This count allows dependence among the comparisons, keeps all failures, and counts no founding index twice as one of the two choices at that opening.

The number of earlier choices with such comparisons grows without a fixed bound. For any finite collection of successful pairs there are eventually simultaneous separate offers and continuing joint uses for **each pair against its own three rivals**. We have no single combined test of all 2^m settings after turnover. Different windows compare different earlier interventions, and no result identifies which attempts will persist forever at their launch.

## What the new birth carries

The repeated actual events have the full answer table below. Yes means the same named pair can pay in the indicated current history. The two individual offers can use different names from the actual event.

| Earlier settings | Ask i | Ask j | Counted actual payment |
|---|---|---|---|
| Keep both | Yes | Yes | Yes |
| Change i | No | Yes | No |
| Change j | Yes | No | No |
| Change both | No | No | No |

Each counted birth really spends two different young issues, so it is an ordinary crossing. Its own new six inherits all three rival-family marks from **one** common first payer. That rule cannot show that both histories are separately stored in that new six. A useful further control comes from the [direct-line obstruction](../../CHANGING-PARTNERS-20261219-001C/CHANGING-PARTNERS-20261219-001C-P001_reuse/proof.md). In fact many of the joint uses themselves admit the full pairing exchange.

To see this, let Y count the recent qualifying payments in a final half window, and A be the sum of their conditional prices. Iterating the one-step inequality 1−p+p exp(−1)≤exp(−(1−exp(−1))p) gives

    E exp(−Y+(1−exp(−1))A) ≤ 1.

On joint survival A≥const(ω) n^(a+b−α) eventually. The probability that A≥n^((a+b−α)/2) but Y≤(1−exp(−1))A/2 is summable over powers of two, by the displayed bound. Thus Y too is at least a random positive multiple of n^(α−3/4) in every sufficiently late window on this event. The total number of exceptions in the entire continuing part through 2n is only O_ω(log² n). A vanishing fraction of these counted births can escape the four-group exchange. Both choices can keep affecting actual meetings even when the assignment in almost every one of those meetings, by this count, is unnecessary for the later word table. Neither repeated conjunction nor increasing numbers of such pairs imply increasing necessary dependence in a single product.

[Joint payments](../../../research/CHANGING-PARTNERS-20261219-001/jointE/report.md) · [Two separate answers](../../../research/CHANGING-PARTNERS-20261219-001/separateE/report.md) · [Joint initialization](../../../research/CHANGING-PARTNERS-20261219-001/startE/report.md) · [Exact arithmetic and finite types](../../../research/CHANGING-PARTNERS-20261219-001/checkE/report.md).
