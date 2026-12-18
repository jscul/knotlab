# Referee R1: DRAWN-COMBINE-20261218-001 (two drawn payments combining inside one part)

**Verdict: upheld, with four narrowings and no block.** I rebuilt S, seven, odd and wT with my own code, which imports only
the law (`COMBINE-AGAIN-20261215-001/words.py`, loaded read-only after a check against literal tables). Then I computed
**every one of the 9,316 configurations of each state** with the law's engine, not only one representative per class. Every
count and chance in claims 1–4 came out exactly as stated (the study's own check counts, such as its 4,192 paid
readers, were replaced by my own paid checks). My verdicts agree with the study's per-class rows with 0 mismatches: 988
rows at S, 282 at seven, 282 at odd and 2,788 at wT. The readings of the simplest case were replayed by actual payments,
prices included. The narrowings:

* **(a) At S the combination is only conjunctive, as the finding says. It meets B509's letter, not a stronger reading.**
  * In every configuration at S where b is legal after a (5,447 of 9,316), the kept set after both payments is exactly
    the intersection of the two kept sets after each payment alone.
  * So the verdict after both is fixed by the two separate tables. The reading is refused because its witnesses lie
    one in each difference. This is the separate-versus-joint witness shape of JOINT-PAYMENT, with payments as the two
    conditions.
  * The strong form (seven; and, added here, the seed paid in three or four doubles) is the case that meets "a new
    distinction that requires both" in the stronger sense. There the pair removes vectors that neither payment removes,
    and no single payment leaves the table that results.
* **(b) "The state is supplied" is true of the weak form at S, not of combination itself** (added computation).
  * Before the transfer, at the collected cut, none of the 55 configurations combines. So the weak form at S needs both
    the 80-payment preparation and the across transfer.
  * The strong form needs neither. Pay the seed in three doubles, the first three free draws with chance 1/88 under the
    frozen weighting. Then 6,912 of the 14,535 legal name-level configurations combine, every one in the strong form,
    and the first two free draws combine with chance 576/2,185.
  * So a free history of five draws from the seed ends in a strong combination with chance at least 72/24,035 ≈ 0.0030,
    under the frozen weighting, along this one route. Other routes were not counted.
* **(c) The single-payment form, and the composition rule, have prior work that the finding does not cite.**
  * READ-THE-NEXT-SIX-20261212-001 proved the general joint-permission criterion: some missing word survives every
    combination of the pairs' flips (`decision.md` §2). The composition formula is that criterion on an every-mixed-word
    table.
  * The same record proved three requests of which any two succeed together while the third is then refused with its
    inputs available (`criterion/proof.md`, "Genuine transfer on either branch", yz ≤ q′). That is this study's "legal
    after either alone, refused after both" on a single payment, at prepared states under the same law.
  * ONE-HIDDEN-SUM-20261214-001 (`general/group.md`) and CHANGING-ODDS-20261214-001 are related; see "Prior work".
  * The novelty sentence holds in a narrower form: both payments drawn at one stated state, exhaustively classified,
    with four-payment readers and readers in turn, exact chances and the weak/strong split.
* **(d) Wording.**
  * "Every reading pays at S" holds for readers and single payments only. 96 of the 247 sets read in turn are already
    refused at S, for example U's and P's outputs together.
  * 205,696/131,065,935 is the chance of any of the 15 classes. The simplest Q-and-R pair alone has 256/3,048,045
    ≈ 8.4 × 10⁻⁵.
  * "Far commoner" (wT) should name its count or weighting: 936 of 2,788 classes; 0.025 against 0.0016 under the
    frozen weighting.
  * "Neither is an outcome of two draws in an exterior part" does not apply at seven, which has no exterior. The
    definition does not need it.

Nothing here bears on SAT, factoring or cryptography.

## Claims and verdicts

