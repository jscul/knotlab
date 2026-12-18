# Independent check of ticket A (B544): four intact issues with the same receiving parents

This note checks `collection.md`, `reading.md` and `controls.md`, their code (`prepare.py`, `collect.py`, `read.py`, `challenges.py`, `control.py`, `reorder.py`) and their result files, against the frozen `design.md` and the baseline records it names. My own code and results are under `replay/` with names starting `four_`; none of them imports the authors' modules or the earlier thread's pilot files.

## Verdict: holds with fixes

**Every number of the authors' that I recomputed agrees exactly, and none of the fixes below is a Block.** The registered predictions held on both histories (computation, two independent methods). The authors' main finding is correct: the second history is the first with independent payments taken in another order and renamed by birth rank. I checked the schedule identity payment by payment and the table identity on all 328 names, by two methods that share nothing with the authors' decision diagrams. I also proved the commutation from the definition of a payment (below). Once the names of P and Q are exchanged, no registered quantity differs between the histories. So the registered contrast is a difference of rank names, as the authors say.

Two statements need narrowing. The criterion on the graph of births fails on a schedule whose four receivers make up one part (F3). It holds on every schedule run that satisfies the hypotheses the advisor gave with it. The statements about the three-issue baseline must carry the hypotheses of the baseline referee's fix F2 (F2 here). The other fixes complete a support or tighten a sentence.

## Fixes

**F1. Not a block: the commutation is cited and the disjointness is not checked** (`collection.md`, "One history in two orders", bullet "The schedules (check)"; same claim in `controls.md`, "A reordering of commuting payments (check)").

Sentence: "Each exchanged block spends and issues names disjoint from the block it passes. Such payments commute in the exact update ([three-issue record](../WHOLE-CHOICES-20261216-001/receivers.md#the-six-parents-at-one-exterior)), so the second history's whole table is the first's under this renaming."

`reorder.py` states the disjointness in a comment but no code tests it. The commutation rests on a one-line remark in `receivers.md`. The conclusion is right: see "Commutation" below and `replay/four_reorder.py`, where all 405 exchanged pairs are independent. Proposed wording: "Each of the 405 pairs of payments whose order is exchanged has no payer in common, and neither spends a name the other issues (independent check, `replay/four_reorder.py`). Two such payments commute in the exact update, legality included (proof in `review/internal.md`, "Commutation"). So the second history's whole table is the first's under this renaming (proof), and the diagram comparison in `reorder.py` checks the same identity on the whole table (computation)."

**F2. Narrowing: the baseline's hypotheses** (`collection.md`, "Are the receiving names and their earlier payers the same?", first paragraph; and the four-kinds paragraph in "One history in two orders").

Sentence 1: "The condition of [the three-issue theorem](../WHOLE-CHOICES-20261216-001/transfer.md) is the earlier birth of each payer of each receiving pair, and whether a pair's two payers share a birth."
Proposed: "For three intact issues that make up a whole separate part, in growth from one original eight with two payers and six fresh names at every payment (every rule has eight places and every part has an even number of names; `WHOLE-CHOICES-20261216-001/referee-R2/report.md`, F2), the condition of the three-issue theorem is the earlier birth of each payer of each receiving pair, and whether a pair's two payers share a birth. All of these hypotheses hold on both histories here: all 21 final parts are even (computation)."

Sentence 2: "and both three-issue tables are symmetric, which is why three issues could never show this."
Proposed: "and under those hypotheses the two three-issue tables are symmetric, so three intact issues making up a whole part cannot show this."

**F3. Narrowing: the criterion for the excluded issue needs its hypotheses** (`collection.md`, "Which issue is excluded with U (checks on five schedules, not a theorem)"; `controls.md`, "Which issue is excluded (checks, not a theorem)").

Sentences: "The advisor's proposed criterion: in the graph of births with one link per spent name, remove V, the birth of U's payers. The excluded issue is the receiver that is left unlinked to the other two. It predicted every case run:" and "On five schedules the advisor's criterion predicts the excluded issue. Remove V from the graph of births; the excluded receiver is the one left unlinked to the other two."

