Nothing was run. Everything below is by hand and `unverified` unless marked; the hivemind entry is added and nothing else was touched.

## 1. Two holders: the conclusion stands, the stated reason does not

**Gap A, a counter-case to "a whole closed six-knot component".** The referee's classification is for connected stages. Off a connected stage, a strict bound triple can be carried by the four knots meeting once each (the 54-cover row of `cover_argument.md`). They hold two members of each block with both holdings; the third members are held anywhere. That table's "cannot supply nine read distinctions" uses connectedness.

- Check: on `(0,1,2) (0,3,4) (1,3,5) (2,4,5) (6,7,8)`, `bound_triples` should give six strict bound triples (pairs {0,5}, {1,4}, {2,3}, with 6, 7, 8 added in any order).
- Each should need the first four laws only.

**Gap B, the definition.** The argument needs the nine lower blocks pairwise disjoint (27 distinctions). Without that, the stock-take component alone has four bound triples sharing its block of singles. I worked one such arrangement (three of the four partitions as upper blocks) and it takes 000; other overlapping arrangements are not examined.

**Repaired argument**, for nine pairwise disjoint lower blocks, each in a strict bound triple:
- A carrier (four or six knots) is a whole component, and has states fixing its triple's majorities to each of the six words whatever the rest does.
- Two bound triples sharing a block share a distinction with both holdings, so they share the carrier and are one triple.
- So the nine lower majorities take exactly a product of not-all-equal triples and free ones; no lower majority has two upper holders.
- Put one 1 in each triple, in different upper blocks (always possible for up to three triples): the top is 000.

This covers both readings of your sentence: an upper block that is itself a bound triple, and upper knots running across the upper blocks as in your item 2. It rests on the referee's cover enumeration holding on stages that are not connected. I read it that way (connectedness enters only at its last step) but did not rerun it.

## 2. Four holders: the candidate should pass

**Joint image and top relation.** With every block constant, each lower law reads the upper word. So for any lower carriers the nine majorities take exactly the upper system's allowed words: 126, and the top is exactly not-all-equal. This is a two-line proof, which is also what a referee would press first: with holders unlimited the stack is a substitution, at every height (the stock-take entry in the hivemind already says nesting needs four holders).

**Every law needed.** Taking the c blocks as the singles in every component, the candidate is the knots (a(i,t), b(i,t), c(i+d, t+e)), with d, e in {0,1} and indices cyclic in three.
- Predicted: 507,174 allowed states of 2^27, and all 36 laws needed.
- Witness: a(1,·) = 010, b(1,·) = 001, a(2,·) = 111, b(3,·) = 111, c(1,·) = 010, c(2,·) = 110, the rest 0. It breaks only (a(1,1), b(1,1), c(1,1)) and gives top 000.
- Renamings that keep both layers of blocks carry any knot to any other, so one witness serves all 36.
- Other choices of which block holds the singles are not worked.

**Smaller carrier: 24 knots.** Realize each upper knot by four knots meeting once each on two members of each block: (p,q,r), (p,q′,r′), (p′,q,r′), (p′,q′,r). A block's two upper knots use its members {1,2} and {2,3}, so holders are 2, 4, 2.
- Image and top follow by the same argument.
- I worked 5 of the 24 laws as needed; the rest need enumeration.
- A floor of four lower laws per upper knot is a guess.

**Definition point.** If an upper knot need not be needed at the top, the four-knot pattern at the upper layer gives about 20 knots. Say which you mean before freezing.

**Three holders:** open. The check is to rerun the referee's cover enumeration with the capacity raised to three.

## 3. Uniform addition from 27 distinctions

A hit is permitted by the rule but beyond any seed search.

- **How to bound it.** At move k the stage is a uniform k-set of the 2,925 triples (any order of a satisfiable set is a legal history). The chance of a hit is the number of labelled carriers divided by C(2925, k), the referee's method at nine.
- **The count.** Labelled carriers are at most (partitions into nine blocks, 2.98e15) × (upper systems, 52,920) × (covers per upper knot)^6. The covers per upper knot are 432 for six-knot carriers and 54 for four-knot ones.
- **36 knots:** at most 1.0e36 of 1.3e83, so the chance is below 1e-47.
- **24 knots:** at most 3.9e30 of 2.3e59, so below 2e-29. Mixed carriers lie between; the whole family is under 1e-28.
- **For comparison:** the single-layer chance at nine distinctions was 35/268,837.
- **Carriers inside a larger stage.** Up to the roughly 57 knots where U(27) ends, the first-moment bound is about 1e-13, and the other laws are then not needed.

**Premise to correct.** The co-knotted-pair rule has no holder limit of its own. `laws_evidence.md` line 18 (`checked` by reading): all 90 archived not-all-equal endings hold a third holder. So item 1 does not exclude it. From its single founder it cannot build the candidate above, since each pair (a, b) enters as two new distinctions in one knot; other arrangements are not examined.

## Checks, in order of cost

1. Run the five-knot stage of Gap A: six triples, four laws needed each.
2. Enumerate the 36-knot system: 507,174 states, nine-majority image 126, top six words, 36 of 36 needed, no reading read at one knot.
3. Run the same on the 24-knot variant.
4. Rerun the cover enumeration at capacity three, to settle whether four holders is the least.