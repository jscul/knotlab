# Independent referee report on strict block majorities on closed stages
**Refuted. One Block on the claim that no recorded growth law makes a strict bound triple.**

The earlier rule that adds a uniformly chosen missing three-place knot makes **both** successful classes. Starting with nine available distinctions and zero knots, seed 726 gives these six births. Each string lists the distinctions of one knot.

```text
456   136   123   058   047   278
```

The knots added so far are connected at every nonempty prefix. The first five knots are a renaming of **the study's own five-knot start**, census entry 1567. The sixth closes it, reducing 130 allowed states to 94. The majorities of `026`, `148`, `357` then take words 001 through 110 with counts **16, 16, 15, 15, 16, 16**. Deleting the birth restores two states for 000 and two for 111. All six laws are necessary. Seed 285117 reaches the stock-take class with four strict triples. The archived sampler reproduces both histories. Closure means every distinction has two holders at that stage. The uniform process can continue. Nine is a new pool size for the recorded rule. Its original runs used 50, 100, 200 and 300. [Rule](../../RANDOM-FATES-20261112-001/preregistration.md) · [Histories, locality and deletions](laws_uniform.json)

In the study's labels, its desired birth `(2,4,5)` is **one of 79** missing triples, giving it chance 1/79 on the next addition. The recorded expansion law also draws that birth directly from this start at closing probability 0.3 and seed 102. Starting empty under the uniform rule, 52,920 of the 406,481,544 six-knot sets on nine names bind, giving **35/268837** under uniform addition without replacement. This count is independent of the witness seed search. [Exact weighting](laws_uniform.json)

## What holds

| Claim | Independent result |
| --- | --- |
| Loose-distinction obstruction | On a finite connected stage with a loose distinction, unsigned not-all-equal laws, at least three distinct places per law and at most two holders per distinction, strict majorities admit 000 and 111. The stock-take’s closed control binds all four of its strict partitions. [Earlier proof](../../ONE-RULE-20261130-001/referee-R1/local_strict_argument.md) |
| Six-knot census | **640** connected patterns on six named knots give **six** classes. In order of allowed-state counts 102, 86, 94, 118, 98, 126, there are **2, 1, 2, 4, 0, 4** strict partitions and **0, 0, 2, 0, 0, 4** bound triples. Each hit needs all six laws and passes the canonical test with each reading as contact, **18/18** checks. [Counts](six_counts.json) · [Canonical checks](six_canonical.json) |
| Two rival cuts | Of **7,075** census starts per law, 230 were closed initially, 149 newly closed after one round and 22 after two. The 171 new closures have identical ordered supports under both laws, with 145 classes up to renaming. Of 168 with nine or more distinctions, **90** admit an eligible triple. All **184,720** eligible triples admit both equal words. **Zero** reached the birth-deletion test. Every initially closed start has at most five knots, too few for 18 read holdings. [Census](growth_recount.json) · [Class counts](closure_local.json) |
| Built birth and actual births | Adding `(2,4,5)` by hand binds both eligible triples. Ordinary growth and both cuts instead join 4 and 5 with a fresh distinction and give 2 its own birth. Both cuts stall after round three. Ordinary growth has 22 loose distinctions at round six. All these formed stages satisfy the loose-distinction theorem. [Replay](growth_notes.md) |
| Merging by proved ties | Fix any two raw values. A part with a loose unread distinction or an unread cycle extends. A remaining part of `v` knots requires at least `v+2` prescribed holdings, with only four available. The only possible case gives two knots the same three places and always extends. All **418,293** census pairs and **21,309,551** pairs in the small-system enumeration took all four values. There is no eligible merge. [Argument and controls](merge_argument.md) · [Prior proof](../../NAE-LAYER-20261127-001/referee-R1/lemma_arguments.md) |
| Only the two six-knot classes | **The conjecture holds** for every finite connected closed stage under the stated arity and holder bounds. Eliminating unread distinctions reduces absence of 000 to covering 64 raw words. **None of 201** classes of essential parts containing an unread distinction can complete a cover. An independent calculation checks all 3,418 individual candidates. Direct laws give 54 minimal four-law covers using only six distinctions, and **324 + 108** six-law covers using all nine. Each spends both holdings of every distinction it uses. Connectedness makes it the whole stage, leaving exactly the two six-knot classes. [Proof](cover_argument.md) · [Enumeration](cover_counts.json) · [Independent calculation](cover_crosscheck.json) |

**Why the two cuts miss at every size.** In a closed last round, a three-place birth takes one old distinction from each of three distinct parents. Every pair of its parents must have an old common witness. Across the two successful classes, **0 of 126** nonempty choices of final births satisfy even these necessary conditions. The same test accepts a four-knot closure actually made by both cuts. Ordinary growth always leaves a loose distinction at a funded birth. [Last-round check](last_round.json)

## The fixes