| # | Claim (brief) | Verdict | Referee evidence |
|---|---|---|---|
| 1 | At S, 15 of 988 classes (141 of 9,316 configurations) combine on all three kinds of reading. Simplest: Q companion × Q.D with R companion × R.D; U's and P's outputs read odd after either, refused after both. Chances 1/17,052, then 1/12,870; the first two free draws make a joint configuration with chance 205,696/131,065,935 | **Upheld** (exact), wording (d) | `out/analysis_S.json`, `out/replay.json` (class 911), `out/chance_S.json` |
| 2 | At S every joint effect is weak: no joint removal; the old restriction does the combining. Composition, commutation, second representatives, exterior control, paid readers | **Upheld**; reading narrowed (a), (b) | `out/analysis_S.json`, `out/misc.json`, `out/replay.json`, `out/pretransfer.json` |
| 3 | The advisor's reason holds for crossings: none of the 448 classes with a two-crossing member combines; every joint class pays a Q or R companion with a name of its own output | **Upheld** (all 4,656 two-crossing configurations; all 141 joint configurations) | `out/analysis_S.json` |
| 4 | seven: 69 classes, 54 strong; chances ≈ 0.45 and ≈ 0.35. odd: only readers in turn, 3 classes. wT: 936 of 2,788 classes, chance ≈ 0.025; the prediction of none failed | **Upheld** (exact, all configurations, wT too) | `out/analysis_{seven,odd,wT}.json`, `out/chance_*.json`, `out/wt_extra.json` |

## What I ran

All under `systemd-run --user --scope -q -p MemoryMax=8G` (or less), one heavy run at a time. The largest peak of a
completed run was about 3 GB.
The code is in `code/`; the outputs are in `out/`.

* **`code/lawcheck.py` → `out/lawcheck.json` (64 s): the law against literal tables, all agree.**
  * Missing words are kept as integers and updated by turnover.md's definition of a payment.
  * 50 states: the seed; every pair paid at the seed; the four-doubles and opening routes (three payments each); five
    random legal routes of three payments, `random.Random(7)`. The largest table has 417,600 words on 20 names.
  * Compared on each state: the word sets; the legality of every pair, against the menu, by "two missing words differ
    exactly at x, y"; the degrees and eligible count; `weights()`. Also `pay()` against the literal update: on every
    legal pair at ≤ 12 names, and on 12 drawn pairs at 16 names.
  * My first version had the filling parity swapped and disagreed everywhere. I found the error in my code, fixed it,
    and reran. The word sets then agree on all 50 states.
* **`code/core.py`: the states, written from the records' prose.**
  * The 80-payment cut schedule is generated from collection.md's description. It is asserted equal, pair by pair, to
    `FOUR-RECEIVERS/collect.json` (history 1).
  * The transfer (across or within copy), the four doubles and the opening come from their definitions.
  * The 88 descendants are cut out as a separate factor; a single frontier node is checked. The factor's menu equals
    the whole state's menu on the 88.
* **`code/joint.py <prep> I N`, merged → `out/joint_<prep>.json.gz`: every unordered pair {Ga, Gb} of group pairs (9,316
  per state).**
  * Pay a, b, a then b, and b then a with `law.pay`, lowest free names.
  * On the common items at the four states: the reader verdict on each intact six, from the exact parity projection.
    Readers in turn on every set: all 247 at S, seven and odd; sets of at most three in wT. Every single payment of two
    common names, from the law's menu.
  * The kept sets are pulled back from the exact projection on the post-payment blocks, through the update's two
    fillings. They are not taken from the composition formula, which is checked against them.
  * A second representative (highest names) for every joint configuration and every 20th other, all agreeing. A plain
    projection cross-checks the run-memoised one every 50th configuration.
  * Times per chunk: S 100–146 s, seven 133–231 s, odd 140–354 s, wT 139–172 s.
* **`code/analyse.py` → `out/analysis_<prep>.json`.**
  * Classes are computed only to compare with the study: my own automorphism search (128 at S, 384 at seven and odd),
    and the four lineage exchanges for wT.
  * An orbit test: on every orbit all members have the same verdict invariants. This holds on all orbits of all four
    states.
  * A row-by-row comparison with `bench/out/search_<prep>.json`: legality, joint or not, numbers of joint readers, sets
    and payments, class size, lists and joint removal. 0 mismatches.
* **`code/chance.py` → `out/chance_<prep>.json`.** Exact chances under the frozen weighting, every ordered pair of group
  pairs, prices taken on the whole state.
