# Independent referee report R2: KEEP-LINKS-20261218-001, the growth branch

**Verdict.** Claims 1, 2 and 3 are upheld as computed. I reproduced every record exactly with my own engine and my own
block code. The stop test was applied as frozen, and it fails. The closure stands.

Three readings need narrowing (none is a Block):
- The one-sided rules' "almost every knot in one block" is what a draw that ignores every table also gives. It shows
  that these rules restrict growth less than the law does. It does not show that they read their links.
- Prediction 2 is vacuous for {0,2,4,6,7}: no spent knot arises under it.
- The identical growth of {0,2,4,6,7} and {0,2,4,6,7,8} is not unexpected. It follows exactly from the engine, and
  count 8 is redundant, not unreachable.

All code is mine (`referee-R2/code/`). The engine `allowed_bdd.py` is a reduced decision diagram of the *allowed*
words. Each payment is computed as an existential projection: OR over the settings (bx, by) of
A|x=bx,y=by AND [fresh count + bx + by in W]. Legality comes from a separate one-name-apart search, `OneApart`.
None of this is imported from `bench/`. The study's `words_w.py` and `words.py` are used only as the objects of
comparison. Every run was capped with `systemd-run --user --scope -p MemoryMax=8G`.

## 1. The engine change, re-derived

Let M be the missing table, and pay (x, y) into a new knot with six fresh names. A new word (rest r, fresh names
with w ones) is allowed when some setting (bx, by) has (r, bx, by) allowed and w + bx + by in W. So the word is
missing exactly when (r, bx, by) is missing for every *candidate* (bx, by), that is, every setting with
w + bx + by in W. Row w is therefore the intersection of M's cofactors over the candidates. **"Keep a row when the
count is in W" is the right rule for every W in which each {w, w+1} meets W, so for every knot rule.** The
assertion `candidates` holds because of K2. Dropping the assertion that rows 0 and 6 are empty is also right:
under W0 those rows are empty, as shown next, but under other rules they need not be.

**An invariant (proved).** In a knot rule's missing table, no two words differ in exactly one name.
- At the seed, two such words would put two neighbouring counts outside W, which K2 excludes.
- A payment keeps the invariant. Suppose two new missing words differ only in an old name. Take any candidate
  setting: two old missing words would then differ in one name. Suppose instead they differ only in a fresh name.
  Rows w and w+1 would share an r, and both cases ({00,11} or {01,10} missing at r) force two neighbouring missing
  counts.
- This is what words.py's `assert a!=b` relies on. It never fired in any run.

**The row lemma (proved).** Among the four words (r,00), (r,01), (r,10), (r,11), at most two are missing, and if two
then they are opposite. So row w can be nonempty only when its candidates are {00,11} (exactly when w+1 is missing)
or {01,10} (exactly when w and w+2 are both missing). Every other row is empty. Under W0, rows 0 and 6 are of the
second kind.

**Legality.** The law's menu calls (x, y) legal when some r has {00,11} or {01,10} missing. By the lemma, the next
table is nonempty exactly when:
- some r has {00,11} missing and the rule has a missing count in 1..7, or
- some r has {01,10} missing and the rule has two missing counts that differ by two.

The two agree for every rule whose missing counts include two that differ by two. These are the 48 knot rules that
grow, which include every rule grown here. **So legality is still "next table nonempty" for these rules.** For the
other 40 knot rules, every payment leaves a table with nothing missing, while the menu can still list pairs at the
seed. Those rules are not grown, so nothing depends on it.

**Brute force from the definition** (`brute_check.py`, `brute_check.log`): 10 rules (W0, the six one-sided rules,
odd, even and {0,2,3,5,7}), 120 tables through three payments and 12,020 pairs. Tables, legality, and "legal exactly
when the next table is nonempty" all agree, with 0 mismatches. The fast legality search agrees with the pair test on
63,640 pairs along grown tapes. On the same tapes, interchangeable names of one knot always had the same partners
(`check_oneapart.log`).

