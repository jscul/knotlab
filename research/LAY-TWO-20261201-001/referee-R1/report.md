# Referee R1 · Can births under the meeting rule lay a two-layer stage?

**Confirmed with fixes. No Block.**

None of the 19 named targets can occur among the laws of a completed stage under the recorded meeting rule. This covers every eligible choice, both fresh-count settings, arbitrary starts with at most two holders per distinction, and arbitrarily many rounds and outside laws. A hand proof now covers every target, including the 15 previously excluded by search alone. A target law here is an entire three-place law of the stage. [Hand proof for the previously computed cases](cover_argument.md) · [Registered search](history_registered.json)

## What holds

| Claim | Independent check and result |
| --- | --- |
| Lemma 1, take count | Order the selected knots by birth round, breaking ties arbitrarily. A third or later selected holder had to take the distinction. A loose distinction can be dealt only once in its round, and a distinction first shared in that round cannot yet be taken. Each knot takes at most once, and the first two selected knots contribute no third holding. The 27-knot carrier needs 27 takes against 25 and the 36-knot carrier needs 54 against 34. The 16- and 24-law counts, 12 against 14 and 18 against 22, pass this first test. |
| Lemma 2, outside roles | Among `I` selected holdings on `D` distinctions held at least twice in the selection, exactly `2D − o` are first or second holdings. The remaining `I − 2D + o` are takes. A start knot never takes. For the 16-law layouts this gives `o + s ≤ 4`, where `s` counts selected start knots. Count outside roles even if one outside knot supplies several. |
| Theorem A, four covers keeping the all-shared law | A cover whose private first and second holders are all internal has three knots pairwise one birth round apart unless a pair are both starts. Hence it needs at least two starts. With `a` such covers, `s ≥ 2a` and `o ≥ 4 − a`. Equality in the budget leaves zero starts and exactly one outside private role per cover. Every knot would then take. The earliest would need **two** outside roles on its take, contradicting that allocation. In whole mode zero outside roles would already require eight starts against the bound of four. |
| Theorem B, four covers keeping the all-private law | The six shared members require at least 12 takes by 12 leaves. Equality forces every leaf to take once and all six second holders to be leaves. The earliest leaf cannot take a distinction from an earlier second holder. The argument allows delayed dealing. |
| Fourteen mixed layouts and the 24-knot carrier | In a target of `m` covers the non-taking knots and outside first or second roles total exactly `m`. Every cover accounts for at least one of those knots or roles. Equality accounts for every role and forces the earliest knot holding a shared member to have an earlier such knot. This proves all 17 cover-built targets, including the mixed layouts and the 24-knot carrier. It needs neither the fresh count nor the test for a meeting witness. [Four-step proof](cover_argument.md) · [Checked cover hypotheses](recount.json) |
| Exclusion search | All **152/152** registered rows have no solution with unbounded integer birth rounds. For each target the outside-allowed, unrestricted-start, FLOOR0 row implies the other seven. Permuting four cover names gives five distinct layout kinds, with 1, 4, 6, 4 and 1 labelled layouts. The study's 15 search-only targets therefore posed four different questions at the weakest setting. [Raw recount and relabellings](recount.json) · [Independent solutions](history_registered.json) |
| Target identity and binding | All 19 law lists match in order, including the earlier referee's 27-knot table. Each of the 16 layouts admits 1,458 assignments on its 18 held distinctions and 18 words on the six held-block majorities. Completing the reading with three free blocks gives exactly the six unequal words at each crossing and at the top. All **256/256** single-law deletions restore both equal top words. The 24-, 27- and 36-knot carriers have 91,854, 42,946 and 507,174 allowed states respectively, 126 middle words each, and the same six top words. All **87/87** deletions restore both equal words. The top relation passes K1–K3. [Counts and source comparisons](targets_checked.json) |

### Engine and encoding