* **`code/replay.py` → `out/replay.json` (750 s): actual payments.**
  * Class 911 on the whole state, with prices.
  * Every joint configuration at S: 3,136 four-payment readers, 4,256 sets read in turn of at most three sixes, and
    5,640 joint single payments (ten drawn per configuration and state, `random.Random(a1·1000 + b1)`). All agree with
    the table.
  * 40 non-joint configurations (`random.Random(11)`): 1,048 readers, all agree.
  * The seven-list, wT and four-doubles examples.
  * My first replay ran against its 6 GB cap and was throttled. I stopped it and reran it with the caches cleared and
    the single payments sampled.
* **Added checks:**
  * `code/misc.py`: the exterior control, and wT's table structure.
  * `code/pretransfer.py`: the cut, the four doubles and the opening, before any transfer.
  * `code/smallstates.py`: the seed and one to four doubles, at the level of names.
  * `code/d3check.py`: the three-doubles state, weak or strong, with a paid example.
  * `code/wt_extra.py`: the further wT counts.

## Details

### The states

| | S | seven | odd | wT |
|---|---|---|---|---|
| Living / eligible | 392 / 392 | 88 / 88 | 92 / 92 | 392 / 392 |
| Parity vectors of the 88 over the 16 groups | 5,376 | 6,400 | 10,240 | 12,816 |
| Every mixed word of them | yes (counted, and no group constant) | yes | yes | **no** (as stated) |
| Lists | the six | even less 1111 | the eight odd | the six |
| Pairs legal in the 88 / degree | 3,828 / 87 | 3,828 / 87 | 3,828 / 87 | 3,828 / 87 |
| Within-group transpositions that keep the table | all 200 | all 200 | all 200 | all 204 |
| Across-group (first names) | none | none | none | none |
| Group automorphisms of the vectors | 128 | 384 | 384 | — (4 lineage exchanges used) |
| Classes | 988 | 282 | 282 | 2,788 |

### At S (claims 1–3)

* **Joint effects.**
  * 141 configurations combine, in 15 classes, each on a reader, readers in turn and single payments.
  * b is illegal after a in 3,869 configurations (316 classes).
  * Every joint effect is a refusal. There are no monotone violations, and commutation holds in all 9,316
    configurations: the same readings and the same projection with the issued blocks exchanged.
* **The two families**, exactly as tabled.
  * **Q and R:** 3 classes and 9 configurations; lists 0011, 0110, 1010 / 0011, 0101, 1001 / 0011. U's and P's output
    readers are refused, with 676 single payments, and 30, 14 and 6 sets read in turn.
  * **U–P with Q:** 12 classes and 132 configurations. R's output reader is refused, with 96 single payments and 1 to 15
    sets read in turn.
  * Every one of the 141 joint configurations contains a payment of a Q or R companion with a name of its own output.
* **Class 911, by actual payments on the whole state.**
  * a = (538, 555) and b = (562, 579) cost 1/17,052 each at S, and each costs 1/12,870 after the other.
  * U's and P's output readers pay at S (1/116,740,640,448,432,000) and after either payment (1/41,138,907,617,808,000).
    After both they are refused at the fourth payment, and the five-payment test at its fifth.
  * (490, 507) costs 1/17,052 at S and 1/12,870 after either payment; it is refused after both.
  * U's third issue still pays after both (1/300,479,752,656,000).
* **Weak form, composition and single payments.**
  * The kept sets pulled back from the engine's tables equal V ∩ (V + f) after one payment. After both they equal the
    four-term formula, empty exactly when b is illegal, in every configuration.
  * There is no joint removal at the group level or the lineage level in any configuration.
  * No single payment leaves the kept set, or the lists, of any of the 141 joint configurations after both. 29 distinct
    single-payment kept sets were compared.
* **The advisor's reason, on all 4,656 two-crossing configurations (448 classes).** None combines. Whenever b is legal,
  the lists after both are the intersection and the two list sets are nested.
* **The chances (frozen weighting).**
  * The first draw lies in the 88 with chance 11/49. Both draws lie there, the second on old names and legal, with
    chance 62,198,836,500,668,801/1,360,354,324,234,315,410 ≈ 0.0457.
  * A joint configuration has chance 205,696/131,065,935.
* **Exterior control.**
  * A payment in an exterior part of each size (2, 6, 26) leaves the projection on the 16 groups and the menu on the 88
    unchanged.
  * After the inside payment (538, 555) as well, the projection on the post-payment blocks and the menu on the common
    names are unchanged.
