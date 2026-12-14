# Ten and twelve names outside an earlier receipt

**Result.** Before an independent deadline of rate eight, the expected total increase in the number of whole parts is at most **0.577073** from the mixed four and mixed six at odd joint parity (432 missing words), and **0.529867** from the free singleton, mixed five and mixed six at one total (1,860 words). Count every service in all descendants. A division producing $k$ parts costs $k-1$, even if some of those parts have already acted by the time of observation. These bounds use only the stated actual starting relation and the external deadline. They price raw physical divisions, so they also cover all directly restored losses at these charges under an arbitrary defined omission.

If the earlier receipt is initially in a different complete part of the indicated size, its actual first service gives the smaller prices below. The columns labelled $m$ use an independent deadline of just that rate as a calculation. The last two columns include possible survival of the comparison after this first service. All entries are rounded **up** to multiples of $10^{-6}$.

| Receipt part size $m$ | Ten, rate $m$ | Twelve, rate $m$ | Ten, physical receipt | Twelve, physical receipt |
|---:|---:|---:|---:|---:|
| 12 | 0.249872 | 0.186704 | **0.472963** | **0.420678** |
| 16 | 0.145735 | 0.091994 | **0.469238** | **0.420398** |
| 20 | 0.096923 | 0.053063 | **0.480200** | **0.433669** |
| 22 | 0.081510 | 0.041874 | **0.486051** | **0.440235** |
| 26 | 0.060184 | 0.027553 | **0.496668** | **0.451729** |

**One rate-eight deadline suffices for all outside daughters together.** At the first service in the other $m$-part, a payment using the earlier six-name receipt $W$ disqualifies any future literal omission. Only $q_m=\binom{m-6}{2}/\binom m2$ can avoid that use. Afterwards the effective ending rate is at least eight, including the special sterilization in a whole eight. Thus an upper survival function is
$$
 e^{-mt}+mq_m\int_0^t e^{-mu}e^{-8(t-u)}\,du
     =(1-\alpha_m)e^{-mt}+\alpha_m e^{-8t},\qquad
 \alpha_m=\frac{(m-6)(m-7)}{(m-1)(m-8)} .