As written the criterion fails on a schedule inside the study's own setting. Take U, P and Q all doubles of V, whose payers come from the seed and the first issue. Take R from the C,D conversion of the S,T crosses, and pay the E,F survivors and read that issue with the five-payment test: 64 payments (`replay/four_variants.py`, "eighth"). The four receivers make exactly one part of 24 with seven sign lists, 0000, 0011, 0101, 0110, 1001, 1010, 1100. That is even total less 1111, the second kind. With V removed every receiver is left unlinked to the other two, yet no issue is excluded with U. A satisfiability check on the full system of rules gives the same seven lists (`replay/four_sat_eighth.py`). A sixth schedule, with each V double feeding its own receiver, leaves all three receivers unlinked and makes the four receivers four separate even sixes. The advisor stated the criterion with hypotheses (standing fact of 2026-12-16 in `docs/ADVISOR_HIVEMIND.md`, item (c)): exactly one receiving pair consists of two names of one birth V, and V's own payers come from two births. Both failures break the first hypothesis. Under those hypotheses the criterion held on every schedule run: the authors' five, the nine rank-by-lineage runs of `replay/four_nine.py` (three of which repeat the authors'), and the two histories one generation deeper (`replay/four_deeper.py`).

Proposed wording: "The advisor's proposed criterion, for schedules in which exactly one receiving pair (U's) consists of two names of one birth V and V's own payers come from two births: in the graph of births with one link per spent name, remove V. The excluded issue is the receiver left unlinked to the other two, and if all three stay linked the four are not one part. It predicted all five cases below and eight further schedules (independent check). Without its hypothesis it fails: with U, P, Q all doubles of V and R from the S,T lineage, the four make one part of 24 with seven lists (even total less 1111) and no issue is excluded with U, although every receiver is left unlinked (independent check)."

**F4. Not a block: the fourth kind is attained, and the enumeration of kinds can be stated** (`collection.md`, paragraph beginning "The advisor proposes that four intact issues in one part allow exactly four kinds of sign table").

Sentence: "The fourth kind was not run."
Proposed: "The fourth kind is attained (independent check, `replay/four_kinds.py` and `replay/four_sat_eighth.py`). After the opening, pay the opposed pair 7, 8 to issue a separate mixed even six E. Double E on its last pair to issue Y, double Y on its last pair to issue Z, and read Z odd. Then collect E's first two pairs and Y's first two pairs. The four make one part of exactly 24 with exactly one odd (lists 1000, 0100, 0010, 0001), whether Z is read by the five-payment test or by the four-payment reader. The second kind also occurs with V's payers from two births (U, P, Q doubles of V, R from the S,T lineage). Given the site rules of `receivers.md`, the trees with four terminals are exactly the four listed (enumeration in `review/internal.md`). Those rules are: one incidence per intact receiver, other holders of degree at least three, a block of degree d with target d − 1, and holders and blocks alternating. They were not re-derived here for four issues, so 'exactly four kinds' is conditional on them." The sentence "Only the third kind changes when issues are exchanged" holds for the four tables. The other three are unchanged by every exchange of issues, and the third only by the eight exchanges that keep its pair together.

**F5. Not a block: one more generation checked** (`collection.md`, end of "Which issue is excluded with U").

Sentence: "No fixed number of generations decides the role either, according to the advisor (unverified): one more conversion generation in both lineages would keep the rank records equal two births further back, and the same reordering would still exchange the roles."
Proposed: "At one further conversion generation in both lineages (112 payments; independent check, `replay/four_deeper.py`), the rank-named ancestry of P and Q agrees through the second generation back and first differs at the third. The reordering still exchanges the roles: P is never odd with U on one history and Q on the other. Beyond that depth, that no fixed number of generations decides the role is a conjecture."

**F6. Not a block: "no table can hold it" says more than is shown** (`collection.md`, "One history in two orders", the paragraph after the bullets: "and no table can hold it: the second history's unnamed table equals the first's"; `collection.md`, "Where this stops": "because no table can hold the order of commuting payments"; `controls.md`, "A reordering of commuting payments": "The unnamed table cannot hold it; only the rank names change.").

What is proved is narrower. The table with every name matched to the payment that issued it is the same for both orders. The rank-named tables do differ, by the exchange of P and Q, and that difference is how the order shows in the tables. Proposed wording, in each place: "the table with every name matched to the payment that issued it is the same for both orders (proof in `review/internal.md`), so the order of independent payments is carried only by the birth-rank names".

