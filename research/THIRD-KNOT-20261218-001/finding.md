# THIRD-KNOT-20261218-001: a third holder lets the table see inside a hank, and leaves the menu blind

**Result.** Let a name stay available until a third knot takes it, keeping everything else of the eight-name law. Then the
table of missing words does see inside a hank: name for name, systems and histories with equal labelled hank data have
different tables (all 79 groups of five-knot histories that could differ do, and all 660 such groups of six-knot
histories in a sample). But the law's reading of its table, which pairs may meet and with what chance, goes blind:
whenever the holders carry two independent parity checks, every pair of available names may meet (computed on every
history through five knots and on a sample at six; proved when the checks lie on knots with enough available names),
and then the named draw is the blind draw exactly. The proved case covers 1,599 of the 1,600 states grown. On the
sixteen frozen tapes the variant drew the same pair as the blind draw at every birth on 15; the stop test found 0 of 16. **STOP** on the line as frozen.

Evidence class: computation (exact diagrams and an independent count-vector engine), two lemmas proved here (A and B),
and one post hoc account found in the data, computed but not proved. Nothing has been refereed.

## Definitions

- **The variant law (cap three).** As the law (`research/COMBINE-AGAIN-20261215-001/words.py`): the seed is one knot on
  names 1..8; birth k places a knot on two available names and the fresh names 9+6(k-1)..9+6(k-1)+5; every knot allows a
  row whose number of ones is in W0 = {0, 1, 3, 5, 7, 8}; the table is the set of missing words, the words on the
  available names that no assignment of the spent names completes. Change: a name with one or two holders is available,
  a birth that takes it adds a holder, and a name is spent when it has three holders. The table is still the projection
  of all rules, so it alone fixes the next table. Engine: [`bench/variant.py`](bench/variant.py), words.py generalised to
  reduced diagrams in which a name may be skipped, with the holder cap as a parameter.
- **Legality.** L1 (the menu): x, y may meet when two missing words differ exactly at x and y. L2: the birth on x, y
  leaves a nonempty table. The draw is the law's: a name uniformly among those with a partner, then a partner uniformly
  among its partners (the named chance (1/a + 1/b)/n).
- **Labelled hank data with three holders** (a scaffold). The glossary's hank is defined for two holders. Here a hank is
  a block of the incidence graph whose vertices are the knots and the spent names, each spent name joined to its holders
  (the literature's blocks of a hypergraph's incidence graph). The data, name for name: the block-cut tree of that graph
  with each knot fixed and spent names and blocks anonymous; at each knot of each block, how many of its places lie there;
  every available name with its holders. With two holders it is the glossary's labelled hank tree. A separation under it
  is also one under any coarser reading.
- **Full knot:** a knot all of whose eight places hold available names. **Own name** of a knot: an available name it
  alone holds. **Check:** a set of knots that holds every spent name an even number of times (the literature's parity
  check of the holder incidence); the number of independent checks is c = knots − rank of the knot-by-spent-name
  incidence over the two-element field. Under the law (two holders, one connected history) c = 1 and the one check is
  every knot.
- **d** of a birth on x, y: the least number of steps, in the graph of knots joined when they share a name with two or
  more holders, from a holder of x to a holder of y, before the birth (0 when they share a holder). The birth closes a cycle of d + 2 knots. Short:
  d = 1 or 2. Linked: d = 1.

## Two lemmas (proved here)

**Lemma A (full knots).** Under W0 and any holder cap, if two full knots exist, every pair of available names may meet.

*Proof.* A full knot K whose letters have an even count other than 0 and 8 is broken whatever the spent names are, so
such a word is missing. (i) If K holds neither x nor y, a word that breaks K and the word with x and y flipped are both
missing. If K holds both, put four ones at K with x = 1, y = 0 and flip. (ii) Otherwise each of two full knots K1, K2
holds exactly one of x, y. Their shared names number at most four: each was made by one and taken by the other, or taken
by both, and each knot takes two names. So each has at least four names the other lacks. Set every shared name other
than x, y to 0. If K1 and K2 hold the same one, z, set z = 0, two ones among K1's other names (K1 broken, count 2) and
three among K2's (count 3, then 4 after the flip). If they hold different ones, z1 at K1 and z2 at K2, set both to 0,
two other ones at K1 (count 2) and three at K2 (count 3, then 4 when z2 flips). Either way both words are missing.
Two full knots give (i) or (ii) for every pair. ∎