* **Narrowing (d).** At S, 96 of the 247 sets of intact sixes read in turn are refused before any payment. Each contains
  the outputs of U and P, of U, Q and R, or of P, Q and R (the smallest excluded sets UP, UQR, PQR), with any third issues:
  6 × 16 = 96. The definition of a joint effect is unaffected.

### seven, odd (claim 4)

* **seven.**
  * 69 classes (3,318 configurations) combine: 48 on a reader, 48 on readers in turn, 69 on single payments.
  * 54 classes (2,688 configurations) are strong. Every one is two crossings, and 33 also lose a reader. 15 classes
    (630 configurations) are weak. Every joint removal comes with a joint effect.
  * Chances: 4,596,210,860/10,225,129,343 ≈ 0.45, and 24,864,148/71,504,401 ≈ 0.35 strong.
  * Class 281, paid: (51, 75) then (99, 123) leaves 0101, 0110, 1001, 1010, so 0000 is removed jointly. All 100 single
    payments of a U or P output name with a Q or R output name are legal at S and after either payment, and none is
    legal after both.
* **odd.**
  * 3 classes (54 configurations), on readers in turn only, all weak.
  * Chance 384/43,355.
* **Composition, commutation and second representatives** hold at both.

### wT (claim 4), all 9,316 configurations rather than a sample

* 2,788 classes; b illegal in 528.
* 936 classes (3,076 configurations) combine: 648 on a reader, 706 on readers in turn, 886 on single payments. The sixes
  refused jointly are only the outputs D and the sixes B, never C.
* Two crossings: 470 of the 780 legal two-crossing classes (1,620 configurations).
* With no payer in A4 and no group shared: 201 classes (688 configurations), 123 of them two crossings.
* Chance 315,809,600/12,483,892,827 ≈ 0.025.
* Class 1281 paid: U's and P's outputs read odd at S and after either payment, and are refused after both.
* All of these match the finding. Its hand derivation of why wT combines ("c = 0 or A4 mixed" and so on) was not checked;
  the computation stands without it.

### Added: before the transfer, and from the seed (narrowing b)

| State (route of free draws) | Legal configurations | Combine | Form | Two free draws combine (frozen weighting) |
|---|---|---|---|---|
| The seed; one double; two doubles | every pair of disjoint legal pairs (legal pairs: 28; 66; 120) | 0; 0; 0 | — | 0 |
| **Three seed doubles (20 names)**, reached with chance 1/88 | 14,535 name configurations with b legal after a | **6,912** | **all strong** | **576/2,185** |
| Four seed doubles (24 names), reached with chance 1/16,720 | 55 group configurations | 15 (every pair of distinct crossings) | all strong | 52/161 |
| The collected cut, before the transfer (six lists) | 55 | **0** | — | 0 |
| The opening's five payments, before the transfer (eight odd lists) | 55 | 0 | — | 0 |

* The three-doubles table is exactly every word with the three issues mixed and its seven block vectors: 411,120
  words, counted. So the vector-level strong form is a word-level fact.
* Example a = (7, 9), b = (8, 15). The reader on the third issue (21–26) pays at the state and after either payment, and
  it is refused after both. The five-payment test agrees. 60 single payments are legal after either alone and refused
  after both.
* The four-doubles counts agree at the level of names: 16,848 name configurations, the same chance 52/161.

## The questions pressed

* **Is "pays after either alone, refused after both" a combination in B509's sense, or only a joint failure?**
  * In its weak form at S it is both, so the distinction is between readings of B509.
  * The refusal is a new paid distinction, and it requires both payments. No single payment leaves the table after
    both. The two are independent draws on disjoint names, in different issues' descendants.
  * But the table after both is the intersection of the two tables after each, in every legal configuration. So nothing is
    produced by the pair beyond what each produces. The new verdict is ordinary conjunction, read through the old
    restriction: (σ_U or σ_P) = σ_Q + σ_R, and not both σ_U and σ_P.
  * Every possible effect of this kind is a refusal, since kept sets only shrink.
  * I would report S as "B509 in its weak (conjunctive) reading". The strong form, a removal that needs the pair, is
    where "a new distinction that requires both" holds in the stronger reading. It exists at seven, and from the seed.
