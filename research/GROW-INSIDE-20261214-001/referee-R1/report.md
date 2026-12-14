# Confirmed with fixes

From the stated start, the oldest and newest orders each grow one continuing joint condition from 10 to 130 names in 30 births. They give different relations. Paying inside is insufficient on its own. One other deterministic inside order destroys the condition on its fourth birth. Under the plain weighting the recorded selection gets 2,698 of 60,000 births. Exact factoring gives 2,697, and both readings find four of 2,000 histories beginning with ten inside births. The fixes concern how a condition is identified, the reported range of hazards, and what can now be decided about the newest order.

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · independent referee | Successful | Replayed the four frozen samples and tested other orders |
| Local direction · growth of one condition | Continue | The chosen pair determines whether one factor persists |
| Broader exploration · weighting of payments | Known alternatives | Selecting one condition differs from tracking its surviving names |
| Long-term goal · G5 Dynamics | Capability gained | The law permits persistent growth under specified orders |

## Frozen predictions

| Prediction | Score | Test |
| --- | --- | --- |
| P1 · oldest and newest survive to 30 or to the limit, at least a third dissolve under uniform inside pairs | Pass | Both orders survive through 30 without the cutoff. The frozen uniform sample already has 140 observed dissolutions out of 200. |
| P2 · every inside birth adds four names while a condition holds | Fail | In 283 observed births the selected factor gains two names. Its two other surviving names form a separate opposite pair. |
| P3 · newest signatures settle within ten births, oldest signatures keep changing | Fail as a combined prediction | The frozen data decide the oldest half only. In the extended newest run the number of variables in the signature grows by four every birth, including after birth ten. |
| P4 · under plain draws, first ten inside below 5%, widest below 50 in at least 90% of samples | Pass | Four of 2,000 samples start with ten inside births. In 1,997 samples the widest condition observed stays below 50. The exact probability of even the first **five** all being inside is 3.27634%. |

## What the condition measures

A condition is a prime factor that binds at least two names and imposes more than the mixed words of the parities it permits. A product allows every combination of its factors’ words. “Prime” means there is no product on two nonempty disjoint sets of its variables. A mixed six permits all 62 words containing both letters. Each block describes a factor of the part’s missing-word relation. Its compressed reading counts one word per choice of its explicit letters and group parities. The numbers below use that convention. A part also has a total parity. Along both persistent orders, a separate mixed six can supply either parity, so this total parity leaves every word of the condition attainable in the part.

Each new selection first maximizes the number of names, then the number of compressed words. The recorded implementation takes the first remaining tie in its list order. We checked both the recorded reading and the prime factors of the Boolean relation. The condition's width at successive births records the current winner. Persistence requires a further check on which individual names survive the payment. [Frozen instrument](../instrument.md) · [Study context](../context.md) · [Study results](../results.md)

## Oldest and newest orders

The decision-diagram replay matches all 29 oldest-order observations including every word count and signature. Width is 10+4*t* at birth *t*. The same prime factor keeps every unspent name and adds all six new names. We factored the relation both on its compressed variables and after expanding every mixed group into individual names, through birth 41 (174 names). At birth 29 the width is 126. Birth 30 gives 130 names, 25 compressed variables and 6,341,004 compressed words. The archive attained birth 29 and could not compute birth 30. Its declared 22-variable limit is a guard inside operations. For a payment within a mixed group with *k* names left over, the implementation tests old arity + *k* − 1 and returns old arity + *k*. Thus a 23-variable result was already recorded at birth 27. [All oldest widths, word counts and factors](oldest.json) · [Executable check](oldest.py)

| Oldest birth | 2 | 5 | 8 | 11 | 14 | 17 | 20 | 23 | 26 | 29 | 32 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Untouched sixes | 3 | 5 | 7 | 9 | 11 | 13 | 15 | 17 | 19 | 21 | 23 |
| Compressed words | 7 | 24 | 82 | 279 | 952 | 3,234 | 10,935 | 37,296 | 126,630 | 427,923 | 1,458,810 |

