# A linear number of letters can be changed together

**Statement.** Fix any legal order of eight-place odd-or-constant growth, independently of the values of the letters. At $n$ knots, including the seed, write $F=4n+4$ for the number of currently available names. For an actual word $w$ on them let $d_n(w)$ be the minimum number of letters that must be changed to reach **any** missing word. There are absolute constants $a,c,C>0$ such that
$$
                  \Pr(d_n\le a n)\le C e^{-c n}.
$$
This holds for each of the following choices of $w$.

* Choose the exterior bits uniformly and independently. The word can then itself be missing.
* Choose uniformly among distinct allowed exterior words.
* From a uniform seed row, choose uniformly among permitted ways to complete each new knot, given its actual inputs.
* Choose a whole physical assignment uniformly through any fixed cutoff at or beyond $n$, then read its exterior at $n$. The estimate persists in the limit as the cutoff tends to infinity.

The estimate is uniform over orders. It is a lower bound on the number of changes needed for exclusion, with no claim of useful finite constants. The deterministic upper bound is $F$. At a word with $d_n>a n$, **every** prescription on **any** at most $\lfloor a n\rfloor$ available names extends with every other available value fixed. This does allow the hidden letters to change. The conclusion concerns possibilities, without assigning them equal probabilities.

## Many independent places to test a necessary condition

Use the [incidence tree for missing words](../ODD-EXCEPTIONS-20261211-001/messages/proof.md). Its nodes are the physical knots and the blocks of the multigraph recording their shared names. Its links carry certificate bits. Assume $n>1$. Every block has at least two knots and no shared name by itself is a bridge. Each addition has two links into an already connected pattern. A two-knot block therefore consists of exactly two shared letters, since a later knot took only two inputs and no further link ever goes between two old knots. A leaf of the incidence tree must be a physical knot.

A missing word has one certificate. At each knot, its exterior values together with **all** ways of filling each attached group of hidden names at the group's indicated parity must be forbidden. Thus exterior parity plus the incident bits must be even. Two small exterior events rule out every certificate.

1. At a leaf all its exterior letters agree. If they have value $b$, then the one incident bit required by even total is precisely the parity of filling its entire hidden group with $b$, as the arity eight is even. This would forbid an allowed constant. If there were no exterior letter the same argument with zero would rule out the existence of any missing word, contrary to legality.
2. At two neighboring knots each incident to just two blocks, all of those blocks on two knots, all their exterior letters are zero. Each has four exterior letters. At either knot the two incident bits must agree by parity. Both zero would forbid the constant zero row. Both must therefore be one. Yet at their common block the two bits must sum to one modulo two. This too cannot occur in a missing word.

Here is an explicit count of disjoint tests. If the incidence tree has $L$ leaves, then the sum of degree minus two over nodes of degree at least three is $L-2$. Remove from consideration all leaf knots, all knots of degree at least three and all knots incident to any block of degree at least three. Their number $e$ is at most $4L$, since a degree $j\ge3$ block affects at most $j\le3(j-2)$ knots. The sum of degrees at these excluded knots is at most $2e-L+(L-2)\le2e$. The remaining knots form chains through blocks on two knots. Each nonempty chain has two ends leading to excluded knots, counting both ends of a singleton. Thus there are at most $e$ chains. Pairing neighbors in each chain gives at least $(n-2e)/2$ disjoint pairs. Either $L\ge n/10$, or the latter count exceeds $n/10$. Drop a test containing the seed. Use at least $n/10-1$ disjoint tests all of one type.

## Earlier letters may already have been chosen

Fix these tests from the order alone and inspect assignments in the actual birth order. For each participating knot, conditional on **all** earlier physical values, the required event at that knot can be obtained with a particular legal fresh tuple. At a leaf with some of the six fresh names spent by size $n$, set every exterior letter to zero and use a spent place to arrange odd total. At a leaf with all six still available use the common input bit if equal, and zeros if mixed. At a knot in a paired test two of the fresh letters have been spent by size $n$. Either can adjust the total while keeping all exterior letters zero. These completions are for the tests separately and use no assumption about later values.

Under successive uniform completion every particular legal tuple has probability at least $1/33$. Even with equal weight per complete solution at any more distant cutoff, the [backward count estimate](../SOURCE-CHOICE-20261211-001/weightings.md#a-bound-that-survives-uniform-weighting-at-a-distant-cutoff) gives at least $p=4^{-6}$ to any such tuple after every earlier assignment. The older letter values are arbitrary in this bound. Place the chosen tuple first in the conditional sampling interval at each participating knot. Use independent uniform numbers in birth order. A number below $p$ guarantees success at that knot, and the guarantees at the two knots of a paired test are independent even if other tests occur between them. The actual successes need not be independent. Under independent fair exterior letters the events themselves are independent across disjoint tests and have at least these same lower bounds.

Put $q=p^2$. The number of successful tests dominates a sum $Y$ of $s\ge n/10-1$ independent indicators of chance $q$. Each success must be broken to obtain a missing word. The sets of exterior letters tested are disjoint, so $d_n\ge Y$. For $n\ge20$, $s\ge n/20$, and
$$
 \Pr(Y\le qs/2)\le e^{qs/2}(1-q+q/e)^s
                 \le \exp[-(1/2-1/e)qs].
$$
Here $e$ in the probability display is the base of natural logarithms. One can take $a=q/40$. For distinct allowed exterior words condition independent fair letters on being allowed, an event of chance at least $1/2$ by K2. This costs at most a factor of two. Finally the event at a fixed stage involves finitely many letters, so a bound uniform in the cutoff passes to any limiting law.

## Releases

For a separated pair $P$ suppose the missing words are $\{01,10\}\times M_C$ on $P$ and the remaining list $C$. This is exactly the [four-single release](../SHARED-PROOFS-20261211-001/release.md). At any sampled allowed word with $w_C\in M_C$, the pair is equal and changing either of its two letters makes the word impossible. Thus $d_n=1$. Conversely a one-letter change **at that pair** to a missing word means its context was constraining. The estimate covers all pairs simultaneously, and more generally all small lists at once.

Write $u=|M_C|/2^{F-2}$. The chance that a uniformly sampled allowed exterior word holds a constraining context is exactly $u/(2-u)$, counting two pair possibilities on such contexts and four elsewhere. Each release therefore has probability at least $2^{-F}$ of such a context. With uniform complete assignments through $n$ or successive sampling, one full possible assignment having this context suffices for a lower bound $1/(130\cdot33^{n-1})$. For a later cutoff the same argument uses the backward bound on each of the six fresh bits as a tuple, and the seed bound $4^{-8}$ by the same successive one-letter estimate before restricting to its allowed rows. Consequently, whenever such a pair is present and $n$ grows, all these probabilities have order $\exp[-\Theta(n)]$. Independent restarts to **see** this event with fixed nonzero confidence require exponentially many samples. This does not bound tests which know the physical record, can ask for selected words, or estimate a statistical preference without seeing an exclusion.

The same product gives an exact reading of the number of **other** letters one must change. Write $d_H$ for minimum number of different positions from a list. Then
$$
           d_H(w_C,M_C)=d_n(w)-\mathbf 1\{w_P\text{ is equal}\}.
$$
Every target context extends with an equal pair. When the observed pair is mixed, reaching a constraining context requires changing the pair as well to stay in a physical solution.
