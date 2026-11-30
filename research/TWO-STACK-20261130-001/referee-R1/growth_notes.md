# What the two recorded growth rules can reach

Uniform addition from an empty pool of 27 named distinctions has positive probability of growing each recorded carrier. Adding the 27-law, three-holder carrier gives a third such case. The rule that adds a knot on a co-knotted pair excludes all three from its single founder. It can grow the 36-law carrier from nine supplied knots. It can also grow a different 49-law stage from one founder, with seven strict bound triples at the next layer. Only 12 of its 49 laws are needed at the top. [Uniform counts and prepared histories](growth_reach.json) · [Single-founder 49-law route](growth_other.json)

## Uniform addition from the empty pool

At its own size *k*, a fixed satisfiable labelled stage has probability 1/C(2925, k). Draw a uniform ordering of all C(27, 3) = 2,925 triples and stop at the first contradiction. Every order of the target's laws remains satisfiable through the target. This gives the *unconditional* probability of reaching it, including histories ending before *k* elsewhere in the denominator. Relabelling a carrier gives 27! divided by the number of its symmetries (permutations of distinctions preserving its laws). The counts below allow its blocks to be transported by the same relabelling. [Recorded uniform rule](../../RANDOM-FATES-20261112-001/preregistration.md) · [Exact fractions and successive counts of equivalent names](growth_reach.json)

| Named carrier | Laws | Symmetries | Probability of growing the carrier up to renaming at that many draws |
| --- | ---: | ---: | ---: |
| Four lower laws per upper law | 24 | 24 | 2.011621 × 10⁻³³ |
| Six lower laws per upper law | 36 | 36,864 | 2.261024 × 10⁻⁶⁰ |
| Three holders throughout | 27 | 24 | 1.447536 × 10⁻³⁹ |

For the 36-law carrier, nine pairs of distinctions have identical holders and their members may be exchanged independently. The other nine distinctions have labels (i, t) with each index running through three values. The pairs of identical holders are indexed by choosing two values of each index, hence four of these nine distinctions. Two of the nine distinctions share two such choices if their first or their second index agrees, and one otherwise. Every symmetry permutes the three first-index values and the three second-index values and may interchange the indices. These choices account for all 36,864 (2⁹ × (3!)² × 2) symmetries, independently of the incidence calculation.

For the broader family *specified by the count*, let *r* of the six upper laws have six-law lower covers and the others have four-law covers. There are P = 27! / ((3!)⁹ × 9!) = 2,977,546,171,600,000 partitions into nine blocks. Recounting 17,550 four-law choices and 296,010 six-law choices on three fixed blocks gives 54 and 432 minimal covers under the two-holder limit *within a lower copy*. On nine named block majorities the two permitted six-law upper classes have 45,360 and 7,560 placements, giving U = 52,920. The union bound for this construction, at k = 24 + 2r, is

`P × U × C(6, r) × 54^(6−r) × 432^r / C(2925, k)`.

At r = 0 and r = 6 the bounds are 1.732270 × 10⁻²⁹ and 7.839814 × 10⁻⁴⁸. Summing all seven values of *r* gives 1.738706 × 10⁻²⁹ when rounded upward. Repeated representations and covers failing top necessity only increase these bounds. A proper superset contains a dispensable law for the same reading. For mere containment by **a fixed 57 draws**, the corresponding sum multiplied term by term by C(57, k) is at most 1.310939 × 10⁻¹³. The rule stops at a contradiction and may survive past 57. These events leave different upper systems, different lower relations and other block choices outside the constructed family uncounted. [All seven terms](growth_reach.json)

Changing the start changes the weighting. Supply all but the chosen last knot of a recorded carrier and keep the same rule. The next accepted addition has probability 1/2902 from the 23-knot preparation and 1/2890 from the 35-knot preparation. Seeds 599 and 378 propose (1,10,22) and (0,9,22) respectively. On the 26-knot preparation for the three-holder target, seed 1825 proposes (0,9,18) with probability 1/2899. At nine distinctions, **52,920 out of 406,481,544** labelled six-knot sets give a bound triple in the two earlier classes. The fraction reduces to **35/268,837**. [Prepared moves and earlier-trace comparisons](growth_reach.json)