## 2. Claim 1 upheld

- **Histories A and B** (`step0_r2.log`). W0 gives A and B the same table, with 51,894,000 missing words. All six
  one-sided rules give them different tables. The missing counts are 89,602,656 for {0,1,3,5,7} and {1,3,5,7,8}, and
  13,893,386 for the other four. These equal the counts in `step0.log`.
- **Name for name along the study's tapes** (`compare_engines.py`, `cmp_*.log`). I compared five rules (W0,
  {0,1,3,5,7}, {1,3,5,7,8}, {0,2,4,6,7}, {0,2,4,6,7,8}) on tapes 1 to 4 at all 101 states. That is 20 tapes and
  2,020 states, with 2,861,128 name pairs per tape.
  - words_w's table, copied into my diagram, equals the complement of my allowed table at every state.
  - Its menu equals mine at every name pair.
  - Under W0, words_w equals words.py at every state.
  - 0 mismatches.

## 3. Claims 2 and 3: recomputed and upheld

My growth code is `grow_r2.py`. It replays the study's draw protocol: a name uniformly among sorted names with a
partner, then a partner uniformly among its sorted partners. It draws the same pairs only if its menus agree. I ran
all 16 tapes for every rule and the control. **All 8,184 records agree field by field** with `bench/grow/`: pair,
knots, payer distance, n, names, names with no partner, legal name pairs, largest block, blocks, cut knots, spent
knots and their block counts (`analyze.log`).

| Rule | Largest block share at 100 (mean, range) | Linked share | Same-knot payments | No partner | States with a spent knot |
| --- | --- | --- | --- | --- | --- |
| W0 | 0.778 (0.42 to 0.95) | 0.128 | 0.174 | 0 | 1,243 |
| {0,1,3,5,7} = {1,3,5,7,8} | 0.997 (0.99 to 1.00) | 0.102 | 0.047 | 1.84% | 154 |
| {0,2,4,6,7} = {0,2,4,6,7,8} | 0.960 (0.69 to 1.00) | 0.106 | 0.056 | 9.66% | **0** |
| No table: two living names drawn uniformly (200 tapes) | 0.997 (0.97 to 1.00) | 0.098 | 0.047 | — | 12,507 |

- No menu emptied in 100 payments.
- Every spent knot was a cut knot in every state reached, under every rule. Without a table, 12,423 of the 12,507
  states with a spent knot have a spent knot that is not a cut knot. So "spent ⇒ cut" is a real effect of the
  tables, where it is tested.
- Complement partners grow identically, and so do {0,2,4,6,7} and {0,2,4,6,7,8} (section 4).
- "No partner" is the mean, over all states, of the share of names with no partner.

**Stop test** (claim 3; `analyze.log`). Each of the four one-sided rules beats W0 on the largest block in 16 of 16
tapes, on the linked share in 6 of 16 (one tie, counted as not beating), and on both in 6 of 16. The test needs 13
of 16 in both, so it fails under either reading of "in both".

**Applied as frozen?** Yes: seeds 1 to 16, 100 payments, matched by seed, timed first on a 40-payment history. The
deviations are minor:
- The record keeps the number of legal *name* pairs, not legal *knot* pairs. The knot pairs can be recovered.
- **Prediction 3 (the minimum-block rule explains at least 90% of illegal pairs) was neither measured nor reported.**
  `scan.md` should list it as "not run".
- Step balls were conditional on passing, so they were rightly not run.

## 4. Why {0,2,4,6,7} and {0,2,4,6,7,8} grow identically

**It is not that count 8 is unreachable.** A setting with count 8 at a paid knot (all six fresh names on and both
spent names on) is allowed under {0,2,4,6,7,8}, and it does complete words. But it is never needed.
- **Why it is never needed.** The old table cannot miss all three of (r,00), (r,01) and (r,10). So whenever count 8
  completes a word, a setting with count 6 or 7 completes it too.