**F7. Not a block: the guard is not removed** (`reorder.py`, docstring item 4 "where the guard is removed", and the key "where the guard is removed" in `reorder.json`).

At the first cross of the V-derived pair the guard turns into a parity condition. Before the cross it reads "25 = 26 implies not both A and B odd". After it, it reads "25 = 26 implies the joint parity of A and B is odd". In the relation read through the joint parity, this removes exactly the 16 entries with 25 = 26 and even joint parity, on each history, and adds none (computation, `replay/four_stages.py`). The proof's step (3) in `collection.md` and its bullet "Where the guard is placed ... Nothing else changes there" state this correctly. Proposed key: "where the guard becomes a parity condition (entries removed at the first cross)".

**F8. Not a block: the exclusion proof rests on three computed facts** (`collection.md`, "Why the exclusion holds (proof)").

Sentence: "(4) Parity bookkeeping through the three crosses and the two doubles gives $x+y=t+1+r_1+r_2+r_3$, given that both doubles issue even sixes (checked on a separate bed, below)."
The bed is in `reading.md` and is a supplied start, not the preparation. On the preparations themselves each double's issue is a separate part of six whose only class is mixed even (computation). The derivation also uses step (1), $\pi(V)+\pi(S)+\pi(T)=0$, and the fact that each five-payment test leaves exactly the entries in which its issue is odd and separates its residue. Both are computed facts.
Proposed: heading "Why the exclusion holds (a derivation from three computed facts)", and in (4): "given that both doubles issue even sixes (computation: on both preparations each of the six doubles issues a separate mixed even six; also on a separate bed in reading.md)".

**F9. Not a block: say which naming each difference uses** (`reading.md`, first paragraph and "Where the permissions first differ").

Sentences: "The histories first differ in permission just after the U reader, before any payment in P or Q." and "The first registered named price that differs is payment 5, P's first double."
Proposed: append to each "(names matched by birth rank; matched by lineage, U then P on the first history and U then Q on the second agree in every menu, permission and price at every step)".

**F10. Not a block: evidence class of "every part is a complete menu"** (`collection.md`, "The preparation, payment by payment").

Sentence: "Every part is a complete menu: each name's legal partners are exactly the other names of its part, so a pair in a part of size $c$ costs $2/[N(c-1)]$."
Proposed: insert after "of its part": "(computation, at every one of the 81 states of each preparation, by the authors and by an independent check)".

**F11. Not a block: "What stands without the second history" as one-history statements** (`collection.md`, the three bullets under that heading).

Each holds on the first history alone (computation). Proposed wording:
- "One part of four intact issues can hold a restriction that is not symmetric in the issues: on the first history six sign lists, with U never odd together with P (computation)."
- "On that history P, Q and R each have two payers from two different births, none born together, yet only P is never odd with U. So the births of the receiving payers and their co-birth do not give the role. The births of those births' payers do: both of P's come from V's doubles, and Q's and R's from the S,T crosses (computation)."
- "The paid readings show the role. After U is read odd, a double inside P costs 1/860 against 1/1892 inside Q or R, and U then P is refused at its last trial (computation)."

**F12. Not a block: the advisor's test was run** (`collection.md`, "Where this stops").

Sentence: "The advisor proposes that test, in which the excluded issue should follow the lineage in every case. It was not run."
Proposed: "An independent check ran it (`replay/four_nine.py`). V's doubles were placed at ranks A,B, C,D or E,F, and independently converted as the first, second or third pair. In all nine runs the four receivers make one part of 24, and the issue never odd with U is the one fed by V's doubles, whatever their place in the order."

**F13. Not a block: why outside draws leave the family alone** (`reading.md`, "The readings").

Sentence: "Because the receiving part is a separate factor and outside payments leave it unchanged, this is the price of the same local record when outside draws may come between its payments."
Proposed: insert after "leave it unchanged": "(a payment of two names in different parts is never legal, so no outside payment touches the family's parts; proof in `review/internal.md`, "Parts never join")". The remaining step, that the family is served again with probability one, is cited from `ISSUE-SIZE-20261216-001/outputs.md` and was not rechecked.

## The law as checked

