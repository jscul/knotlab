# The first return tells the roles apart

**Sharp answer.** In any history reaching six knots, take any consistent assignment of the roles. All the roles are uniquely determined by the present exactly from the first claim to start a new V by meeting R with H. The earliest such claim is knot **31**, counting the initial knot. Its finish can be knot 32. The claim occurs at a finite stage in each fair history. No fixed stage suffices for all fair orders.

This strengthens the [eventual identification proof](fair/proof.md). The [question and prediction](role_test.md) specify which point is counted. A claim is the first of two writes, the one that names its two inputs. In the implication test a new signal still needs the second write.

## Why there is a last ambiguity

Until the first claim involving H as a meeting input, H can only advance. Its only meetings are with an R, and their targets are V at second count zero. The only completed V's so far come from the seed at (1,0) by advances that preserve first count 1. Every G₁ has first count at least 2. So no meeting with G₁ and V has taken place. There is no P₁, hence no Q₁ to meet G₁ either. In particular **the H and G₁ seeds and all their advances can exchange roles**. Reinterpret each chain by its number of advances, including an unfinished last claim. Both kinds can advance forever, their consecutive targets are distinct, and neither kind has another producer. The rest of the interpretation is unchanged. It makes no difference that the menus of still unchosen pairs might distinguish them. No absent offer is an observation.

## Necessary writes

At the first return claim, the only possible R is R₀. Its initial production needs the meeting with G₀ at (1,5), since the V stream has no other first count so far and P₀, Q₀ preserve it. A higher G₀ would need a Q₀ there, which would need the missing P₀ there. Q₀ cannot come from below second count 5. Thus the required operations are forced. The table counts different completed targets separately.

| Required part | New knots | Total |
| --- | ---: | ---: |
| Six initial knots on the common pair | 6 | 6 |
| Five V advances to (1,5) | 10 | 16 |
| V with A makes B, V with G₀ makes P₀ | 4 | 20 |
| B with P₀ makes Q₀, Q₀ with G₀ makes R₀ | 4 | 24 |
| One R₀ advance to (2,0) | 2 | 26 |
| Two H advances to (2,0) | 4 | 30 |
| Claim the return using R₀ and H | 1 | 31 |

B at the guide has no earlier B from which to advance. It must use A and V. All the displayed targets are absent when first claimed in this order. Reading the table in order therefore attains the bound, and the [fair-order argument](fair/proof.md) extends that finite history fairly.

## Why these writes suffice even among other work

The listed writes include the introductions of every input they use. Any assignment on a larger current pattern containing this actual set of writes restricts to it. By the [unique introduction proof](parse/proof.md) the input pairs are the same in every such reading. Dropping unrelated writes removes possible competition for targets, while the displayed introductions remain. Roles can therefore be certified on these 31 knots alone.

The two first advances from the V and H seeds identify the single helper they use in common. No meeting can take two seeds directly. A finish identifies which shared name is a. The same signal reached after five advances meets two different seeds. Only A and G₀ have equal seed counts. Their only common meeting partner is V, so its advance chain identifies the V seed. Their meeting outputs B and P₀ make Q₀ in either ordering, but the next meeting of Q₀ must be with G₀. This identifies G₀ and A. Finally the advanced R₀ can use only H in the last claim, resolving the last two roles. This also establishes that the identifying event is independent of any provisional assignment used to find it.

An arbitrarily long chain of just one kind before these meetings is legal and still has a fair continuation. Neither identification nor the first return has a common finite deadline.

## Checks

[Counting script](roles.py) · [All four lists and assignments](roles.json) · [Unordered reader](finite/reader.py). From this directory run `python3 -B roles.py`. The short counting check uses known introductions, justified by the unordered proof. It tests all 1,440 assignments afresh at each prefix. Moving the H advances earlier and exchanging the two first meetings gives four histories. All four go from two to one assignment at 31. When H is late the counts change as follows.

| Knots | 6 | 7 | 8 | 9 | 17 | 19 | 23 | 31 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Assignments | 1,440 | 480 | 240 | 120 | 12 | 4 | 2 | 1 |

One prefix took 0.01 seconds. The four checks through 32 knots took 0.15 seconds with less than 12 MiB of measured peak memory and a 512 MiB cap. The lower bound comes from the necessary writes, independently of these examples.
