# Independent referee report on two strict layers grown from one knot

**Confirmed with fixes** · **Two scoped Blocks.** The gate-rejection clauses can discard a valid solution when connection is switched off. The 4,000 connection-preserving endpoints include nonminimal stages. The 44-law growth witness meets A339’s strict reading.

## What holds

**One founder, 43 legal births.** The deposited order contains exactly the 44 selected laws. Renumbering by first appearance gives founder (0,1,2). Each later birth shares a pair with an identifiable earlier knot. After the founder, 24 births add one distinction and 19 reuse only held distinctions. All 44 prefixes passed the registered `read_law_sat`. The endpoint holds all 27 distinctions, with 44 three-place bonds, zero extras, zero frozen distinctions and zero ties. This is a legal history under the written free rule on the supplied majority blocks. [Per-birth witnesses and gate results](stages.json)

**Layer-by-layer binding.** The seven local covers have 6, 7, 6, 6, 6, 7 and 6 laws. In isolation each gives precisely the six unequal words. The raw stage realizes exactly the **106** of 512 middle words allowed by those seven crossing laws. Indeed, every allowed middle word lifts by repeating each bit on all three members of its block. Of the 84 possible middle triples, only the seven named crossings bind. The other 77, including A334’s three within-block alternatives, each take eight words. On otherwise free middle readings, the seven crossings give top words **001, 010, 011, 100, 101, 110**. Deleting any crossing gives eight. The six-word relation passes K1–K3. [Stage and crossing counts](stages.json)

**Individual necessity.** Every one of the 44 single deletions admits top `000` and `111` and frees precisely its own middle crossing. Each saved raw witness satisfies every surviving law. This includes the law holding loose distinction 20, whose deletion leaves 26 distinctions held. All 528 combinations of a raw knot and a reading admit a fixed word at that knot with both values of the reading. Both layers use majority and bind by not-all-equal. A339’s strict reading is met in full. Its fourth reading follows with zero forced laws. [Deletion witnesses](stages.json)

The search tried **one** founder. All 44 choices can reach all 44 laws by shared pairs. Full-stage states already supply every required singleton, pair and unequal law word, and all eight words on unlisted triples. On an omitted law its deletion witness and complement supply the two missing equal words in every smaller subcollection. Thus every subcollection is faithful on the distinctions it holds, and every order reusing an earlier pair works. This uses full-stage faithfulness and the individual witnesses. [Founder counts](precedent.json) · [Earlier deletion argument](../../PAIR-TOWER-20261202-001/referee-R1/report.md)

| Two other outputs on the same blocks | Shared-pair parts | Top-essential laws | What the check establishes |
| --- | --- | ---: | --- |
| 42 laws with connection switched off | 32, 4, 3, 2, 1 | 42/42 | Faithful, seven direct covers, 106 middle words. No single founder reaches all five parts. |
| 42 laws from the connection-preserving sample | One part | 30/42 | 41/41 legal births, 42/42 prefixes faithful. All seven crossings bind, two by their own laws alone. Two further laws are needed for a crossing. Of the ten left, eight preserve connection, one alone holds a distinction and one can go. |

The four solver runs returned **two** distinct selections. Both gate settings accepted the same first proposal for each connection setting, with zero rejection clauses, at 11.9–12.0 and 259.8–260.1 seconds respectively. The gate switch can change a search only after a refusal. Testing the same seven abstract crossings also cannot distinguish stages retaining them. Testing the raw laws under a crossing can, as the two 42-law stages show. [Stage comparisons](stages.json)

**The static encoding.** A majority-zero block has four possible words. Each of the 64 combinations across three blocks requires a selected law choosing three zeros or three ones. All **12,096** clause memberships agree with evaluation of the raw states (7 × 64 × 27). Complementation covers the majority-one states. The 448 clauses therefore bind every crossing directly. Given the resulting full-stage top binding, a top-`000` witness satisfying every other chosen law must break the omitted law. Its complement gives `111`. The binding premise matters. A connected 126-law selection holds all 27 distinctions and passes the member comparisons, yet the same already-allowed top-`000` state witnesses every deletion. [Clause and necessity checks](encoding.json)

