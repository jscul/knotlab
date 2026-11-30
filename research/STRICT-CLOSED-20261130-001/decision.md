# Strict block majorities on closed stages: what stands


> **Referee R1: refuted, one Block** ([report](referee-R1/report.md)). The counts reproduce (six classes; strict bound
> triples on exactly two, every law needed; none on the 171 stages the cuts close: 0 of 184,720 eligible triples on 90
> stages). **Block:** a recorded growth law does make one. The uniform-addition rule of `RANDOM-FATES-20261112-001`
> (add a uniformly chosen missing three-place knot) grows both classes from an empty pool of nine distinctions: seed 726
> gives 456, 136, 123, 058, 047, 278, whose first five knots are this study's five-knot start (census 1567), closed by
> the sixth, with all six laws needed; 35 of 268,837 six-knot sets under uniform addition bind. A second recorded rule
> (propose a co-knotted pair, test faithfulness) reaches the stock-take class in two births from a four-knot census
> start. Ordinary growth, both cuts (no last round can close either class) and merging (proved: no two distinctions are
> ever tied) supply none. **Also proved by the referee:** exactly two classes of connected closed stages carry a strict
> bound triple (the advisor's conjecture). **Narrowings:** the ingredient is a doubled pair, which a birth can create
> or keep; the cuts do make zero-fresh births (315 and 363), but their parent rule prevents this closure; the theorem's
> hypotheses (connected, three or more places, two holders) qualify "only on closed stages"; credit for predictions.
`STRICT-CLOSED-20261130-001`. Frozen in commit f590ea9c8e. Results are in `out/strict_closed.json`. Referee pending.

**Answer: strict bound majorities exist only on closed stages, and no recorded growth law makes one from the starts
read: a clean none.** All five predictions (the advisor's) held.

| Check | Result |
| --- | --- |
| Step 1, the proof without its hypothesis | The referee's cover argument needs a loose distinction. Without one it says nothing, and closed systems pass (below) |
| S1, the stock-take's system | 4 strict bound triples, all needing every law (P1 held) |
| S2, all six connected closed six-knot classes (pairs sharing two distinctions: 0, 0, 1, 2, 2, 3) | strict bound triples on exactly two: the one-pair class (2) and the stock-take's (4), every law needed; the other four have none (P2 held) |
| S3, the stages the rival laws close from census starts | 0 of 168 read under each law (3 more have fewer than nine distinctions) (P3 held) |
| S4, the advisor's ingredient | built: the one-pair class with its closing knot (2, 4, 5) as a birth gives 2 strict triples, both needing that birth. Grown: ordinary growth and both rival laws turn the same start's loose 4, 5 into a join with a fresh distinction, (4, 5, f), not the closing knot. Ordinary growth keeps loose distinctions; the rival laws stall after round 3. None of the stages read has a strict triple (P4 held) |

**Why this is a clean none for growth.**
- A connected stage with a loose distinction admits no strict bound triple: that is the ONE-RULE referee's theorem.
  Ordinary growth always leaves one.
- The rival laws close 171 census starts, none of which carries a triple.
- The one closing birth that would supply the ingredient is a join with no fresh distinction, taking two loose
  distinctions of one knot and one of another. Neither rival law makes it on the built start.
- Merging (G18's third law) needs tied distinctions. The advisor argues that no two distinctions are ever tied on such
  stages, so merging never fires. That is an argument, for the referee to check.

**The missing ingredient, named.** A stage that holds two knots sharing two distinctions, closed by a birth with no
fresh distinction. The census allows starts with such a pair, but no recorded law makes the closing birth.

## On the owner's rungs

The tower's first step with one reading rule, under the strict control, exists only on closed systems built by hand.
No recorded growth law makes it on the starts read, so it is not shown as made by growth. A332 and A333 stand.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: strict majorities on closed stages | **Status:** STOP (P1 to P4 held; P5 an argument) | Two closed six-knot classes bind; no growth law makes one from the starts read |
| Local direction: the one-rule tower | [R1, Block: not a clean none; uniform addition and co-knotted-pair growth make strict hits] ~~Closed (the coordinator's stop rule: a clean none)~~ | Ordinary growth, the cuts and merging make none; two recorded rules do |
| Long-term goal: G18, comparing growth laws | Obstruction learned | A law would need births with no fresh distinction that close a doubled pair |

**Next step:** Full pivot within the line: close it (coordinator's call for the next direction).

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | A growth law that allows a closing birth with no fresh distinction (taking loose places of two knots) | 2/3 | 2/3 | State it as a G18 rival beside A129 and A130; grow the census → a strict hit made by growth, or none | Proposed (a new law: owner's G18 choice) |
| 2 | The advisor's conjecture: the two six-knot classes are the only connected closed stages with a strict bound triple | 2/3 | 2/3 | Rerun the referee's cover enumeration with every read distinction used twice (at most 16 knots) → proof or a third class | Proposed |

**Corrections:** none.
**Goals:** checkpoint row added (G18).
**Assumptions:** none added.
**Scaffolds:**
- The block size of three and the strict control.
- Six knots as the smallest closed family.
- Census starts and six rounds.

**Advisor:** consulted before the freeze. Its four computable predictions held; its merging argument is not yet checked.