- **In the row lemma's terms.** A payment depends on W only through two things: which of 1..7 are missing, and which
  pairs m, m+2 are both missing. The two rules differ only at 8, and since 6 is allowed, 8 is in no such pair. So
  every payment is the same function under both rules.
- **At the seed.** The two tables differ only at the all-ones word. Every word two names away from it has count 6,
  which is allowed, so the seed menus agree. The all-ones word enters no row of the first payment either. So from
  the first payment on, the tables are equal name for name, and the draws coincide.

The general statement is that rules agreeing on 1..7 grow identically when they differ at 0 only where 2 is allowed,
or at 8 only where 6 is allowed.
- The 48 growing knot rules fall into 33 such classes. 13 of these classes contain more than one rule
  (`same_growth.log`).
- **Tested:** all 18 pairs of rules within a class give equal tables after every payment on three random
  12-payment tapes, and their seed menus agree. All 60 sampled pairs from different classes differ somewhere.
- **Consequence:** up to complement, the six one-sided rules give only two distinct growths, {0,1,3,5,7} and
  {0,2,4,6,7}.
- W0 is not equivalent to {0,1,3,5,7}: under W0, 6 is missing, so dropping 8 adds the pair (6, 8).

## 5. "Almost every knot in one block": real, but it is what a table-blind draw gives

**It is not an artifact of how blocks are computed.** My blocks come from networkx's biconnected components of the
multigraph, with every link made its own vertex so that double links count correctly. They agree with the study's
code on all 8,184 records.

**But the share is not something the one-sided rules gain by reading their links.**
- **The table-blind draw** (`null_model.py`, `null_model.log`): two living names drawn uniformly, no table, 200 tapes.
  It gives a largest-block share of 0.997 (0.97 to 1.00), a linked share of 0.098 and same-knot payments at 0.047.
  These match {0,1,3,5,7}: 0.997, 0.102 and 0.047.
- **Why the multigraph is almost one block.** Each new knot has two links. Only a same-knot payment starts a new
  block, and later payments merge such blocks back in unless the menu forbids it.
- **Under {0,1,3,5,7}, the menu forbids almost nothing.** Every pair of names with a partner is legal in 1,446 of
  1,600 states. On tapes 1 to 4 (`who_is_refused.log`), its only refusal was the last living name of a knot that lies
  in one block (1,740 name-states). Among knots whose names have partners, 0 of 568,325 knot pairs were illegal. In
  its own growth, it reads one bit of block data at a knot about to be spent, and nothing of which knot joined which.
- **{0,2,4,6,7} sits between W0 and the table-blind draw.**
  - 16.8% of knot pairs among knots with partners are illegal, and a knot's last two names are usually refused, so
    no knot is ever spent.
  - Its largest-block share also depends on the tape. On fresh tapes 17 to 24 (`fresh_tapes.log`) it is 0.892 (0.55
    to 1.00), and it beats W0 on the largest block in only 5 of 8. The "16 of 16" holds on the frozen tapes only.
- **W0 is the outlier.**
  - Its menu is complete in 96 of 1,600 states, and on average 64% of name pairs are legal.
  - Same-knot payments make up 17.4% of its payments.
  - It has six spent knots at 100 payments, each a cut knot.
  - The law's menu is what keeps blocks apart.

**Legality is read off block data, not links** (`legality_keys.log`, tapes 1 to 4). I keyed each pair of knots by
both knots' living counts and block counts, whether they share a block, and whether they are linked.
- Under {0,1,3,5,7}, no key mixes legal and illegal pairs.
- Under {0,2,4,6,7} and W0, the mixed keys involve pairs that do not share a block, or a cut knot with two living
  names. Adding "linked" to the key resolves none of {0,2,4,6,7}'s 43,102 mixed illegal pairs, and 42 of W0's 5,804.
