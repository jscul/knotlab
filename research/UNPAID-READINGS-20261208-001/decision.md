# What stops a depth-two reading being paid?

## Final report as sent

**Mostly the merged word has no state before the write; once, on the closed arm of the two-constituent lower, nothing stops it.** Pairing every stored reading of each operand across the 177 rows read at nominal depth two in 40 stored censuses, one depth-two join on a tape's own births passes all six tests, four-to-three included. It is on closed seed 1 at birth 96, write (101, 108, 110), and joins the two constituents. A recheck with separate code passes it, and so does the referee of the two-constituents study. The reader had credited it only at depth one, because its book of 12 readings per name no longer held either part's reading; at a cap of 48 the reader credits it at depth two, but by a reading that fails the part-by-part guard (corrected 2026-12-08; [reader guard](../READER-GUARD-20261208-001/finding.md)). Of the other 160 rows outside the controls:
- 131 stop because the merged word has no state before the write;
- 12 because the write loses more than the word and its complement;
- 6 because some lower cause does not return the word;
- 5 at four-to-three, each one closing a pair already tied through an original;
- 6 have no usable pairing.

Computed; the matched true/fresh comparisons were not run. [Finding](finding.md) · [Frozen instrument](instrument.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · what stops depth two being paid | **Status:** Successful · computed; the birth-96 reading confirmed by the two-constituents referee | One paid-test depth-two join outside the controls; the rest stop mostly before the write |
| Local direction · combining stored readings | Continue | Cheap (seconds), and it found what the capped reader missed |
| Broader exploration · native depth two on running uppers | Found once, under a written rule on a built lower | The missing-cells study, running, tests both scaffolds |
| G18 · how newness compounds; G17 · typical and rare meeting patterns | Capability gained (computed) | A depth-two join of two separately grown parts on a tape's own births, at every archived test run |

**What was run.**
- **The ladder.** The frozen pairing ladder ran on the 40 stored censuses of the two-constituents, running-closings and neighbour-third studies. All 16 built joins pass, as the control requires. The two-constituents credits reproduce their four-to-three failure.
- **Rerun.** The ladder was rerun with the full-panel rung checked over every word before the table rung. The frozen pass had classed some rows by their first failing word. That rerun is the table reported; no outcome past the table rung changed.
- **Recheck.** The one pairing outside the controls was rechecked with separate code, then put through the advisor's further archived checks. All passed:
  - four-to-three with the shared original pinned;
  - the parent cuts at a shared complete original;
  - the panel widened by the separator;
  - parent B's sibling;
  - the six births alone.

[Pairings](pairings.py) · [Rerun](ladder_v2.py) · [Recheck](recheck.py) · [Further checks](checks96.py)

**The frozen prediction.** At least one more depth-two reading among the demoted rows (credence 0.6): holds.

**What it changes.** The two-constituents study's "at the archived paid standard, neither arm shows a depth-two join" was wrong for the closed arm. It is corrected there, in A468, in the goals doc and in the corrections log. On the open arm and the 47-original lower, no pairing of stored readings passes all six tests. That zero is a statement about a capped reader's stored readings.

**Not shown.** The study used only stored readings, and the matched true/fresh comparisons were not run. The join is one event on a built lower, under a written rule (A468). No rate follows.

**Next step:** Research directions. Selected: the missing cells (the two-constituents study's direction #2, the coordinator's pick), already running.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | One layer up: is a depth-two output used as a part? | 3/3 · G18's compounding on a tape's own births (advisor's credence of a pass 0.25) | 3/3 · stored tapes and the ladder | Closed seed 1: the nine later writes holding 110 with another upper-born name, first (105, 110, 124) at birth 194, with 110's depth-two readings as a part; then outputs 115, 116, 127, 128, 119 → a reading whose six causes and three closings all return the word, or each write's first failing rung | Alternative · deferred |
| 2 | The pairing ladder on the one-history censuses | 3/3 · depth two with no stopped lower, built lower or A468 (0.2) | 2/3 · rows keyed by prefix; about 247 entries | One cell, growing reading → a paid-test pairing with recheck, or the rung table for all cells | Alternative · deferred (overlaps another thread) |
| 3 | Count the six-birth patterns on each lower, with the chance A461 draws one | 3/3 · an exact count per lower and a rate under a named weighting (G17) | 2/3 · new enumerator | Pairs of parts on the bare 94-original lower → counts for 47, 94 and 139, or one hour on one lower | Alternative · deferred |
| 4 | Which births close a panel | 2/3 · whether depth two stops because of other births | 3/3 | The 131 rows with no full panel: test on the lower alone, then with the ancestor births → the three-way table | Alternative · deferred |
| 5 | A reader with no book: prime lost words by SAT | 2/3 · would make the open and 47-original zeros about tapes | 2/3 | Birth 96, widths up to 8 → both known readings found, or ten minutes | Alternative · deferred |
| 6 | The closed arm on the 376-original lower | 2/3 | 2/3 | Only if the 139-original closed cell pays | Alternative · deferred |
| 7 | Leftovers: the matched true/fresh comparisons at birth 96, the reader's held-pair field per pairing | 1/3 | 3/3 | Each filled | Alternative · deferred |

These directions and ratings are the advisor's (Fable 5.2, extra-high effort, read from the study's files). My checks against the code and records:
- **The advisor's checks of birth 96 were run, and all passed.** It had put each at 0.8 to 0.95.
- **Its two corrections to the finding are taken.** 108 had four credited closings before birth 96, not three. The rows' held-pair field describes the reader's pair, not the pairing's.
- **#1 and #3 are the cheapest routes to the program's goals.** #1 asks whether newness compounds one layer up on a tape's own births. #3 turns the six-birth pattern into a count and a rate under A461. The six births alone pass every test, which is #3's precondition.
- **#2 and #5 may overlap** the other thread's reader-free test of depth-two readiness, so I would hand them to that thread.
- **The span rule (A469) is not a weaker A468, as the advisor notes.** It refuses knots with one original from each constituent and an upper-born name, which A468 admits, and it admits knots wholly on one constituent's originals. The missing-cells report will say so.

**Corrections:** One, Not a block, in the two-constituents study: "at the archived paid standard, neither arm shows a depth-two join" was wrong for the closed arm. Logged with the referee's narrowings. [Corrections log](../../docs/CORRECTIONS.md)
**Goals:** G18 and G17 checkpoint: capability gained (computed).
**Assumptions:** No new entry. A464's history records that its cap hid a reading that passes every test. A468's history records the correction.
**Scaffolds:**
- **The reader (A464).** It supplied the stored readings and was not varied here. At a cap of 48 it credits the same write at depth two by another reading (referee), but that reading fails the part-by-part guard (corrected 2026-12-08), so the cap-48 credit is not a second witness. The join stands on its stored readings; the zeros elsewhere may depend on the cap.
- **The built lower and A468.** The join depends on both so far. The missing-cells study tests the closed rule on two grown lowers and a different rule on the built lower. A law with a growing base should replace both.
- **The order of the ladder's rungs.** It is a reading choice that only names where a row stops. Changing the order of full panel and table moved 34 rows between those two rungs and nothing past them.

**Advisor:** Fable 5.2 proposed this direction and its prediction at the two-constituents close. At this close it:
- reproduced the counts;
- named five archived checks that could break the join (all run, all passed);
- caught two errors in the finding;
- made predictions for the missing cells before any result;
- wrote the directions.

[Hivemind](../../docs/ADVISOR_HIVEMIND.md)