The five forms choose oldest, newest or by count under FLOOR0, and oldest or newest under FLOOR1. They use the not-all-equal law, cancellation with offshoots, release, no fillers and the ordinary distinct-input fresh count. The branching chooser selects from the same eligible list. The source gives a map from **every completed history** to the constraints. This is the reason a negative solver result transfers to growth. [Round implementation](../../../experiments/PARTS-MEET-AGAIN-20261124-001A/PARTS-MEET-AGAIN-20261124-001A-E001_meet_again/pm.py) · [Meeting rule definitions, section 2](../../PARTS-MEET-AGAIN-20261124-001/definitions.md)

| Fact | Why an actual history satisfies it |
| --- | --- |
| E1, second holding | Every usable loose distinction goes to one birth if the next round completes. A short member loses all its joins and gets one offshoot per loose distinction. Release gives every other member an offshoot for each remainder. A start with two loose distinctions can give them to two births. A distinction still loose at the read has no second holder yet. Starts constructed from lists of distinctions have no initial bars. An initially barred singleton, if allowed as an extension, stays single and cannot occur in these targets. |
| E2, parents | A kept join receives a different loose distinction from each parent. Each parent supplies exactly one. Immediate dealing makes these parents the same age. Start knots that share two distinctions have no parent obligation. No pair of laws in a 16-law layout shares two distinctions, so those targets alone cannot exercise the same-parent or parent-held-take prohibitions. |
| E3, take | All eligibility tests read the opening holder lists. A single MET choice supplies at most one distinction already held **at least twice**, by no parent. Several births can take the same distinction in one round. Each is later than its second holder. The takers need no order among themselves. |
| E4, fresh count | The loose inputs and the take are distinct. The engine uses their total in `max(3 − inputs, floor)`. Both closing exceptions apply only to parity. Four parity controls suppressed a fresh distinction required by the not-all-equal formula. A guard can fire after tentative knots were appended, but the drivers discard the interrupted round. The retained prefix ends at the previous completed round. |
| E5, whole stage | Some older holder of the candidate must meet every parent, and none of the parents may hold the candidate. Older knots have fixed places, so the test can use their final place lists and their birth rounds. With a nonempty eligible list the chooser takes one. Outside mode omits this test because the common holder can be outside the selection. |

For a subcollection, retain each visible knot's round and its real first, second or later role. Mark a missing first or second holder as outside. If a visible born founder has an outside second holder, a visible take must be at least two rounds later. A start founder can already have an outside start as second holder. A selected distinction's first and second roles may **both** be outside. The census flag adds necessary size and multiplicity bounds but does not enumerate exact census membership. Outside roles are local to a distinction. They do not specify complete outside knots or their parents. The projection also omits the engine's group construction. For example, a registered join of three or more cannot itself have a MET take, because the engine keeps such a group only if it lacks a single common meeting knot. The delayed probe also retains the last-round restriction on a lone visible distinction. Every target distinction already has two or more visible holders, so this restriction affects no target here. [Role encoding](../roles.py) · [Independent checker](solve_histories.py)

### Controls and probes

The engine replay reconstructed the 80 fixed-role histories, the 129 sampled subcollections, the 149 archived form/kind examples, ten small whole stages and three eight-round newest-choice stages. The largest of the last three had 61 laws and 56 takes. Among the 80 fixed-role histories, 6 contain a three-parent join, 37 contain a short member, 51 exercise a start giving two loose distinctions to separate births, 40 have simultaneous takes of a distinction already held twice, and 27 exercise the positive fresh minimum on three or more inputs. Three histories made no births. The old fixed-role outside-mode check could add no failure after whole mode passed. It fixed the same roles and required both outside flags false. [Engine controls](engine_controls.json)

Of the 129 actual cuts, 123 lack a first holder, 128 lack a second, 67 lack both on at least one distinction, and 12 have a visible born first holder, an outside second and a visible taker. In free role searches, 47 cuts even admit assigning every visible knot to the start under the census bounds. Only 79 of the 129 cuts force an outside role in the free search. Of the 149 carrier examples, 135 have a true outside role and 101 force one. The paired-birth construction passes at levels 4, 8 and 12 on both floors. Its true embeddings use two outside roles. Each of the six relaxed problems requires just one. Across the older completed five-form panel, all **153** form/kind examples pass. The independent checker accepted all 608 true certificates, including complete and cut stages under all five forms. A separate short-member fixture gave 81 eligible one-round histories per floor. In 73, two or more births took the same already twice-held distinction. A six-knot start giving three loose distinctions from one knot passed on every form. Four of six injected guards changed a discarded trial, and zero retained a partial stage. The five-knot control G5 is admitted as a subcollection on both floors. The six-law stock-take and C6 controls are excluded from census starts. With unrestricted starts the six-law stock-take carrier can itself be the start. [Free control searches](control_carriers.json)

