# Checking the meeting rule

The census file gives the multiplicity of each pair of holders and the number of loose distinctions at each knot. The replay decodes these lists, then selects the same 1,000 starts with seed 20261202. Before every round it finds, for each knot, all other knots it meets. A pair of members can join if these sets intersect. The replay enumerates the maximal pairwise joinable groups of at least three without a common knot, then includes the remaining joinable pairs. It computes every member's debt before cancelling groups. The retained groups take their loose distinctions first. It schedules offshoots from the rest according to the short-member and release rules.

For each new knot the replay intersects its parents' sets of meetings and takes the shared distinctions in the result that no parent holds. It reads all these choices on the stage before the round. The five forms use the number of distinct inputs to calculate the fresh count. That formula is independent of demand, and all fresh distinctions are usable. Not-all-equal has no parity closing. These facts let the replay calculate the outcome without constructing the recorded engine's demand roster.

The replay checks the ordered holdings, parents, loose and shared inputs, fresh distinctions, groups, short members and cancelled groups against the recorded engine at every round. At every stored stage it also checks the archived metadata. The output includes the initial stage again on 34 starts per form because the logged first round made no birth. Each of the five forms funded 966 starts. The recorded engine is used only for the comparison.

[Replay](law_replay.py) · [Checks and totals](law_counts.json) · [Stage feed](stages.jsonl.gz)

## Matched comparisons

All comparisons use the same starts, count each start once, and stop at six rounds or when a round is the last one reached under its law. They use the original choice and fresh ration except where a control explicitly changes one. Each effect compares the whole course under two rules. The direct one-birth substitutions keep every other birth fixed.

| Control | Change from the recorded meeting rule |
| --- | --- |
| Parent-taking offshoots | Only offshoots take an extra distinction, from those their parent holds and that are already shared. This is the taking clause of rule Q. |
| Outside-taking offshoots | The original offshoot clause alone. A join takes one loose distinction from each parent. |
| Parent-held at each eligible birth | On the current stage, test whether the meeting rule has an outside candidate. If it does, take one shared distinction held by a parent instead, with the same choice. The test is repeated on the control's own course. |
| Short members wait | Cancel their groups and let those members keep their loose distinctions. Other members still release unused distinctions. |
| A short member stalls the round | The whole round makes no birth when any member is short. |
| Hold | A member that can pay keeps the loose distinctions owed to its cancelled groups. Short members still make offshoots. |
| Exchange two shared names | Under the by-count form, exchange names 0 and 1 in the start. These are shared distinctions in every census start. Parent names, group order and the order among loose distinctions stay fixed. |

The earlier rule Q panel used seed 20261201, with 135 starts in common. It stalled on a short member, handed out loose distinctions in reverse order and used a demand-dependent ration in its main forms. The comparisons here replace its taking clause alone or change a single short-member or release rule.

The table counts starts with a strict triple bound by its needed laws alone and with a birth among them. Each column uses the same 1,000 starts. Of these, 966 funded a first birth under the main forms, 923 under waiting and 728 under stalling.

| Take or short-member rule | Oldest, floor 0 | Newest, floor 0 | By count, floor 0 | Oldest, floor 1 | Newest, floor 1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Recorded meeting rule | 32 | 245 | 73 | 29 | 261 |
| Parent-taking offshoots | 0 | 0 | 0 | 0 | 0 |
| Outside-taking offshoots | 33 | 268 | 132 | 33 | 269 |
| Parent-held at each eligible birth | 0 | 0 | 0 | 0 | 0 |
| Short members wait | 5 | 18 | 15 | 0 | 7 |
| A short member stalls the round | 5 | 17 | 14 | 0 | 7 |
| Hold | 31 | 232 | 67 | 28 | 243 |

Exchanging shared names 0 and 1 under the by-count form changed 73 qualifying starts to 61. Across these two name orders, 56 qualified in both, 17 only in the original order and 5 only in the transposed order. The two parent-held comparisons had zero strict triples of any kind over 28,561 and 24,839 stage rows respectively.

The direct checks enumerate all binary assignments and all strict disjoint rosters of three blocks on the small intervention stages. They test the six reading words, compare values within each knot's observed assignment, and drop each law in turn to find which deletions restore an equal word. For the larger panel, the referee's current strict reader must agree on all 36 small whole-rule controls. Identical stages within one start reuse their exact readings. The stage feed and the combined file from the main reading supply the baseline. A row above 63 distinctions is recorded separately if any occurs.

[Exact small controls](law_controls.json) · [Direct truth tables](law_controls.py) · [Matched comparisons](law_matched.json) · [Panel script](law_matched.py)

## A sign under the hold rule

At the five-knot census start numbered 1297, the by-count zero-floor form with HOLD has ten qualifying pairs in its sixth round. All ten share the block `(9,12,27)`. For example, one reading uses it with `(3,24,30)` and `(4,7,20)`. A second uses it with `(17,18,25)` and `(22,23,28)`. The other four blocks use twelve different distinctions. The first reading needs seven laws, a renaming of the bare chain. The second needs eleven. Each set of needed laws alone admits exactly the six unequal words. In the whole stage each reading varies while the distinctions of any one of the 25 knots stay fixed. The two growth histories first differ in round one, when two start knots keep a loose distinction apiece under HOLD. RELEASE has 31 strict triples and zero qualifying pairs in round six. Under HOLD the 97 strict triples permit no third crossing triple alongside a qualifying pair.

The witness checks all thirteen readings in the ten pairs with explicit word constraints, every single-law deletion and exact comparisons for all three blocks at each knot. Their projected six-word relation passes the canonical knot test with each of its three variables as contact. All 25 stage laws keep their own not-all-equal relation over all 240 local words. The witness tests renaming by matching knots to knots and distinctions to distinctions. Four of the ten pairs need seven laws on one side and eleven on the other. Six need nine and eleven. Their seven distinct sets of needed laws have five shapes. Only the seven-law chain has a match among the carrier examples in the five archived forms.

[Held stage and ten pairs](law_sign.json) · [Independent checks and relabellings](law_sign_witness.json) · [All crossing placements](upper_cross.json)

## Reproduce

Run these commands from the repository root. The matched comparison follows the independent main reading that creates `first_layer_stages.jsonl.gz` and builds the shared reader. All commands below run sequentially. The pilots use the full settings on shorter prefixes or representative direct checks. A 12-start replay took 0.20 seconds. The three small direct checks took about 14 seconds, dominated by the largest control. The 20-start matched pilot took 2.26 seconds for 2,612 comparison stages following its 490 baseline stages.

```bash
D=research/OUTSIDE-TAKE-20261201-001/referee-R1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 2097152
.venv/bin/python -B "$D/law_replay.py" --starts 12
.venv/bin/python -B "$D/law_replay.py"
.venv/bin/python -B "$D/law_controls.py" --pilot
.venv/bin/python -B "$D/law_controls.py"
.venv/bin/python -B "$D/law_matched.py" --starts 20
.venv/bin/python -B "$D/law_matched.py"
.venv/bin/python -B "$D/law_sign.py" --starts 25
.venv/bin/python -B "$D/law_sign.py"
.venv/bin/python -B "$D/law_sign_witness.py" --pairs 1
.venv/bin/python -B "$D/law_sign_witness.py"
```
