# Close notes for the thread that closes FOUR-RECEIVERS-20261216-001

Working notes for the closing thread, written with [the decision record](decision.md). Nothing here is committed or logged yet.
Each item is a proposal for the thread to check and apply.

**Checked while writing.**
* **Hashes.** Every file bound by the three proof manifests hashes as bound: F 202 files, A 199, B 159. The frozen and pilot
  files match the table in [the change of hands](handover.md).
* **Where the study's claims went.** Nothing of the study is committed except tracker entries B543 and B544. The claims that
  left the session are those reported to John in the session that ran it (`a2c912d4-…`, notes of 2026-12-17 at 00:36, 01:05,
  01:17, 02:28 and 04:04 UTC). Two committed records also mention the study: the three-name-flips and obstruction-paper
  decision records and their joint report of 2026-12-18 13:12 UTC. The project chat and the current thread hold nothing more
  about it.
* **Advisor rows.** `docs/ADVISOR_HIVEMIND.md` (committed) holds the advisor's unverified claims for this study. They need
  caller's checks (item 2 of "Before closing"), not corrections entries.

## (a) Claims that left the session and that the checks narrow

Proposed entries for `docs/CORRECTIONS.md`, newest first, in its format. Entries 1 to 4 are recommended. Entry 5 is for the
thread's judgment.

### 2026-12-18 · The least weight 2 + r and the easier certificate hold for the minimum-two class