Trace a final reachability mark backward. Each new mark requires a selected law and a neighbor marked one step earlier. Only the selected founder can be marked at step zero. Conversely, marking the laws actually reached by each step satisfies the clauses. The 188-step limit suffices. Even 80 suffices here. A shortest chain of `d` steps uses `3(d+1) − d = 2d+3` distinct pairs because only consecutive laws share a pair. The pool has 135 pairs, giving **at most 66 steps from any founder**. The 18 adjacent-member exchanges preserve every condition. The comparison flags enforce lexicographic order up to the first difference, so a greatest member of each relabelling class survives. Several may survive. [Encoding checks](encoding.json) · [Pool counts](searches.json)

**Local cover census.** At sizes four through eight we found **54, 324, 8,370, 28,728 and 324** inclusion-minimal direct covers. All 255,744 single deletions have a private state. Excluding the 37,800 listed covers and their supersets leaves no solution. Dropping one exclusion readmits its four-law cover. The labelled set matches the earlier direct-cover referee’s digest. [Coverage check](encoding.json) · [Earlier direct-cover census](../../ANY-CARRIER-20261201-001/referee-R1/report.md)

**Deletion samples.** Each row counts endpoints of a seeded single deletion pass starting from the full pool. All three passes preserve the 27 held distinctions. Every archived endpoint was read again.

| Additional condition preserved during deletion | Endpoints | All seven crossings bound | Every law needed at the top | Connected | Faithful |
| --- | ---: | ---: | ---: | ---: | ---: |
| All crossings | 12,000 | 12,000 | 7 | 0 | 46 |
| All crossings and connection | 4,000 | 4,000 | 0 | 4,000 | 16 |
| Top binding | 5,010 | 0 (nine bound six) | 3,072 | 0 | 284 |

The seven strict endpoints in the plain crossing arm have 28–31 laws. Four bind zero crossings directly, two bind one and one binds two. The gate refused all seven. Adding their 2–13 forced pool triples gives 33–41 laws with 16–30 needed at the top. All seven closures are faithful, five meet the conditions of reading (d), and all seven remain disconnected. **Faithfulness after complete closure is guaranteed here.** Constant group assignments supply every unequal word on a three-group triple. Fixing two groups oppositely and varying the third makes triples using fewer groups free. Complementation pairs the equal words. Thus each extra bond is precisely not-all-equal. Naming every such bond leaves the allowed states unchanged and accounts for every bond the gate reads. [Endpoint and closure counts](sampling.json)

The eight local join runs made 210,020 proposals. Twenty-two accepted proposals changed the stage. The best reached ten parts. Zero proposals attained connection, leaving zero eligible for the original gate check. In the top-deletion sample, zero of 5,010 endpoints qualified for its closure check. [Join replays and eligibility](sampling.json)

**Prior work.** The built-tower review had strict stages of 24, 27 and 36 laws, a proof at every height for its six-law construction, and a legal growth of the 36 from **nine supplied knots**. From one founder, the earlier 35-law stage needed all 35 at the top, but its crossings alone allowed eight top words. The 40-law stage’s crossings alone gave six, with 24/40 laws needed. The repeated 49-law stage needed 12/49. Only **20 of the present 44** belong to that fixed 49-law pool, and only 12 to the second tested 49-law pool. None of the seven new local covers fits even a renamed copy of the old seven-law pattern. The earlier 190-law third layer had four laws spare for every crossing. The competing rule allowing one shared distinction grows strict stages from one founder. These scopes leave the one-founder, held-pair result new in the compared records. [Prior counts](precedent.json) · [Built and prepared stages](../../TWO-STACK-20261130-001/referee-R1/growth_notes.md) · [49-law exclusion](../../PAIR-TOWER-20261202-001/referee-R1/report.md) · [Earlier third layer](../../LEAN-THIRD-20261202-001/referee-R1/report.md) · [One-distinction births](../../ONE-HELD-20261202-001/decision.md)

## The fixes