The law paragraph of the brief agrees with the records (`design.md`, `receivers.md`, `transfer.md`, `prices.md`, `operation.md`). These facts are used throughout.

**Classes of whole births (proof).** The rule allows every odd word and both constant words, so a fresh issue enters the table only through "mixed" and its parity. When one name $x$ of a group of interchangeable names pays, the class of the group is a function of $x$ and of the class of the remainder: all zero, all one, mixed even or mixed odd, as its size allows. By induction over payments, the table of a part depends on each living remainder of one birth only through its class. This is the representation of method (a) below.

**Parts never join (proof).** Let the table be a product $H=H_1\times H_2$ over two parts, with $a$ in the first and $b$ in the second. A word missing after paying $a,b$ needs $(s,p)$ missing for both payer fillings $p$ of one parity. These two fillings differ in $a$'s letter, so $H_1$ would need two missing words differing only in $a$'s letter, which full one-letter erasures exclude. So every legal payment lies inside one part, parts only split, and an outside payment never changes a separate factor. This rests on the definition of a payment and on full one-letter erasures only.

**Commutation (proof).** Let $H$ be a table on the living names. Let $\pi_1$ pay $a,b$ and issue $y$, and $\pi_2$ pay $c,d$ and issue $z$, with $\{a,b\}\cap\{c,d\}=\emptyset$. Issued names are fresh, so neither payment spends a name the other issues. Write $s$ for the other letters, $M$ for "mixed", and $P(v)$ for the two payer fillings of parity $1+v$; both sets are nonempty. Then
$$H_1(s,c,d,y)=M(y)\wedge\forall p\in P(\pi(y)):\ H(s,p,c,d),$$
$$H_{12}(s,y,z)=M(z)\wedge\forall r\in P(\pi(z)):\ H_1(s,r,y)=M(y)\wedge M(z)\wedge\forall p\in P(\pi(y))\ \forall r\in P(\pi(z)):\ H(s,p,r).$$
The second equality takes $M(y)$ out of the quantifier over the nonempty $P(\pi(z))$. The last expression is unchanged when $(a,b,y)$ and $(c,d,z)$ are exchanged. So paying $\pi_2$ first gives the same table, each issued name matched to the payment that issued it. On legality: if $(s,y,z)$ is missing in $H_{12}$, then $(s,r,y)$ is missing in $H_1$ for every $r\in P(\pi(z))$, so $\pi_1$ was legal, and likewise $\pi_2$ from $H_{21}=H_{12}$. Both orders are therefore legal exactly when $H_{12}$ has a missing word. By induction over exchanges of adjacent independent payments, any reordering in which every exchanged pair is independent leaves the final table unchanged under this matching of names. Every prefix of a schedule with a nonempty final table is legal, since a missing word pulls back through each payment. This rests on the definition of a payment alone. Renaming by birth rank is then a relabelling of the same table. Prices are not covered by the lemma, since the order changes which names compete at each step; here every step's price happens to agree on the two histories (computation).

**Four kinds (conditional enumeration).** Assume the site rules of `receivers.md`: each intact receiver is a terminal holder with one incidence; other active holders have degree at least three; a block of degree $d$ has target $d-1$, so a block of degree two transmits opposite bits; holders and blocks alternate; and a non-receiving holder of degree $k$ allows exactly the even nonzero rows on its $k$ incidences. A finite tree with four terminals has either one internal site of degree four, or two internal sites of degree three, all other internal sites having degree two. Sites of degree two are blocks, and two blocks cannot be adjacent, so a chain of them between two sites is empty or one block. That leaves four kinds:
- a block of degree four: odd total, 8 lists;
- a holder of degree four reaching each receiver through one binary block: even total less 1111, 7 lists;
- a holder of degree three adjacent to a block of degree three, reaching two receivers through binary blocks: even total less "those two both odd", 6 lists;
- two holders of degree three joined by one binary block, each reaching two receivers through binary blocks: exactly one odd, 4 lists.

Two blocks of degree three would need a holder of degree two between them, which is excluded. All four kinds are attained: W, V, S, T after payment 5; the seed in four doubles, and the eighth schedule; this study; and the two-holder schedule of F4 (computation). The site rules themselves were not re-derived here for four issues.

## The two histories, payment by payment (brief item 6)

