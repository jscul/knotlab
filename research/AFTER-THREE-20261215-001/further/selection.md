# The expense of following an actual succession

Use the [admission estimate](price.md). Every auxiliary choice, including previously unrevealed budgets, may equivalently be attached independently to physical ranks before observing the history. Because the actual draws never consult them, the estimates for assigning independent samples at admission are unchanged. Conditional on any **actual full history**, we can now ask for the observation probability of a path chosen by using that history. Hidden allowance sizes never enter the rule for admission before turn four.

First count all payments of each preceding family after the first three, with reciprocal expense \(H^{\rm all}(\pi)\). Conditional on the history, the observation that follows all daughters admits a specified path with probability at least \(\exp[-q H^{\rm all}(\pi)]\). Each link uses a different source. Additional earlier options can only add admissions. For a path of length \(d\), choose the first qualifying witness in a fixed enumeration if one exists. Thus a probability bound for observing \(d\) admissions also bounds the chance that **any** path costs at most \(h\), after multiplication by \(e^{qh}\). For instance the [exponential estimate](price.md) implies a lower limit of at least \(10^{-23}\) per link almost surely. A long wait in a departing part can make this weaker cost large.

## Only charge the continuing part

Take the other observation. On a link reaching a target after more than three payments of its source family, write \(s\) for the source's prepayment size. The whole family after three later services has \(s+16\) names. Let \(c_1,\ldots,c_t\) be the prepayment sizes along the continuing descent after those three services through the target. There is at least one such payment, including when all intervening payments were elsewhere. The probability that our auxiliary choices for this link follow the needed parts is
\[
 \Pi=\frac{c_1}{s+16}\prod_{i<t}\frac{c_{i+1}}{c_i+4}
     =\frac{c_t}{s+16}\prod_{i<t}\frac{c_i}{c_i+4}
     \ \ge\ \frac{c_t}{s+16}e^{-4H_i}.
\]
In the last term \(H_i\) denotes the entire link's expense after the three free payments. The chosen part stays unchanged during any number of ignored sister payments. No choice of daughter is needed on a link completed by payment three.

Number the longer links in their order on the path. Let \(y_j\) be the prepayment size of the target of long link \(j\), and \(s_j\) the corresponding source size. Between that target and the source of the next long link are \(k_j\) short links. For a short link its target size is at most the source size plus twelve. Thus
\[
                 s_{j+1}+16\le y_j+12k_j+16 .
\]
The first long source has size at most \(s_0+12d\). The last long target has size at least two. On pairing consecutive numerator and denominator terms across the **long** links, write \(H=H(\pi)\). Then
\[
\begin{split}
 -\log\prod_j \Pi_j
 &\le 4H+\log((s_0+12d+16)/2)
       +\sum_{j<{\rm last}}\log[1+(12k_j+16)/y_j]\\
 &\le 4H+\log((s_0+12d+16)/2)+4\sqrt{dH}.
\end{split}
\]
Indeed \(\log(1+x)\le\sqrt x\) for \(x\ge0\) by differentiation, \(\sum(k_j+1)\le d\), and \(1/y_j\) costs at most the last charge of its own long link. Apply the inequality for a sum of products of square roots. With no long links the estimate holds with the empty product. This is where paying for the **actual landing sizes** avoids a charge on every short division.

Conditional on the history, following all the necessary descents and covering all their expenses suffices. Reaching a loss earlier by another eligible comparison does not change that loss's outgoing choices, its fresh budget or its physical start time. Using the same fixed enumeration, for \(d\) sufficiently large at this fixed start we get
\[
 \Pr(\exists\pi,\ |\pi|=d,\ H(\pi)\le hd)
 \le \tfrac32(s_0+12d+16)
      \exp\{[(q+4)h+4\sqrt h-10^{-14}]d\}.
\]
The series in \(d\) converges for \(h=10^{-36}\). Its tail therefore bounds the chance of an exception at any later length and tends to zero. This proves the theorem simultaneously over all hindsight choices. Countably many fixed finite starts also cover any eventual tail of an infinite succession.

In particular, among links with a fixed upper bound \(M\) on the cost after three, long links must occupy positive lower fraction at least \(10^{-36}/M\) if **all** costs are bounded by \(M>0\). This conclusion allows almost all turns to fall in separate parts. A few long links of unbounded expense are a different case. The argument does not say how many of those a free history can supply.