## Faithful co-knotted-pair growth

A new law keeps a pair already held together by an old law. Starting from one founder, every later law is connected to it by a sequence of laws with consecutive members sharing two distinctions. Across different lower copies of a substitution, sharing two raw distinctions requires the two upper laws to share two block names. The two classified six-law upper patterns both have more than one component under this requirement. No substitution using all six of either pattern can grow from one founder, regardless of the lower covers chosen. Additional laws connecting its components would be dispensable at the top for the same reading. In particular, a 24-law stage from one founder can use at most 26 distinctions, since each birth adds at most one. [Recorded proposal and acceptance rules](../../GROW-COUNT-20261111-001/preregistration.md) · [Component counts](growth_reach.json)

| Carrier | Sizes of components under two shared distinctions | Unlisted raw triples restricted by the stage | From a supplied preparation |
| --- | --- | ---: | --- |
| 24 laws | Eighteen of size one, three of size two | 24 | The final stage fails faithfulness |
| 36 laws | Nine of size four | 0 | Nine disjoint starting laws suffice for 27 legal births |
| 27 laws, three holders | Twenty-seven of size one | 24 | The final stage fails faithfulness |

Each four-law cover uses two of three members per block. On any of the four complementary raw triples of these six distinctions, putting all three values to zero forces the three remaining values to one, violating the fourth imposed law. Complementation excludes 111 as well. Faithfulness asks for all four implied triples to be imposed. Each would be dispensable in a stage already containing the four-law cover. This excludes any such cover from a faithful stage whose every law is necessary at the top. The sample three-holder stage also has 24 extra raw triples, confirmed by checking all words up to complementation on all 27 distinctions, 351 pairs and 2,925 triples. [Raw counterexamples for both stages](growth_reach.json)

For the 36-law stage, the same check finds that the only restricted triples are its own laws, each taking all six unequal words. Deleting each law admits 000 on its places and, by complement, 111. Consequently every subset is faithful on its used distinctions. An unlisted triple free in the full stage stays free, and an omitted law admits its two equal words by the deletion witness and its six unequal words from the full stage. One supplied starting law per component is necessary. The nine recorded starts suffice, and every subsequent birth shares an old pair. At closing bias 3/5, starting from the last 35-law preparation, exactly one of 79 co-knotted pairs can propose the missing (0,9,22). One of 27 existing third distinctions completes it. This first raw proposal has probability 1/3555, and seed 1252 gives it. None of these preparations was grown from the rule's single founder. [Starting laws and each proposed birth](growth_reach.json)

## Single-founder controls and other arrangements

The co-knotted-pair rule can grow a strict one-layer bound triple from its single founder. With closing bias 3/10 and seed 80 the first seven knots are (0,1,2), (0,2,3), (1,2,4), (1,4,5), (4,5,6), (0,1,7), (2,3,8). On blocks 048, 136 and 257, all seven laws are needed. For a count, require the first six raw proposals all to introduce a fresh distinction. The numbers of available pairs are 3, 5, 7, 9, 11 and 13. A strict partition, if present, is determined up to permuting its three blocks by the founder's three distinctions and by assigning each newly arrived distinction to the block absent from its birth pair. Of the **135,135** equally weighted pair histories, 106,665 miss the three block sizes, 27,054 admit equal majorities and **1,416** give a strict faithful bound triple with all seven laws needed. All prefixes of a successful history are faithful by the deletion argument above. With the probability of fresh proposals included, success has probability (1,416 / 135,135) × (1 − b)⁵ for this specific six-proposal event, about **0.00176111** at b = 0.3. At the first proposal the third distinction is always fresh. A count allowing intervening rejections would answer a different question. [Enumeration and seed](growth_founder.json)

