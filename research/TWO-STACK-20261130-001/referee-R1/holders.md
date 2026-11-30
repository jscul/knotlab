# Two holders and strict block majorities

On a finite stage with an allowed state and unsigned not-all-equal laws, each on at least three distinct places, suppose each distinction has at most two holders. Fix nine pairwise disjoint blocks of three, with each law using at most one member per block. **Two bound triples in this fixed roster either have disjoint blocks or are the same triple.** This excludes the registered pattern on any such stage. For example, its triples on blocks 0, 3, 6 and 0, 3, 7 share two blocks. If every lower block participates in a bound triple, the three top majorities take all eight words for every grouping into threes.

## Why the cover calculation applies on a disconnected stage

Choose three of the blocks. There are 64 raw words on their nine distinctions giving three zero majorities. Fix such a word and divide the laws into parts connected through unread distinctions. A part with a loose unread distinction extends every fixing by settling laws towards that distinction. A part with an unread cycle also extends every fixing. Settle the attached laws inwards, then alternate on the cycle. For an odd cycle let the two consecutive values agree at one law, opposite to a value already assigned there. These arguments work separately on every part. [Full elimination proof](../../ONE-RULE-20261130-001/referee-R1/local_strict_argument.md)

The remaining parts have no loose unread distinction. A part consisting of one law uses one member from each block. In a larger part the shared unread distinctions form a tree. Complement the occurrences on alternate laws. Eliminating a shared distinction from the two oppositely signed occurrences leaves one signed not-all-equal relation on the other occurrences. Opposite signs on a repeated read distinction always satisfy it. For a retained part with $p,q$ laws on the two sides and $r,s$ read occurrences there, each side has $p+q-1$ unread occurrences. Thus $3p ≤ r+p+q-1$, $3q ≤ s+p+q-1$ and $p+q ≤ r+s-2 ≤ 16$. Each side uses at most its number of laws in any one block. Connectivity of the whole stage has entered none of these steps. [Preceding cover proof](../../STRICT-CLOSED-20261130-001/referee-R1/cover_argument.md)

If 000 is absent, choose an inclusion-minimal collection of retained relations excluding all 64 words. Each relation excludes a private word allowed by the other chosen relations. The new count builds every signed restriction from the words it can exclude, takes every inclusion-minimal feasible set of repeated occurrences, and checks the remaining two-holder budgets without grouping candidates by symmetry at a fixed private word. There are **9,418** candidate records for indirect parts. For private words with ones in zero, one, two or three blocks, the numbers of distinguished indirect candidates are **1,165, 874, 724 and 655**. None of the **3,418** can be completed to a cover. Treating one direct law as distinguished gives **12/12** and **9/9** completions in the last two cases. Of the **15,246** nonempty capacity-admissible sets of direct laws, the table gives every minimal cover.

| Laws | Used distinctions per block | Holdings of each used distinction | Pairs of laws sharing two distinctions | Labelled covers |
| ---: | ---: | ---: | ---: | ---: |
| 4 | 2 | 2 | 0 | 54 |
| 6 | 3 | 2 | 1 | 324 |
| 6 | 3 | 2 | 3 | 108 |

Every used distinction already has both holders in its cover. Each cover is connected. A closed part of distinct three-place laws has an even number of laws, and two could close only by repeating a law. Hence a closed part here needs at least four laws, and a four- or six-law cover cannot split. Its laws form one whole isolated component of the original stage.

## Which laws are needed

A carrier realizes each nonconstant word for its triple independently of an allowed state elsewhere. Give every used member of a block the requested value. Every carrier law then sees the nonconstant word, and at least two members of every block have the requested value. This works with any values of their spare members.

Deleting an outside law leaves this carrier's exclusion of 000 and 111 intact. If an inside deletion still excluded 000, the deletion stage would contain another saturated carrier on these same three blocks. Its used distinctions would have both holders there already, making it an isolated component of the original stage as well. Two such carriers must share a distinction because each uses at least two members of the same three-member block. They would have to be the same original component, which contains the deleted law. Hence every inside deletion restores 000, and complementation restores 111.

For the four-law case this also has a direct witness. Choose an allowed outside state or its complement so that at most one of the three spare members is 1. Set the three members of the deleted law to 0. Set the other carrier member in each block to 1 exactly when its spare member is 0. Each surviving law now sees a 0 and at least one 1. Every block has majority 0. The truth table gives **5, 1, 1, 0, 1, 0, 0, 0** such zero-majority states, counting all witnesses, as the spare word ranges from 000 to 111. The table is the same for every deletion.