**Lemma B (checks on rich knots).** Call a knot rich when it has at least five own names. Under W0 and any cap, if the
checks made only of rich knots have dimension two or more, every pair of available names may meet.

*Proof.* Let λ be a nonzero check of rich knots. A completion that gives each knot of λ a row that is not constant gives
it an odd row, and summing those rows over λ counts each spent name an even number of times. So any completion of a word
u with no constant row on λ has f(u) = |λ| mod 2, where f(u) counts, over the available names, the ones held by an odd
number of knots of λ. At each knot of λ choose three own names other than x and y: set one to 0 and one to 1 (its row is
then not constant), and use the third, held by that knot alone, to make f(u) ≠ |λ| at one knot. Then u is missing. If λ
holds x and y an even number of times in total, flipping x and y changes neither f nor the two letters that keep each
row non-constant, so u with x and y flipped is missing too. Given two independent checks λ1, λ2, one of λ1, λ2, λ1 + λ2
holds x and y an even number of times in total. ∎

Under the law neither applies: no born knot is full (it holds two spent names), and the only check is every knot. Both
were added after the freeze (deviation 3) and were checked against the exact menu on every variant history through four
births (2,112 states: Lemma A's condition held in 958, Lemma B's in 1,781, and never where the menu was incomplete;
[`bench/out/check_lemmas4.json`](bench/out/check_lemmas4.json)) and at every certified state through twelve births of the
growth tapes (an assertion; none fired).

**Consequence.** Where either condition holds, every name has L − 1 partners, n = L, and the named chance of every pair is
(2/(L − 1))/L = 1/C(L, 2): the variant's draw is the blind draw, and with the same random calls it draws the same pair.

## The frozen design and its deviations

The design is [preregistration.md](preregistration.md), frozen before the first evidence run. Deviations:

1. **No advisor.** The one consultation the brief asks for was refused: the advisor's allowance for this orchestration
   was used up (`/tmp/advisor/ask_opus.sh`, exit 3). The design is mine; the question is kept at the end of this note.
2. **A pilot before the freeze.** A timing run on a tape outside the sixteen (seed 99, [`bench/out/pilot_seed99.jsonl`](bench/out/pilot_seed99.jsonl)) showed every pair legal at all 17
   of its states, and the exact diagram roughly tripling in cost per birth from birth 13 (the process died at birth 18,
   very probably at the 8 GB cap). Prediction 6 and Lemma A (one-knot form) were written after seeing it.
3. **Lemma A's strong form and Lemma B were added after the freeze**, when three tapes (4, 8, 13) reached states past
   twelve births with fewer than two full knots and stopped as "not run" under the one-knot form. Both are proved; where
   neither holds the exact diagram decides; through twelve births both are checked against it. All sixteen variant tapes
   were rerun with both lemmas ([`bench/out/growB/`](bench/out/growB/)); the thirteen tapes that had finished, and the
   first 13 to 14 births of the other three, came out pair for pair as before. The blind tapes never read a table and are
   unchanged ([`bench/out/grow/`](bench/out/grow/)).
4. **The five-birth enumeration was cut.** `sep_hist.py` at five births grew past 6.5 GB of its 8 GB cap and was stopped;
   `sep_hist_lean.py` empties the diagram store for each three-birth subtree and compares tables by a content hash (it
   reproduces every four-birth count exactly). Even so a subtree took about 150 s, so five births were run on 12 of the 81
   three-birth subtrees, drawn with seed 1; the other 69 subtrees were not run.
5. **The six-knot systems with up to three spent names per knot** were run on the frozen sample of 20,000 of 788,910
   (seed 1); the rest not run.

## Results