1. **Block — exclusion with connection off.** Replace “Every model is then a strict stage and ‘no model’ would be a certificate, with nothing learned in rounds” in `decision.md` line 28 and the corresponding claim in `strict7.py` lines 6–9 with **“The static clauses decide direct binding and individual top necessity up to member relabelling, with connection when requested. Faithfulness is checked afterward. All four saved runs accepted their first proposal.”** At `strict7.py` line 34, skip component clauses when connection is off, or block the exact rejected selection. A 37-law static solution passes the member comparisons and all 37 deletion checks but has four extra bonds. On rejection, `strict5.check` returns eleven component clauses. One requires a neighbor for law 176, the triple (7,16,26), whenever that law is selected. The saved faithful 42-law solution has that law isolated. The cuts discard nine of its 24 surviving relabellings, including the saved one. Fifteen survive. No run reported a false unsatisfiable result or emitted an unsatisfiability proof. In `strict3.py`, `strict4.py` and `strict5.py`, qualify “every model is a stage whose every law is needed at the top” with **“once the selected laws bind the top.”** [Counterexample and cuts](encoding.json)

2. **Block — the 4,000 “least stages.”** Replace “None of 4,000 least stages kept connected during deletion is strict” and its chance comparison in `decision.md` lines 49–50 with **“None of 4,000 connection-preserving endpoints was strict. In 1,311 a further deletion preserves all crossings, all distinctions and connection. On the same 4,000 seeds the plain arm found two strict endpoints.”** Connection can cease to require a law retained earlier in the pass. For deletion seed 1, removing (0,9,24) preserves all three requirements. All 4,000 endpoints allow a deletion preserving crossings and holding if connection is released, so zero passed the prerequisite for individual top necessity. The 0.097 calculation assumes independent trials at the other arm’s hit rate. A supplied order reaches the 44-law witness under all three deletion rules. [Counterexamples and control](sampling.json)

   **Narrowing — the other arms.** In `decision.md` lines 43–48 and 62, `README.md` lines 21–23 and the sampling scripts’ descriptions, replace “least stages binding all seven crossings” and “least stages binding the top” with **“one-pass endpoints preserving all 27 distinctions and the specified binding.”** Only 6,484/12,000 and 3,072/5,010 respectively are minimal for binding alone. Replace “the sample says nothing about connection” with **“Zero of 12,000 were connected under this deletion weighting, leaving no connected comparison within the sample.”** Replace “almost never” with **“zero of 5,010.”** In `sample3.py`, name the flag `crossings bound == 7` **“all seven crossings bound”** or also check individual top necessity. Its seven-crossing branch had zero hits. [Counts by requirement](sampling.json)

3. **Narrowing — deletion criterion.** Replace the sentences beginning “A law is needed at the top when removing it lets one crossing’s three majorities agree” and “So strictness is a matching condition” in `decision.md` lines 83–85 with **“After a deletion from a directly covered stage, a middle word with equal top that breaks only the deleted law’s crossing must extend to one raw state satisfying every remaining law.”** At top `000` there are eleven such candidate middle words, distributed 2, 1, 2, 1, 1, 1, 3. In the old 49-law stage, 17 deletions free only their own crossing while the top stays bound. Deleting (0,10,20) gives an example with top `001`. For deletion of (2,10,19), middle word `000010001` with top `000` extends through all covers sharing a block with its crossing, yet cannot extend through the entire stage after deletion. [Raw counterexamples](precedent.json)

4. **Narrowing — stopped searches.** In `README.md` lines 19–20 replace “clauses of about 43 laws, some 12,000 a second” with **“The last strict checkpoint counts 1,630,363 clause instances through proposal 45,050 at 143.9 seconds, across clause kinds. Widths were not logged.”** In `decision.md` lines 52–58 use **“The searches learning the bindings have no terminal verdict. The last classified checkpoints count 113,520 and 169,580 proposals and 261,163 and 346,033 crossing-clause instances. The connection-off listing has an empty log and no saved result.”** The intervening witness search last logged 14,780 proposals and 85,200 instances. The archive does not establish the listing’s reported 50 minutes. The 11.7 minutes per sampled hit is summed batch time under the deletion weighting. Clause length is a proposed explanation for timing. A failed crossing breaks at least 12 whole-pool laws (15 for the sixth crossing), whereas a direct clause can have width nine. In `docs/ADVISOR_HIVEMIND.md`, the first-draft consultation’s “exact only up to 81 laws” should cite the 66-step bound above. [Logs and width counts](searches.json)