- This fits the scoped closure: the rules read the block tree at cut knots, not the order inside a block.

## Fixes for the study (for `scan.md` and `docs/CORRECTIONS.md`; each a Narrowing, none a Block)

1. **"What does change."** Replace "growth keeps almost every knot in one block … the history makes many more
   cycles" with this: the one-sided menus are almost complete (90% of states under {0,1,3,5,7}), so their growth is
   close to a table-blind draw, which gives the same 0.997. The law's menu is what splits the multigraph into
   blocks.
2. **Prediction 2** was tested only under W0 (1,243 states) and {0,1,3,5,7} (154 states). It is untested for
   {0,2,4,6,7} and {0,2,4,6,7,8}, the one rule pair not proved by hand, because no spent knot arises under them.
3. **Prediction 3:** "not run".
4. **"Unexpectedly"** should become the exact statement of section 4. The six one-sided rules are two growths up to
   complement.
5. **"16 of 16 on the largest block"** holds on the frozen tapes. On tapes 17 to 24 it is 8 of 8 for {0,1,3,5,7}
   and 5 of 8 for {0,2,4,6,7}.
6. **Small fixes:**
   - The control stops *after* 5 to 20 payments: the 6th to 21st payment empties the table.
   - `grow.py` counts the refused stopping payment in the control's linked share: 0.353 in `grow_summary.log`,
     against 0.312 over completed payments. This share is not used in any claim.
   - "The one-sided rules read the block tree at spent knots" should say "at cut knots and at knots about to be
     spent", since {0,2,4,6,7} has no spent knots.

## Position

| Scope | Verdict | Why |
| --- | --- | --- |
| This referee check: the growth branch | **Status:** Successful | Every record is reproduced with independent code; the stop test fails as frozen |
| Local direction: one-sided knot rules | Retire, as the study closes it | Their growth is close to a table-blind draw; legality reads block data |
| Broader exploration: rules of one count on eight places | Known alternatives | 33 growth classes among 48 growing knot rules; mixed and ordered knots are untried |
| G1 Space from a law | No demonstrated advance | Nothing read inside a block |

**Corrections:** none logged by me (outside my scope). Fixes 1 to 5 above are Narrowings for the thread to log.
**Goals:** none changed. **Assumptions:** none changed. I suggest one entry, the growth equivalence of section 4.
**Scaffolds:** the study's draw (named chance) and the legality rule are scaffolds, as recorded. My table-blind draw
(two living names uniformly) is a reference sample, not a model claim.

## Intuition (not evidence)

**A known mechanism matches K2.** Whether a living word is allowed is, in the literature's terms, a *general factor*
problem on the knot multigraph. The question is whether some set of links gives each knot k a number of on links in
(W minus its living count). Cornuéjols (General factors of graphs, J. Combin. Theory B 45, 1988; cited from memory,
not checked) showed this is polynomial when no allowed set has a gap of two or more. That is exactly K2's "no two
neighbouring missing counts".
- So the row lemma and the invariant of section 1 may be the table-level face of Cornuéjols' alternating-path
  argument.
- **Cheapest test:** a small general-factor solver against `brute_check.py`'s tables.

## Publication hold

Nothing here bears on SAT, factoring or cryptography. Membership in a knot rule's table is, if the link above holds,
a known polynomial case.

## Files (all under `referee-R2/`)

- **Engine:** `code/allowed_bdd.py`. Growth: `code/grow_r2.py`. Runs: `runs/` (tapes 1 to 16) and `runs_fresh/`
  (tapes 17 to 24).
- **Checks:** `brute_check.log`, `check_oneapart.log`, `step0_r2.log`, `cmp_*.log`, `analyze.log`, `same_growth.log`,
  `null_model.log`, `who_is_refused.log`, `legality_keys.log`, `fresh_tapes.log`.
