# Does the one-rule step stack twice? What stands


> **Reading settled 2026-11-30.** The coordinator has since said the crossing reading is the one meant: A332 asks for
> the same relation at every layer, and each first-layer knot takes one distinction from each block. That is recorded as
> register entry A334, with the within-block reading as the named alternative, not shown and untested above two holders.
> On the crossing reading the result stands: the tower stands at every height on built stages (proved).

> **Referee R1: refuted, one Block** ([report](referee-R1/report.md)). **Block (which members bind):** the question asked
> that the three members of each upper block be a strict bound triple. Both carriers instead bind six crossing triples
> (one member from each upper block, the stock-take pattern one layer up) and the top. The three readings within each
> upper block take all eight words. The frozen crossing construction is confirmed: 91,854 and 507,174 states, 126 words,
> a six-word top, every law needed. On the crossing reading the referee settles more:
> - three holders suffice: a new 27-knot carrier, every law needed;
> - two holders are impossible: the cover proof extends to stages that are not connected;
> - every height is proved, with 6^h laws and 2^h holders, all deletion witnesses checked through height four;
> - prepared growth reaches the 36-knot carrier: uniform addition from a 35-knot preparation draws the closing law first
>   with chance 1/2,890.
> On the within-block reading, three disjoint bound triples covering the nine readings always let all eight top words
> occur (all 280 placements, two holders); no construction was tried. **Narrowings:**
> - the lower majorities are not a plain product (a closed two-holder stage realizes 336 words, not 384);
> - "out of reach" holds for the empty pool only; one-founder co-knotted-pair growth remains open (a 49-knot stage it
>   reaches has a six-word top but only 12 of 49 laws needed);
> - the one-layer chance is 52,920 of 406,481,544 sets (35/268,837), and co-knotted-pair growth gives 0.0018 for a
>   seven-knot one-layer stage in its first six proposals;
> - 24 knots is least in the restricted construction.
`TWO-STACK-20261130-001`. Frozen in commit 7782a82ca8. Results are in `out/`. Referee pending.

**Answer.**
- **With at most two holders per distinction: no.** This is the advisor's argument, to be refereed.
- **With four holders: yes, on built stages.** It is exact for a 24-knot carrier and a 36-knot one.
- **Made by growth: out of computational reach.**

All frozen predictions held.

| Check | Result |
| --- | --- |
| G, the advisor's Gap A: (0,1,2) (0,3,4) (1,3,5) (2,4,5) (6,7,8) | 6 strict bound triples, each needing exactly the first four laws: a strict bound triple need not fill a whole connected component |
| S, the stock-take system at both layers: 36 knots on 27 distinctions, four holders each | 507,174 allowed states of 2^27 (the advisor's number); the nine majorities take exactly the 126 words the six upper laws allow; each upper triple and the top take exactly the six not-all-equal words; all 36 laws needed for the top and for their own upper triple; no reading read at a single knot |
| F, four-knot carriers at the lower layer: 24 knots, holders 2 and 4 | 91,854 allowed states; image 126; top exactly not-all-equal; all 24 laws needed; no reading read at a single knot |

**Two holders.** This is the advisor's argument, repaired from mine. A strict bound triple's carrier (four or six knots)
fixes its three majorities to each of the six not-all-equal words, whatever the rest of the stage does. Two triples
sharing a block share both holdings of a distinction, so they are one triple. The nine lower majorities therefore take a
product of not-all-equal triples and free values. Placing one 1 in each triple, in different upper blocks, puts 000 at
the top. The argument rests on the earlier referee's cover enumeration holding on stages that are not connected, which
G supports.

**Why four holders work at every height** (the advisor's substitution argument). When every block's members are equal,
each lower law reads the upper word. So the lower readings take exactly the words the upper laws allow, at any height,
given enough holders. The image part is a short proof; that every law is needed is computed here at height two only.

**Growth.**
- Uniform addition of missing knots places no limit on holders. Its chance of growing either carrier from an empty
  27-distinction pool is below 1e-28 by the advisor's counting bound; no run was made.
- The co-knotted-pair rule also has no holder limit of its own, contrary to my question's premise. It cannot build the
  36-knot carrier from its single founder; other arrangements are not examined.
- How typical the one-layer hit is, from runs already made: under uniform addition, 35 of 268,837 six-knot sets on nine
  distinctions bind (the STRICT-CLOSED referee's count). Under co-knotted-pair growth no count exists.

## On the owner's rungs

| Rung | Verdict |
| --- | --- |
| The tower's first step (one rule, one relation, strict) | made by two recorded rules (STRICT-CLOSED) |
| The tower's further step | **exists on built stages with four holders** (24 and 36 knots, exact); impossible with two holders (argument); not made by any growth run, and a grown hit is out of reach (below 1e-28 under uniform addition) |
| The tower's every step | by substitution, the image part holds at every height with enough holders (argument); computed at height two |
| Recursion | not shown (A333): the stack is built by substitution, not fed back by growth |

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: the one-rule step twice | **Status:** STOP (G, S, F held; U a bound) | Built carriers exist with four holders; none with two; growth out of reach |
| Local direction: the tower with one rule | Stopped at a reach limit | The step stacks by substitution, and growth does not reach it |
| Long-term goal: G18 | Obstruction learned | A tower needs holders the two-holder laws never give; the laws that allow more do not reach it |

**Next step:** Research directions (the coordinator's call).

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Three holders: rerun the cover enumeration at capacity three to find whether three suffice | 2/3 | 3/3 | The earlier referee's enumeration with capacity three → a carrier, or four is the least | Proposed |
| 2 | A growth law that adds holders deliberately (a birth that holds an old shared distinction) | 2/3 | 1/3 | State it as a G18 rival → reach a 24-knot carrier, or a bound | Proposed (a new law: owner's choice) |

**Corrections:** none.
**Goals:** checkpoint row added (G18).
**Assumptions:** none added.
**Scaffolds:**
- The block size of three, the strict control and the stock-take pattern at the upper layer.
- The two carriers, built by hand.
- "Needed" read at the top.

**Advisor:** consulted before the freeze. Its counts (507,174 states, six triples on G) held exactly, and its
two-holder argument and growth bound are for the referee.
