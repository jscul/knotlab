# What one fully charged release pays for

**Theorem.** Start at the [fixed loss at birth 14](../replay/check.md), and look at either one of the two sixes it separates. Draw an eligible name uniformly and a legal partner uniformly. Include every service anywhere in that six's family. The chance of even one direct loss needing the earlier payment is less than $33/1000$. The expected number of distinct second losses $g$ in paths $h\to f\to g$ through that family is less than $943/1000$. This permits $g$ before or after first use of the original receipt. In fact one can charge **all** the increases in part count up to the stopping rule below, on the histories with a first link, for less than $122/125$ in expectation. This last price is reusable.

**Scope.** The [earlier estimate](../../FIRST-DEPARTURE-20261213-001/restart/proof.md) counts one deadline. Here the new deadline includes the replacements, and the estimate uses the outside work required to keep the original comparison usable. A six with a different exterior need not have this price. The bounds are conditional on reaching the stated release. They do not include two releases in one initial price.

## The outside comparison

Use the [private calculation](../../REMEMBER-CAUSES-20261213-001/merge/proof.md#the-opening-and-the-private-table-at-a-high) with incoming parity zero. Call the loss $h$, its receipt $H$, and its two released mixed-even sixes $C,D$. Follow $Q=D$. The other choice is identical by the displayed equations. In the actual 28-name part, apart from the total, there are

* $H$, six mixed names,
* $S$, the five mixed survivors of the group called $S$ in that calculation,
* $R$, a free letter $u$, two mixed fives and a mixed six.

The actual opposite pair has already separated. In the omission an odd entrance at $D$ requires even $C$ and private parity $b=0$. Indeed $b+c+d=1$ and $111$ is forbidden. Then the original six containing $S$ has even parity. Its restored sixth letter is fixed in each witness. Every later payment requires **both** earlier orientations. Thus odd support is impossible forever once a local payment in the 28 or its descendants uses one descendant of $S$ and one of $R$, while $H$ is untouched. Before the first such cross, membership is inherited from the common input side. The original parity of $S$ equals the total on its current descendants plus the number of internal payments modulo two. A cross changes that earlier parity between its two required completions. No fixed restored letter works for both. This argument applies also when tested much later, by pulling any putative word back through the intervening services.

Stop the initial comparison at the first service touching $H$ or making this cross. The latter can occur first. Using just the even entrance on $Q$ cannot restore a lost local meeting. The section on the untouched six at fixed exterior is mixing at a fixed parity, and the local update is the same as on the actual tape at even parity. For a restored meeting pull the four required rows back through exterior work, using the same orientations on their common exterior. This is the [single-section argument](../../RENEW-CAUSES-20261213-001/renewal/reduction.md). Thus every direct loss in this family needing $h$ occurs **strictly before** the stop. Earlier loss of odd support would only help the upper bound.

## How fast the outside work competes

Use the independent name clocks of [the earlier comparison](../../RENEW-CAUSES-20261213-001/renewal/together.md#how-much-a-list-of-causes-buys). Equivalently, a rate below is the chance on the next draw multiplied by the current whole population. Nothing is removed from the actual history. Until the stop, apart from the total and $H$, the two sides have separate predicates. Any internal payment applies the usual two-completion operation to its own predicate. The intact $H$ fits either total. The names from each side in its menu are exactly the letters that can flip singly in that side's predicate. A joint flip with a letter of $H$ realizes each such possibility.

Each side always contributes at least one name to this menu. Its number of descendants is odd, and the side predicate admits complements, by induction from the displayed factors. Every actual part has even size by its fixed parity and complement symmetry. A part outside the menu of $H$ cannot mix sides, since a flip across sides in a product requires a single flip in each. So an odd number remains with $H$ on each side.

Write $s,r$ for lower bounds on the two contributions. Start at $(5,17)$. On $S$ use five until its first internal payment, thereafter one. While the bound is five this change has rate at most $20/(s+r+5)$. On $R$ initially count the free letter and the three mixed groups. Keep tracking ordinary mixed groups as in the [collection proof](../../FREE-CAUSE-20261212-001/turnover/names.md#how-to-follow-one-part). A double in a tracked mixed group discards that group and does not count its new receipt. This loses at most six. A cross involving a tracked name adds the fresh six and loses at most three names on each touched tracked group, including a newly separated opposite pair. A free letter simply disappears when spent. A cross to an untracked list has the same new mixing factor, since both values of each input are required in the two independent predicates. Other services leave the tracked factors intact. All tracked names are singly flippable. Thus drop the bound $17\to11\to5\to1$ at successive tracked doubles, whose combined rate is at most five since each first name has at most five such partners.

If the contributions are $a,b$, the menu of $H$ has $6+a+b$ names. The rate for stopping is
$$
 12+\frac{2ab-30}{5+a+b}\ \ge\ L(s,r)=12+\frac{2sr-30}{5+s+r}.
$$
The first term with the subtraction counts touches of $H$ and the positive fraction adds all crosses. The expression increases separately in each argument. Its minimum is eight.

Use a slower stop with rate $L(s,r)$ and let the bounds deteriorate at the two upper rates, ignoring intervening payments in the count. This comparison really delays the stop. Couple while the true and comparison processes are alive, letting the comparison keep componentwise smaller bounds. Use a common stop at the smaller rate, allowing extra real stops. Whenever the $S$ bounds agree at five the comparison rate of deterioration is at least the real rate, since its $r$ is no larger. The same holds at equal $R$ bounds by the constant rate five. Use the real deterioration also on the comparison at equality, and allow extra deteriorations there. At unequal bounds one real change cannot jump past the comparison. These competing rates construct a coupling by successive exponential waits. All outside work is independent of the full local draw sequence in $Q$ by independent actual factors. In particular we can run the comparison without looking at the identities of the local draws.

## Which later payments have been paid for?

Let $K$ count all family services before the actual stop described above. Register **all** reachable losses made in this family before it, starting with $h$ and testing every still eligible predecessor by [literal omission](../instrument.md). Keep a registration at the stop only while its own receipt is unspent. Set $T$ to the later of that stop and the last expiry of these retained receipts. Further losses can occur through $T$. Do not extend $T$ with their receipts.

Each payment acting in one part increases the number of parts by $d-1$, with $d$ children. A loss needs $d\ge2$. After $j$ services in the family the sum of these increases is at most $\lfloor j/2\rfloor$, by the [supplier rank bound](../../FIRST-DEPARTURE-20261213-001/restart/proof.md). Each charged supplier has spent at least four of its names, and only $2j$ names have been spent. Thus at the stop with $K=j$ there are at most $l=\lfloor j/2\rfloor$ receipts to follow. If a second target $g$ occurs after this stop, its actual direct predecessor $f$ needing $h$ was registered and had to survive through $g$, so $g<T$. The same coverage holds for arbitrary further links up to $T$ itself. Count every payment only once.

For $k$ currently retained receipts and family size $m$ consider $(m-4)F(k)$ with
$$
 F(0)=1,\qquad F(k)=\prod_{i=1}^k\frac{3i}{3i-2}.
$$
Every expiry now takes place on a service **inside** the family. Each of the $k$ receipts expires on the next family service with probability at least $6/m$, and deleting several together saves at least their number times the last increment of $F$ since its increments decrease. The expected next value before stopping is at most $mF(k)-6k(F(k)-F(k-1))=(m-4)F(k)$. Stopping at a finite service cap and taking a limit proves the mean number of additional services through $T$ is at most $(m-4)(F(k)-1)/4$. This sharpens the [common price](../../RENEW-CAUSES-20261213-001/renewal/shared.md) for these internal expiries. It remains true if the old receipt $H$ is still intact when the cross ends the comparison.

Consequently, on prefixes with a first actual link, the conditional mean total increase in part count from release through $T$ is at most
$$
 B_j=\frac{j+(j+1/2)(F(\lfloor j/2\rfloor)-1)}{2},\qquad m=6+4j .
$$
This sums **all** splits on these tapes, including payments before the first link, other branches and the last service. The number of distinct second targets costs at most $B_j-1$ in conditional expectation because the earliest first link already accounts for a split and cannot be such a target.

There is no first link for $j<3$. At three the local share of first links is at most $128/455$ by [the three-draw calculation](../../FIRST-DEPARTURE-20261213-001/restart/earliest.md). Any additional restrictions outside can only lower it. Use one for $j\ge4$. These bounds multiply the price above because the event of any first link is decided by the stop. For clarity, if the actual stop has conditional count $j$, **first** multiply by the upper probability over local choices, using their independence of that count. The resulting functions of $j$ are nondecreasing, so then substitute the slower stop. This does not condition any new receipt's future on how long that artificial comparison would have lasted.

## Exact probability bound including the infinite tail

At $j$ local payments, the comparison gives the next payment weight $6+4j$, stopping weight $L$ and each change of bounds its stated rate. Divide by their sum. [Exact arithmetic](price.py) distributes this probability, finishing all one-way changes at fixed $j$ before advancing. For $K=2l$ or $2l+1$ all the required prices at large $l$ are at most $b_l=(l+3/4)F(l)$. Starting at $2l$ the conditional chance of two more services is at most
$$
 \sigma_l=\frac{(4l+3)(4l+5)}{(4l+7)(4l+9)}
$$
using rate eight alone. The conditional expected price from this point, including all later possibilities, is at most $8b_l$. Indeed $8b_l\ge (1-\sigma_l)b_l+\sigma_l8b_{l+1}$ since
$$
 \frac{1-\sigma_l}{1-\sigma_l b_{l+1}/b_l}
 =\frac{(32l+48)(3l+1)}{(4l+7)(4l-6)}\le8\quad(l\ge8).
$$
First use a finite number of pairs of services with zero payoff for going beyond them, then take the increasing limit. For the probability alone charge one for any reach of the tail.

With 512 terms the upper roundings are $0.032966$ for the first-link probability, $0.975596$ for total divisions above one child on successful histories and $0.942631$ for distinct second targets. The last two **include** at most $0.171726$ for everything from 512 on. The pilot at 16 terms took 0.01 seconds. The 128-term check took 0.04 seconds and the 512-term calculation under one second, with less than 16 MiB peak resident memory.

    prlimit --as=268435456 -- python3 -B research/PAY-RETURNS-20261213-001/accounting/price.py

## Reapply at the actual output

For each linked loss reached inside the family by $T$, take every newly separate even six other than the part with its receipt which meets these same conditions. Specifically require an intact supplier six present in the omission as well, so its even sections contain no constants. The actual menu of the receipt must consist of exactly the displayed 28 names with exactly those factors at one total. Require a single function of the restored input letters alone that gives the parity of the indicated five on every omitted word with odd entrance, simultaneously over the other exterior settings. An empty odd section is harmless. These are tests on the finite prefix at that loss. One part is one entry, regardless of how many descriptions work. The conditions hold at the opening used here and at any new use of the same nine payments on a separate even six. More generally the calculation needs only the inequalities above.

The number of qualifying parts at any one such loss is at most $d-1$. **Every** entry with a next passage has a first actual link. Hence the expected number of eligible entries one passage later is below $122/125$. Include all of them, even if several follow the same payment. The stopping rule and membership up through each output are decided at its own prefix. Earlier receipts may expire later, in parts that will also be used to test a new entry. There is no need for independence. Condition separately at each output, sum first over bounded prefixes and then over all prefixes. The expected number of paths after $n$ passages is at most $(122/125)^n$ from one entry. Multiple paths can reach the same physical loss. Counting those paths separately here only enlarges the bound on existence. Thus there is almost surely no infinite succession of such passages, even chosen in hindsight.

This rules out returns through an arbitrary first cause and a second actual target, and any number of linked payments within the same interval, **when those passages are repeated indefinitely**. It permits finite returns. It leaves open continuing via a loss after $T$ whose predecessor was itself earned after the original stop, or through a part without the tested exterior. An infinite line need only [revisit some bounded sizes](../../RENEW-CAUSES-20261213-001/renewal/bounded.md).

## Both sixes from the one payment

The preceding calculation deliberately waited for physical first use. For actual second targets one can stop each retained record at the [effective ending](../review/isolation.md). Start at the same $K$, now retaining only *effective* records. Include the ending draw itself. No other part of the conditional computation changes. Some paths counted using physical expiry may stop earlier in this version.

Each effective record ends at rate at least eight inside the family. Replace $F$ by
$$
 F_8(k)=\prod_{i=1}^k\frac{2i}{2i-1}.
$$
The increments decrease and $8k(F_8(k)-F_8(k-1))=4F_8(k)$. The same stopped expectation proof and the same tail bound apply, since the ratio of successive $b_l$ only decreases. At 512 terms the bound for the total increase on tapes with a first link is **0.434473** per side, including at most **0.045092** for the tail. For distinct second targets it is **0.401508**. The first-link probability bound is unchanged.

    prlimit --as=268435456 -- python3 -B research/PAY-RETURNS-20261213-001/accounting/price.py 512 --effective

In particular, **together** the two sixes of the named payment cost at most **0.868946** in expected total divisions on the respective successful tapes and **0.803016** in expected distinct second targets. The probability of any first link through them is at most **0.065932**. One physical birth cannot act in both families. Linearity and the union bound require no independence. This prices the work from release, conditional on the opening. It leaves other descendants of the opening outside these two sixes uncounted.

The [backward computation](../first/arithmetic_review.md) reduces the tail multiplier from eight to $1409040/351571$ at this cutoff. The two families together then cost at most **0.823942** total divisions on the successful tapes and **0.758013** distinct second targets. The same forward computation with the improved tail verifies both values.

    prlimit --as=268435456 -- python3 -B research/PAY-RETURNS-20261213-001/accounting/price.py 512 --effective --tight

## Longer physical check

The [common order from the fourteenth birth](../returns/another.md#one-infinite-physical-order-from-the-fourteenth-birth) gives a second independent check on what the two releases can do. The two-sixteen version checks through 63 births in the original numbering. For the version using a surviving single name the diagram in that order exceeded both 512 MiB and 2 GiB at depth three. One [fixed bijection of all fresh names](prefix.py) keeps names from the same subsequent work close in the diagram's variable order. It never rearranges a payment and is identical in the paid and omitted tapes. At depth two this took 1.78 s and 61,432 KiB. Through birth 63 it took 17.01 s and 111,020 KiB. All 14 immediate links and seven retirements passed in this numbering too.

    timeout 90s prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/PAY-RETURNS-20261213-001/accounting/prefix.py --depth 3