5. **Narrowing — three layers.** Replace “Three layers: running” and the “Running” entries in `decision.md` lines 3–4, 67, 78 and 93 with **“Three-layer input built. No solver outcome recorded at referee entry.”** The log records 1,188 laws and 3,104,765 clauses. Replace “registered gate learned by clauses from failed proposals” in `strict3l.py` lines 12–13 with **“Connection failures add clauses. The first connected proposal receives one registered gate check. A refusal ends the run.”** Lines 147–150 set `found` on that proposal with a separate faithfulness flag. A refusal leaves the existence of a faithful three-layer stage open. [Three-layer record](searches.json)

6. **Not a block — credit and current summaries.** Replace “That is the built tower’s form, which no grown stage had met before” in `decision.md` lines 14–16 with **“This is the first recorded strict two-layer stage under the registered pair rule from a single founder.”** For the G18 checkpoint use **“The free pair rule admits a faithful order from one knot to a strict 44-law stage on the supplied blocks.”** In the Intuitions guide, lesson 12.3 and the comparison table, replace the two current-status phrases “are not found grown” and “in the built tower’s form, not found grown” with that finding. In A339’s historical “excluded on the 49-law stage’s blocks” and the earlier pair-tower decision’s “excludes every pair-connected subset on these blocks,” specify **“among the subsets of that fixed 49-law stage on its declared blocks.”** Its blocks are also used by the 44. In `decision.md` line 69 replace “Other tops (ONE-HELD’s 1,728 pair-connected seven-law tops)” with **“The other class of pair-connected seven-law tops (432 labelled patterns). T7’s class accounts for the other 1,296.”** [Guide](../../../publication/knotlab/INTUITIONS.md) · [A339](../../../docs/ASSUMPTIONS.md) · [Earlier exclusion](../../PAIR-TOWER-20261202-001/decision.md) · [Seven-law classes](../../ONE-HELD-20261202-001/decision.md)

## What was not run

At entry there was no `out/strict3l.json` to replay. The stopped searches, all possible birth orders, the minimum size of a strict grown stage, a connected faithful example bound only jointly, other tops, and the frequency under the pair rule’s own proposals were not run. All 21,010 archived endpoints and all eight local join runs were checked. Of the original deletion histories, 65 specified seeds were regenerated. Earlier exhaustive exclusions were read from their records.

## How it was checked

The five checkers read the deposits directly. The registered gate is the only original computational routine reused. The prefix and gate comparisons call the registered, hash-checked `read_law_sat`. Local covers were checked by raw truth tables, reading relations by enumerating middle words, and deletion witnesses against surviving raw laws. A separate reader encoded the top directly on the raw distinctions. Run sequentially from the repository root.

```sh
set -e
ulimit -v 1900000
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
r=research/STRICT-FORM-20261202-001/referee-R1
for name in stages encoding sampling searches precedent; do
  .venv/bin/python -B "$r/$name.py" --pilot >/dev/null
  if [ "$name" = encoding ]; then
    .venv/bin/python -B "$r/$name.py"
  else
    .venv/bin/python -B "$r/$name.py" >"$r/$name.json"
  fi
done
PYTHONPATH=tools .venv/bin/python -B -m knotlab check --cnf 'a b k; ~a ~b ~k' --loops a b --contact k --json
.venv/bin/python -B scripts/track.py objects 'two-layer'
.venv/bin/python -B scripts/track.py objects --epic TWO-STACK-20261130-001
```

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| Two-layer referee check | Confirmed with fixes | 44 legal prefixes and 44 top-essential laws |
| One-founder pair growth | Two-layer existence settled | Exact middle and top relations |
| Strict three-layer growth under this rule | Unresolved | Input build only |
| G18, Comparing growth laws | Capability gained | One held pair at each birth suffices at two layers |

**Next step:** Continue — selected #1 for the study record. **STOP** on the independent referee brief.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Correct the search and the sample claims | 2/3 | 3/3 | Use the 37-law rejection and the removable-law example → both regressions pass and the text agrees | Selected · deferred to the record owner |
| 2 | Referee a strict third layer | 3/3 | 1/3 | Obtain a faithful candidate and an order → check all prefixes and deletions | Alternative · deferred |

**Corrections:** Two scoped Blocks. The headline stands. The source edits are specified above.  
**Goals:** G18 gains existence at two layers under the one-founder pair rule.  
**Assumptions:** A334’s crossing reading and A339’s strict reading apply. The fourth reading also holds with zero forced laws.  
**Scaffolds:** The seven upper crossings, majority blocks, direct-cover search and seeded deletion weightings delimit the result.
