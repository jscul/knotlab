# Paying for arbitrarily large preparations before the loss that uses them

**Result.** Under uniform first names and uniform legal partners, the [mixed return exclusion](proof.md) still holds after adding any number of the following changes between a sixteen and its next listed entries. Take either original five. Three separate uses of one name each leave an opposite pair. At the last use change to the other supplier's surviving mixed group, if eligible, and change the protected receipt to the one just issued. Repeat, shortening that group down to two, or go to any of the usual entries from a later loss. The intervening preparation, time, menu sizes, number of divisions and number of resulting entries have **no fixed bound**. Each change of receipt must correspond to an actual causal loss. This covers the [arbitrarily large delayed preparation](../mark/boundary.md), including all the collateral parts it can release. An individual line can switch among the different priced returns.

**Nearest result.** The [four early cases](../late/review.md#the-24-and-the-three-26s) give a first extension after three immediate crosses. Their own table test counts an additional part of size 24 or 26 at weight $7/4$ with relative price below $0.988$. Here a count before the interposed loss replaces the early restriction. The large price possible **after** allowing an arbitrary preparation is real.

## Which changes are allowed

Enter the specified sixteen at $g$. Take the entire family of its sixteen names and everything it issues, including all descendants of put-aside parts. The original separate pair is priced separately. Conditional on a service in the sixteen's family the first-name rule is exactly the same rule in that family. Its size is $m=16+4k$ after $k$ such services. All actual outside work stays on the tape.

Initially follow either original five and protect the receipt of $g$. While following $r\ge3$ remaining names require their ordinary mixing predicate, on a separate list with the untouched protected six, both otherwise entering only in the common total with the remainder. Thus both lists share a complete menu, possibly only one among many in this family. They can flip one letter apiece with tails mixed. This form persists when other letters are used. A single use of the followed list with an outside partner forces mixing of its remainder, since both old orientations are required. At a triple this separates an opposite pair. Stop this way of following if both inputs lie in the list, or the protected six is used. An earlier failure of the table description can only reduce our upper bound.

Call the last single use, leaving the pair, $h$. Require the actual preceding loss to restore a meeting lost at $h$ by literal omission. There are two simultaneous options for observations.

1. From $h$ take **all** directly dependent losses $f$ before its new receipt is used, and every eligible [small entry](proof.md#what-is-counted) newly produced at each $f$. The other partner at $h$ may have come from an arbitrarily prepared group. The resulting entries can in turn use their own rules.
2. Also follow the remaining original names of the **other physical supplier** used at $h$, if there are three to five and they have the specified ordinary description with the new protected receipt. Follow that entire remaining list, with no subset choices. The next $h$ must itself be a direct causal successor. At most one such continuation is followed per $h$. One can also end the succession by option 1 at **any** earlier $h$.

Include all the original transitions straight from $g$ as well. An entry made at $h$ itself is already counted at the preceding loss. Neither option tests the future to determine whether to charge it. If there are two descriptions after the same event they can both be counted. A new deadline never lengthens the literal comparison for a previous link.

## The age at the changes

Let $c$ be the current complete menu size shared by the $r$ names and the protected six. Conditional on the next service anywhere in the family, the respective chances of one qualifying single hit, and of any hit on these $r+6$ names, are $s/m$ and $t/m$, where

$$
 s=\frac{2r(c-r-6)}{c-1},\qquad t=\frac{(r+6)(2c-r-7)}{c-1}.
$$

This counts potentially successful hits by the draw, dropping the additional causal test. A safe wait outside both lists increases $m$ by four. At every eligible $c$ one has
$$
 s/(t-4)\le r/(r+4),\qquad s/t\le r/(r+6).
$$
For the first inequality, multiplying by $(c-1)/r$ leaves a difference of $(r+5)(r+2)$ on the favorable side. Thus the expected value of the new $m-4$ on reaching a qualifying single hit, zero if spoiled, is at most $(m-4)r/(r+4)$ from the present size. Indeed with $a=r/(r+4)$ the bound after one more draw is $s+(m-t)a\le (m-4)a$. Induct on a finite horizon and increase it. The same argument at unit value gives the second bound. This allows changing menu sizes throughout.

Each change $h$ needs at least the last hit at $r=3$. The later changes through this same option thus cost at most $3/7$ each on size and $1/3$ on count. From any one current list the expected sum over later changes of $m_h-4$ is at most $3(m-4)/4$, and the expected number is at most $1/2$. In particular an infinite succession without an exit has probability zero.

Use these two analytic bounds at size 104. For $m=100,96,\ldots,16$ compute the following exact upper bounds backwards. To sum $k_h=(m_h-16)/4$, give a success at the next draw the current reward $R_m=(m-12)/4$. For a count use $R_m=1$. At size 104 take respectively $3(104-4)/16$ and $1/2$ for each starting $r$. At each earlier step put
$$
 B_2(m+4)=R_m+\max_{j=3,4,5} B_j(m+4),\qquad
 B_r(m)=\max_{c}\frac{s B_{r-1}(m+4)+(m-t)B_r(m+4)}m
$$
for $r=3,4,5$ and every even $c$ from $r+6$ up to $m$. At the final hit of a triple the first term pays for both an exit and the option of changing again. Ineligible restarts only reduce it. The [exact recursion](extended.py) gives, using $2B_5(16)$ for the two initial lists,
$$
  \mathbb E\sum_h k_h < 0.32,\qquad \mathbb E\sum_h 1 < 0.054.
$$
The size 104 is where a uniform inequality takes over. It is not a cutoff on the histories, the number of changes or their preparations.

## Charging every possible exit

Here are the details with a new set of proof weights. Give the sixteen $5/8$, the twelve containing the latest receipt $1/10$, and keep the pair at $1/8$ and the other entries at one. The [combined rank price](proof.md#counting-the-receipt-as-well) now uses $b=11/10$, $l=9/40$ and an extra charge $5/8-1/10$ per trigger. An independent ten that can start a trigger must be disjoint from the current protected receipt. If that receipt is in the ten, permutation symmetry of its six untouched names and uniqueness of the four force it to be the six in this ten. The trigger would require spending it. At each other acting ten the conditional trigger price is at most
$$
 c=(5/8-1/10)(6/45)(14/20)(36/91)=63/3250.
$$

A trigger yielding a direct successor of $h$ cannot already be in progress at $h$. A fourteen in the middle of the two successive services was made by a nonsplitting double, so it was not issued by $h$. If it was already independent before $h$, either $h$ itself interrupts the two services or it acts in another independent part. In the latter case its omission cannot matter for a meeting lost in this fourteen. This is one place where it is important to count an actual link. We can count every earlier or later service inside an eligible ten regardless of whether all the other omission tests would pass.

At $h$ the whole family has size $16+4k$. Use the original virtual history with its original outside pair frozen, all $k$ services paid, and every subsequent draw before the new receipt is used. Include parts put aside even before $h$. Charge **all** possible later qualifying divisions in these descendants. The weighted rank at the final cut overcounts them because the earlier increases were nonnegative. The new receipt contributes no supplier charge, and the original frozen pair is subtracted as before. The initial fives and initial protected six together with the first $k-1$ added sixes give $k+2$ other suppliers. They have altogether $2+2k$ positions used, including the two missing positions of the initial fives. For this table $v_6=23/200$ and $v_r\le v_6+(197/1000)(6-r)$ for $0\le r\le6$. There are at most $5+2k$ further safe services in conditional expectation. Thus at this observed $h$ the total expected exit weight is at most
$$
 (k+2)v_6+(2+2k)(197/1000)+(5+2k)(v_6+c)
   =(10111k+16847)/13000.
$$
This handles unbounded outside preparation in that family, including the release of parts whose earlier group did not carry the previous loss. Summing against the preceding age and count bounds gives at most $159433/500000$ per initial sixteen.

For the original entries use the same early averages as before. Add the trigger charge per expected safe service **in which a ten can act**. At the ten there is the possible first service, never the second (fourteen), then at most $9$ expected further services if both were reached. The bound is $5/8+(7/16)9$. At either twelve and at the sixteen no trigger can start during the three averaged draws since the pre-draw sizes are wrong. Use the probability of reaching all three times respectively $12,9,11$ subsequent expected services for the outside twelve, inside twelve and sixteen. In a single-parity start simply allow all $m/2$ expected services. At an equal pair the odd-six redemption costs at most $3(v_6+c)/4$. The [exact evaluator](extended.py) gives the relative upper bounds below.

| Entry | Expected next weight divided by present weight, rounded up |
|---|---:|
| Ten or pair | 0.949610 |
| Twelve with outside receipt | 0.988112 |
| Twelve with inside receipt | 0.924666 |
| Sixteen including the new changes | 0.939914 |
| Single parity with up to two exclusions | 0.833689 |

From the sixteen this sums the price for all direct exits and all additional exit prices, counted for every finite number of changes. This does not condition a price at one cut on a later successful change. Sum nonnegative counts at observed times. As in [the basic iteration](proof.md#check-and-iteration), $j$ passages between listed entries have probability at most $\min(1,10(0.99)^j)$, even counting paths that overlap one another. Each passage from a sixteen can include arbitrarily many losses changing the protected receipt. An infinite final succession of changes alone was already excluded. The passage count is distinct from the number of actual births or even the number of intervening causal links.

[A double before a change](doubles.md) shows why the single-use restriction matters and removes part of it. The methods can also be used with the [large monitored collections](../late/unbounded.md), under the conditions stated there.
