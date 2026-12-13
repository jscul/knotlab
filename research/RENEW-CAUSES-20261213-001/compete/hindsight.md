# A necessary balance along every realized succession of losses

Under uniform eligible first names followed by uniform partners, fix an observed loss $h_0$ at a finite cut. This test allows selection after seeing the **whole** history. Count a later birth $f$ exactly once for $h$ if $h\to f$ in the [physical omission](../instrument.md), however many meetings or changed parts witness it. For each source $h$, choose a number $a(h)$, from the history through $h$, bounding the conditional expectation of the number of its later direct successors. The whole subsequent physical tape is unrestricted.

Two unconditional choices can be made directly from a finite cut.

* If the pre-birth menu has size $M-4$, its whole post-birth family, **including** the part with the new receipt, has $M$ names. After $j$ local services it has exactly $M+4j$. Every service issues a uniform first name in this family, so the chance to end the comparison is at least $6/(M+4j)$ while the receipt is untouched. Write $K$ for the number of local services strictly before that use. Induction to a finite horizon gives $EK\le(M-6)/2$, since $(1-6/M)[1+(M+4-6)/2]=(M-6)/2$. All candidate successors belong to this family. Work in parts already separate before $h$ can neither change their permissions nor explain an internal loss there. Thus $a(h)=(M-6)/2$ works without any information about the table. If an eligible successor were in one of the resulting smaller parts while the receipt was elsewhere, it is still counted.
* At an ordinary cross of a mandatory mixed triple and a separate mandatory mixed group of $s\in\{3,4,5,6\}$ in a common total with arbitrary other predicates, one can use $a(h)=0,49/120,8/15,551/1155$, respectively. These bounds count **all** later directly affected births, including changes in a complicated predicate or departures in another part. They are conditional at the actual cross, before later draws. [Marked-predicate proof](../../REBUILD-SPLITS-20261213-001/mark/proof.md)

For other starts, counting just the first $k$ next local services gives arbitrarily accurate, certified upper prices in principle. Include a later $f$ only after checking the actual and omitted tapes on all their names. All other parts had already separated before $h$, so they are independent and may be commuted through both tapes. Within the family one must include **every** service, also in its independent daughters. The certified additive error in the expected count is at most

$$
 E(K-k)_+\ \le\ \sum_{j>k}(1+4j/M)^{-3/2}
             \ \le\ (M/2)(1+4k/M)^{-1/2}.
$$

Indeed the probability of $j$ safe services is at most the product of $1-6/(M+4i)$ over $0\le i<j$. An integral bounds the logarithm of the product and the displayed sum. The [eventual service rule](../../FREE-CAUSE-20261212-001/turnover/names.md#how-to-follow-one-part) justifies the use of local services. Each finite enumeration would have finitely many branches. This is an error bound, not a claim that an enumeration was run or is inexpensive.

## The proof applies even when different sources use the same later payment

Give $h_0$ weight one. To each actual path ending at $h$, append **every** later $f$ with $h\to f$, giving each extension the weight of its prefix divided by $a(h)$. A zero bound has almost surely no children. Conditional on the complete prefix through $h$, the expected sum of these child weights is at most the weight at $h$. The test that a specified earlier path reaches $h$ is measurable through $h$. Grouping terms by the finite physical history through their last birth therefore allows the inequality to be summed over all paths of a given length. Distinct paths can have the same terminal birth or overlapping time intervals. No joint independence or filtration at a common physical time for a whole generation is needed.

Stop each path the first time its weight reaches $K_0\ge1$. Keep that terminal term instead of extending it when summing subsequent generations. Induction gives expected stopped total by any depth at most one. The positive stopped terms persist, so the chance that **any** path reaches $K_0$, at any finite depth, is at most $1/K_0$. Consequently almost surely, uniformly on all true paths from this source,

$$
             \sum_{h\text{ on path before its last birth}}\log a(h)
                    \ \ge\ -O_\omega(1). \tag{1}
$$

There are countably many finite roots. The same conclusion with a root-dependent constant holds almost surely at every one of them. The proof uses a single unconditional family of conditional first moments, even if the particular path is chosen at the end of the entire sample.

In particular, let $b$ be the number of ordinary sources in such a path before its last birth. A triple/triple payment cannot be an internal source. With the displayed choices the following inequality holds for every other path:

$$
   b\log(15/8) \ \le\
      \sum_{h\text{ nonordinary source}}\log^+((M_h-6)/2)
               +O_\omega(1). \tag{2}
$$

One may use the smaller individual ordinary constants or an improved checked price at any nonordinary cut. As an example, if every nonordinary source along a line has post-birth family size at most $M_*>8$, its lower limiting fraction among all sources must be at least $\log(15/8)/[\log(15/8)+\log((M_*-6)/2)]$. This goes beyond excluding an eventually all-ordinary line. If only finitely many nonordinary sources occur, their realized finite sizes cannot compensate an unbounded ordinary tail. When the sizes grow, (2) still gives their necessary cumulative contribution. An [actual conditioned loss](../../REBUILD-SPLITS-20261213-001/mark/boundary.md#its-first-local-draw-and-the-two-omissions) can start an arbitrarily large expected number of direct successors, which rules out using a single strict subunit price without additional information. The unrestricted sign of (1) in the other direction, and the existence of an infinite line under this weighting, remain open.
