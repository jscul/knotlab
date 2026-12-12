# Uniform first names give infinitely many new losses

**Standard statement.** With probability one the [uniform first name, then uniform partner draw](../instrument.md) removes all 36 meetings of two older intact sixes only in the first preparation at infinitely many different births. There are infinitely many such reports with mutually distinct monitored groups. No claim is made about their density in the sequence of births.

**Nearest known result.** The [one-name service bound](../../EIGHT-MAKERS-20261211-001/names/proof.md#waiting-for-a-local-choice) guarantees that every available name is eventually used. It need not wait for any particular partner. [New differences between consecutive outputs](../../RANDOM-DIFFERENCES-20261212-001/names/proof.md) occur only finitely often under this drawing. Here a birth affects older outputs without using either one.

## A risk in following the next six

Use the [decomposition and menu bounds](proof.md). Starting at Q there is almost surely an infinite path of successively younger sixes obtained by using two names from the preceding six in one birth. Some sixes may have been in use for a long time by the time we know they belong to a path. Starting a fresh trial on each of these retrospectively would be incorrect.

We will show that infinitely often a six can be recognized **while still fresh**. The observable condition is that every old missing word setting in the first preparation admits exactly the mixed even words on that six, when it admits any, and that each such setting admits all mixed odd words in the second calculation at the odd entrance. Here and throughout the test, an old setting fixes every other available internal letter, with the respective original entrance exteriors as in the [criterion](../criterion/proof.md). The first table therefore factors off this six. The test can be made from finite tables with no future information.

On a path without any such opportunities from some vertex onward, the following conditions are necessary. Number the successive births using two names of the *same* six by their chronological order among those doubles. There can be at most three. Let $c$ denote the number of names in the complete menu at the stated draw in the first history.

1. At every path vertex its six names are first used by a double, with $c\ge8$.
2. To follow its first double as the next vertex, the next use of the remaining four must be a double, with $c\ge6$. It could occur after the next vertex has itself had children.
3. To follow its second double there is no further charge.
4. To follow its third double the last two names must be spent together with $c\ge4$. The two others may be residual names of an ancestor.

These are necessary tests only. They may ignore many ways in which a proposed path could fail. The first and last menu sizes in particular require the availability of an actual trial if the indicated other names are missing. See [why the tests apply](proof.md).

## A simultaneous bound without independent paths

Fix a starting birth index (zero for Q) and a finite string of $m$ child indices in $\{1,2,3\}$. Each index specifies the next vertex, so the first-use test applies to each of the $m$ parents. Follow named vertices when they are born. The following accounting reads only the finite past.

* Start a test on the six names of each required vertex as it appears. Its first hit must be an internal pair, earning multiplier $9/5$.
* For index 1 start a test immediately afterwards on the other four names, earning multiplier $7/4$ for an internal pair at their first hit. Start following the child immediately, even before the four are hit.
* For index 2 wait for the second double, then start following its child. For index 3 wait for two doubles using four names with no intervening single use of this vertex. Test its last two names, earning multiplier $9/2$ at their first hit together, and then follow that child.
* Require the stated menu bounds at the hit. Ignore other restrictions on the history. Any failed required hit sets the running product to zero. No hit on any pending test leaves it unchanged. If a required continuation becomes impossible one may also set it to zero. A finite string is successful only when every outstanding ancestor test has passed. Every required child, including the last one, must actually have been born.

Pending sets are disjoint. There may be several ancestor fours, and at most one other pending set, either a six or a pair at the current vertex. All the still unused names on one six are interchangeable, hence in a single complete menu. Every unordered pair in a given menu of size $c$ has probability $2/[N(c-1)]$ at this draw, where $N$ is the number of available internal names. The common factor cancels when comparing the following counts within each menu.

Suppose $a$ ancestor fours are pending in this menu and the other pending set there has size $d=0,2$ or $6$. There are
$$
   \binom c2-\binom{c-4a-d}2
$$
pairs hitting at least one test. A pair hitting two tests fails. A successful internal pair pays for just one test. The weighted counts for a four, a six and a pair are respectively $6(7/4)=21/2$, $15(9/5)=27$ and $1(9/2)=9/2$, or zero if the menu bound fails. Their sum never exceeds the displayed count.

* For fours alone, one needs $c\ge6$ to pay even one, giving at least 14 incident pairs. For $a\ge2$, already $\binom{4a}2\ge14a$.
* With a six alone $c\ge8$ gives at least 27. For $a\ge1$, $\binom{4a+6}2\ge14a+27$.
* For the pair alone $c\ge4$ gives at least five. Together with one four, already at $c=6$ all 15 pairs hit a test and $21/2+9/2=15$ exactly. With $a\ge2$ use $\binom{4a+2}2\ge(21a+9)/2$. This case allows a descendant's last pair to compete in a menu consisting entirely of that pair and its ancestor's four.

Thus the running product, starting at one and held fixed on completion, has conditional expected next value at most its current value. For any finite horizon its expectation is at most one by iteration. A completed successful string with $i$ indices 1 and $j$ indices 3 has product $(9/5)^m(7/4)^i(9/2)^j$. Let the horizon increase to obtain the bound $(5/9)^m(4/7)^i(2/9)^j$ on its success probability.

Sum over **all** index strings. The probability of any such path of length $m$ from that specified birth is bounded by
$$
 \left[\frac59\left(1+\frac47+\frac29\right)\right]^m
 = (565/567)^m .
$$
It tends to zero. A countable union over the starting index rules out even a random start of an infinite path with no fresh opportunity. This argument never conditions a draw on which vertex is eventually chosen. It controls lengths along such paths, not waiting times in physical births.

## Turn observed sixes into successful trials

Almost surely infinitely many different sixes therefore meet the observable condition before their first use. Look for one, taking the earliest birth index in a tie. Waiting and reading this condition changes no draw. On the first side no meeting with the outside is possible, because the six has fixed parity in a product of missing words. Throughout internal growth the same separation holds. In the other calculation the inclusion for odd entrance survives arbitrary intervening outside births. Each new outside missing word requires both old completions, so both also work on the odd side for each permitted internal word. Internal births update the even and odd tables separately with the same two-completion rule. This gives all the positive witnesses needed on the odd side even if other witnesses there are available too.

Within the growing part the first four local draws occur almost surely. Until each next one a particular eligible name there has first-choice chance $1/(6+4n)$ at global stage $n$, with divergent sum. The conditional local draw is exactly uniform first name and then uniform partner, since the first-history factor is separate. Thus the local [three successful classes through four births](../early/check.md) have combined probability $p=16/4641$ each time a trial starts. Each success counts at its actual global birth, however many outside births intervened. The first-side refusal is exact. The second-side acceptance needs just the supported odd witness. The explicit directed route alone would also give a fixed positive lower bound.

Wait until the fourth local draw before looking for another intact six. Each completed trial excludes only finitely many possibilities, and subsequent trials begin on a fresh six and create their monitored outputs after the previous trial. The chance of $h$ consecutive failures from any fixed trial number is at most $(1-p)^h$ by iterating conditional probabilities. A countable union over trial numbers gives infinitely many successes almost surely on disjoint group pairs. No independence of the trial start times and no positive frequency per global birth is needed.

## One of the two groups can carry the next change

There is a stronger conclusion than infinitely many disjoint reports. Almost surely there is an infinite sequence of qualifying births such that the groups watched at the next one are made by successive **actual uses** inside one of the two groups just affected, including its descendants.

Keep even just the successful ordering of the [fourth-birth example](../criterion/proof.md#earliest-event-and-exact-control), allowing renaming. Its per-trial probability is at least $16/13923$. After this loss the birth making the untouched group $B$ accounts for the two original inputs of one separate piece. The other piece took three, with one original left. In the even table every exterior still present permits all mixed even words of $B$ and none odd. In the odd table the very same exterior permits all its odd words. Indeed changing the parity of $B$ alone toggles the original total and makes the original six automatically mixed. All the other tests remain satisfied. This is also the direct computation of the trigger. The fresh factor and odd support therefore hold globally after any intervening outside actions.

Now restrict **observation** to the actual descendants of $B$. There are infinitely many local draws almost surely by the same first-name service argument. Their conditional law is precisely the local first-name law starting at a mixed even six. The odd table need only contain the protected copy. The proof just given, run on this local process, yields another such successful trial at finite local and global times almost surely. Its internally observed source and its monitored groups are reached by a chain of real births from $B$ because the entire first-history part is separate. Its positive second-history witnesses lift to the global comparison. Repeating this argument at the successive observed successes and taking the countable intersection proves the assertion.

This is a selection from the history, never a prescription of a birth. It makes no assertion of new kinds of readings at successive stages, that every affected group can continue, or that growth identifies this succession by itself. [Direct count of the simultaneous tests](check.py) checks 768 combinations of pending sets and even menu sizes through 64. Equality holds at sizes six and eight. The inequalities above cover all sizes.
