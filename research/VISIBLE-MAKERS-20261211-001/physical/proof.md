# A uniform gap under complete physical counts

**Theorem.** Fix any legal eight-place order independently of the letters and stop at any finite stage. Give each full physical solution equal weight. For two distinct currently visible letters $x,y$ define $r(x,y)=\mathbb E[(-1)^{x+y}]$. If they were made at the same knot then $r(x,y)>0.007$. If they were made at different knots then $|r(x,y)|<0.0015$. Thus threshold $0.004$ recovers the partition of visible names by maker. A maker with only one visible name gives a singleton. A maker with no visible names contributes no member of the partition. The gap concerns this weighting with a free terminal exterior.

## Two backward estimates

Let $z$ count the completions of a chronological suffix from given values of its currently available names, before imposing anything earlier. For a set of $k$ free current names let $\chi_k$ mean the product of their signs $(-1)^x$. Pin all other current names arbitrarily. Put $s=0.03$, $B(k)=s^{\lceil k/2\rceil}$, $p=(1-s)/2=0.485$ and $P=(1+s)/2=0.515$. Then
$$
                  |\sum\chi_k z|\ \le\ B(k)\sum z.                    \tag{1}
$$
This specializes the [even-arity backward contrast proof](../../TAIL-READING-20261211-001/general/proof.md) to six fresh letters. At the horizon $z=1$. Suppose the next birth consumes $j$ free inputs and leaves $t$ free names untouched. For $j=0$ sum the later bound on $t$ over the allowed fresh words. For $j=1,2$ the odd rows have mass $D=2^{j-1}\sum z'$ over the untouched and fresh names. The sign of the consumed inputs is determined by the fresh parity and fixed inputs. Their signed contribution has magnitude at most $DB(t+6)$. The extra constant rows have mass $C$ and contribution at most $CB(t)$. For $j=1$ only one constant fits, giving $C/D\le P^6$ by the one-letter bound. For $j=2$, $C/D$ is half the probability that six unrestricted fresh bits are constant under $z'$. Expanding that indicator in even sign products gives
$$
 C/D\le (1+15s+15s^2+s^3)/64 < s.