| Outside mode, any start | 16-law layouts admitted | 24-knot | 27- and 36-knot |
| --- | --- | --- | --- |
| FLOOR0, one take, next round | 0/16 | No | Neither |
| FLOOR0, one take, later dealing | 1/16, all four covers keep their all-shared law | No | Neither |
| FLOOR0, two takes, next round | 16/16, five require an outside role | Yes | Neither |
| FLOOR0, two takes, later dealing | 16/16 | Yes | Neither |
| FLOOR1, any of the four settings | 0/16 | No | Neither |

With immediate dealing and two takes, the minimum is three outside roles when all four covers keep their all-shared law, one when exactly one cover keeps its all-private law, and zero in the remaining eleven layouts. All 35 archived positive witnesses satisfy the projected conditions. Eight deliberately paired positive and negative checks distinguish, among other things, a common meeting holder from a different witness for each parent, and a compulsory take from a birth that skips it. The independent search matched all 114 probe rows (35 positive, 79 negative), plus 30 positive and five negative results when zero outside roles were required. All 65 newly produced certificates passed the numerical checker. Zero outside roles in this probe still leaves E5 switched off. The delayed one-take witness includes a round-four birth with parents made in rounds one and three. Keeping the same-age-parent requirement excludes even this layout. The latest of three private-sharing laws would need two parents of different ages unless two are starts. Theorem A's budget then applies. [Witness audit](history_stored_witnesses.json) · [Independent probes](history_probes.json) · [Controls on the changed conditions](history_diagnostics.json)

The last target birth explains two of the negative columns. Under FLOOR1 the latest target birth makes a fresh distinction with no other target holder. Every target distinction requires at least two, and some requires more than the start allows. This settles all 76 registered FLOOR1 rows and all 57 relaxed FLOOR1 rows. In the 27- and 36-knot carriers **every** distinction has at least three target holders. A last target birth there could neither originate nor receive any of its three distinctions, because another target holder would then have to come later. This also excludes both carriers with two takes. The plain solver timed out on the two 27-knot, two-take FLOOR0 probes. Adding this proved last-birth consequence settled both. [Search outcomes, including initial timeouts](history_summary.json)

## The fixes