**What repeats every three births is a rule for replacing a parity.** At birth 2, the relation admits seven assignments to the three parities and excludes `111`. At each later period the oldest untouched six pays its three pairs in succession. Write *p* for its former parity and *a,b,c* for the three newly issued parities. Keep the preceding condition with *p* replaced by 1⊕*a*⊕*b*⊕*c*, and exclude `111` on *a,b,c*. If the preceding word count is *W* and *O* of those words have oldest parity one, the following count is **3W+O**. An even old bit has three replacements and an odd old bit has four. For example 3×7+3=24. Applying the substitution in issue order determines *O* at each stage. The arity increases by two and each variable matters, so successive relations cannot be renamings of one fixed relation. The observed count ratios range from 3.37932 to **3.42857**. [Count recurrence and all-finite derivation](oldest.md)

**Why a product cannot appear.** Suppose a prime relation R uses an open parity *p*. Replace it by a function *f* of a fresh set of variables L, requiring a prime local relation M on L which realizes both values of *f*. Projecting the substituted relation onto L gives exactly M, because *p* was open. Any product would therefore have to keep all of L in one factor. Replacing L by *f*(L) in that factor would then give a product of R. For *j* = 1, 2 or 3 consecutive payments in a six, M requires at least one of the *j* fresh parities to be even or the 6−2*j* surviving letters to be mixed. Its old parity equals the XOR of those letters and fresh parities, plus *j* modulo two. M forbids some words and forgetting any one variable leaves all words on the rest. That establishes its primeness, and both old parity values occur. An untouched mixed six likewise realizes both parities. This proves primeness at intermediate births and on individual names as well as at the completed periods. It also gives a sufficient rule beyond oldest and newest. At each birth, choosing any two names in any untouched six of the current condition keeps the condition prime. Each such birth issues another untouched six. [Local completion checks](oldest.json) · [Derivation](oldest.md)

**Newest.** All 50 frozen histories completed four births and hit the size guard on the fifth attempt. Choosing any two names of the most recently issued six invokes the same one-payment substitution every time. It keeps four new explicit letters and the newest parity, and every pair choice within the six is equivalent up to renaming. After *t* births the condition has 10+4*t* names and 5+4*t* variables. Hence its frozen signature changes every birth, even though one formula generates the family. Its compressed word count starts at 30 and 448, and obeys **W(t+2)=16W(t+1)−16W(t)**. Birth 5 gives 22,249,472 words. Birth 30 gives 125 variables on 130 names. Direct factoring on names and on compressed variables agrees at each of those 30 births. [Newest formula and proof](newest.md) · [Replay and all counts](newest.json)

The instrument also describes the archive field `groups` as the number of untouched sixes. That field counts *all* grouped variables. For example, uniform sample 2 at birth 1 reports two groups. Its own signature gives their sizes as five and six, so only one is an untouched six. The oldest table above counts groups of size exactly six. [Frozen uniform rows](../results/uniform_11_200_30.json)

## Two other specified inside orders

| Which two names pay | What happened to the paid condition |
| --- | --- |
| Take the least name in each of the two largest groups, treating an explicit name as a group of one. Favor the group with the larger least name when sizes tie. | One prime condition through birth 30. Width 130, 34 compressed variables, 15,032,385,536 words. Every unspent name and the fresh six remain together. |
| Take the smallest and the largest name of the whole condition. | Widths 14, 18, 22, then no joint factor. The successful payments are (5,20), (6,26), (7,32), (8,38). The first three counts are 28, 24 and 16 words. |

The first order pays across different groups. Its factor permits 7×2^(*t*+1) compressed words for *t*≥1. The closed form for this order also proves primeness at every finite birth. The second payment rule gives a short counterexample to unconditional growth by inside births. Each transition in both histories was also checked by expanding the words onto individual names and directly testing the two required completions of the paid pair. [Derivation for the two other orders](alternative_orders.md) · [Executable checks](alternative_orders.py) · [Named payments and outcomes](alternative_orders.json)

## Uniform pairs inside the condition

The seed-11 replay reproduces all 200 histories with the frozen size cutoff. Of them, 140 end with no joint factor, 58 hit the cutoff, and two finish 30 births with a condition. The replay also recovers all 1,267 recorded signatures. Exact product factoring agrees with the choice of widest factor at every birth of this replay. [Independent uniform replay](uniform.py) · [History counts and payment witnesses](uniform_seed11.json)