I rebuilt both histories from the seed with my own law. The reading of the design is identical to the authors', with all 80 named pairs equal, and so are both schedules' part sizes, eligible counts, degrees and prices at every payment. All names are eligible at every state and every part is a complete menu at all 81 states of each history (computation). The 80 named prices multiply to the same value on both histories, $\approx4.0003\times10^{-264}$. With origin multiplicities the product is $\approx2.9092\times10^{-179}$ on both. The exact fractions are in `replay/four_histories.json` and agree with `collect.json`.

**Payers and their origins back to the seed** (`replay/four_ancestry.json`). Births are by rank; 0 is the seed.

| Receiver | Payers (births) | Payers of those births (births), first history | Same, second history |
|---|---|---|---|
| U = 465–470 | 25, 26 (3, 3), born together | birth 3: 4 (0), 10 (1) | the same |
| P = 471–476 | 74, 80 (11, 12) | birth 11: 21, 22 (3, 3); birth 12: 23, 24 (3, 3) | birth 11: 27, 33 (4, 5); birth 12: 28, 34 (4, 5) |
| Q = 477–482 | 86, 92 (13, 14) | birth 13: 27, 33 (4, 5); birth 14: 28, 34 (4, 5) | birth 13: 21, 22 (3, 3); birth 14: 23, 24 (3, 3) |
| R = 483–488 | 98, 104 (15, 16) | birth 15: 29, 35 (4, 5); birth 16: 30, 36 (4, 5) | the same |

Further back, births 3, 4, 5 have payers (4, 10), (5, 11), (6, 12) from births 0 and 1, and birth 1 has payers 1, 2 from the seed, on both histories. **The first difference is at the second generation of P and Q, the payers of births 11 to 14.** At the first generation everything agrees, including which receiving pairs were born together: only U's. At the second, which payers were born together differs. On the first history both payers of birth 11, and both of birth 12, come from one birth, V; on the second they come from S and T. Matched by lineage, so that the first history's P goes with the second's Q, the whole ancestry agrees at every generation up to the renaming of births 11–14.

**Sign lists by two methods different from the authors' decision diagrams.**
- (a) A forward computation on classes of whole births: each living remainder of one birth enters the table only through all-zero, all-one, mixed-even or mixed-odd. It agrees with literal tables of missing words on all words through 24 names, on sampled words at 28 names, and on 40 random schedules of 162 steps (`replay/four_literal.py`).
- (b) A backward check that asks a satisfiability solver whether a chosen word extends through all 80 rules (`replay/four_sat.py`).

Both give the same lists: first history 0000, 0011, 0101, 0110, 1001, 1010; second history 0000, 0011, 0101, 0110, 1001, 1100. The receivers make exactly one part of 24, every issue mixed, with 5,418,000 missing words. Before collection the eight payers form one part of 8, whose 96 missing words depend only on the four pair sums: $s_V+s_{AB}+s_{CD}+s_{EF}=0$, together with $s_V=1$ or $s_{AB}=1$ on the first history ($s_{CD}$ on the second) (`replay/four_stages.json`, "eight_payers_before_collection").

**Readings with every competitor** (`replay/four_readers.json`).
- Each single reader pays at 1/3772, 1/4482, 1/5208, 1/5950 on both histories.
- U then P: after U's four payments, P's reader pays 1/860, 1/1566, 1/2288 on the first history and is refused at its last trial. On the second history it pays 1/1892, 1/2610, 1/3344, and the last trial pays at 1/4094. U then Q is the reverse, and U then R pays on both at the paying prices.
- After U is read odd, a double inside P costs 1/860 against 1/1892 inside Q or R on the first history; on the second, P and Q exchange.
- Products: 1/523,879,588,310,400 for a single reader; 1/35,416,629,157,640,057,803,542,528,000 for the paying two-reader record. With origins they are 1/80,845,615,480 and 9/7,591,012,765,269,216,778,880. The family prices, computed as $2/(n_f d)$ from my degrees with $n_f=24+4j$, give 1/32,600,413,440 and 1/645,395,235,813,199,872,000 (`replay/four_stages.json`, "reading_products").

