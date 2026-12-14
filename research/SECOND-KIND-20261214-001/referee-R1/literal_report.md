# Independent literal replay of closed sets

**Confirmed with fixes.** In a part containing both inside and outside names, the replay found two distinct **nonempty** missing-word fibers, one for each inside parity. Counting the empty fiber gives three. The first birth suffices to distinguish those statements. A reading that takes only three names of the six issued by that birth has four distinct nonempty fibers.

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — literal replay | **Status:** Successful | Physical projection checks the nonempty count and exhibits the empty row |
| Local direction — whole issuances | Continue | Preserve the parity statement with its domain and part hypotheses |
| Broader exploration — readings that split an issuance | Known alternatives | A three-name reading of the first six already has four nonempty fibers |
| Long-term goal — G5 Dynamics and G17 Typical and rare meeting patterns | Obstruction learned | An exact read of a whole issuance obeys the tested parity restriction |

## Coverage and counts

I joined the physical constraints, each allowing the odd words and both constant words, and existentially forgot paid names. I derived the parts from pairs admitting a two-name change between missing words, checked each part’s complete menu, and checked that their projected missing sets multiply to the whole missing set. At each prefix I examined every closed issuance. The whole-history read uses every outside live name. Each part read uses the intersection of the closed set with that part and the rest of that part. Fiber counts deduplicate equal outside word sets. The singleton containing the length-zero word has size one. An empty fiber has size zero.

| Cases | Closed issuance occurrences | Whole-history counts, nonempty / including empty | Exact part counts, nonempty / including empty |
| --- | ---: | --- | --- |
| Exhaustive issuer-pair census through four births | 485 | 485 at 2 / 3 | 485 at 2 / 3 |
| Nine named payment histories, through nine births | 86 | 83 at 2 / 3, 3 at 1 / 2 | 83 at 2 / 3, 8 at 1 / 2 |

At depths zero through four the census has 1, 1, 3, 18 and 180 representative prefixes. Names still available from the same issuing knot can be permuted without changing that prefix’s constraints or the next payment choices. The replay follows one representative per pair of issuing knots and retains its named multiplicity. At depth four the 180 prefixes cover 42,134,400 named histories. The 485 closed-issuance counts concern the representative prefixes. The nine named histories reuse some prefixes. These checks did not sample a weighting or replay the study’s longer draws. [Replay program](literal_fibers.py) · [Raw fiber rows and payment histories](literal_replay.json)

For the study's eligibility condition of at least one inside birth and outside names in the same part, all 90 census readings and 30 named occurrences had two distinct nonempty fibers. The 19 census closed issuances with an inside birth whose root paid names from different issuing knots are included. Literal evaluation of the two sides rejoined to the whole physical allowed relation in every closed case. When a word had a nonempty fiber, its allowed paid pairs were exactly the parity class predicted in the theorem. With an empty fiber, a word could also admit a parity class and one extra pair, or all four pairs. The evidence supports the study’s P1 for qualifying cases. It also supports P2 on eight closed readings by an independent comparison of the physical decision diagrams with deduplicated rows from expanded joint assignments. The latter also covered two crossed readings. Three such controls each evaluated 67,108,864 joint assignments and agreed on every exterior word. [Raw comparisons and paid-pair counts](literal_replay.json)

There is also a lower bound when the inside names form a proper nonempty subset of an exact part. An available payment with one name on each side gives two missing words that differ on those names alone. Their inside parities differ. The total parity of missing words is fixed within each exact part, so their two outside fibers are nonempty and disjoint. The earlier complete-menu result supplies such a payment for any two names of the part. [Complete menus](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus)

## Named checks

- The seed alone has 126 missing words among 256 and issues eight names. There is no closed six at birth zero. Immediately after payment `(1,2)`, read the first issued six `(9,10,11,12,13,14)` against `(3,4,5,6,7,8)`. The two nonempty fibers have sizes 30 and 32. Inside words `000000` and `000011` both have even parity. Against the same outside word `000001`, the first pair of words is allowed and the second is missing. Thus the full fiber function can differ within a parity. In this case the empty fiber comes from the two constant sixes.
- The payments `(1,2), (9,10), (15,16)` test a same-six root with a later inside birth. The payments `(1,2), (3,9), (15,16)` test a root paying one seed-remainder name and one issued name, then growing inside. A root paying names from **two distinct post-seed issuances** occurs at `(11,15)` after `(1,2), (9,10)`. Its closed set has two nonempty fibers after inside payment `(21,22)` and outside payment `(3,4)`. Swapping those two payments and renaming their fresh sixes kept its literal fiber rows and its paid-pair counts equal.
- After `(1,2), (9,10), (11,15), (16,21), (17,22), (18,23)`, the closure of the first issued six occupies two parts. One contains all six remaining seed names and gives a 2 / 3 read. The other consists of `(19,20)`. Its fiber is the singleton containing the length-zero word on either mixed pair word and empty on either constant pair word, giving 1 / 2. The proposed payment `(3,19)` physically admits every exterior word and is illegal. Continuing with `(19,20), (3,4), (45,46)` pays in the two parts separately. The six issued by `(19,20)`, with its later inside birth, then occupies its own whole part and still gives a 1 / 2 read there. Five named closed occurrences in total span multiple parts.
- Immediately after `(1,2)`, take only `(9,10,11)` on the inside of the reading. Cutting the first issued six this way gives four nonempty fibers of sizes 216, 216, 248 and 248, with two per parity. For example, at the outside word `000001000` on `(3,4,5,6,7,8,12,13,14)`, the inside word `000` is allowed and the same-parity word `011` is missing. This is a scope control for the claim about readings of whole issuances. [Exact rows](literal_replay.json)