| Birth | At risk | Dissolved | Observed hazard | Estimated share dissolved by then |
| ---: | ---: | ---: | ---: | ---: |
| 3 | 200 | 14 | 7.0% | 7.0% |
| 5 | 169 | 16 | 9.5% | 23.5% |
| 10 | 106 | 5 | 4.7% | 48.7% |
| 11 | 101 | 3 | 3.0% | 50.2% |
| 16 | 69 | 4 | 5.8% | 63.8% |
| 18 | 51 | 1 | 2.0% | 66.8% |
| 21 | 33 | 4 | 12.1% | 73.0% |
| 24 | 12 | 0 | 0% | 75.5% |
| 26 | 6 | 1 | 16.7% | 79.6% |
| 30 | 2 | 0 | 0% | 79.6% |

The estimate multiplies the observed survival fractions through each birth. A cutoff after birth *t* leaves the outcome of *t* known and of *t*+1 unknown. At births 1 and 2 the observed hazard is zero. At births 3–8 it is 7.0–9.47%, and at 9–16 it is 2.97–7.89%. The late counts above do not support a steady hazard in that range. Censoring depends on the current condition and payment. Yet the halfway birth **in these 200 histories** can be located without any assumption about the censored outcomes. By birth 10 at most 99 can have dissolved, including both unknown outcomes. By birth 11 at least 100 have dissolved. The cutoff-free continuation retained the 58 attempted pairs that triggered the cutoff, then used a separate uniform random stream. It found 154 dissolutions and 46 survivors by birth 30. [Full risk table and assumption-free bounds](archive_audit.json) · [Continued sample](uniform_seed11.json)

Across 2,272 observed successful transitions with a condition afterward, the widest width grew by four in 1,915, by two in 283, and by three in two. It stayed level in 15 and fell in 57. The mean widths among observed surviving histories were 28.1 at birth 5 (153 histories), 42.6 at 10 (101), and 73.7 at 20 (36). These are means over different sets of histories. [Archive recount](archive_audit.json)

Sample 35 shows why the width alone cannot establish persistence. Birth 7 pays names 30 and 35 in a 34-name condition. Two joint factors remain, of widths nine and eight. The eight-name factor contains names 5–8, 16–18 and 20. At birth 11 the paid 21-name condition leaves 19 old names and none belongs to a joint factor. The eight-name factor survives unchanged and becomes widest. The reported width is eight and the inside run continues. The other split occurs in sample 168 at birth 10, when a 40-name factor leaves joint descendants of widths 28 and nine. “Dissolved” in the frozen stop rule means **no joint factor anywhere in the history**. Loss of the paid condition can happen earlier. A separate 200-history sample, drawn uniformly inside the widest exact factor with seed 17, has 141 dissolutions by 30 and a halfway birth of 14. In its sample 7, a disjoint nine-name factor wins a tie at birth 15 even while a nine-name descendant of the paid factor survives. [Named witnesses](uniform_seed11.json) · [Independent account of both splits](uniform.md)

## Under the plain weighting

A birth draws a uniform live name and then a uniform different partner **in its part**. For a condition of width *w* in a part of size *s*, among *N* live names, the conditional inside probability is *w(w−1)/[N(s−1)]*. All 2,000 runs complete 30 births. Counting the starting width as 10 changes the lower end of the peak-width distribution and leaves the threshold at 50 unchanged. The three peaks at or above 50 are 50, 50 and 66 under the recorded selection. [Independent plain replay](plain.py) · [Plain counts](plain.json)

| First consecutive inside births | Seed-13 count / 2,000 | Observed share | Exact probability under the weighting |
| ---: | ---: | ---: | ---: |
| 1 | 722 | 36.10% | 37.50% |
| 2 | 342 | 17.10% | 17.9605% |
| 3 | 207 | 10.35% | 9.9564% |
| 5 | 65 | 3.25% | 3.27634% |
| 10 | 4 | 0.20% | At most 3.27634% by inclusion |

