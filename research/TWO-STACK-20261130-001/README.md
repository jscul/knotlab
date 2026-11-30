# Does the one-rule step stack twice?

`TWO-STACK-20261130-001`, on the coordinator's go-ahead.

**Background.** Strict block majorities (three disjoint blocks of three, no block holding two places of one knot) can be
bound by not-all-equal, every law needed. This happens on the two closed six-knot classes, and two recorded rules grow
them (`STRICT-CLOSED-20261130-001`, refereed).

**The question.** Does the same rule stack once more on one stage? Nine pairwise disjoint lower blocks (27
distinctions) have majorities m_0 .. m_8. They are grouped into upper blocks A, B and C whose majorities M_A, M_B and
M_C take exactly the six not-all-equal words. Each upper relation one layer down is itself a strict bound triple.
"Every law needed" here means: needed for the top relation, so that removing the law lets 000 or 111 reach the top.

## Advisor (before the freeze; `advisor/answer.md`)

- **Two holders.** The stack is impossible with nine disjoint lower blocks. A strict bound triple's carrier (four or six
  knots) fixes its triple to each of the six words whatever the rest does, and two triples sharing a block share both
  holdings of a distinction. So the nine lower majorities take a product of not-all-equal triples and free values, and a
  1 placed in each triple in different upper blocks puts 000 at the top.
  - The argument rests on the referee's cover enumeration holding on stages that are not connected.
  - Its Gap A: a strict bound triple can be carried by four knots on a stage that is not connected.
- **Four holders.** The stack is a substitution. With every block constant, each lower law reads the upper word. So the
  nine majorities take exactly the 126 words the six upper laws allow, and the top is exactly not-all-equal, at every
  height, given enough holders.
- **Uniform addition of missing knots** from an empty 27-distinction pool: a grown hit has chance below 1e-28 by a
  counting bound, out of reach. The co-knotted-pair rule has no holder limit of its own, contrary to my question's
  premise.

## Frozen checks and predictions (the advisor's)

- G. `gap_a.py`: on (0,1,2) (0,3,4) (1,3,5) (2,4,5) (6,7,8), six strict bound triples, each needing the first four laws.
- S. `two_stack.py six`: the stock-take system at both layers (36 knots, four holders each):
  - 507,174 allowed states of 2^27;
  - the nine majorities take exactly the 126 words;
  - each upper triple and the top are exactly not-all-equal;
  - all 36 laws are needed for the top;
  - no reading is read at a single knot.
- F. `two_stack.py four`: four-knot covers (24 knots, holders 2, 4, 2). The image is 126, the top exactly not-all-equal.
  The advisor showed 5 of the 24 laws needed by hand; I predict all 24 are needed.
- U. Growth: the bound below 1e-28 under uniform addition is the advisor's count, reported as such. No run, so a
  grown hit is out of computational reach.

**Scaffolds:**
- The block size of three and the strict control.
- The stock-take pattern at the upper layer.
- The two carriers built by hand.

**Compute:** about 2 minutes per variant, with a 6G memory cap.
