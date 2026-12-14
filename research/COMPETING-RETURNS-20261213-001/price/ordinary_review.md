# Independent review of a loss within one predicate

**Verdict.** The proposed upper bound on the conditional mean number of all literal direct successors is valid:

$$
  \frac{s-2}{4}+\frac{m}{4}(3/5)^{\lceil D/6\rceil}.
$$

Here $s$ counts the names in the predicate supplying both physical inputs. The number $m$ counts the **whole** actual family immediately after the loss, including every part the payment puts aside. The number $D$ counts names in a chosen collection of ordinary mixed groups of size three through six. These must be separate factors before selecting the total in the full representation. Their one-group projections in an actual fixed-total table would be an insufficient premise. The proof allows other unmarked requirements if they too occur on disjoint names from the initial affected predicate and remain necessary on omission. The only weighting used is uniform eligible first name followed by uniform partner.

**Which payments can matter.** Write $W$ for the source receipt. The actual predicate, off its single total, is
$$
 M(W)J(p(W),R)B(U).
$$
The $s-2$ surviving names of the supplying predicate form $R$. The omitted source may relax $J$ or tie its old inputs to other names, but it still requires $B$. A red-red payment adds its six to $R$. A payment with just one red requires both values of that name at fixed surviving red letters and $p(W)$, and gives an unmarked mixed six. In particular crossing a red name with an ordinary group still gives a fresh *unmarked* mixing test. An unmarked-only payment acts on $B$ and leaves $J$ unchanged. The compulsory backward orientations preserve necessity of the updated $B$ for every retained history, including service in later separate parts. A watch containing a name of $W$ cannot be restored on the literal omission. [Two-completion and factor argument](../accounting/raw.md#inside-the-24-after-the-first-division)

Keep every previously tracked group until an actual touch. A cross involving the collection shortens its touched groups, discards opposite two-name remainders from tracking, and adds the new six. A double inside a group removes it from tracking. Suppose an unmarked-only payment loses a surviving pair that remains offered on omission. The omitted witnesses give its required two-letter or one-letter flip in the updated $B$, if any unmarked letter is watched. For the red part of the watch use an actual **before-payment** witness, retaining its value of $W$. A single red flip can be oriented either way. If an ordinary group survives, its letters can fit the combined actual total while preserving the unmarked watch. With no tested letter there, use a mixed word of either parity. With one there, keep two others opposite and fit the starting bit. With both there, exchange opposite tested letters and use a third to fit parity. This constructs an actual post-payment witness, a contradiction. In particular this argument works when $J$ fixes $p(W)$; it never asks $W$ to supply both parities.

The last tracked group can disappear only on its internal double. This payment itself preserves every actual old surviving watch. Choose the fresh six even, so its two old inputs are opposite in both backward orientations. The group's residual slots, at least one, are then unrestricted. Retain an actual before-payment witness on all other predicates and use a residual slot to fit the new total. If that slot is watched, choose its starting orientation and flip it in the second word. The new six cannot be among the old watched names. [Last-double calculation](../structure/last.md#which-flips-can-see-the-entrance-total)

**Price while the collection survives.** Count only family services up to the [effective receipt deadline](../../PAY-RETURNS-20261213-001/review/isolation.md#the-rate), using the extension that counts the first service isolating $W$ before closing its record. The killing rate is at least eight in units where eligible first names have rate one. With $y$ red names left, let $a,d$ be the rates of safe services using one and two reds. Then $a+2d\le2y$ since each endpoint is marginally uniform on eligible names. Each single subtracts one red and each double adds four. The drift of the count of safe red-touch services plus the live allowance $y/4$ is at most
$$
 \tfrac34 a+2d-8y/4\le0.
$$
Killing discards the current allowance. This calculation even bounds all red touches before expiry if tracking has already ended. Truncating and taking increasing limits gives the first term of the verdict.

**Price following extinction.** Let $D_t$ be the current number of tracked names and $m_t$ the current population of the whole family. A cross never decreases $D_t$: even two size-three inputs discard at most six names and issue six. A tracked internal double decreases it by at most six. The groups share one actual menu of size $c$, since any two of their members can flip there while their other letters fit the total. The double rate is $\sum_i r_i(r_i-1)/(c-1)\le6$. For $D_t\le6$ it is at most $D_t$ by first endpoints. For $D_t\ge6$ use $5D_t/(D_t-1)\le6$.

Set $w(D_t)=(3/5)^{\lceil D_t/6\rceil}$. Only a tracked double can increase $w$, by at most a factor $5/3$. With value zero at killing, the expected next value of $m_t w(D_t)$ at a local service is at most
$$
 (m_t+4)w(D_t)\left(1-8/m_t+(6/m_t)(5/3-1)\right)
 = (m_t-16/m_t)w(D_t)\le m_t w(D_t).
$$
Only *safe* doubles need their extra factor, so this estimate does not assume independence of deterioration and expiry. If a service in the family first isolates $W$, allow that service and use the [later artificial ending draw](../../PAY-RETURNS-20261213-001/accounting/universal.md#two-deadlines); the family contains enough other names. At the first empty collection before killing, stopping this nonnegative process gives $\mathbb E[m_\tau\mathbf1_{\tau<\dagger}]\le m w(D)$. From that prefix the expected number of all remaining safe family services is at most $(m_\tau-8)/4\le m_\tau/4$. This follows by finite-horizon induction from $(1-8/u)(1+(u+4-8)/4)=(u-8)/4$. Every physical direct successor after extinction is among these later services. This proves the second term without conditioning on a particular later target or omitting service in discarded parts.

For a large ordinary collection and fixed $s\le5$ the bound is strictly below one when $m(3/5)^{\lceil D/6\rceil}<6-s$. At $s=6$ the first allowance alone is one. Repeated application requires the corresponding hypotheses at every replacement under consideration.