1. **Block — the growth verdict.** Replace “no recorded growth law makes one from the starts read: a clean none” and “exists only on closed systems built by hand” in the [decision](../decision.md), and “No recorded growth law makes one from the starts read” in the [G18 checkpoint](../../../docs/RESEARCH_GOALS.md), with “Ordinary growth, the two fresh-count cuts and merging by proved ties supply no hit. Uniform addition of missing triples grows both classes from an empty nine-distinction pool and passes through the tested five-knot start.” A second recorded rule, which proposes a co-knotted pair and tests faithfulness, reaches the stock-take class in two births from a four-knot census start. It reaches either class from a five-knot census preparation. Its registered single-knot founder cannot reach either: adding a third knot would give a distinction a third holder. [Census draws](census_birth.json) · [Earlier rules and starting conditions](laws_evidence.md)
2. **Narrowing — the ingredient.** Replace “taking two loose distinctions of one knot and one of another” with “The tested birth takes 2 from `012`, 4 from `468` and 5 from `578`.” Replace “A stage that holds two knots sharing two distinctions, closed by a birth with no fresh distinction” with “Both final classes have a doubled pair. A birth can create the pair or preserve one already present.” Removing `012` from the one-pair class leaves a census start with no doubled pair, and co-knotted-pair growth restores it. The two cuts already make **315 and 363** zero-fresh births in six rounds. Their parent rule prevents the successful closure. [Decision](../decision.md) · [Single deletions](laws_free.json) · [Cut counts](growth_recount.json)
3. **Narrowing — scope and denominator.** Qualify “strict bound majorities exist only on closed stages” in the [decision](../decision.md) and [goals row](../../../docs/RESEARCH_GOALS.md), and “open stages admit none” in the [object entry](../../../docs/OBJECTS.md), with the connectedness, arity, sign and holder hypotheses above. An unrelated loose knot preserves a positive stage's upper relation and is dispensable. Replace “0 of 168 read under each law” with “0 of 184,720 eligible triples on 90 stages, in the same 171 closures under both laws.” Use “imposed laws” for stage sizes: three of 1,039 imposed supports fail a projected one-place erasure check. [Closure checks](closure_local.json)
4. **Not a block — prediction credit and minimum size.** Replace “All five predictions (the advisor's) held” with “The four computed outcomes reproduce. The stock-take count predates the freeze, the built control follows from marking a necessary law as a birth, and the raw-pair result already had a proof.” The earlier cover enumeration gave 432 minimal six-law covers. Reclassification gives the 324/108 split. All three frozen hashes match. The reading and threshold are identical in the frozen and closing commits. The closure roster and its sizes were available before the freeze. Replace “Six knots as the smallest closed family” with “Six knots as the minimum for nine closed read distinctions under strictness”, also in the design. The guide's lesson 12.3 addresses other readings. [Decision](../decision.md) · [Design](../README.md) · [Earlier controls](../../ONE-RULE-20261130-001/referee-R1/local_controls.json) · [Freeze and index checks](record_counts.json) · [Guide](../../../publication/knotlab/INTUITIONS.md#123-whether-it-happens-again-one-pattern-up)

## What was not run

Later census rounds and built stages above the author's explicit-reading cap were not exhaustively truth-tabled. The all-round result for the named cuts uses the last-round argument. Production of the nine initial distinctions by the uniform rule, growth selecting the blocks, a second majority layer, and speculative merging driven by a search history were not run.

## How it was checked

Run `bash research/STRICT-CLOSED-20261130-001/referee-R1/replay.sh` from the repository root. Each family times a pilot first. The [earlier independent ordinary growth implementation](../../NAE-LAYER-20261127-001/referee-R1/growth_rule.py) and separately implemented cuts reproduce all **342** raw closure rows, **16** chunk tallies and the built start's ordered births. A separate one-round check of 3,000 larger sampled starts found no strict hit on 12 new closures per cut. The uniform sampler, majority, deletion and cover checks use independent code. This study has one raw output and no `post/` directory. The preceding study’s `post/` control reproduces 5,130 and 5,115,636 allowed states in its two rounds, with two places of one knot in a block. [Replay script](replay.sh) · [Growth cross-check](growth_verify.json) · [Larger sample](laws_extension.json) · [Post-reading and seed checks](record_counts.json)

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| Repository-wide growth claim | Refuted | Two grown witnesses |
| Ordinary parent rule with either cut | Settled | Neither class admits a last round |
| Finite connected closed stages | Classified | Exactly two successful classes |
| G18, comparing growth laws | Difference established | The result depends on which births the rule permits |

**Next step:** Research directions — selected #1.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Correct the research record | 3/3 | 3/3 | Apply the replacements above → decision and checkpoint distinguish the laws | Selected · deferred to record owners |
| 2 | Selection of the blocks by growth | 2/3 | 1/3 | Specify a selection preserved by renaming → test both successful classes | Alternative · deferred |

**STOP** on the repository-wide negative. The witnesses settle existence. How growth could select the blocks remains open.

**Corrections:** One Block on the growth verdict, two narrowings and one credit and wording fix.  
**Goals:** G18 gains a growth-law comparison.  
**Assumptions:** The same-rule and feedback criteria A332 and A333 were held fixed.  
**Scaffolds:** Three disjoint blocks of three, strictness, the two-holder limit and the nine-distinction pool for uniform growth.