* **Does the weak form add anything beyond the old restriction?**
  * As a relation, no: the joint table is the intersection of the separate ones. The combining is done by V, which the
    80 supplied payments leave.
  * What it adds is a fact about the law: drawn payments realize it at this state, in 141 of 9,316 configurations, with
    chance 0.0016 in the first two draws.
  * odd shows that the total alone already combines readers in turn.
* **The stop was seen before the freeze.**
  * This is correctly disclosed. The registered counts were outputs of the author's model before any evidence run.
  * My computation is independent of that model and of the smoke tests, and it reproduces the stop and every count. So
    the stop is established as a computed fact, though not as a blind test.
* **What is supplied.**
  * At S: the preparation, the transfer (which is needed: the cut has no combination), and the readings. At seven: four
    doubles and the transfer.
  * The two payments are draws, and every configuration was computed.
  * The added route shows that combination, strong at that, does not need any supplied step (narrowing b).
* **Scaffolds.** The finding's table is accurate. I would add one row: "the transfer: needed for the weak form at S (none
  at the cut); not needed for the strong form (three or four seed doubles)".

## Prior work (`track.py objects`, until 2026-12-18, excluding this study)

* **READ-THE-NEXT-SIX-20261212-001.**
  * The joint-permission criterion for disjoint pairs, of which the composition formula is the every-mixed-word case.
  * Three requests that pairwise succeed but refuse the third once the other two are made, at prepared states under
    the law (`criterion/proof.md`, "Genuine transfer on either branch").
  * This is the closest prior record for the single-payment form, and the finding should cite it.
* **ONE-HIDDEN-SUM-20261214-001** (`general/group.md`): "a direct effect requires two disjoint proposals that work together
  at zero but cannot both be used at one". It is the same joint-legality reading of a hidden sum.
* **CHANGING-ODDS-20261214-001:** many private choices jointly affecting a later chance under the frozen weighting, with
  nonzero mixed differences. It is a combination on chances rather than on paid verdicts.
* **The four records the finding compares.** I agree with its comparison: JOINT-PAYMENT has the same witness shape, and
  COMBINE-AGAIN has an AND of the opposite polarity.
* **What is new:** an exhaustive classification at stated states, with both inputs drawn, on readers and readers in
  turn; exact chances; and the weak/strong split, with the strong form found.

## Intuition (not evidence)

Two payments keep the vectors v for which all of v + span(f_a, f_b) lie in V. A joint removal needs three of those four
vectors in V and the fourth, v + f_a + f_b, missing. So the strong form happens exactly where V fails, in the payments'
two directions, to be closed under x + y + z, the closure that characterizes the literature's affine subspace over the
two-element field.

* At the lineage level the eight odd lists form such a coset, and odd has no strong form. (At the group level odd's V is
  not a coset, so being a coset is sufficient for having no strong form, not necessary.)
* Seven lists (one isolated missing list) have the strong form.
* At S every failure of closure in two payments' directions comes with the second payment illegal: there is no joint
  removal in any legal configuration (the advisor's "nested or empty").

The cheapest test, for a new preparation, is to look for three of four such vectors in V along two payment directions
before searching it.

## For the orchestrator

* **No block.** Proposed verdicts:
  * (a) Narrowing: the plain-words section should say the weak form is a conjunction of two restrictions read through
    the old one.
  * (b) Narrowing of the scope bullet "the state is supplied". The strong form needs no supplied step.
  * (c) Narrowing of novelty: cite READ-THE-NEXT-SIX for the single-payment form and the criterion.
  * (d) Wording.
* The author's assumption entries stand. One more scaffold note: the transfer is needed for combination at six lists.
* **Words.** "Draw" is used for the law throughout. No words from a space of two or three dimensions appear for the
  program's own objects. "Far commoner" needs its weighting (d).
* **Publication hold:** nothing here bears on SAT, factoring or cryptography.
* **Reproduction**, from the repository root, each command under the memory cap:
  * `lawcheck.py`;
  * `joint.py <prep> I N` for each chunk, then `joint.py <prep> merge N` (S, seven and odd in 4 chunks, wT in 6; the
    chunk files were deleted after merging);
  * `analyse.py <prep>`, `chance.py <prep>`, `replay.py`, `misc.py`, `pretransfer.py`, `smallstates.py`, `d3check.py`,
    `wt_extra.py`.
