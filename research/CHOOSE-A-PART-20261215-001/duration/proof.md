# Time to empty the flags during a dominant phase

**Statement.** At a finite ordinary-collection launch of size \(d\) follow its largest child under uniform eligible first name then uniform legal partner. Use the [original dominance test](../../RENEW-CAUSES-20261213-001/renewal/bounded.md#how-many-threshold-hits-can-be-newly-made), with \(K\ge100\). Stop on the first failure of its two barriers, on a visit below \(K\), or when every flag and every untracked name has gone. The conditional expected auxiliary time to this stop is at most \(C_0+C_1\log(1+d)\) for absolute finite constants. The estimate includes histories paying two untracked names and histories never attaining a prescribed triple proportion. An observer that abandons the dominant child earlier spends at most this much time before that departure. The clock is only the unit first-name weighting, with all unrelated work admitted.

**Closest earlier result.** The [earlier flag proof](../../ESCAPING-CAUSES-20261214-001/gap/proof.md#count-the-competing-flags) established eventual emptying on a persistent regular tail. Its drift used a lower density of triples and excluded later payments on two untracked names. Here a finite observed window takes a flag to a partner that reaches three within that same window. It works from every launch in the stated phase.

## Keep the whole inventory

Use the collection of mixed lists of lengths three through six and initially free singleton lists at one total. Let \(g\) count these names, \(U=s-g\) the rest in the followed part. Its weight \(W\) counts list size minus two, and one for each singleton. At launch \(W=w\), \(U\le w/16\), and \(d\le4w\). At service index \(t\) since launch require
\[
                      W\ge(w+t)/2,\qquad U\le W/4.
\]
Thus while live \(g\ge4s/5\). A cross between distinct clean lists or between a clean list and an untracked name issues a new ordinary six. Shortening a mixed list requires the remainder mixed; its last opposite pair leaves. A singleton disappears. A double within a mixed group removes its remaining names and receipt to the untracked inventory. On an untracked pair every new name is untracked. The part retaining all unaffected lists is uniquely largest through the live dominance thresholds. [Original collection including singletons](../../RENEW-CAUSES-20261213-001/escape/proof.md#keeping-the-collection-in-the-largest-child)

Flag every initial list, including untouched sixes, shortened groups and free singleton lists. A flag remains with its group until a double or a terminal single. On a single of a flagged triple or initial singleton, transfer its flag to the other list if this is a tracked group with at least three survivors. On every untracked-to-clean single flag the other group if it has at least three survivors. No flag is placed on a newly issued six merely for being issued. Take the union if the other group is already flagged. Write \(A\) for the number of flagged groups. Each existing label can be carried by at most one group, even if several labels merge. Each untracked-to-clean single introduces at most one additional label. A terminal single against a different triple or a singleton leaves no successor label on either side. For this upper accounting a flagged free singleton is allowed the same transfer as a flagged triple, although its actual role can be weaker. On exit set all counts to zero. The structural use of an empty list is separate from the duration argument below.

## Epochs in actual service order

From a live cut of size \(s_0\), observe up to \(s_0\) further local services; call this one epoch. At each live pre-service cut in it the size satisfies
\[
                        s_0/8\le s\le5s_0.
\]
If the epoch starts at elapsed rank \(t_0\), then \(s_0\le d+4t_0\le4(w+t_0)\), and the persistent lower barrier gives the first inequality. The second follows from the increase of at most four per service. The conditional mean duration of a complete or stopped epoch is at most eight, since each live waiting time has mean \(1/s\) in the auxiliary clock. The next payer pair is uniform among the unordered pairs in the current part. No outside draw has been steered.

Take one flag at the starting cut. There is an absolute \(\delta>0\) such that with probability at least \(\delta\) the phase stops or this flag has no label left by the end of the epoch. The following construction will also be used when \(J=A+U\) is bounded.

* Select its group \(S\). For the bounded-count construction one may instead select one particular untracked name as \(S\). As prospective partners \(T\) take all other initial clean lists in the part. There are at least \(s_0/9\): \(g\ge4s_0/5\), each list has at most six, and excluding \(S\) costs at most one.
* Set \(h=\lfloor s_0/8\rfloor\ge s_0/9\). In the first six intervals of \(h\) services, prescribe at most three singles of \(S\) and at most three singles of \(T\), one in each required interval. On such a service the partner is any tracked name outside both lists. The goal is size three in each mixed list; a singleton or a selected untracked name needs no preparatory service. In each used interval the one specified hit may occur at any of its \(h\) ranks. On all other services through the preparation and before the terminal payment keep both lists untouched. Ordinary unrelated work is included.
* In the seventh interval allow the first cross between the remaining \(S,T\). On the active event that the previous prescribed hits have occurred and neither list has otherwise paid, each final rank has conditional chance at least \(2/(25s_0^2)\) to make this cross. For the initial flag this ends its label. A target originally at size six has followed only its own three prior singles. No information from a future rank enters the actual drawing.

Here are lower probabilities, including exits. At any scheduled preparatory rank the required single has probability at least \(1/(5s_0)\). There are at least \(g-12\) permitted partners, hence the bound follows from \(s\ge K\) and \(s\le5s_0\). For now an ordinary waiting rank merely avoids the two lists. For the second application from \(J\le B\), also forbid tracked internal doubles and untracked pairs throughout the waiting and preparation, stopping early upon a decrease of \(J\). Such forbidden draws are physical failures of that attempt. Through every still correct prefix the absence of the forbidden draws implies \(J\le B\): on a terminal flag use at most one flag transfers, and one untracked name spent can create at most one new flag. At a waiting rank the hit rate of the two lists is at most 24 in auxiliary units. Tracked internal doubles have rate at most \(5s/(s-1)\le6\), and in the bounded version the rate of untracked pairs is at most \(U\le B\). In both versions the conditional waiting probability is therefore at least
\[
        \max\{1/4, 1-C_B/s_0\},\qquad C_B=8(30+B),
\]
using \(B=0\) for the original flag test which imposes no prohibition on untracked pairs. For the first term count all crosses between two different clean lists entirely outside \(S,T\): at least \((g-12)(g-18)\) ordered pairs out of \(s(s-1)\). These draws are allowed even if other flags pay. The product of the waiting bounds over any at most \(s_0\) ranks is at least \(4^{-2C_B}\), by splitting at \(s_0=2C_B\). This lower bound permits every other unobserved probability to depend on the whole past.

Fix a partner \(T\) and a terminal rank in the seventh interval. The probability of a correct prefix up to that rank **or** a desired early stop is at least
\[
                         \zeta_B=4^{-2C_B}45^{-6}.
\]
For one proof, after a desired early stop continue the prefix calculation with a dummy categorical draw assigning the required lower probabilities to waiting and to a scheduled hit, with any leftover mass unused. If a scheduled hit has already occurred its remaining interval uses only the waiting bound. These two lower probabilities fit together: \(1/(5s_0)\le 1-\max(1/4,1-C_B/s_0)\). This extension only bounds probabilities up to a stop. For each allowed selection of the scheduled hit ranks multiply the waiting and hitting lower bounds. The choices are disjoint: each used interval has exactly one hit of its designated list. Summing its \(h\) choices costs at most the factor 45 per used interval. A wrong physical move before a desired stop does not qualify by this calculation. No desired success on a hypothetical tape is counted as an additional actual cross. To check the summation explicitly, keep one extended categorical stream for this fixed \(T,j\), not a separate after-stop stream per planned rank vector. Classify the stopping draw from its physical pre-draw inputs and extend only the subsequent ranks of a still-correct prefix. Different choices of one hit in each required interval now describe disjoint words of this one stream. If \(m\) intervals require hits, summing their lower masses gives at least \(h^m(5s_0)^{-m}4^{-2C_B}\). The union of the realized words is contained in the union of the desired early-stop event and one actual live-prefix event for \(T,j\). Hence the whole early-stop probability is subtracted just once for that \(T,j\). Only when it is below \(\zeta_B/2\) do we sum over different partners and terminal ranks, and that final sum uses only actual terminal payments.

Let \(p\) be the probability of a desired early stop by the epoch end (phase termination in the flag test, termination or a reduction of \(J\) before any forbidden draw in the bounded test). If \(p\ge\zeta_B/2\) the desired probability already has a uniform lower bound. Otherwise, for each prospective partner and final rank an actual still-live correct prefix has probability at least \(\zeta_B/2\). In the bounded case interpret this as the prefix immediately before its first reduction. If a selected untracked name departs to a different part without paying, then \(J\) has already decreased before a forbidden draw, since an addition to the flag count costs a paid flag or a paid untracked name. The selected name is therefore present on the correct live prefix. Multiply the prefix bound by \(2/(25s_0^2)\) and sum over at least \(s_0/9\) partners and \(s_0/9\) terminal ranks. The actual final payments so counted are disjoint: the selected name is spent, or the selected original group ends there and cannot end at another rank or on another partner. Thus \(\delta_B=\zeta_B/2025\) is a lower bound for stop or label death in the first application, and for stop or reduction before failure in the second. In particular the first application gives \(\delta=\delta_0\) without assuming that the starting cut already contains any triples.

## Drift over an epoch

The rate of tracked internal doubles is at most six and each adds at most ten untracked names. Counting each paid untracked name at its individual rate two, and granting six new untracked names per untracked pair, gives
\[
 \mathcal L U\ \le\ 60-2U+6U(U-1)/(s-1)\ \le\ 60-4U/5
\]
because \(U\le s/5\). A division only helps this upper bound. Here and below the rate multiplied by \(1/s\) is the actual conditional one-local-draw expectation before stopping. Treat counts after phase termination as zero, and retain the live indicator in sums divided by the size. Summing through an epoch gives
\[
 \mathbb E\sum_{j<s_0,\ \mathrm{live}}U_j/s_j\le(5/4)(U_0+480).
\]
At its end the expectation satisfies \(\mathbb E U'\le R U_0+480\), \(R=e^{-4/25}<1\). Indeed the one-step multiplicative factor is at most \(1-4/(25s_0)\) and each additive term at most \(480/s_0\).

Assign the starting labels individually, allowing several labels to be carried by one already-flagged group after a transfer. Each original label has chance at least \(\delta\) of being absent by the endpoint. Along a single event no label branches. A new label from an untracked-to-clean payment occurs at rate at most \(2U\). Thus
\[
       \mathbb E A'\le(1-\delta)A_0+(5/2)(U_0+480).
\]
This permits both flagged payers and shared successors without treating future partners as independent. For
\[
  V=A+\lambda U,\qquad \lambda=5/(1-R),\qquad
  \eta=\min(\delta,(1-R)/2),\qquad D=1200+480\lambda
\]
we obtain \(\mathbb E V'\le(1-\eta)V+D\) at every epoch start. Fix \(B=\lceil\max(1,2D/\eta)\rceil\). While \(V>B\) the expected next value is at most \((1-\eta/2)V\). Concavity of \(\log\) and \(V>1\) then lower the expected \(\log(1+V)\) by at least \(\eta/4\) per such epoch. Summing to truncated horizons bounds the expected epochs needed to reach \(V\le B\) or terminate by \(4\log(1+V_0)/\eta\).

## Finish from bounded counts

At \(V\le B\), \(J=A+U\) is an integer at most \(B\). If positive, choose one untracked name when possible, otherwise one flagged group. End its trial at the first reduction of \(J\), phase termination, forbidden draw (internal tracked double or untracked pair), or the epoch end. A termination counts first on a simultaneous event. On a terminal cross of the selected untracked name to the prepared triple or singleton, that name leaves with no new flag; an already flagged partner cannot transfer to a spent untracked name. For a flagged selected group the terminal cross leaves neither side with a tracked group that could inherit its flag. Consequently each trial reduces \(J\) or terminates before failure with conditional probability at least \(\delta_B\). A draw on any existing flag can at most replace that flag on a different surviving group; there is no cost in also allowing unrelated flagged singles while waiting.

Run these trials consecutively, restarting immediately at the first reduction. Their conditional success probability gives at least \(p_B=\delta_B^B>0\) for termination or complete clearance before the first failed trial. No independence between trials is used. A failure leaves \(J\le B+10\): before that first forbidden draw \(J\) did not increase, and each such draw adds at most ten to it. Thus \(V\le\lambda(B+10)\). Use the log drift to return to \(V\le B\) at a cost in expected epochs bounded by a fixed constant; then retry. At most \(B\) trials per attempt each cost at most eight mean auxiliary units, even when the trial ends early. A geometric sum over attempts and the initial log return give
\[
                 \mathbb E[\text{phase duration}\mid\text{launch}]
                 \le C_0+C_1\log(1+d)
\]
since \(V_0\le\lambda d\). Every price is conditional on the observed past at the start being used. The constants can be very large and no computation of them is needed. This is a bound on the time of this stopped phase. It does not identify a future part in hindsight, restart a cause by itself, or replace the matched controls for the actual losses.