**The ordinary rule with links, given its best chance** (`replay/four_ordinary.py`, my own reading of `ISSUE-SIZE-20261216-001/design.md`).
- From the seed it first refuses at payment 9, (19, 41), with or without links, on both histories.
- Given the actual roster and parts at collection, it refuses the U reader's third payment, (469, 489), on both histories and for every second reader; the law pays it.
- Given the actual parts at the eight final payers, it reproduces the four receiving payments at the law's prices (1/1092, 1/1738, 1/2400, 1/3078). My run stops there; the authors' run continues to the same refusal at (469, 489).
- Without splitting, it pays all eight reading payments on both histories, including the trial the law refuses.

Its inputs are identical on the two histories under rank names, and within one history P and Q are interchangeable in its input. So it cannot give "U never odd with P but sometimes with Q", and it does not reproduce the difference. The authors' control is this rule, and I find the same failures.

## One history in two orders (brief item 7)

- **(i) Schedule identity: holds** (computation, `replay/four_reorder.py`). I reordered the first history's payments as 1–10, 13, 14, 11, 12, 15, 16, 37–56, 17–36, 57–77, 79, 78, 80, and renamed every issued name by its new birth rank. The result equals the second history's 80 pairs exactly.
- **(ii) Table identity on all 328 names: holds.**
  - Under the same renaming the two final tables are equal on all 21 parts, every group and every class (forward method).
  - On 120 sampled words, 75 of them missing in the first history, the solver gives the same answer for the word in the first history and its rename in the second (backward method).
  - The authors' diagram comparison, rerun, agrees.
- **(iii) Independence: holds.** All 405 inverted pairs of payments are independent (computation). The commutation, legality included, is proved above from the definition of a payment.
- **(iv) Nothing registered differs once P and Q are exchanged.**
  - Under rank names the final tables differ only on the receivers' part, and with the names of P and Q exchanged they are equal (both methods).
  - Every step's part sizes, eligible count, degrees and price agree, without any exchange.
  - U then P on the first history equals U then Q on the second, step by step and price by price.
  - The newest-issue control: the first history with A,B collected last gives the record chance 331/75690. So does the second history with C,D collected last, its V-derived issue. The second history with A,B collected last gives 1658057/387305730, and so does the first with C,D last. So the registered difference 41/445179 compares reading the V-derived issue with reading an S,T-derived issue on one table.
  - With one sign free, the first history skipping in A,B and the second skipping in C,D give the same lists after the exchange and the same last trial price, 1/3864.

**Which of the authors' sentences survive when names are matched by lineage.**
- *Survive* (statements about one table):
  - the six-list restriction, not symmetric in the issues;
  - the derivation of the exclusion;
  - U then (the V-derived issue) refused, U then either other issue paying;
  - after U is read odd, the V-derived issue becomes a separate even six while the other two share a part of 12, at 1/860 against 1/1892;
  - the free-sign challenge: the refusal is lost;
  - the parts 6, 12 against 18, and the record difference 41/445179, read as reading the V-derived issue against an S,T-derived issue;
  - the preparation prices;
  - the failure of the ordinary rule.
- *Survive only under rank names:* "U and P are never odd together on the first history, U and Q never on the second" as a contrast between histories; "The receiving names, their eight payers, those payers' birth ranks and which payers were born together agree on the two histories"; "The histories first differ in permission just after the U reader"; "The first registered named price that differs is payment 5"; "the first history exceeds the second by 41/445179" as a difference between histories. Matched by lineage, each of these is one statement made twice, or a comparison of two readings on one history.
- *Do not survive as written:* the three "no table can hold it" sentences (F6).

The authors already state the lineage readings of the record difference and of the readings, which is correct.

## Further points pressed (brief item 8)