| Verdict | Exact text to change | Replacement or action |
| --- | --- | --- |
| Narrowing | `decision.md:105–107`, “The rung a second layer needs is a distinction held four times” and “only along chains” | Restrict four holders to the 16-, 24- and 36-law targets. The 27-knot carrier binds with three holders everywhere. Several births can take one distinction in one round. |
| Narrowing | `decision.md:68`, “So the none rests on one take per birth”; the G18 checkpoint's “One take per birth carries the none” in `docs/RESEARCH_GOALS.md`; `docs/ASSUMPTIONS.md` A338, “use one take per birth only” | Say that relaxing the cap admits all 16 layouts and the 24-knot carrier **in the FLOOR0 projected conditions**. The 27- and 36-knot exclusions survive two takes, FLOOR1 excludes all 19 by itself, and descent also uses the strict order after the second holder and the start cap. |
| Narrowing | `roles.py:10`, “a join's parents were made in the same round”, and the delayed row at `decision.md:63` | Record same-age parents as a consequence of immediate dealing. The admitted delayed case allows parents of different ages. A two-take certificate also does not specify a SHORT-TAKES or CARRY replay. Those settings can supply a parent-held distinction, whereas the model's MET takes exclude the identified loose-giving parents. |
| Narrowing | `decision.md:51–55`, “a smallest set of condition families”, and `proof.md:112–114`, “Its smallest sets of facts ... E4's counts” | Say “an inclusion-minimal set in the given encoding.” For the whole 24-knot carrier without the census cap the archived six-family set has a four-family alternative on both floors. A grouped count does not show each member necessary. For three-place laws the FLOOR0 fresh equation follows from partitioning the three holdings. Each of the 56 sets is inclusion-minimal. All 244 one-family deletions admit a solution. Of the 56 sets, 54 have minimum size and 23 rows admit more than one inclusion-minimal set. Four timed-out individual queries were settled by containment using completed queries. [Core counts](core_checked.json) |
| Narrowing | `decision.md:42`, “every one of the 149 carrier kinds the meeting rule grew”, and `decision.md:49`, “among its 149 kinds” | The capped original archive had 149 form/kind rows and 92 distinct kinds across forms. The earlier completed panel has 153 rows and 94 distinct kinds. The four additional rows also pass here. |
| Narrowing | `docs/ASSUMPTIONS.md` A338, “None of them has been run with the meeting rule's outside take” | Say that this study did not replay the admitted target assignments. The earlier five-form referee already ran HOLD with MET (one sign-positive stage in 4,160) and CANCEL-WAIT with MET (5, 18, 15, 0 and 7 positive starts per 1,000 by form). [Earlier controls](../../OUTSIDE-TAKE-20261201-001/referee-R1/report.md) |
| Not a block | `proof.md:76`, “the 18 held block majorities”; `decision.md:35`, “Every layout binds the top” | Say “six held-block majorities on 18 distinctions realize 18 words. With three additional free blocks, the top realizes six words.” A whole engine stage consisting of exactly those laws has only 18 distinctions. Arbitrary extra laws may shrink the image and change deletion minimality. The exclusion concerns containment of laws. |
| Not a block | `decision.md:23`, “the take count allows neither”; `decision.md:145` and `docs/ADVISOR_HIVEMIND.md`, “in Theorem A every law takes” | The whole-stage calculation gives 12 takes and a contradiction from the start count. All 16 would take only in the hypothetical case with four outside roles. Specify this when crediting the earlier whole-stage prediction. |
| Not a block | `decision.md:29–31`, “held twice at the start of the round”; `proof.md:18`, “gets its second holder in the next round” | Use “held **at least** twice” and “a usable loose distinction is dealt if the next round completes.” State the inherited not-all-equal setting. Give E5 a named entry beside E1–E4 in the proof. |
| Not a block | `decision.md:89–90`, “proved for four targets, computed for the rest” and “needs 3 − 6/2^h takes per law” | Add the mixed-cover argument to `proof.md`. All 19 now have hand proofs. The second number is a **lower bound on the mean** for the stated built family. An outside first or second role increases it. At heights 1–4 the bounds are 0, 3/2, 9/4 and 21/8. |
| Not a block | `README.md`, “would report `unknown` ... None did” | The main checks expose their status. `core.py` does not log the deletion statuses, and `roles.solve` can stop minimization on an unknown. Preserve and distinguish those outcomes in future evidence for minimality. |
| Not a block | `decision.md:47`, “The controls caught one encoding error before any target was read” | The corrected encoder and a fixed two-start example confirm the repair. The saved outputs establish the final behavior. The reported order of discovery was not independently recoverable from them. |
| Narrowing | `decision.md:126–127`, “the first growth law that could lay a second layer” and “settles whether the registered rule can ever make a second layer” | Restrict the first claim to the meeting-rule variants in question. The earlier built-tower referee showed prepared uniform addition reaches the 36-knot carrier. A bounded search over small carriers settles existence on a positive replay, or exclusion only through its stated size. [Earlier tower referee](../../TWO-STACK-20261130-001/referee-R1/report.md) |