## Crossed sets generated from a whole issuance

I also continued taking the least set generated by a whole issued six through births paying two of its names. At a mixed payment, the inside name is spent and all six fresh names stay outside. The census contains 296 such crossed readings, all 2 / 3. The named histories supply another 24 at 2 / 3 and five at 1 / 2. No parity had two different nonempty fibers. For example, after `(1,2), (3,9), (15,16)`, the first issued six has been crossed by paying its name `9` with seed name `3`. The surviving inside set is `(10,11,12,13,14)`. Each parity has one nonempty fiber of size 13,920, and the constants give the empty fiber. Here the six issued by `(3,9)` and its later descendants are outside this set.

The earlier [two-completion identity](../../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything) suggests a direct induction for this broader restriction. Immediately after a birth, the missing relation on its whole issued six and the old remainder is an inside predicate and an outside predicate together with the fixed total parity. The inside predicate requires the six to be mixed. For an outside word, its parity and the old total parity pick the pair of old completions required by the outside predicate. If both payments of a later birth are on the same side, take both required completions in that side’s predicate and put the fresh mixed six there. At a mixed payment, the two required pair assignments include both values on each side. Require both values in each side’s predicate independently and require the new six to be mixed on the outside. The new total parity flips in each case, so it enforces the old total parity for both completions. An inside word satisfying the resulting inside predicate can only have the one outside fiber belonging to its parity, which may itself be empty. This argument also explains why a read splitting the original six can fail the invariant from the outset.

## Replay

From the repository root, use a fresh output path.

```sh
/usr/bin/time -f 'elapsed=%e seconds peak_RSS=%M KiB' \
  timeout 1200 taskset -c 0 prlimit --as=8589934592 -- .venv/bin/python -B \
  research/SECOND-KIND-20261214-001/referee-R1/literal_fibers.py --depth 4 \
  --output research/SECOND-KIND-20261214-001/referee-R1/literal_replay.check.json
```

The depth-three pilot took 1.18 seconds before the extra crossed-set and row checks. The retained replay took 4.43 seconds and reached 383,972 KiB peak RSS. A second replay reproduced its JSON byte for byte. It covers the exhaustive four-birth cases and the stated named histories. Its replay and direct controls use no study modules.

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Incorporate the literal counts in the referee verdict | 2/3 — Substantial | 3/3 — Ready | Check the qualifier against the first-birth witness → stop when the verdict states the counted domain | Selected · started |
| 2 | Classify reads splitting the original issuance | 2/3 — Substantial | 2/3 — Testable | Start from the four-fiber read → stop at the first reproducible refinement | Alternative · deferred |

The first direction resolves the ambiguity in the study’s count with one reproducible word pair. The second can move G5 by explaining which partial readings can distinguish more than parity, and the four-fiber example gives a candidate without settling its later behavior.

**STOP for this independent replay.** The literal counts, direct expansions and named exceptions answer its assigned checks. A missing fiber records failed extension of an inside word. Two equal-parity words can differ in whether they have an extension even though every nonempty outside fiber of that parity agrees. The general range of reads splitting the original issuance remains open.

**Corrections:** Narrowing. State the bound for distinct nonempty fibers. State exact two only where the closed set intersects a part that contains outside names.

**Goals:** The result checks an outside reading relevant to G5 and puts no new weighted claim into G17.

**Assumptions:** Named spectra count prefix occurrences. Exhaustive spectra count one representative per sequence of pairs of issuing knots, with the named multiplicities retained.

**Scaffolds:** The four-birth census and named histories bound this replay. The history-order check swaps independent inside and outside births. The three-name reading deliberately splits the first issued six to test the scope.
