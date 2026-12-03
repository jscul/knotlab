# What passes from one height to the next

Five knots on the first-layer A/B holders pass beside the height-three P6 tower. The corresponding five knots beside height two are refused. The only lower witness uses a C distinction.

## The five knots

Number the nine words in each group from 0 to 8, in base-three order. Place

| Knot | Its three distinctions |
| --- | --- |
| 1 | A3, A8, B0 |
| 2 | A3, B6, B7 |
| 3 | A4, B0, B8 |
| 4 | A7, B4, B6 |
| 5 | A7, B4, B8 |

The lower stage implies the unlaid knot on **A4, B7, C8**. Suppose all three are zero. C8 belongs to tower laws on each of the matched pairs 4, 7 and 8. Consequently B4 and A7 are one. Knots 4 and 5 force B6 and B8 to zero. The law on pair 8 now forces A8 to one. Knot 2 gives A3 equal to one, and knot 1 gives B0 equal to zero. This violates knot 3. Exchanging the two values excludes 111 as well. An exhaustive lower truth table finds the other six words and every other word required by the gate.

Beside height three, first hold all eighteen A/B readings. Place the five knots on the corresponding holders. Each of the 32 subsets passes the full upper gate, so all 120 orders pass after the holders are in place. Every proper subset also passes below. The two upper holders together with any **one** of the three original C8 distinctions take eight words. With the opposite of the C8 majority as the third reading they take six. Both stages retain six words at the tower's own top. Separate deletion checks find all 36 lower laws and all 216 upper laws individually needed at that top. [Exact counts and words](transfer_counts.json)

## Which words transfer

For each lower law, if the A and B block majorities agree at value $s$, some matched child has both values $s$. Its two laws force two C children to $1-s$. Thus the three majority readings obey the lower law. Conversely any allowed lower state extends by assigning each of its children its own value. Each upper A/B holder is the opposite of its majority. Exchanging all values preserves the tower and every not-all-equal knot. These two constructions identify the projected A/B words exactly for any family of knots on these holders. They transfer any defect witnessed entirely among those holders. The five knots show why the full gates can disagree.

There is also a direct test of the original fine laws. Suppose every matched lower pair can agree in some state with the added knots. To violate just the fine law on pair $(p,i)$ and C word $(q,j)$, choose a lower state in which pair $p$ agrees at $s$. All agreeing pairs have this value because any two allowed C-word sets intersect. In block $p$ make $i$ its only agreeing child. In every other agreeing block use the child whose allowed C digits exclude $j$. Set each agreeing child to $(s,s)$, with the remaining two children set to $(s,1-s)$ and $(1-s,s)$. Unequal lower pairs use opposite constant blocks. Set C to $1-s$ everywhere except $(q,j)$, which takes $s$. This keeps every required A/B reading and violates exactly the chosen law. It proves individual necessity for the raw relation. Necessity for a chosen top requires its own test.

## Further checks

| Upper stage | Coverage | Result |
| --- | ---: | --- |
| Height two, arbitrary knots on the six A/B holders | All 1,048,576 families | The empty family and eight singleton families pass at both heights. |
| Height three, one knot on eighteen holders | All 816 | Both heights pass 672. Every archived row agrees. |
| Height three, two knots on eighteen holders | All 332,520 unordered pairs | Both heights pass 223,104. Of 225,456 pairs with both knots individually admissible, 2,352 are refused together. |
| Height four, one knot on 54 holders | All 24,804 | Both heights pass 23,400. The other 1,404 knots contain a matched pair. |
| Height two, both A/B layers held | 50 fresh triples on eight holders | Mirroring the higher holders below gives six passes and 44 refusals at both heights. Six further triples are already gadget knots. |

A knot containing a matched pair $A_p,B_p$ and an endpoint $X_q$ of another pair forces $X_q=1-s$ whenever $A_p=B_p=s$. Its partner then takes $s$, since two agreeing pairs cannot take different values. The resulting missing mixed word on the pair and that partner persists under every further knot. This covers every family containing such a knot. For the height-two table, all 256 subsets of the remaining eight knots were checked. For height three, both full gates were evaluated on 160 classes of pairs of individually admissible knots. The single-knot counts use six classes at height three and thirteen at height four. One may exchange the A/B endpoints independently in any matched word, permute prefix digits and permute each digit's three values. Relabel each C digit by its corresponding missing value. These exchanges preserve the original laws and the complete holding gadgets.

The mixed-layer distinction matters even for one knot. A knot on the three first-layer A holders passes with just the six A/B holders. With both top holders also present, it implies the unlaid knot on the first A holder, the first B holder and the top B holder. The six passing fresh mixed knots each join a matched pair of first-layer holders to one top holder. On those three signed holders the six words exclude 000 and 111. On the ordinary unsigned readings they exclude 001 and 110, because the first layer reverses the reading and the second restores it. [Checker](transfer_check.py)

**Not run.** A census of all families of three or more knots at height three, or of multi-knot families at height four. The five-knot witness is minimal under deletion within its displayed family.