- **(a) Rerun of the authors' scripts.** I copied `prepare.py`, `collect.py`, `read.py`, `challenges.py`, `control.py` and `reorder.py` to a scratch folder, with their three dependencies linked read-only. I ran them in order from the repository root. Every output equals the saved result file key for key, apart from timing values: `collect.json`, `read.json`, `control.json` and `reorder.json` identically, and `challenges.json` except two "seconds" fields. `prepare.py` had sha256 prefix `ec393b69d081905a`, saved at 12:55, before `collect.json` (12:58). The saved files are unchanged. The numbers of cases match the serialized keys: 80 steps per history; 7 readings per history; 4 "one table" cases; 4 free-sign rows; 11 ordinary-rule cases per history (the 4 rows of the table in `controls.md` expanded per reading); 2,401 weight vectors.
- **(b) The guard at the first cross.** At 16 → 17 on the first history and 36 → 37 on the second, the entries with 25 = 26 and even joint parity disappear, 16 of them, and none is added (computation; F7 on the key's wording). In every conversion, the relation on (rest, $x+y$) after the 20 payments equals the relation on (rest, $\pi(A)+\pi(B)$) before them, restricted to entries where both orientations of the first cross survive. The table after depends on the survivors only through their sum. On the S,T-derived pairs the restriction removes nothing (computation).
- **(c) The criterion.** I rebuilt all five schedules and get the authors' result on each: P; Q; R with lists 0000, 0011, 0101, 0110, 1010, 1100; no part of 24 when V's doubles are split, with U a separate even six and P, Q, R one part of 18 even; P for two receivers from V's doubled lineage. On my own schedules it fails, as in F3: the sixth gives four separate even sixes, and the eighth gives one part of 24, seven lists, no issue excluded with U. Both lie outside the advisor's hypothesis. Inside it, nine more runs follow lineage.
- **(d) Sentences that may say more than shown.** "the unnamed table cannot hold it" (F6). "only the third kind changes when issues are exchanged": true of the four tables, conditional on the enumeration (F4). "every part is a complete menu": true at all 81 states of each preparation (computation; F10). The four kinds: the fourth is now built (F4), and "exactly four" is conditional on the site rules. "no fixed number of generations decides it": checked at one more generation, a conjecture beyond (F5).
- **(e) What stands on one history.** All three statements hold on the first history alone (F11). The asymmetric six-list table goes beyond the baseline, which covered one to three issues. The sentence "older ancestry does [say which issue shares the exclusion]" holds on the schedules run inside the advisor's hypothesis, but not in general (F3).
- **(f) The baseline's hypotheses.** All of them hold in both histories: one original eight, eight places, the receivers making up the whole part, all parts even. The authors' statements about the baseline need them written in (F2). Four issues go beyond the baseline in two ways. First, the three-issue criterion on the receiving payers (co-birth) no longer gives the table: on one history, P, Q and R have records of the same kind but different roles. Second, the step that fails is the one the baseline referee named, a second site of degree three.
- **Further numbers reproduced** (`replay/four_stages.py`, `replay/four_extra.py`, `replay/four_free.py`):
  - W, V, S, T after payment 5: one part of 24 with the 8 lists of odd total.
  - After payment 10: the W-test residue is one part of 26, and V, S, T one part of 18 with lists 000, 011, 101, 110.
  - The 448 parity vectors after payment 16, equal after exchanging A,B with C,D.
  - The seed in four doubles: 7 lists.
  - The conversion bed: 4,000 missing weight vectors, every vector matching the identity.
  - The V-derived bed: lists 0001, 0010, 0100, 1000, 1101, 1110 with all tests; 12 lists with the first sign free; 48 with none.
  - Skip and replace on both histories: 12 lists; parts of 30 and 50; 71 and 76 payments before collection; populations 308 and 328 at collection; last trials 1/3864 and 1/7654 on the same pairs as the authors'.
  - The newest-issue control: parts 6, 12 against 18; record chances 331/75690 and 1658057/387305730; difference 41/445179, over 3,656 and 3,728 first pairs.
  - The missing-word counts 126, 1,920 and 27,900 after zero, one and two payments.
  - `replay/four_compare.py` matches 1,338 numbers and cases of the authors' files against mine, with no disagreement.

## What I checked and how

Everything above is a computation, except the three proofs (parts never join, commutation, and the conditional enumeration of kinds). All probabilities are exact fractions.
- **Exhaustive:** both histories, all 80 payments, all menus at every state. The receivers' table over all class tuples, equivalent to all 2,401 weight vectors. Every legal first draw of the two-draw record, grouped by births with multiplicities (symmetry within a birth is part of the class lemma).
- **Literal tables:** exact on all words through 24 names. At 28 names, $2^{22}$ sampled words plus up to $2^{22}$ missing words (generator seed 5). Forty random legal schedules from the seed with $q=6$ or $4$, up to 20 names, 162 steps, comparing tables, menus by three tests, and erasures (generator seed 20261216).
- **Satisfiability checks:** 6 sampled words per sign list per history (seed 16122026); 120 words for the table identity; 4 per sign list on the eighth and two-holder schedules (seed 8).

## What I did not check

- Arrival at the collected tables by any route other than the exact schedules. No one ran it, and the prices are lower bounds.
- The site rules of `receivers.md` for four issues. So "exactly four kinds" stays conditional.
- The advisor's criterion as a theorem, beyond the 13 distinct schedules within its hypothesis that I ran or rebuilt.
- "No fixed number of generations" beyond one more generation.
- That the family is served again with probability one, cited from `ISSUE-SIZE-20261216-001/outputs.md`.
- The canonical K1–K3 check of the seed and the joining rule: my rerun of `collect.py` reproduced the authors' result, but I did not write an independent one.
- The earlier thread's pilot files (`payment.json`, `replace0.json`, `replace1.json`, `skip0.json`, `skip1.json`, `replay/check.py`, `replay/pilot.json`): not opened.
- The other tickets' files in this folder: not reviewed.

## Assumptions and scaffolds

- **Default: the reading of the design**, the same as the authors'.
  - The five-payment test on $x_1..x_6$ pays $(x_1,x_2)\to Y$, $(x_3,x_4)\to Z$, $(y_1,y_2)\to Q$, $(x_5,y_3)$, $(z_1,q_1)$.
  - The four-payment reader pays $(x_1,x_2)\to A$, $(x_3,x_4)\to B$, $(x_5,a_1)$, $(x_6,b_1)$.
  - Each conversion takes the three crosses, then the three tests in order, then the two doubles.
- **Proved, and checked as code: the class representation** (symmetry within a birth). It is a lemma, not an assumption, and is compared with literal tables and with the solver.
- **Scaffold: supplied schedules.** The sixth, eighth, two-holder, one-generation-deeper and nine rank-by-lineage schedules are supplied by hand in this check. Each result concerns those schedules only, and each was run once as written.
- **Scaffold: supplied starts.** The two separate beds of `reading.md`, the conversion bed and the V-derived bed, are tables supplied by hand and not reached from the seed. I rebuilt them as the authors describe.
- **Scaffold: the ordinary rule.** I read `ISSUE-SIZE-20261216-001/design.md` myself, in `replay/four_ordinary.py`. I chose its supplied starts: the seed, the actual parts at collection, and the actual parts at the eight final payers. Without links and without splitting are variants.
- **Default: the "replace" way of freeing a sign** follows the authors' description.
- **Default: names matched by lineage** use the reorder map; names matched by birth rank are the registered matching.

## Deviations from the frozen files

None. I used the frozen design as written; the readings above are the defaults it leaves open.

## Advisor

Not consulted. I settled every point needed for this note by computation or proof. After my blind replay I read the advisor's earlier answer to the author (its entry of 2026-12-16 for this ticket in `docs/ADVISOR_HIVEMIND.md`), and checked each claim used here.
- The reordering: confirmed.
- The four kinds: enumeration confirmed conditionally, and all four attained.
- The criterion: confirmed on every schedule within its stated hypothesis. Without that hypothesis it fails (F3); the authors' text drops the hypothesis.
- One more generation: confirmed at one more.

## Rerunning

From the repository root, each under the memory cap; all together take about three minutes. `four_compare.py` reads the other outputs, and `four_law.py` is the shared library.

```sh
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/four_histories.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/four_literal.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/four_reorder.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/four_sat.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/four_ancestry.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/four_readers.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/four_ordinary.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/four_stages.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/four_extra.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/four_free.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/four_kinds.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/four_variants.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/four_sat_eighth.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/four_nine.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/four_deeper.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/replay/four_compare.py
```

## Note added by the coordinator at reconciliation

The last sentence of F4 says the third kind of table is unchanged by eight exchanges of issues. The number is four. An exchange that leaves the table unchanged must fix its two excluded lists, 1100 and 1111, so it keeps U and the excluded issue together as a set and the other two issues together as a set: two times two exchanges. The other four of the eight exchanges that respect the two pairs carry one pair onto the other, and they move the excluded list 1100 to the allowed list 0011. The authors' note states four, with this argument. Nothing else in this note changes.