### The engine reproduces the law

[`bench/check_engine.py`](bench/check_engine.py), [`bench/out/check_engine.log`](bench/out/check_engine.log),
[`bench/out/check_engine_v4.log`](bench/out/check_engine_v4.log):

- With the cap at two, the engine gives words.py's own table, diagram for diagram, and its own menu on all 2,881 law
  histories through five births (one per sequence of issuing knots).
- With the cap at three, on the same histories (no name is taken twice), quantifying away the names with two holders
  gives the law's table in every case.
- With the cap at three, the diagram engine and the independent count-vector engine agree on all 89 variant histories
  through three births and on 300 drawn (seed 3) from the 2,112 through four: missing-word counts, menus, one-letter
  differences, and 15,560 sampled words.

### (a) Separation: yes, under W0, from three knots on

**Systems** ([`bench/sep_sys.py`](bench/sep_sys.py), [`bench/out/sep_sys.jsonl`](bench/out/sep_sys.jsonl)). A group is
a set of systems with equal labelled hank data; it separates when it holds two different tables.

| Knots | Spent names per knot | Systems | Groups of two or more | Separating |
| --- | --- | --- | --- | --- |
| 3 | 1 to 3 | 16 | 1 | 1 |
| 4 | 1 to 3 | 445 | 48 | 44 |
| 5 | 1 to 3 | 16,402 | 1,092 | 1,052 |
| 6 | 1 to 2 | 7,935 | 432 | 432 |
| 6 | 1 to 3, 20,000 of 788,910 (seed 1) | 20,000 | 1,326 | 1,215 |

The advisor's four-knot example separates under W0 as it does for parity: equal labelled hank data, different tables,
12,050,680 missing words each ([`bench/out/sep_sys_example.jsonl`](bench/out/sep_sys_example.jsonl)). The smallest case
is three knots: three names each held by all three knots, against three names each held by two of them and a fourth held
by all three. Both are one hank with three places of each knot in it; the first misses 22,950 words, the second none.

**The variant's own histories** ([`bench/sep_hist.py`](bench/sep_hist.py), [`bench/sep_hist_lean.py`](bench/sep_hist_lean.py),
[`bench/out/sep_hist4.jsonl`](bench/out/sep_hist4.jsonl), [`bench/out/sep_hist_lean5.jsonl`](bench/out/sep_hist_lean5.jsonl)).
Through three births (four knots) no two histories share labelled hank data. At four births (five knots) there are 2,023
histories in 1,906 groups; 79 groups hold two or more, and **all 79 separate**, name for name. The smallest pair:

- (1,2), (3,4), (5,1), (3,5) and (1,2), (3,4), (5,3), (1,5).
- In both, seed names 1, 3 and 5 end with three holders, and names 2 and 4 stay available with the same two holders.
  The seed and knots 3 and 4 form one hank; knots 1 and 2 are each joined to it by one spent name.
- In the first, knot 1's spent name also binds knot 3 and knot 2's binds knot 4; in the second, the reverse.
- Both miss 391,835,672 words; the tables differ name for name. The table reads which knot of the hank each spent name
  reaches, which no labelled hank data records.

At five births (six knots), on the 12 sampled three-birth subtrees: 11,792 histories in 10,855 groups; 660 groups hold
two or more (1,597 histories), and **all 660 separate**. One pair: (1,2), (3,4), (1,15), (5,2), (3,5) against
(1,2), (3,4), (1,15), (5,3), (2,5). Groups whose menus also differ: 3 at four births, 6 at five (in the sample); see
prediction 3.

### (b) One-letter differences, and the two legalities

- Every state after the first birth has two missing words that differ in one letter (all 2,111 states through four
  births, and every name of every state on the timing pilot from the second state on). Lemma 0 fails at once.
- L1 against L2, over every candidate birth from every state with up to three births (2,117 births):