Report to John, 2026-12-17 00:36 UTC ("Foundations (B543), proved and checked in three passes. After r payments the smallest
missing word has exactly 2 + r ones. Agreement at that count never needs the condition on the seed that rebuilding the whole
table from its smallest words needs. In that exact sense agreement is easier to certify than reconstruction.") · G19 ·
**Narrowing** · Too general
- **Claimed.** That after r payments the least missing word has exactly 2 + r ones, and that agreement is easier to certify
  than reconstruction, with no class or condition stated.
- **Wrong.**
  - The least weight is exactly 2 + r for seeds that miss the even words outside a proper linear subspace containing the
    all-ones word, with any even issue sizes from four (Theorem A).
  - Outside that class it can exceed 2 + r. The frozen eight-name control, missing the words of weight two or six and those
    odd in every pair, has least weight 7 after three of its pair payments, against 5. Its count then never stops, which
    happens with chance at least 1/840 under the frozen weighting.
  - To certify, the count must stop. That needs one matching of the opening names, issue sizes announced in advance and a
    divergent sum of reciprocal populations. Agreement wherever the count reaches 2 + r needs no class (Proposition C3).
- **Why it was missed.** A one-line summary of a theorem dropped its class and the count's conditions.
- **Changes.** The decision record states the class and the conditions.
- **Stands.** Theorem A, Proposition B1, Theorems B2 and B3 and Propositions C1 to C5, as stated in `minimum.md`.
- **Lesson.** Carry a theorem's class and conditions into every one-line summary of it.
- **Record.** [Decision record](decision.md) · [Minimum two](minimum.md).

### 2026-12-18 · The new issues keep "U and P never odd together" only under the copy's supplied third payment

Report to John, 2026-12-17 01:17 UTC ("All 24 names are spent, and the four new issues still show 'U and P are never odd
together'"; "the four new issues alone keep the 'never together' restrictions and lose 'an even number are odd'"). The same
point appears in the 01:05 UTC note as an intuition ("a designated part gets the 'not both'"), scoped there to "the copy we
registered". · G19 · **Narrowing** · Hidden choice
- **Claimed.** That after turnover the four new issues alone keep the restriction.
- **Wrong.**
  - On the outputs the restriction rests on the across third payment in the copies of U and of P.
  - With the other choice, a payment inside the first new issue, in U's copy or in P's, the outputs of U and P can be odd
    together (14 lists), and the reading U then P pays (`turnover.md`, the controls of prediction 6; independent check, F4).
  - In every case the totals over each issue's 22 descendants keep the six collected lists.
- **Why it was missed.** The other choice had been registered as a control for exactly this, but the summary described the
  frozen copy without saying that the outputs' restriction depends on its third payment.
- **Changes.** The decision record states F4. John was told the check's finding at 04:04 UTC that day, and this entry logs it.
- **Stands.**
  - The six lists in the descendants' totals.
  - Theorem 5 for the across copy.
  - The paid refusal under the frozen copy.
  - One companion payment showing the role.
- **Lesson.** When a registered control varies one supplied payment, say in every summary which result rests on that payment.
- **Record.** [Decision record, F4](decision.md#ticket-b-the-authors-notes-f1-to-f13-of-the-check) ·
  [Independent check](review/output.md).

### 2026-12-18 · What the copy carries is a restriction fixed by the preparation, within the proof's stated class

Report to John, 2026-12-17 02:28 UTC ("What growth remembers is exactly which answers can be true together. … The author's
proof covers any starting family and any number of replacements, for this one way of copying"; "So one history from the seed
shows recognition, use, memory through complete replacement, and a three-answer restriction used after it.") · G19 ·
**Narrowing** · Overreading, Too general
- **Claimed.** That growth remembers which answers can be true together through complete replacement, and that the proof covers
  any starting family and any number of replacements for this copy. Also, that a restriction held by three answers (U, Q and
  R never all odd) is used after the replacement.
- **Wrong, or narrower.**
  1. The copies are supplied schedules. The statement is about what one supplied copy carries, not what growth remembers.
  2. The proof covers k intact issues of six in a state with full one-letter erasures. It needs the across copy on every issue
     with no other payment among its payments, in orders that keep each copy's third payment after its first two. Other orders
     follow by the commutation of independent payments, which the proof does not cite (F1, F2).
  3. The three-answer restriction on the outputs also rests on the across third payments. With the within choice in U's, Q's
     or R's copy the outputs allow U, Q and R odd together (list 1011; `turnover.json`, the controls of prediction 6). On the
     collected issues it follows from the even total.
  4. The memory is of a restriction fixed when the two doubles of U's parent issue V are paid, not of an earlier choice. The two registered
     histories are two orders of one set of independent payments. The Memory sub-goal's comparison of two histories (B508)
     ends at its second stop: after renaming, the two laws of the observation coincide.
- **Why it was missed.** The study was read for the goal while its check was still running. The third payment's control was
  registered, but its bearing on the outputs was not stated.
- **Changes.** The decision record states the class, the dependence on the third payment and the kind of memory.
- **Stands.**
  - The six lists in the descendants' totals.
  - The lower set on the outputs under the across copy, for any number of further copies.
  - The paid refusal.
  - The finite case of Memory for a restriction.
- **Lesson.** Keep "a supplied copy carries" apart from "growth remembers", and name the class a proof covers.
- **Record.** [Decision record](decision.md#the-advisors-reading-at-the-three-name-flips-close-checked) ·
  [Turnover](turnover.md) · [Independent check](review/output.md).

### 2026-12-18 · The four-receivers study's independent check had already run

`THREE-FLIP-20261218-001` (the three-name-flips study) and `OBSTRUCTION-PAPER-20261218-001` (the G1 obstruction paper): both
decision records, and their joint report to John of
2026-12-18 13:12 UTC, list the direction "Write the record, then the independent check it still needs". The advisor's close
answer for both says "then run the independent check still pending (lines 269, 351)". · G19 · **Not a block** · Wrong step
- **Claimed.** That ticket B of the four-receivers study (the turnover test) still needed its independent check.
- **Wrong.** The check reported on 2026-12-17 at about 04:03 UTC (`review/output.md`): it holds with fixes, none a Block. Lines
  269 and 351 of `turnover.md`, which say "the independent check is pending", were written before it.
- **Why it was missed.** The status lines of the author's note were read, not the study's review folder.
- **Stands.** Every result. The close needed no new check.
- **Lesson.** Read a study's review folder, not its notes' status lines, before calling a check pending.
- **Record.** [Independent check](review/output.md).

### For the thread's judgment: "no proper part of the lineage holds anything"

The 01:05 UTC note to John, link 2, an intuition marked "not evidence", said: "Given the rest of the state, no proper part of
the lineage holds anything."
* This study's Theorem 5 (iii) shows that a proper part, the output, holds the one-way half of the sign.
* The coordinator's scratch check of 01:58 UTC, which was not a study, found a proper part holding the sign exactly after five
  payments.
* If logged: **Not a block** (Overreading). The bookkeeping that the link reduced (every payment inside a lineage flips the
  parity of every missing word) stands.

### Not corrections, for the record

* **The 00:36 UTC note on ticket A** ("one set of independent payments made in two orders … a difference of names, not a choice
  carried forward"). It holds as the check left it.
* **The 01:17 UTC note on the free draw.** It was already scoped ("a fact about this weighting and this supplied reading, not
  yet about the law"), which is F5. Its report of the failed control value and of the two wrong sentences of the pre-run note
  is accurate.
* **The 04:04 UTC note.** It matches the check.
* **The entrance files' sentences narrowed by C2 to C5.** They had not left the session before the check: `entrance.md` is
  uncommitted, and John was told only that two sentences were wrong. They are committed unchanged, since they are bound by
  hash, and their reading is in the decision record, so no log entry is needed.
* **C1, the advisor's hand value of 6, 6, 6, 16, 22, 36.** It is a registered prediction that failed, not a correction. Its
  hivemind row needs a caller's check.
* **The 18:25 UTC note's credit** ("the taken-over study's own note derives it from the third payment") concerns the
  coordinator's scratch work after the pause, not this study's checks. `collection.md` derives the exclusion through V, the
  issue of the third payment, and V's two doubles; it does not name one spent knot. Read it before citing that credit again.

## (b) Goals

**Checkpoint row** (`docs/RESEARCH_GOALS.md`, "Checkpoints", newest first; with `.codex/skills/research-goals/SKILL.md`):

| Date | Epic | Goals | Effect | What changed |
| --- | --- | --- | --- | --- |
| 2026-12-18 | [Minimum two and four issues through turnover: the count certifies agreement, growth keeps a restriction and carries no choice](../research/FOUR-RECEIVERS-20261216-001/decision.md) | G19 | Capability gained | For seeds missing the even words outside a proper subspace containing the all-ones word, the least weight is 2 + r. Under divergence the count certifies agreement for every such subspace, while the least words rebuild the table at every state only when the subspace is generated by its two-name words and the all-ones word. Four intact issues hold a restriction, one pair never odd together, that survives the spending of all 24 receiving names. It stays exactly in the descendants' totals and, under the supplied copy, as its lower set on the new issues, where a paid reading uses it. The two registered histories are one set of independent payments in two orders, so no earlier choice is carried. |

**G16 (optional).** The decoder result is a reader's recovery of a whole table from part of what the system allows, which is
G16's question. `COUNT-DEPENDENCE-20261215-001` recorded G16 for a reader's recovery. `WHOLE-CHOICES-20261216-001`, which
introduced the decoder, recorded G19 only. If G16 is added, write "G19, G16" in the Goals cell.

**G19's text** (current text is the version under revision; record the old wording):
* **Stands on**, append: "[At minimum two](../research/FOUR-RECEIVERS-20261216-001/minimum.md) the count certifies agreement
  for every seed of the class under divergence, while the least words rebuild the table at every state only for subspaces
  generated by their two-name words. [Four intact issues](../research/FOUR-RECEIVERS-20261216-001/collection.md) can hold a
  restriction not symmetric in the issues, but the two registered histories are one set of payments in two orders. [Through
  complete turnover](../research/FOUR-RECEIVERS-20261216-001/turnover.md) that restriction stays exactly in the descendants'
  totals and, under the supplied copy, as its lower set on the new issues."
* **Open**, old first two sentences: "When does the count work even though minimum words fail? Can four intact issues carry
  different answers through turnover?"
  * Proposed: "Beyond six names, do the two necessary conditions for the count's stop suffice? Can any preparation carry an
    earlier choice that is not a reordering of independent payments through matched receivers and their turnover?"
  * Append to "The first two now have finite examples under free draws with a specified opening": "; Memory has a finite case
    for a restriction, on supplied schedules."
* **Lines**, old: "B543 separates minimum words from the observation test. B544 tests transfer through four issues and their
  replacement." Proposed: "B543 closed: at minimum two the count certifies agreement where the least words fail. B544 closed: a
  restriction of four intact issues survives turnover, and the registered contrast between earlier choices is a renaming."

**Goal changes** entry:

> ### 2026-12-18 · G19 minimum two and four issues through turnover
>
> - **Why.** At minimum two the count certifies agreement where the least words fail. A restriction of four intact issues
>   survives complete turnover on supplied schedules, and the registered contrast between earlier choices is a renaming. G19
>   stays Active.
> - **Evidence.** [Minimum two](../research/FOUR-RECEIVERS-20261216-001/minimum.md),
>   [four intact issues](../research/FOUR-RECEIVERS-20261216-001/collection.md) and
>   [turnover](../research/FOUR-RECEIVERS-20261216-001/turnover.md).
> - **Old wording.** "What can growth discover about itself?" Unchanged. The five sub-goals keep their wording. "Open" began
>   "When does the count work even though minimum words fail? Can four intact issues carry different answers through
>   turnover?" "Lines" read "B543 separates minimum words from the observation test. B544 tests transfer through four issues
>   and their replacement."

**Optional sub-goal note.** Add a history line to B508 (Memory) with `track.py edit B508`: "2026-12-18 ·
FOUR-RECEIVERS-20261216-001: a finite case for a restriction on supplied schedules. Its two-history comparison ends at 'the two
laws coincide after renaming'."

## (c) Scaffold entries for `docs/ASSUMPTIONS.md`

I searched the register. A525 covers the frozen weighting, A665 the copy and reader, A677 comparing whole histories at one
minimum, and A678 matching the parents of a released part of up to three issues. No entry covers the four-issue preparation and
its matching by birth rank, the copy's third payment, the reading of U, or the entrance rules. Four new entries are proposed, for
`track.py assumption-new --file <block.md> --by FOUR-RECEIVERS-20261216-001`, and four history lines for `track.py edit`. Run
`python3 -B publication/knotlab/tests/test_assumptions.py docs/ASSUMPTIONS.md` before committing.

```
### A? · Prepare four intact receivers by a supplied schedule in two orders, matched by birth rank

**Assumed** · 2026-12-16 · scaffold

- **Statement.** From the original eight, prepare four intact issues U, P, Q, R by one supplied 80-payment schedule: the seed
  doubled, four crosses, the odd tests, three pair conversions and the collection. It is registered in two orders that differ
  only in when the two doubles of U's parent issue V are paid. Names are given by birth rank, with one common matching of slots.
  Compare the two histories name for name under that matching.
- **Why.** Frozen in the first test of FOUR-RECEIVERS-20261216-001, to ask whether the same receiving parents can issue four
  groups with different joint possibilities.
- **Rests on it.** [Collection](../research/FOUR-RECEIVERS-20261216-001/collection.md),
  [readings](../research/FOUR-RECEIVERS-20261216-001/reading.md), [controls](../research/FOUR-RECEIVERS-20261216-001/controls.md),
  and the turnover test built on the collected cut ([turnover](../research/FOUR-RECEIVERS-20261216-001/turnover.md),
  [free draw](../research/FOUR-RECEIVERS-20261216-001/draw.md)).
- **Challenge.** Match by lineage instead (done: the two histories are one table). Vary which pair V's doubles feed separately
  from their place in the order (done, nine runs: the issue never odd with U follows the lineage). Draw the preparation under a
  named weighting instead of supplying it (not run). Sampled histories are expected to replace the supplied schedule.
- **History.**
  - 2026-12-18 · FOUR-RECEIVERS-20261216-001 closed ([decision](../research/FOUR-RECEIVERS-20261216-001/decision.md)). Under
    the birth-rank matching the two histories differ by the exchange of P and Q. Under the lineage matching they are one table,
    since the 405 exchanged pairs of payments are independent and commute. The two registered orders have one chance under the
    frozen weighting; other placements of V's doubles have 37/33 or 37/29 times it.
  - 2026-12-16 · Adopted at the freeze.
```

```
### A? · Copy each intact issue by the four-payment copy with its third payment across

**Assumed** · 2026-12-16 · scaffold

- **Statement.** Copy each of U, P, Q, R in that order, as follows. Double the issue on its first two names and on its next two.
  Pay the first names of the two new issues together (the across choice). Pay the issue's last two names. The fourth birth is
  the output. The other third payment, a payment inside the first new issue (the within choice), is a control.
- **Why.** Frozen in the turnover test of FOUR-RECEIVERS-20261216-001, from the
  [copy record](../research/ANCESTRAL-USE-20261215-001/operation.md), so that all 24 receiving names are spent before any
  reading.
- **Rests on it.** Every statement of [turnover](../research/FOUR-RECEIVERS-20261216-001/turnover.md) about the outputs: the ten
  lists, "U and P never odd together" on the outputs, the refusal of U then P, and the second replacement. Also the
  [free draw's](../research/FOUR-RECEIVERS-20261216-001/draw.md) 43/5.
- **Challenge.** The within choice in each copy in turn was run. After it, in U's or P's copy, U and P can be odd together; in
  U's, Q's or R's copy U, Q and R can be odd together. The totals over each issue's descendants keep the six lists in every
  case. Untried: other internal schedules, and a copy onto two issues (the coordinator's scratch bench, not a study). The
  future: a copy chosen by growth, not supplied.
- **History.**
  - 2026-12-18 · FOUR-RECEIVERS-20261216-001 closed ([decision](../research/FOUR-RECEIVERS-20261216-001/decision.md)). The
    outputs' restriction is about the copy; the descendants' totals are about the law (Lemma 3, Theorem 5, independent check).
  - 2026-12-16 · Adopted at the freeze.
```

```
### A? · Read the first receiver's output before one free draw

**Assumed** · 2026-12-16 · scaffold

- **Statement.** After the copy, read U's output odd by the four-payment reader, by prescription. Then draw one payment under the
  frozen weighting. It designates X when both its names lie in X's output, for X among P, Q, R, and the common prescription then
  finishes the reader on the designated output. A second reading draws at the collected cut, before any reading.
- **Why.** Registered before the run in the revision of the turnover test's entrance note, as the reading of "the first free
  payment within a whole cut".
- **Rests on it.** [Free draw](../research/FOUR-RECEIVERS-20261216-001/draw.md): P's output is designated with 1/68, against
  5/2924 for Q's or R's.
- **Challenge.** With no reading, each output is designated with 5/5684 (independent check). Reading P's output instead sets U's
  output apart in the same parts (computed; the draw after it was not run). A weighting uniform over legal pairs keeps the three
  designations equal (argued, not run). The future: let the reading itself be drawn.
- **History.**
  - 2026-12-18 · FOUR-RECEIVERS-20261216-001 closed ([decision](../research/FOUR-RECEIVERS-20261216-001/decision.md)). At the
    collected cut the draw is blind (15/3772 each).
  - 2026-12-16 · Adopted before the run.
```

```
### A? · Enter the turnover test through a gate and readings registered before it ran

**Assumed** · 2026-12-16 · scaffold

- **Statement.**
  - Start the turnover only if the first test's independent check upholds the six lists.
  - Report one history and run the second as a check of the code.
  - Read "the outputs allow a list" over all settings of the other names.
  - Where the revision of the entrance note, written before any payment, differs from its first layer, take the revision.
  - Read "by counting" as the ordinary rule given the actual parts, and "by the surviving companions" as whether they alone
    decide the refusal.
  - Read "a path that avoids these output groups" as one payment between companions of two issues.
- **Why.** Set by the coordinator after the first test found that the two registered histories are one set of payments in two
  orders, and after the advisor's answer on the entrance note.
- **Rests on it.** Every verdict of [turnover](../research/FOUR-RECEIVERS-20261216-001/turnover.md) and
  [free draw](../research/FOUR-RECEIVERS-20261216-001/draw.md).
- **Challenge.** The other readings considered are listed in turnover's "The alternative explanations the frozen test names",
  and none changes a verdict there. The second history was run as a renaming check, and every compared number agrees with P and
  Q exchanged. The independent check narrowed four sentences of the revision (C2 to C5).
- **History.**
  - 2026-12-18 · FOUR-RECEIVERS-20261216-001 closed ([decision](../research/FOUR-RECEIVERS-20261216-001/decision.md)).
  - 2026-12-16 · Adopted before the run.
```

**History lines on existing entries** (newest first in each):
* **A525** (the frozen weighting): "2026-12-18 · [Turnover and the free draw](../research/FOUR-RECEIVERS-20261216-001/draw.md).
  Under a uniform eligible first name then a uniform legal partner, the draw after the copy and the reading of U designates the
  output set apart 43/5 times as often as each other output. A weighting uniform over legal pairs would make the three equal
  (argued by the independent check, not run). At minimum two the count's almost-sure stop uses this weighting with a divergent
  sum of reciprocal populations ([minimum two](../research/FOUR-RECEIVERS-20261216-001/minimum.md))."
* **A665** (the copy and reader): "2026-12-18 · [Turnover](../research/FOUR-RECEIVERS-20261216-001/turnover.md). The across copy
  applied to every intact issue of a part composes. The outputs allow the lower set of the joint lists, and the totals over the
  descendants keep the lists (Theorem 5, proved; independent check). The within choice keeps the totals and frees the output."
* **A677** (whole histories at one minimum): "2026-12-18 · [Minimum two](../research/FOUR-RECEIVERS-20261216-001/minimum.md).
  For seeds missing the even words outside a proper subspace containing the all-ones word, h = 2 + r, and the count carries over
  under the same conditions. Agreement at d = h needs no class. Stopping needs two conditions, proved necessary, and on six names
  the second suffices."
* **A678** (matching the parents of a released part): "2026-12-18 · [Four intact
  issues](../research/FOUR-RECEIVERS-20261216-001/collection.md). A part of four intact issues can hold a restriction not
  symmetric in the issues. Matched by birth rank the two registered histories differ; matched by lineage they are one (proved:
  independent payments commute)."

**Not entered as scaffolds.** Ticket F's supplied starts are samples, tested by being possible under the law (A347): the four
eight-name tables, the ten-name groups and the seeds outside the class. Its single tapes are examples. Its theorems are over all
seeds and histories. Its number 2 + r given to the decoder is A677's.

## (d) Ticket B's proof family

**Proposed `proof.md`** for `proofs/FOUR-RECEIVERS-20261216-001B/FOUR-RECEIVERS-20261216-001B-P001_turnover/`:

```
# Can that answer pass through another replacement?

**Standard statement.** In original eight-name growth (two payers, six fresh names at each payment, payers forgotten), take the
collected state of the first test's first history. There four intact issues U, P, Q, R make one separate part of 24 names among
328, with six sign lists. Copy each issue in turn by the four-payment copy: double it on its first two names and on its next
two, pay the first names of the two new issues together, then pay its last two names; the fourth birth is the output. After all
24 receiving names are spent, decide four things. What do the descendants and the four outputs allow? Does a paid reading of
the outputs still refuse U then P? Does the second history differ by more than a renaming? What does one freely drawn payment
designate under the frozen draw (a uniformly drawn eligible first name, then a uniformly drawn legal partner)?

**Nearest known result.** The [copy record](../../../research/ANCESTRAL-USE-20261215-001/operation.md) gives the across and
within tables for one intact issue at one supporting exterior, and its
[referee](../../../research/ANCESTRAL-USE-20261215-001/decision.md#after-the-referee) gives the hypotheses of the copy and the
reader. [What one intact issue can transmit](../../../research/JOINT-FUTURES-20261215-001/transmission.md) classifies the maps
an internal sequence can make (clear, copy, set positive). What this adds is the composition over several intact issues at
once. The joint lists pass to the outputs as their lower set (the literature's downward closure), and they stay exactly in the
totals over each issue's descendants.

**Proof.** [Turnover](../../../research/FOUR-RECEIVERS-20261216-001/turnover.md) ·
[Free draw](../../../research/FOUR-RECEIVERS-20261216-001/draw.md).
* Theorem 5 is proved from the definition of a payment. Take k intact issues of six in a state with full one-letter erasures, a
  setting x of the other names, and its sign lists Σ(x). Apply the across copy to every issue, in any order in which each copy's
  third payment follows its first two, with no other payment among the 4k. Then:
  * every payment is legal when Σ(x) is nonempty;
  * the descendants' table at x is the union over Σ(x) of products of the copy's one-issue tables;
  * the outputs allow exactly the lists below a member of Σ(x);
  * the totals over each issue's 22 descendants are exactly Σ(x).
* After any number of further copies the outputs allow the same lists (Corollary 7).
* On the first history:
  * All sixteen payments are legal. The sixteen groups have 5,376 parity vectors. The outputs allow ten lists, whose smallest
    excluded sets are U with P, U with Q and R, and P with Q and R. The totals are the six lists.
  * U then P is refused at P's last trial. U then Q and U then R pay. U, Q, then R is refused at the third reading.
  * With the within third payment in U's or P's copy, the outputs of U and P can be odd together (14 lists) and U then P pays.
    The totals keep the six lists in every case.
  * One payment between a companion of U and a companion of P, with no output paid and no reader, leaves descendant parts of 6,
    6, 36 and 44. The lists and the two even sixes are proved; the parts of 36 and 44 are computed.
* The free draw: at the collected cut each of P, Q and R is designated with 15/3772. After the copy and the reading of U, P's
  output is designated with 1/68 and Q's or R's with 5/2924. With no reading each has 5/5684.
* The second history gives every compared number from the cut on with P and Q exchanged, so no choice is transferred.

**Validation.** [Independent check](../../../research/FOUR-RECEIVERS-20261216-001/review/output.md).
* It used separate code with two engines. 844 numbers matched and none disagreed. It read the proof step by step and tested
  the theorem on 864 supplied starts with two and three issues.
* It holds with fixes, none a Block. Five are Narrowings: the proof's class and its orders; what is proved about the companion
  payment; the outputs' restriction resting on the supplied third payment; and the weighting and reading behind the draw's
  statement. Six fixes concern the coordinator's entrance files, one of them a corrected hand value of the advisor's. The fixes
  are stated in the [decision record](../../../research/FOUR-RECEIVERS-20261216-001/decision.md#after-the-independent-checks),
  since the notes are left as written.
* Not run:
  * arrival at these states by other routes, so the prices are lower bounds;
  * the second history's companion payments, within controls and draw, beyond the renaming check;
  * the theorem on other states reached from the seed, on more than three issues, or with other issue sizes.
* Supplied: every schedule, the copy and its third payment, the order U, P, Q, R, the reader, the reading of U before the draw,
  and the matching by birth rank. Each price is for that exact record.
```

**Manifest and result.**
* Status: `Proved`, with `remaining_obligations: []`. Both standing obligations are met: the transfer, readings, prices and
  roles are in `turnover.md` and `draw.md`, and limits and evidence were reviewed by `review/output.md`.
* Proposed `claim` and `result`: "After the frozen copy spends all 24 receiving names on the first history, the six collected
  lists stay exactly in the totals over each issue's descendants, and the four outputs allow the ten lists below them, so U and
  P are never odd together and the paid reading U then P is refused. The outputs' restriction holds for the across third
  payment of the copy. The composition is proved for k intact issues of six in any state with full one-letter erasures and any
  number of further copies. No choice is transferred: from the cut on the second history is the first with P and Q exchanged."

**Files the closed manifest should bind**, in addition to the 159 bound now (which include `test.md`, `preregistration.md`,
`entrance.md`, `entrance_advice.md`, `entrance_check.py`, `entrance_check.json` and the F and A proof families):
* the author's notes, code and outputs: `turnover.md`, `turnover.py`, `turnover.json`, `draw.md`, `draw.py`, `draw.json`;
* the check: `review/output.md`;
* the check's code: `replay/turn_lib.py`, `replay/turn_block.py`, `replay/turn_common.py`, `replay/turn_check_small.py`,
  `replay/turn_cut.py`, `replay/turn_onefamily.py`, `replay/turn_transfer.py`, `replay/turn_readings.py`,
  `replay/turn_variants.py`, `replay/turn_companions.py`, `replay/turn_ordinary.py`, `replay/turn_lemma.py`,
  `replay/turn_starts.py`, `replay/turn_theorem.py`, `replay/turn_extra.py`, `replay/turn_extra2.py`, `replay/turn_compare.py`;
* the check's outputs: `replay/turn_check_small.json`, `replay/turn_cut.json`, `replay/turn_onefamily.json`,
  `replay/turn_transfer.json`, `replay/turn_readings.json`, `replay/turn_variants.json`, `replay/turn_companions.json`,
  `replay/turn_ordinary.json`, `replay/turn_lemma.json`, `replay/turn_starts.json`, `replay/turn_theorem_a.json`,
  `replay/turn_theorem_b.json`, `replay/turn_extra.json`, `replay/turn_extra2.json`, `replay/turn_compare.json`;
* `replay/README.md`, which no manifest binds yet. Bind it after the thread adds C6's line ("Run `entrance_check.py` only as
  a script, never import it; a copy may be run elsewhere"), if it does.
* Optional: the committed modules the code imports through `prepare.py` (already bound by A), namely
  `../COMBINE-AGAIN-20261215-001/words.py`, `../FAMILY-RESTRICTION-20261215-001/parts.py` and
  `../ISSUE-SIZE-20261216-001/release.py`. Also the check's imports `replay/four_law.py` and `replay/four_ordinary.py`, which
  A binds.
* `decision.md`, as the brief asks, with one caution. No predecessor binds its decision record (WHOLE-CHOICES and ISSUE-SIZE,
  all four tickets each). A bound record cannot take "Final report as sent" or a later correction note, as THIRD-KNOT's took.
  Bind it only after the final report is appended, or leave it unbound as the predecessors did.

**Ticket Z.** WHOLE-CHOICES and ISSUE-SIZE closed their Z tickets with a proof family (`…Z-P001_conclusions`) that summarizes
the reconciliation. If the thread follows them, its text can be the decision record's "What the count certifies and what growth
carries" section.

## (e) Objects-index rows

No row exists for this study (`track.py objects` shows only the epic node). F and A have none either, so rows for them are
included. One `track.py object-add --epic FOUR-RECEIVERS-20261216-001 …` each:

* **B, turnover.**
  * `--object` "What a four-payment copy of every receiving issue carries after all 24 receiving names are spent"
  * `--standard` "The copy record's across copy applied to U, P, Q, R in order; the four-payment reader; the frozen draw"
  * `--population` "The first test's collected state on its first history, with the second as a renaming check; the theorem for
    k intact issues of six in any state with full one-letter erasures; 864 supplied starts with two and three issues"
  * `--definition` "The outputs allow a list when some missing word has those parities on the outputs; totals are parities over
    each issue's 22 living descendants"
  * `--outcome` "The totals keep exactly the six collected lists, up to one known flip per payment inside one issue's
    descendants. Under the across third payment the outputs allow the ten lists below them (smallest excluded U with P, U with Q
    and R, P with Q and R); with the within choice in U's or P's copy, U and P can be odd together (14 lists). Any number of
    further copies keeps the ten. U then P is refused at its last trial, and one payment between companions shows the role. The
    free draw is blind at the cut (15/3772 each) and favours P's output 43/5 after the reading of U, under the frozen draw."
  * `--status proved+computed` · `--record research/FOUR-RECEIVERS-20261216-001/turnover.md`
  * `--terms` "turnover, copy, lower set, downward closure, memory, outputs, companions, descendants' totals, B508"
* **F, minimum two.**
  * `--object` "Least weight, the least-word decoder and the agreement count for seeds missing the even words outside a
    subspace"
  * `--standard` "A proper linear subspace L of the even words containing the all-ones word; the seed misses E∖L; payments of two
    names with even issues of at least four; the frozen draw"
  * `--population` "Every such L on an even number m ≥ 4 of names and every legal history; checks on every subspace through
    eight names, ten names for the lock clause, and all 155 six-name seed classes of least weight two"
  * `--outcome` "The least weight is exactly 2 + r. The decoder returns the table from E∖K*, so it is exact at every state, the
    seed included, iff L is generated by its two-name words and all-ones; at a later state it is exact iff every word of L* even
    on each locked seed cell lies in K*. Under divergence the count stops almost surely at 2 + r, where every rival still
    possible from a seed of least weight two has the actual table. Agreement never needs the class; stopping needs least weight
    2 + r throughout and no partnerless unpaid opening name; the frozen control fails with chance at least 1/840; 11 of 155
    six-name classes stop."
  * `--status proved+computed` · `--record research/FOUR-RECEIVERS-20261216-001/minimum.md`
  * `--terms` "minimum two, least weight, decoder, agreement count, subspace, seed cells, lock, divergent sum"
* **A, four intact issues.**
  * `--object` "Joint sign lists of four intact issues collected from the same earlier payers, on two registered orders"
  * `--population` "Two registered 80-payment histories from the original eight. The second is the first with 405 pairs of
    independent payments exchanged and names by birth rank."
  * `--outcome` "One separate part of 24 with six lists: even total and one pair never odd together (U with P; U with Q). Reading
    U and then the excluded issue is refused at its last trial. Under the lineage matching the two tables are one, so the
    difference is of rank names, not a transferred choice. In nine runs the excluded issue follows the lineage fed by V's
    doubles. Four kinds of four-issue table are attained (8, 7, 6 and 4 lists); 'exactly four' is conditional on the
    three-issue site rules."
  * `--status proved+computed` · `--record research/FOUR-RECEIVERS-20261216-001/collection.md`
  * `--terms` "four intact issues, receivers, birth rank, lineage, commutation, renaming, six lists"
* **The study (Z).**
  * `--object` "What the count certifies and what growth carries (B543 and B544 reconciled)"
  * `--population` "The minimum-two class of seeds, and the two registered four-issue histories with their turnover"
  * `--outcome` "The count certifies agreement of whole tables at a matched least weight, not the table from its least words and
    not a history. Growth carries a restriction fixed by the preparation through complete turnover: exactly in the descendants'
    totals, and under the supplied copy as its lower set on the outputs. It carries no earlier choice, since the registered
    contrast is a reordering of independent payments."
  * `--status proved+computed` · `--record research/FOUR-RECEIVERS-20261216-001/decision.md`
  * `--terms` "agreement, reconstruction, memory, restriction, choice, renaming, turnover"

## Before closing: what the thread must check or do

1. **Corrections.** Decide on entries 1 to 4 (and 5) of (a). Log them in `docs/CORRECTIONS.md` in the same commit as the
   decision record, and name them in the report to John.
2. **Hivemind.** The coordinator's consultation of 2026-12-16 on the entrance note has only the order claim checked. Its
   second caller's check is still to add. Upheld in part:
   * upheld: 5,376 vectors; ten lists; the same ten for the companions' totals; the six totals; 292 weight vectors and 5
     remainders; 46 triples; 14, 14, 12, 12 lists; the parts after U's reading; 1/1020 and 1/8772; the third reading refused; every
     free-draw fraction at the cut;
   * wrong: the U, P companion parts, which are 6, 6, 36, 44;
   * needing a condition: the one-setting sentence needs every companion group mixed; the price claim of prediction 7 holds by
     computation, as the advisor warned; "empty as written" holds only in the frame of a separate part.
   Commit the hivemind alone, staging only that file.
3. **Ticket B's proof family.** Write `proof.md`, the manifest's status, claim and `remaining_obligations`, and `result.json`
   as in (d). Bind the files listed there. Decide on binding `decision.md` (the caution in (d)).
4. **Ticket Z.** Decide whether to give it a proof family like the predecessors'. Then set the statuses of B, Z and the epic
   with `research_scope.py set-status --class … --detail …`, and run `research_scope.py validate --id
   FOUR-RECEIVERS-20261216-001`.
5. **Tracking.** Run the four `object-add` rows, the four `assumption-new` blocks and the four history lines. Add the G19
   checkpoint and goal change (research-goals skill). Run `track.py long-set FOUR-RECEIVERS-Z1` when this writer is folded in.
6. **The advisor.** It ranks the next directions. Give it the decision record's "Unresolved" list, G19's open sub-goals B508 to
   B510, and the STOP for carrying a choice by reordering, as a question. Fill the placeholder, the Next step line and the
   Basket line from its answer.
7. **Hazard.** Never import `entrance_check.py` from the study folder. Nothing in `commit_epic.py` does.
8. **Pilot files.** `collection.py`, `payment.json`, `replace0.json`, `replace1.json`, `skip0.json`, `skip1.json`,
   `replay/check.py` and `replay/pilot.json` are unbound and were not opened by A's check. The change of hands lists them as
   unverified pilots, and they are committed as such with the study.
9. **Commit.** Run `python3 -B scripts/commit_epic.py --id FOUR-RECEIVERS-20261216-001 --summary "…"`, then `python3 -B
   scripts/build_program_views.py --write`. Append the report as sent under "Final report as sent" and commit it.