$$
Each character estimate remains valid when averaging other free bits. Since $P^6<s$, $B(t+6)=s^3 B(t)$ and $(s^2+C/D)/(1+C/D)\le s$, induction gives (1) in either case. In particular a specified single bit has conditional probability between $p$ and $P$ under normalized unrestricted continuation counts, with any subset of other current bits pinned. The chronological completion-count convention is the one in the [source comparison](../../SOURCE-CHOICE-20261211-001/weightings.md#a-bound-that-survives-uniform-weighting-at-a-distant-cutoff).

Designate a letter $y$ which will be born later and remains unspent up to the given horizon. Let $g$ be the same completion sum with each assignment multiplied by $\sigma_y=(-1)^y$. Before its birth we claim
$$
             |\sum\chi_k g|\ \le\ \psi(k)\sum z,\qquad
       \psi(k)=0.04s^{\max(0,\lceil(k-2)/2\rceil)}.               \tag{2}
$$
At the birth of $y$, $z'$ for the remaining suffix is independent of $y$. Call the five other fresh bits $U$. For every assignment of the $t$ untouched bits, $U$ and the $j$ free consumed input bits, there is one odd filling of $y$. Thus its mass is $D=2^j\sum z'$. In the signed numerator, multiplying by $\sigma_y$ cancels the signs of all $j$ free inputs against the tested input signs. Up to a fixed sign only the untouched and $U$ signs remain, so the magnitude is at most $DB(t+5)$. This includes $j=0$. The constant mass is $C$ with signed magnitude at most $CB(t)$. For $j=0,1$ at most one constant is possible, and for $j=2$ at most two occur against four input choices. Consequently $C/D\le P^5$. Now $B(t+5)\le s^2B(t)$, including odd $t$, and $s^2+P^5<0.04$. This proves (2) at this birth since $\psi(t+j)\ge0.04 B(t)$ for $j\le2$.

Before this birth, if $j=0$, sum (2) at $t$ over the allowed fresh words, using the triangle inequality. If $j=1,2$, use the odd and constant decomposition again. Its unsigned masses $D,C$ are unchanged, while the marked contrast has bound $D\psi(t+6)+C\psi(t)$. Since $\psi(t+6)\le s^2\psi(t)$, $\psi(t+j)\ge s\psi(t)$ and $C/D\le s$, division by $D+C$ proves (2). A knot may have none or just one of its fresh names visible at the final horizon. All six fresh bits are summed at its own backwards step when it is unmarked.

## Different makers

Let $x$ be the earlier letter. At its birth condition on the entire actual past. Both the unsigned and the $y$-signed continuation counts beyond this birth are independent of $x$, since $x$ stays unspent. Given the five other fresh bits, summing $x$ on the odd sector turns its sign into their parity up to the fixed input signs. By (2) this contributes at most $D\psi(5)$ in absolute value. The extra constant fills have total mass $C\le DP^5$ and contribute at most $C\psi(0)$. Dividing by the total mass, the absolute conditional correlation is at most
$$
                  \psi(5)+P^5\psi(0)<0.00149 .
$$
If $x$ was made at the seed there are seven other fresh names and two possible constant rows with no inputs. The bound is $\psi(7)+2P^7\psi(0)<0.001$. Averaging proves the claimed uniform different-maker bound. No local conditional signs were assumed positive.

## One maker

Suppose $x,y$ are among one nonseed maker's six outputs. Conditional on its entire past, write $U$ for its four other fresh bits under normalized unrestricted continuation counts $z'$. The later suffix is independent of both $x$ and $y$. For each $U$ the odd sector has two choices of $x,y$. Their common sign product is the negative of the sign product on the actual inputs and $U$. Its mean on the odd sector therefore has magnitude at most $B(4)=s^2$. If the inputs are mixed there is no extra row, giving conditional correlation at least $-s^2$. If the inputs both equal $c$, the constant contributes positively with relative mass $\Pr_{z'}(U=c^4)/2$, between $p^4/2$ and $P^4/2$. The conditional correlation there is at least
$$
                        L=(p^4/2-s^2)/(1+P^4/2)>0.02585 .
$$

It remains to bound the chance that the maker's two actual inputs agree under the full physical weighting. Go back to the more recent birth of those two input letters, or their common birth, and fix the entire past before that birth. Among its at most 33 allowed six-bit fillings, at least 16 give equality. For one newly made letter prescribe its match to the earlier bit. For two newly made letters the ordinary parity class gives 16 fillings where they agree. If the newer birth is the seed, at least 64 of 130 allowed rows realize equality for two seed letters. Unrestricted future-count weights on two different fresh rows differ by at most $(P/p)^q$, where $q=6$ or $8$ respectively. Indeed, for a one-bit change the ratio is at most $P/p$ by (1) with other letters fixed, and at most $q$ changes connect any two rows through the unrestricted cube. After restricting to the allowed rows, equality therefore has probability at least
$$
             \min\{(16/33)(p/P)^6,\ (64/130)(p/P)^8\}>0.30 .
$$
This applies to the full physical law of the past, even when these inputs have no visible sibling. The resulting same-maker correlation is at least $0.30L-0.70s^2>0.0071$. At the seed itself the two observed letters have six other fresh letters. Relative to the two odd fillings for each, the combined constant mass is between $p^6$ and $P^6$, and the odd signed term is bounded by $B(6)=s^3$. Its correlation is therefore at least $(p^6-s^3)/(1+P^6)>0.0127$.

Independent full-physical draws estimate each pair sign in $[-1,1]$. For $m$ visible names, the elementary bounded-variable tail estimate and a union bound give $O(\log(m/\delta))$ samples for error probability at most $\delta$, with an absolute constant set by the displayed gap. Distinguishing the number of shared names of two different makers under this weighting remains unresolved here.

**Small exact check.** A literal seed pilot counted its 130 physical words and pair correlation $1/65$ in under a millisecond. At the next birth the two knots have two hidden shared names and six loose names apiece. Scanning all $2^{14}$ physical assignments counted 4,226 solutions, correlation $33/2113$ for two loose names at one knot, and $1/2113$ for one at each. The two-holder run took 0.0041 seconds under a 128 MiB cap. Conditioning on the two hidden names gives the same denominators, since there are two equal choices with $33^2$ completions each and two mixed choices with $32^2$ each.