| Names the birth spends | L1 and L2 both hold | L1 fails, L2 holds | L1 holds, L2 fails | Both fail |
| --- | --- | --- | --- | --- |
| none | 844 | 6 | 0 | 0 |
| one | 935 | 0 | 0 | 0 |
| two | 332 | 0 | 0 | 0 |

  From the 304 states with four births in the five-birth sample (11,798 candidate births): none spent, 4,552 both
  hold and 6 L1 fails, L2 holds; one spent, 5,425 both hold; two spent, 1,815 both hold.
- So the two readings come apart only where the birth spends nothing, as shown by hand; there L2 reads nothing. **L1
  is the variant's legality** (frozen), and it agrees with L2 wherever L2 depends on the table.

### What the menu reads: the parity code (post hoc, computed, not proved)

Found in the data after the runs, not preregistered ([`bench/parity_code.py`](bench/parity_code.py),
[`bench/out/parity_code4.jsonl`](bench/out/parity_code4.jsonl)). On every variant history through four births (2,112
states), with c the number of independent checks:

- **c ≥ 2: every pair may meet** (2,099 states, no exception).
- **c = 1: x and y may meet exactly when the one check λ holds them with the same parity** (the parity rule; the
  parity of a name is whether λ holds it an odd number of times) (13 states, 4,314 pairs, none off the rule). Example: after (1,2), (3,1), (2,3)
  the spent names are 1, held by knots 0, 1, 2; 2, held by 0, 1, 3; and 3, held by 0, 2, 3. The one check is the three
  born knots {1, 2, 3}. The seed's five available names have parity 0 under it and the eighteen names of the born knots
  parity 1, so the 90 pairs between them may not meet and the other 163 may. Every illegal pair joins two linked knots.
- c = 0 never occurs under L1 (the table would be empty).

At five births on the sample the same holds: 11,756 states with c ≥ 2, every one complete; 36 with c = 1, every one
incomplete, and the parity rule exact on all 19,008 of their pairs.