The exact calculation sums the plain pair probabilities over inside histories. It groups interchangeable surviving names by the payment that issued them and checks for ties in the widest factor. Enumeration of all 45 first pairs and all 4,095 first-two inside histories independently gives the same probabilities through three. The first probability is 10×9/(16×15). The 30-birth probability of following the **particular oldest pair at every birth** is the product of the reciprocals of C(16+4*t*,2) for *t*=0,…,29, about 6.83×10⁻¹⁰⁰. This last number refers to a single named order. [Exact sum](early_probability.py) · [Five-birth probabilities](early_grouped.json) · [Individual-pair check](early_literal.json)

Exactly factoring every stored block on the same plain payments changes nine width readings and one inside label, giving **2,697/60,000 = 4.495%**. The five prefix counts, the maximum of 66 and the 1,997 histories below 50 agree under both readings. For example, plain sample 889 after birth 4 has a stored 21-name block that factors into conditions of widths 12 and nine. In 1,261 births the recorded width and compressed word count together leave a tie. Counting a birth inside *any* tied winner adds 96 inside labels under the stored reading. This answers a different probability question. Under the frozen first-winner convention, 1,989 histories have no condition after at least one birth and 1,705 of those have one again later. The plain weighting continues drawing during such absences. [Exact factors on the replayed payments](plain.json)

## Reading and limits

“The law can carry one condition upward along a chosen order, while the plain weighting dilutes it” is fair from this start. The persistence claim follows from a substitution in the birth law and can be checked on the individual names. The dilution claim measures payments landing in the selected condition. It gives neither the probability that a specified condition survives many payments *outside* it nor a universal dissolution rate. The exact ten-birth inside probability and the probability of reaching at least 50 names under the full plain weighting were not computed. The evidence for the latter threshold is the 2,000 complete histories. The instrument, context and results were available. The study had no decision.md at the close of this referee check.

An intuition for dilution is the multiplication rule for the two draws. The share of live names belonging to the condition is *w/N*. Given that the first name belongs to it, the share of eligible partners belonging to it is *(w−1)/(s−1)*. These two factors can be read separately for any recorded payment. A different question is how much inside payment an inherited condition receives after another, disjoint condition becomes wider.

**Next step:** Continue — selected #1 for the study authors. Carry the checked substitutions, the prime-factor reading and the revised P3 score into the decision.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Incorporate the finite-birth proofs and corrected measurements | 2/3 — Substantial | 3/3 — Ready | Compare the study's conclusion with the two derivations and revised scores → stop on agreement | Selected · for the study authors |
| 2 | Apply the two-draw probability to an inherited condition | 2/3 — Substantial | 2/3 — Testable | Compare the paid factor's descendants with the widest factor in the named split → stop if descent is ambiguous | Alternative · deferred |

The first direction settles the persistence question for the two specified orders. The second asks how switching changes a measurement of G5 Dynamics and requires a choice when one paid factor leaves two joint descendants.

**STOP for this referee brief.** The positive and negative inside orders, exact factor checks, replayed samples and early probability bound settle its requested predictions. The two additional orders were chosen after an exploratory comparison. Their stated numerical results and derivations apply to those orders. All runs used the repository’s `.venv/bin/python` under the 8 GiB address-space limit and single-core affinity. The birth implementation came from the earlier independent referee. The recorded sampler's list order was reproduced to compare seeded histories. The authors' growth modules supplied no executable code to these checks. [Independent birth law](../../DEEP-PARTS-20261214-001/referee-R1/law.py) · [Archive counts and input digests](archive_audit.json)

**Corrections:** Narrowing. The later hazard varies outside the stated range, the widest factor can change identity, stored blocks sometimes contain products, and the newest signature keeps changing. The operational size guard and the `groups` field also need their observed meanings. The upward-growth and plain-dilution findings stand.

**Goals:** G5 Dynamics gains a finite-birth persistence argument for specified payment orders. The plain sample measures how often its payments stay inside.

**Assumptions:** The censoring-aware percentages use observed risks. The median bound through birth 11 and the 30-birth continuation are separate checks. Residual widest ties use stored order for the exact replay of the archive.

**Scaffolds:** The prepared start, pair choice, 30-birth horizon, implementation limit, compressed signature and choice of widest factor determine what each measurement answers.