**Prior work.** The stock-take consultation already supplied the take bound, the 27- and 36-knot exclusions, the all-shared 16-law construction and a prediction about the whole stage. The caller had checked that construction's binding. The earlier tower study supplied the three larger carriers. Its 27-knot construction uses six crossing triples. At `proof.md:118` replace “the joint constructions like the 27-knot one at four triples” with “analogous joint constructions on four crossing triples.” Earlier fixed-choice, paired-birth and branching studies supplied finite-stage exclusions and controls. In the original 23,572 fixed-choice stage readings, only 88, 1, 0 and 0 even had enough ternary laws and sufficient holder multiplicities to contain the 16-, 24-, 27- and 36-law targets respectively. In the 26,594 branching readings those counts were 3,488, 2,123, 1,049 and 0. Passing this screen is only an opportunity to test containment. The closed study checked binding and deletion across all 16 layouts. Its growth contribution is the unbounded exclusion with arbitrary outside laws for the 16-law layouts and the 24-knot carrier, and the separation of the settings in the probes. [Index searches](recount.json) · [Forward coverage](screen_forward.json)

## What was not run

There was no engine replay of a changed law toward a target. The positive probes are assignments to projected conditions. No search over all two-layer carriers, arbitrary bindings on actual extended stages, or starts with a distinction held three or more times was run. The finite control histories sample the engine. The proofs establish the unbounded statements.

## How it was checked

The referee code reads the deposited inputs and imports no study script. Only the concrete-history replay uses the recorded `pm.py` engine. The target reconstruction separately reads earlier deposited carriers. See the per-case JSON files for counts, certificates and settings.


From the repository root, the commands below run sequentially. The first invocation of each larger check times a small part with the same settings. The family-subset search took about two minutes and the engine check took about ten seconds. The dated index is live, so rerunning its searches can change the list of related entries.

```sh
cd research/LAY-TWO-20261201-001/referee-R1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 3500000
py=../../../.venv/bin/python
"$py" -B recount.py --pilot
"$py" -B recount.py
"$py" -B target_data.py --target 0000 --suffix-limit 2 > /dev/null
"$py" -B target_data.py --target 36 --suffix-limit 8 > /dev/null
"$py" -B target_data.py > targets_checked.json
PYTHONPATH=../../../tools "$py" -B -m knotlab check --cnf 'A B C; ~A ~B ~C' --loops A B --contact C --json
"$py" -B control_carriers.py --pilot
"$py" -B control_carriers.py
"$py" -B screen_forward.py --pilot
"$py" -B screen_forward.py
"$py" -B solve_histories.py single --target 0000 --timeout 5
"$py" -B solve_histories.py single --target 36 --whole --census --timeout 5
"$py" -B solve_histories.py stored
"$py" -B solve_histories.py registered --fresh --timeout 5
"$py" -B solve_histories.py probes --fresh --timeout 5
"$py" -B solve_histories.py diagnostics --timeout 5
"$py" -B solve_histories.py compare
"$py" -B engine_replay.py --pilot --check-target-model --output engine_pilot.json
"$py" -B engine_replay.py --check-target-model --output engine_controls.json --certificates engine_controls_certificates.json
"$py" -B core_check.py --pilot
"$py" -B core_check.py
```

| Scope | Verdict | Evidence |
| --- | --- | --- |
| Referee check | **Status: Successful** | All 19 exclusions now have hand proofs. |
| Local direction | STOP for these targets | No registered order can supply all their laws. |
| Other carriers or changed rules | Open | The relaxed probes distinguish the settings. |
| G18, Comparing growth laws | Obstruction learned | The count and order of first, second and later holdings explain the failure. |

**Next step:** Research directions — No next action selected. The closed-study review stops with the proof and corrections delivered.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Test a changed taking rule | 3/3 | 2/3 | Model the receipt from a short parent explicitly → compare one admitted history with the changed rule | Alternative, deferred |

**Corrections:** The edits above narrow claims about causation, control coverage and minimum-size constraint sets.  
**Goals:** The proposed G18 wording preserves the exclusion and updates its proof status.  
**Assumptions:** A334 supplies the crossing reading. A336 and A338 specify the meeting rule and its settings. The proposed A338 correction identifies earlier tests of waiting and keeping.  
**Scaffolds:** Completed-round dealing, eligible takes, starts with at most two holders, and the free completion of the 16-law reading delimit the respective claims.