$$
It depends on the receipt family's own history, independent of the outside daughter's local growth. The coefficients are nonnegative at the five sizes. Apply this bound at the successive increases of the cumulative physical count. It permits arbitrary intervening work and any earlier ending of the actual comparison. Distinct exterior daughters can have the same deadline. Linearity pays their bills separately without assuming independent deadlines. [Independent complete-part clocks and earlier twelve estimate](../../COMPETING-RETURNS-20261213-001/accounting/twelve.md) · [Effective ending](../../PAY-RETURNS-20261213-001/review/isolation.md#the-rate)

## One supplier's four surviving names

In the virtual presentation of the ten use a mixed-even six and its first double. Its two charged suppliers have four and six remaining names. The twelve is obtained from a pure parity four by doubling two names and then crossing one of the remaining letters against the fresh six. Its charged suppliers start with five and six, and the pure-parity singleton has no charge. The virtual slots generate the same projected actual relation and all subsequent transitions, whatever the earlier physical provenance. At any finite cut the total increase in the number of parts is bounded by the number of charged suppliers with at most two original names still present. This includes the cumulative charge for divisions which occurred many services earlier. [Virtual tables and rank proof](../../REBUILD-SPLITS-20261213-001/mix/proof.md#which-tables-admit-that-calculation)

Fix an independent exponential deadline of rate $b$. Write $v_r$ for an upper bound on the probability that a supplier with $r$ remaining originals reaches at most two. Take $v_0=v_1=v_2=1$. Its double and single rates are $D,2r-2D$, with $0\le D\le 2\lfloor r/2\rfloor$. For $r=3,4$ take
$$
 v_r=\max_{D=0,\,2\lfloor r/2\rfloor}
          \frac{Dv_{r-2}+(2r-2D)v_{r-1}}{b+2r-D}.
$$
After clearing the denominator each fixed allowance is a linear inequality in $D$. Integrating it through other services until a touch or the deadline permits changing menu sizes. [Supplier rates](../../PAY-RETURNS-20261213-001/accounting/universal.md#one-charge-per-supplier-at-that-cut)

Here is the improvement at a virgin six or an ordinary five. Let $M$ require a mixed word and $p$ denote parity. Suppose a first double of a virgin six leaves four originals $R$ and issues a six $U$. Restricted to $M(R)$, their whole joint predicate is
$$
                         M(R)M(U)F(p(R)+p(U),z)
$$
for some exterior predicate $F$, absorbing constant offsets in $F$. An actual word with constant $R$, if allowed, can be replaced by a mixed $R$ of the same parity while fixing all its other names. Indeed the original virgin part was $M(P)F_0(p(P),z)$; making the four mixed renders $P$ mixed in both old orientations. For a single on an ordinary five $P$, meaning $M(P)F_0(p(P),y,z)$, the same displayed form holds for the four remaining and the fresh six. Both old values of the spent original are required, which already forces $M(R)$. In each case $R$ and $U$ lie in a common complete part, since the two mixed groups can exchange one flip holding their combined parity. Subsequent work outside these groups retains this property by the two required backward orientations. [Two-completion rule](../../EIGHT-MAKERS-20261211-001/proof/identities.md)

While waiting for a touch of $R$, a single on $U$ against a name outside $R,U$ preserves the same hypothesis with the resulting fresh six in place of $U$. In fact its five survivors must mix, and at mixed $R$ their parity just shifts the argument of $F$. The exterior may be arbitrary, including its dependence on those five letters. A double on $U$ instead leaves four of its letters and issues a fresh six. Until the first touch of any of these ten or of $R$, all fourteen are together. To check this, keep $R$ and the four survivors of $U$ mixed. The remaining tests use the three groups through their summed parity and require the new six mixed. This restricted section is nonempty whenever the whole section is: on each still unspent four, replacing a constant by a mixed word of its same parity preserves all backward tests. The same replacements work after any payment outside the fourteen. Thus any two of the groups can exchange a flip. We only use this last guarantee up to the next touch of the fourteen.

After the companion double, let $K$ pay for depleting $R$. In a complete menu of size $c\ge14$, the respective rates multiplied by $c-1$ are $12$ for an $R$-double, $8(c-4)$ for an $R$-single, and $90+20(c-14)$ for a touch of the ten other protected names avoiding $R$. On these three events allow $1,v_3,v_4$, respectively. Therefore
$$
 K=\max_{c=14,\,\infty}
 \frac{12+8(c-4)v_3+[90+20(c-14)]v_4}{(b+28)(c-1)-182}
$$
is sufficient. The infinite endpoint denotes the limit of the linear fraction. Back at the four with one intact companion six, an $R$-double or $R$-single has the same rates. The companion's internal double has numerator $30$ and can spend $K$. A single on just the companion renews this state. The sufficient price is
$$
 B=\max_{c=10,\,\infty}
 \frac{12+8(c-4)v_3+30K}{b(c-1)+12+8(c-4)+30}.
$$
The waiting time for the independent deadline is finite. Integrating the rate inequality for the three decisive events through all renewals gives the same upper bound, without an assumption that their next $c$ is fixed.

An ordinary five first doubled goes to $v_3$, and first crossed singly goes to $B$. An untouched six first doubled goes to $B$; after its first single it is an ordinary five, since its other five slots must mix. These predicates persist through work avoiding their original slots. Thus use
$$
 \begin{split}
 v_5&=\max\{10B/(b+10),(2B+4v_3)/(b+6)\},\\
 v_6&=\max\{12v_5/(b+12),6B/(b+6)\}.
 \end{split}
$$
This includes every later six-name supplier in the virtual history. At $b=8$ the last four prices are $3/7,1/3,5665/35721,1291/11907$ for three through six remaining originals.

## From supplier counts to the total charge

At a cut of size $n$ with charged inventory $r_i$, allow
$$
                     \sum_i v_{r_i}+\frac{n}{b-4}v_6 .
$$
There is one fresh supplier per service. The whole family's rate equals its size and each service adds four. Consequently the expected number of later suppliers before the independent deadline is $n/(b-4)$, by integrating $ne^{(4-b)t}$. Each of their conditional prices is registered at its issue. The inventory bound prices all cumulative divisions at the terminal cut.

Improve the opening by averaging at known complete, still undivided cuts, up to ten services. A local service beats the deadline with probability $n/(n+b)$. Give an unordered pair of original slot groups its true multiplicity $\binom{r_i}{2}$ or $r_i r_j$, including the uncharged singleton as a possible input. Reduce the two counts and append a fresh six. No supplier at two or fewer means no earlier division by the rank proof. In the ten its first service also leaves a complete fourteen; in the twelve its first two services leave their whole family complete. Thus in these guaranteed cases the recursion can continue even if a supplier already reached two. At the first subsequent depletion, or at the depth cap, use the displayed inventory bound. A division on the last averaged service is included. [Physical early cases](../../REBUILD-SPLITS-20261213-001/mix/proof.md#averaging-the-early-draws)

The [rational calculation](outer.py) aggregates interchangeable slot groups only for the complete-menu draw. It never infers a late complete menu from a guessed partition. The three-service pilot already gives 0.587984 and 0.561054 at rate eight. It took 0.02 seconds under 13 MiB. The full ten-service calculation across the six rates took 0.06 seconds and 13,296 KiB. Both the finite averaging and the all-later supplier bound enter each reported price.

~~~sh
script=research/OFFERED-RETURNS-20261214-001/compete/outer.py
timeout 6s prlimit --as=134217728 -- python3 -IB "$script" --pilot
timeout 25s prlimit --as=201326592 -- python3 -IB "$script"
~~~