On the given five-law stage there are **108/512** allowed states, **9/84** strict blocks and **6/6** eligible partitions. Each partition gives 18 states per nonconstant word. Deleting any of the first four laws gives three states per equal word, and deleting the fifth gives zero. All five laws belong to the start, so all six birth flags are false. The four needed laws fill one component. Each block has two members there and one in the separate three-place law. Of the **15** unordered pairs of successful partitions, **nine** share exactly one identical block and six share none. Across those nine pairs the other blocks overlap on raw distinctions. This illustrates the need to fix one disjoint roster before comparing triples. [Counts and raw-field comparison](holders.json)

## The nine readings

Within a fixed disjoint roster, two carriers sharing a block share a saturated distinction, so they coincide. The roster uniquely identifies the three blocks supplying that component's distinctions. Each carrier can therefore set its bound triple independently of every other carrier and of the rest of the stage. The joint relation is the product of those six-word factors **and the actual relation on the remaining readings**.

If all nine readings participate, the factors are three disjoint triples. For any desired top word first give each lower reading its upper group's desired value. From each lower triple whose readings are now equal choose one reading to flip, using each upper group at most once. Such a choice exists by the finite matching criterion. Any $j$ of these disjoint triples contain $3j$ readings and hence meet at least $j$ upper groups. Each triple now admits its lower word, and every upper majority kept its desired value. Of the **280** possible partitions into lower triples, all **280** admit all eight top words. The number of lower words giving 000 ranges from 6 to 27 across these partitions.

Even two bound triples suffice to exclude a six-word top if the other three blocks remain unspecified. If these three readings can take 000, keep that state and choose one 1 in each bound triple in different upper groups. If 000 is absent from the other three readings, the cover calculation gives a third independent carrier. Either way both equal top words occur. If every raw law must also be needed for a bound lower triple, each law belongs to one of the isolated carriers, so any uncovered block has no law using its members.

A single bound triple filling an upper group makes that upper majority free independently of the other two. Their pair must take both 00 and 11 to give the six nonconstant top words, and independent choice would then also give 000 and 111. If a broader test permits at most one bound lower triple, allows other joint restrictions, and requires necessity only at the top, the remaining cases are outside this obstruction.

## A counterexample to free remaining readings

Eight distinct three-place laws on 12 distinctions give **578/4,096** allowed states. The four strict consecutive blocks of three realize all **14** nonconstant words and every three readings are jointly free. Thus none of these blocks belongs to a bound triple within this four-block roster, yet their four readings exclude 0000 and 1111. The canonical check passes for this four-place relation.

The same failure occurs on a closed stage with exactly 27 distinctions and nine disjoint strict blocks. The eight-law system supplies four blocks. A four-law carrier supplies one bound triple, and a six-law component holds its three spare members together with the two remaining blocks. The complete list of 18 laws is in the counts file. Each of the 27 distinctions has two holders. Independent truth tables on the 12- and 15-distinction parts combine to give **1,310,904** raw states and **336** lower words. Exactly one of the **84** triples has six words, and each of the other 83 has eight. If the six uncovered readings were jointly free the number of lower words would be $6 × 64 = 384$. The counterexample refutes the unconditional product assertion. The frozen six-triple obstruction follows directly from its overlapping triples. [Constructions and counts](holders.json)

## Reproduction

The pilot and full check use one process under the same cap. The pilot took under one second and the full calculation about three seconds. The four-reading search stops at its first verified witness. It checked 20 allocations and supplies no frequency estimate. The cover search and the Gap A recount are exhaustive in the classes specified above. [Implementation](holders.py)

~~~sh
ulimit -v 1464000
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
d=research/TWO-STACK-20261130-001/referee-R1
.venv/bin/python -B "$d/holders.py" --pilot
.venv/bin/python -B "$d/holders.py"
PYTHONPATH=tools .venv/bin/python -B -m knotlab check --cnf 'A B C; ~A ~B ~C' --loops A B --contact C --json
PYTHONPATH=tools .venv/bin/python -B -m knotlab check --cnf 'A B C D; ~A ~B ~C ~D' --loops A B C --contact D --json
~~~
