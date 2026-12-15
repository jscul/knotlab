# Renewing the same controlled loss after replacing all six names

An independent mixed even six can renew the same test on six entirely new distinctions. From such a six, the cross between the two issued groups and the later payment of the detached pair return an independent mixed even six. Either sibling double keeps the watched meeting and gives the replacement six odd as well as even support. On the tested continuation, odd support persists and prevents all later watched losses. No original member of an input six is left after its two doubles and redemption. [Frozen comparison](../rounds/two.md) · [Literal replays](results.json)

## From the seed and through successive choices

Pay `(1,2)`, then `(3,9)`, `(4,10)`, `(5,11)`, `(6,12)` and `(7,8)`. The last payment issues `39` through `44`. Literal projection gives their complete missing predicate as the 30 mixed even words. The whole missing predicate is the product of this condition and its exterior's missing predicate. This is a six-birth path from the seed. No minimality claim is needed. [Seed calculation](../../EIGHT-MAKERS-20261211-001/proof/identities.md#separated-choices) · [Literal checker](replay.py)

In the first cycle pay `(39,40)` and `(41,42)` and watch `(43,47)`. Both the two issued groups and the old pair can meet before the third payment. Pay `(45,51)` to lose the watch. Either `(45,46)` or `(51,52)` is legal and leaves the same watch offered. In each route `(43,44)` is still legal and issues the same six names, `63` through `68`. The cross produces the 30-word independent even factor. Either double produces a marginal with all 62 mixed words, with its parity still related to the rest. [Exact watches and fresh slots](results.json)

All 27 choices of cross, U double and V double across three cycles were replayed from literal knots. At every cycle the watch was offered before the compared payment. The watch is lost precisely when that cycle and all earlier cycles use the cross. Changing any one earlier cross to either double, with all subsequent paid inputs held fixed, preserves every later watched meeting. The actual paid pairs are offered throughout all 27 histories. Separately, the all-cross comparison was extended to four cycles and each of its first three crosses was omitted alone. The old pair is still paid, its fresh names are kept by slot, and all remaining payments are legal. Those omissions restore respectively three, two and one strictly later watches. No omitted receipt supplies a retained input. [All switch histories and literal omissions](results.json)

## Check on an arbitrary fixed exterior

At each fixed word of the unspent exterior, the six either has no support or admits all mixed words of one parity $b$. At a reachable state the full missing parity is fixed, so both parities cannot occur at the same fixed full exterior word. The two doubles leave mixed $U,V$ and the extra condition $M(T)$ or $p(U)p(V)=0$. Their total parity $p(T)+p(U)+p(V)$ equals $b$. Here $M$ means contains both letters, and all parity sums are modulo two.

After the cross and the payment of $T$, write $r$ for the combined parity of the two residual fives and the intervening six. They and $X$ must all mix, and the exact remaining conditions are $p(X)+r=b$ and $p(X)=0$ or $r=0$. At even input this forces $p(X)=r=0$. At odd input it permits $p(X)=1$ at even residual parity, and also permits $p(X)=0$ at odd residual parity. The sibling doubles and the omitted crossing have exact Boolean updates that each admit odd output from an even sector. A watch survives the cross wherever an odd sector is supported. Every such sector has an extension with odd output under the cross or either double. Thus no later repetition of those listed payments removes the odd support once present. This describes a growing number of individually pivotal choices through a state distinction with two answers. [Complete Boolean checks and formulas](sectors.py)

I checked all 81 assignments of empty, even or odd support to the four words of a two-distinction exterior. For each assignment I compared the literal Boolean predicates after the doubles, after every cross, sibling double or omission, and after the payment of $T$. I also tested the watch and output parity separately at every fixed exterior word. The literal update never reads the unspent exterior except at its fixed assignment, so the pointwise check does not require a limit on exterior size. An artificial sector admitting both input parities at the same fixed full exterior word falls outside the hypothesis. In that sector, after the first double, `0011` on the old four can coexist with `000000` as a missing word on the newborn six. The mixed-six formula would exclude that word. [Exact sector evidence](sectors.json)

## Prices of the named payments and of the role event

At global size $N$ before a clean cycle, the serving sizes in order are 6, 10, 14 and 2. Each named pair costs $2/[N_i(s_i-1)]$, where $N_i$ is the total available then. Of the 91 pairs in the trigger's part, 36 are crosses between $U$ and $V$, either double has 15 choices, and 25 other payments compete. On either double route, the same named payment of $T$ still has a part of 18 at the response. Its price there is $2/[17(N+12)]$, compared with $2/(N+12)$ after the cross. Every competing draw is in these denominators.

Allowing any first pair, any second pair within the remaining old four, any cross and then the specified detached pair gives multiplicities $15,6,36,1$. Each choice uses a corresponding common watch in its two replays. The fixed name pair `(43,47)` is the watch for the named example. With no outside payment between those draws, the full event probability from that even six is

$$
\frac{6}{N}\cdot\frac{12}{9(N+4)}\cdot\frac{72}{13(N+8)}\cdot\frac{2}{N+12}.
$$

The factors price the trigger and response with failed opportunities retained. A named tape uses the same factors divided by the listed multiplicities. For successive draws that serve the original chosen family, replace $N$ in the formula by its current size. All earlier sibling parts and all detached parts of that family still compete. On the first cycle of the seed replay the full role-event chance is `1/22880`, and it is `8/1365` at service of the chosen family. The named probabilities are `1/74131200` and `1/552825`, respectively. The next two cycles begin with original-family sizes 22 and 38, so at family service their role-event chances are `24/158015` and `24/994175`. The even-factor update supplies a prescribed repeat of any finite length. These conditional prices leave indefinite causal survival under unrestricted growth open. [Per-payment and recipe prices](results.json)

## Reproduction

```bash
ulimit -v 524288
timeout 60s .venv/bin/python -B research/PASS-THE-ODDS-20261214-001/repeat/replay.py --output research/PASS-THE-ODDS-20261214-001/repeat/results.json
timeout 60s .venv/bin/python -B research/PASS-THE-ODDS-20261214-001/repeat/sectors.py --output research/PASS-THE-ODDS-20261214-001/repeat/sectors.json
```

The one- and three-cycle pilots took 0.04 and 0.05 seconds. The full literal replay took 0.83 seconds and 115,072 KiB peak resident memory. The five-map sector pilot took 0.07 seconds. The complete pointwise check took 0.68 seconds and 56,800 KiB under the same 512 MiB cap.