For a two-layer control, take the seven upper knots 036, 038, 048, 147, 247, 248 and 258, each string naming three of nine block majorities. Use the same seven-law cover within every upper knot. Every knot in the resulting 49-law order after its founder shares an already held pair. All 49 prefixes passed the raw faithfulness test. The registered free proposal assigns positive probability to this order at each registered closing bias. The 49-law carrier has exactly the upper system's 106 majority words, gives the six unequal top words, and passes all 588 comparisons of a reading with one raw knot. All 49 laws can be violated on their own raw places if deleted, 29 are necessary for their own upper triple, and **12 are necessary at the top**. This is a legal order verified under the rule. Its unconditioned sampling frequency was not measured. [The full birth order and tests](growth_other.json)

Two exact subset searches sought a pair-connected subset retaining all 27 distinctions and every specified upper law while making every retained law top-necessary. A selected law must have a private assignment allowing top 000 after just its deletion. Each missing upper law in a candidate supplies an assignment whose violated raw laws every valid subset must hit. A disconnected candidate supplies conditions that any valid connected subset must satisfy. The exact searches excluded all subsets for the first two tested 49-law substitutions, after four and seven candidates respectively. A separate fixed-seed search tested 1,200 substitutions and deletion orders, 300 each for the direct square, a relabelled seven-law cover per upper law, mixtures of four and six, and mixtures of four, six and seven. Eleven cases retained all 27 distinctions and a connected, top-minimal stage; every one left some lower majority in no bound crossing triple for the supplied blocks. The other cases failed the size or connectivity requirements earlier. No other readings of those 1,200 stages were tested. No census of all pair-grown carriers or all strict two-layer arrangements under uniform addition was run. [Subset exclusions](growth_subsets.json) · [Sample counts](growth_varied.json)

## Record changes

- **Narrowing.** In the decision, replace “Made by growth: out of computational reach”, “the laws that allow more do not reach it” and the matching goals and object entries with the positive uniform probabilities for the named carriers, the bound restricted to the named substitution family, and the single-founder co-knotted-pair obstruction for it. The same comparison should distinguish unconditioned runs, supplied preparations and verified legal orders.
- **Narrowing.** Replace “It cannot build the 36-knot carrier from its single founder; other arrangements are not examined” with the two-shared-distinction obstruction above for both recorded carriers, the distinct faithfulness failure of the 24-law stage, and the 49-law one-founder control with only 12 top-necessary laws.
- **Not a block.** Replace “35 of 268,837 six-knot sets on nine distinctions bind” with “52,920 of 406,481,544 labelled six-knot sets give the two classes, a probability of 35/268,837”. For co-knotted-pair growth the seven-knot fresh-proposal control specifies a separate event with an exact count.

## Reproduction

These checks use newly written implementations of the two laws at issue. The earlier ordinary two-holder implementation implements a different rule. The uniform implementation reproduces both earlier recorded six-draw histories. The co-knotted-pair implementation reproduces all four consecutive recorded proposals from the three earlier prepared starts at closing bias 3/5, seeds 913, 456 and 359. The graph search counts only incidence-preserving permutations and the growth searches use one process. The runs below time a pilot under the same memory limit and thread setting as their full checks. [Earlier prepared proposal records](../../STRICT-CLOSED-20261130-001/referee-R1/census_birth.json)

```sh
ulimit -v 1900000
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
r=research/TWO-STACK-20261130-001/referee-R1
.venv/bin/python -B "$r/growth_reach.py" --pilot
.venv/bin/python -B "$r/growth_reach.py"
.venv/bin/python -B "$r/growth_other.py" --pilot --sizes 7
.venv/bin/python -B "$r/growth_other.py" --sizes 6 7 8 --limit 12
.venv/bin/python -B "$r/growth_subsets.py" --pilot
.venv/bin/python -B "$r/growth_subsets.py" --templates 2 --limit 192 --conflicts 8000
.venv/bin/python -B "$r/growth_varied.py" --pilot
.venv/bin/python -B "$r/growth_varied.py" --cases 1200
.venv/bin/python -B "$r/growth_founder.py" --pilot
.venv/bin/python -B "$r/growth_founder.py"
```
