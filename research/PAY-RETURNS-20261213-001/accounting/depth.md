# Paying for all actual losses at any fixed number of links

**Theorem.** Fix any reachable finite history up to a specified actual loss. Use uniform eligible first name then uniform legal partner. Count a physical payment once at each number of [literal links](../instrument.md) by which it can be reached, even if many paths reach it. Include every intervening payment. For every **fixed** number of links the total count has finite mean and even finite moments of every order below two. Almost surely every sufficiently late endpoint, including ones selected in hindsight, requires at least
$$
              (1-o(1))\log n/\log\log n
$$
links at birth $n$. This does not give a uniform bound on the total at increasing depth.

The [four-depth estimate](../returns/arrival.md) pays for an entrance by earlier expiry times. Here we can avoid pricing all the preparations of a large part on every payment. The inputs can be located in short lists **before** the payment. Use the [simultaneous estimate](../first/menus.md) for a finite horizon $2n$. Except on a set of probability $O(n^{-3})$, each actual menu at every earlier cut has a description by one total parity and separate predicates on disjoint lists of size at most $D=C\log(2n+2)$. The initial history is fixed, so a bound proved from the seed also holds conditionally, dividing by its positive probability. Enlarge $D$ to at least six. Choose one qualifying description by a fixed tie rule for each observed menu before the draw. Stop counting at the first failure. This use of a bad event never conditions the next draw on future success.

## Which payments could matter

For the starting loss mark its entire resulting family. For each reached loss on two inputs of a single list, again mark its entire resulting family, including its new receipt. Keep all descendants of this family marked. An omission inside an independent part cannot restore the loss of a meeting in an unrelated part. Distinct actual parts never merge. For every comparison end its record at the [effective stopping rule](../review/isolation.md). Permit a last successor on a draw that first leaves its intact receipt by itself.

For a loss across two different lists, mark all surviving inputs of **those lists**. Keep the untouched receipt $H$ separate. Until it is spent, an actual payment with two marks puts all six new names among the marks. A payment with one mark removes that mark and leaves its fresh six unmarked. An unmarked payment creates no marks. The two restored old letters on the omitted tape belong to the marked predicate only.

Here is why a direct successor must spend a mark. Apart from their total, the two tapes have the same unmarked predicate, separate marked predicates and, on the actual tape, the mixing condition on $H$. This holds just after the original payment by requiring both input orientations at the indicated parity. Each input list must allow both values independently of the other. It persists on paying two letters of the same class by the two-completion rule. On paying one from each class the two universal tests separate, and the fresh mixing test can go with the unmarked class. Keep the whole family, including any later separations. The actual $H$ can fit either starting total. No meeting involving $H$ is restored on the other tape.

If an unmarked payment were a direct successor, take two omitted words witnessing the restored meeting after that payment. For an unmarked watch use their unmarked assignments with any actual marked word. For a partly marked watch use their unmarked assignments and the single marked flip from the actual **before** witness. For a wholly marked watch take that before flip and any feasible actual unmarked assignment. The marked factor did not change. In each case fit the first total on $H$ and keep it fixed for the two-letter flip. This restores the meeting in the actual after relation, a contradiction. If an omitted input is absent or a retained operation illegal there is no link to begin with. This proof does not require recovering an old causal explanation from today's relation.

## Keeping the accounts together

Let $N_t=N_0+4t$ be the whole population $t$ births after the chosen start. Let $x_i(t)$ be the expected sum of still effective mark counts of payments reached in exactly $i$ links at that cut, stopped as above. A physical child has the same price whatever the explanation. Pool before charging the child. Multiple parental upper bounds can only overpay for it.

For one live record with $y$ marks, the chance of a two-mark payment is at most $y/N_t$ and it adds at most four. Ending removes the old $y$ with chance at least $8/N_t$. At an ending service that adds marks we can still overpay the increment. The remaining expected mass is at most $(1-4/N_t)y$.

A successor spends a mark. Count both possible orientations with a marked first name, since each legal pair in a menu of size $m$ has identical probabilities in its two orders. A cross costs at most $2D$. For the same-list case at most $D-1$ partners can cost $m+4\le6(m-1)$. Thus the conditional expected new mass is at most $16Dy/N_t$. The probability of any direct target for the record is at most $2y/N_t$. In particular
$$
 x_i(t+1)\le(1-4/N_t)x_i(t)+(16D/N_t)x_{i-1}(t),\qquad x_{-1}=0 .
$$
Initially $x_0(0)\le N_0$ and the higher terms vanish. Multiply the polynomials with nonnegative coefficients majorizing this recursion. The constant factors telescope to $(N_0-4)/(N_t-4)$, and the sum of the normalized linear coefficients is at most $C_1D\log(t+2)$. Products of $i$ distinct coefficients sum to at most the $i$th power of their sum divided by $i!$. Hence
$$
 x_i(t)\le\frac{C_2}{N_t}\frac{(C_1D\log(t+2))^i}{i!}.
$$

In the block $n\le t<2n$ the expected number of distinct targets at depth $i+1$ is at most
$$
 \sum_t 2 x_i(t)/N_t+n\Pr(\text{bad prefix})
 \ \le\ \frac{C_3}{n}\frac{(C_4\log^2(2n+2))^i}{i!}+O(n^{-2}) .
$$
Indeed outside the stopped count **at most $n$ payments** per depth could be lost, irrespective of the number of paths. For fixed $i$ sum over powers of two. For $1<p<2$ multiply each block's mean by $n^{p-1}$ to bound its $p$th moment. The sum of the resulting $p$th roots converges, so the full count has finite $p$th moment. This includes every separate and continuing route under the same weighting.

For the almost-sure assertion count the exceptional event just once per block. Sum the stopped terms up to $i=(1-\epsilon)\log n/\log\log n$. They are increasing over that range for large $n$, and $i!\ge(i/e)^i$ gives a total at most $n^{-\epsilon+o(1)}$. The sum over dyadic blocks converges. The probability of any such later violation tends to zero by the union bound. Take countably many positive $\epsilon$ tending to zero. This concerns every arrival at once, including shortcuts. [Independent argument using the two list sizes](../review/weighted.md)

**Limit.** Neither the factorial nor the time estimate makes the total over unbounded depths summable. They require a surviving line to earn new losses repeatedly, without settling whether it does. The estimates for [returning to sixes](universal.md) control different events.