The law is the case c = 1 with λ every knot, so every name has parity 1 and the parity rule allows every pair; there its menu is shaped by the two
constant words instead (the note's Theorem 5). In the variant the table records the whole parity code of the holders,
which depends on which knots each spent name binds, and that is what (a) sees. The menu reads that code only when it has
a single check, and then only one bit per knot. One full knot is itself a check, so two full knots already give c ≥ 2,
which is Lemma A's case.

### (c) Growth against the blind draw: 0 of 16

Sixteen tapes, seeds 1 to 16, 100 births each ([`bench/grow2.py`](bench/grow2.py),
[`bench/out/grow_summary_cap3.json`](bench/out/grow_summary_cap3.json)).

- Of the 1,600 states of the variant tapes, 1,565 meet Lemma A's condition and 34 more Lemma B's; at all of them every
  pair may meet. Through twelve births the exact diagram agreed at all 207 such states.
- The one other state is on tape 9 at birth 4 (three births made, no full knot, c = 1): 90 of 253 pairs illegal, all
  between linked knots. There the variant's chance of a linked birth was 0.552 against the blind draw's 0.783. The tape
  then drew a different pair and went its own way.
- **15 of 16 variant tapes drew the same pair as their blind tapes at every birth.** Tape 9 ended with short share 0.43
  against 0.46 and linked share 0.14 against 0.18, both below the blind tape.
- **Short-cycle share above the blind tape's: 0 of 16. Linked share above: 0 of 16.** Means over the tapes: short 0.405
  against 0.407, linked 0.132 against 0.134. The stop test fails.
- Secondary (same state): the mean chance of a short birth under the named draw equals the blind chance on 15 tapes to
  every printed digit; on tape 9 it is 0.4309 against 0.4332.
- Descriptive: 36 to 49 names spent per tape; 19 to 42 full knots at 100 births;
  the largest hank holds 18% to 37% of the knots.

**The cap of four** (scaffold test, [`bench/out/grow_summary_cap4.json`](bench/out/grow_summary_cap4.json)): all 1,600
states certified by Lemma A or B, 208 checked against the diagram, and all 16 variant tapes identical to their blind
tapes; 0 of 16.

## Predictions

| # | Prediction (odds) | Outcome |
| --- | --- | --- |
| Advisor | A separation (about 0.8) | Held: at three to six knots, systems and the variant's own histories |
| Advisor | A G1 candidate (0.05 to 0.1) | None: growth is the blind draw |
| 1 | (a-sys) separates; the advisor's example separates under W0 (0.95) | Held |
| 2 | (a-hist) table separation through five births (0.6) | Held (all 79 four-birth groups) |
| 3 | (a-hist) a menu separation exists (0.15) | Held, against my odds: 3 four-birth groups, and 6 five-birth groups in the sample. In each, one history's spent names repeat a holder set (two names held by the same three knots, two checks, every pair legal) and another's do not (one check, 192 of 378 pairs illegal), e.g. (1,2), (1,2), (3,15), (3,15) against (1,2), (3,1), (2,15), (3,15) ([`bench/out/menu_sep_pairs4.jsonl`](bench/out/menu_sep_pairs4.jsonl)) |
| 4 | One-letter differences after the first birth (0.9); L1 = L2 wherever both names are spent, L2 elsewhere (1.0) | Held; held |
| 5 | At least 95% of states complete; no incomplete state meets Lemma A (0.8) | Held: 2,100 of 2,112 through four births; 11,756 of 11,792 at five births (sample) |
| 6 | Lemma A holds after the first few births on all tapes; every tape draws as its blind tape; 0 of 16 (0.85) | Failed in part: the one-knot Lemma A was not enough on three tapes (Lemma B was needed) and tape 9 diverged at birth 4; 0 of 16 held |
| 6' | The stop test passes (0.02) | Did not pass |

## Scaffolds

- **The cap of three holders.** Tested at four: the menu is again complete at every state and growth is again the blind
  draw. Lemmas A and B hold at every cap, so any cap of three or more gives the same picture where two full knots or two
  checks on rich knots exist.
- **L1 as legality.** L2 is blinder (by hand and in (b)); the result holds under either.
- **The blind draw.** With complete menus the variant's own draw is this draw, so another blind draw would compare two
  blind draws.
- **The reading of hanks for three holders.** The finest natural reading; a coarser one only merges groups, so every
  separation found stays one.
- **The lowest name in a holder class; the (a-sys) family and its seeded cuts; short = d of 1 or 2.** None of these bears
  on (c), where the tapes are identical.

## What it means for G1

The law's obstruction (LAW-NOTE, Theorem 4) had three exits; this study takes the third, a name held by a third knot.
The exit is real for the table: it now records which knots each spent name binds, inside a hank, through the parity
code of the holders. But growth that reads its table only through "which pairs may meet, and with what chance" sees
none of it, because the code almost always has two or more independent checks, and two checks make every pair legal.
In that case the variant grows exactly as a draw that never looks. It reads the wiring only at rare states with a
single check, and there one bit per name: its parity under that check. The one such state on the tapes made a
linked birth less likely, not more.

So under this weighting (each available name equally likely, given the menu) the third holder trades a law that reads
labelled hanks and nothing inside them for a law whose menu reads nothing at all. For G1 this is an obstruction learned,
not a candidate. What could still read the code: a growth that reads more of the table than "may meet" (for example,
weighing a pair by how many missing words differ at it), or a birth rule that keeps the code at a single check, such as
taking one name with two holders and one with one at every birth. Each new knot then holds the new spent name alone, so
the number of checks stays at one, and the menu would keep reading the parity rule.

## Publication hold

Nothing here bears on SAT, factoring or cryptography. Deciding a word with three holders is a general constraint problem;
the study decides small cases exactly and certifies large ones by two lemmas about when every pair may meet. No method
for any hard problem is proposed or found.

## Files

- Design: [preregistration.md](preregistration.md). Brief: [brief.md](brief.md).
- Engine: [`bench/variant.py`](bench/variant.py) (diagrams, holder cap), [`bench/systems.py`](bench/systems.py)
  (count-vector engine, labelled hank data). Checks: [`bench/check_engine.py`](bench/check_engine.py),
  [`bench/out/check_engine.log`](bench/out/check_engine.log), [`bench/check_lemmas.py`](bench/check_lemmas.py).
- (a): [`bench/sep_sys.py`](bench/sep_sys.py), [`bench/sep_hist.py`](bench/sep_hist.py),
  [`bench/sep_hist_lean.py`](bench/sep_hist_lean.py), [`bench/menu_sep.py`](bench/menu_sep.py), [`bench/menu_sep_pairs.py`](bench/menu_sep_pairs.py)
  ([`bench/out/menu_incomplete4.jsonl`](bench/out/menu_incomplete4.jsonl)). Post hoc: [`bench/parity_code.py`](bench/parity_code.py).
- (c): [`bench/grow2.py`](bench/grow2.py) (with [`bench/grow.py`](bench/grow.py)'s measures), [`bench/run_grow.sh`](bench/run_grow.sh),
  [`bench/run_growB.sh`](bench/run_growB.sh), [`bench/summarize.py`](bench/summarize.py).

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — a name taken by a third knot (cap three, the law's menu) | **Status:** Failed | The table sees inside a hank, but growth is the blind draw on 15 of 16 tapes; 0 of 16 |
| Local direction — table-reading growth with three holders | Retire as frozen | Two independent checks make every pair legal; they exist at 1,599 of 1,600 growth states |
| Broader exploration — laws that read their own meetings | Known alternatives | A single-check birth rule; a finer reading of the table; full-state counts (need a hand-set amplification) |
| Long-term goal — G1 Space from a law | Obstruction learned | The third exit opens the table and closes the menu |

What the attempt leaves unresolved: the post hoc account of the menu (complete with two or more checks; the parity
rule with one) is computed through four births, not proved; five births were run on 12 of 81 subtrees.

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | One-check growth: each birth takes one name with two holders and one with one | 2/3 — Substantial | 3/3 — Ready | From a one-check start (e.g. (1,2), (3,1), (2,3)), 16 tapes of 100 births against the blind draw with the same rule → short-cycle share above blind on 13 of 16, or park | Selected · awaiting go-ahead |
| 2 | Weigh a pair by how many pairs of missing words differ exactly at it | 2/3 — Substantial | 2/3 — Testable | Exact weights at the 79 separating four-birth groups → linked pairs weigh more on equal labelled data, or none | Alternative · deferred |
| 3 | Prove the menu account (two checks: complete; one check: the parity rule) under W0 | 1/3 — Incremental | 2/3 — Testable | Extend Lemma B to checks through poor knots → proof, or a state off the rule at five or six knots | Alternative · deferred |
| 4 | Amend the note's section 06: the third exit opens the table, not the menu | 1/3 — Incremental | 3/3 — Ready | One paragraph with Lemmas A and B → referee | Alternative · awaiting go-ahead |

1. Payoff 2/3: under one check the menu reads one bit per name that depends on the wiring inside hanks, the first
   menu that does; concreteness 3/3: the engine, lemmas and tapes exist, and each such birth keeps one check because the
   new spent name is the only one the new knot holds. The rule is written by hand (a scaffold), and whether the parity
   bit relates to short cycles is open; on the one such state of the tapes it made linked births less likely. Bound: one
   hour of compute; the diagram stays small only if the one check keeps the table simple, so time 20 births first.
2. Payoff 2/3: it reads the code at two or more checks, where the menu cannot; concreteness 2/3: it changes the draw's
   weighting, which is a choice made by hand, and counting pairs of missing words is a constraint problem at size.
3. Payoff 1/3: it turns a computed account into a theorem but does not move growth; concreteness 2/3: Lemma B is the
   template, and knots with few available names are the gap.
4. Payoff 1/3 for G1; concreteness 3/3; it belongs to the note's publication decision, which is John's.

These directions are mine. The advisor, who ranks next directions under the standing rule, could not be consulted (its
allowance was used up), so the ranking above should be put to it before anything starts.

**STOP** on the frozen line: (a) passed, (c) failed (0 of 16). By the research-round rule a STOP ends this line; #1 is a
different growth rule, a fresh objective.

**Corrections:** none logged here (this study writes only in its folder). For the orchestrator: the LAW-NOTE close (and
its report to John) called a name taken by a third knot "the one open route"; with the law's menu that route is blind, a
candidate **Narrowing**.
**Goals:** G1, a checkpoint to add: obstruction learned (the third exit opens the table and closes the menu).
**Assumptions:** proposed scaffold entries: the cap of three holders; L1 as the variant's legality; hank read as a block
of the incidence graph of knots and spent names for three holders; the blind draw (uniform names). None added to
`docs/ASSUMPTIONS.md` (outside this folder).
**Scaffolds:** the cap was swapped for four and the result held; L1 for L2 by hand and in (b), and it held; the reading of
hanks is the finest available, so coarser readings keep every separation; the blind draw equals the variant's own draw
wherever the menu is complete, so swapping it compares two blind draws.

## Question for the orchestrator (the advisor consultation that was refused)

The question as written is [advisor_question_refused.md](advisor_question_refused.md) (design checks for (a) to (c), asked before the freeze). Now that the result is in, the useful question is narrower: is
there a counterexample to Lemma A or B, to the post hoc account (two checks: every pair may meet; one check: the parity
rule), and is direction 1 (one name with two holders and one with one per birth) worth its hand-written rule, or does
the parity bit provably ignore how many steps apart two knots are?

## After the referee

[Referee report](referee-R1/report.md): **the STOP is upheld; no Block.** With its own engine (checked against brute force and
against words.py at a cap of two on 203 law histories) the referee matched every number, ran all 81 five-birth subtrees
(5,144 of 5,144 groups separate, against the 12 sampled here), and found both lemma proofs correct line by line. Narrowings,
which override the text above where they differ:

- **(a) rests mostly on one choice in the hank reading.** If each spent name that splits a hank also records its holders, 74
  of the 79 five-knot groups split, this finding's own example among them. Every group that remains still separates (5 of 5
  at five knots, 748 of 748 at six), and one of them is a separation of join patterns inside one hank with every name held
  three times. So the separation survives the finer reading, on far fewer groups.
- **The post-hoc account is not general.** Outside histories the referee found a system with two checks in which 56 of 105
  pairs are illegal (brute force); "with two or more independent checks the menu is complete" holds only on the histories
  tested (no failure in 8,700 history states).
- **Lemma A needs the history's structure:** two identical full knots outside a history give an illegal pair.
- **Prior work:** PRODUCTIVE-CHOICES-20261214-001 (`third/proof.md`) should be cited.
- **What the blindness depends on:** neither the legality chosen nor the draw. The next-table reading (L2) is complete at all
  1,600 states too, and any draw that reads only the menu is uniform once the menu is complete. A draw weighted by counts of
  differing missing-word pairs would not be blind, but it needs a weighting set by hand.
- **Process:** the preregistration was not committed before the runs (file times only), and the deviation numbers disagree
  between files; the referee's counts are the ones to use.

## After the closing advice

The advisor (Opus 5.5 at max effort; [answer](advisor_close_answer.md), section C) checked the finding against its records:

- **The selected next direction cannot start (C1).** Each birth adds a holder to two names and makes six names with one
  holder, so T + 2S = 2(K − 1) (T names with two holders, S spent names, K knots), and the number of checks c is at least
  1 + T/2. One check therefore means no name has two holders, and every birth from c = 1 makes T = 2. This agrees with
  `bench/out/parity_code4.jsonl` (c = 1 only at 0, 3 and 4 births). The direction is withdrawn.
- **Weighting by counts is blind at growth sizes (C2, C3).** A pair's weight under missing-word pairs differs from every other
  by at most a factor 1 + a/(1 − 2a) with a ≈ 2^(−c), and c is at least 52 at 100 births; under full-state counts every pair
  lies within a factor 33/32 of every other.
- **Wording (C5, C6).** At one check every available name has one holder, so it is one bit per knot, not per name; "two or
  more checks" means, on histories, that some name has two holders or the spent names' holder sets are dependent.
